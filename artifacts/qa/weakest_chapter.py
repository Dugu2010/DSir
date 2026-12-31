"""Round 10: the weakest-chapter task on Today's plan, from real practice results.

Creates throwaway learners, records graded practice submissions in two seeded
chapters (70% in chapter A, 75% in chapter B), and checks:

* API: GET /api/v1/practice/weakest-chapter is null for a learner with no
  practice, then returns chapter A (lowest accuracy) with the unpassed
  question as its one-tap target and the chapter/course links;
* Dashboard (1440 light and 390 dark): Today's plan shows "Redo practice:
  <chapter A>" with a direct link to that question, the link opens the
  practice question page, no sideways overflow, no console errors.

Run: ~/.cache/qa/venv/bin/python artifacts/qa/weakest_chapter.py
Requires local API :8010, web :3000 and PostgreSQL (psql shim at :55432).
Writes artifacts/qa/weakest_chapter.json and shots/weakest_chapter/.
"""
from __future__ import annotations

import json
import os
import subprocess
import time
import urllib.error
import urllib.request

os.environ["LD_LIBRARY_PATH"] = "/tmp/clibs/usr/lib/x86_64-linux-gnu:/tmp/clibs/lib/x86_64-linux-gnu"
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = "http://127.0.0.1:3000"
API = "http://127.0.0.1:8010"
SHOTS = "artifacts/qa/shots/weakest_chapter"
os.makedirs(SHOTS, exist_ok=True)
OUT = "artifacts/qa/weakest_chapter.json"
PSQL = "/tmp/pgenv/lib/python3.12/site-packages/pgserver/pginstall/bin/psql"
results: list[dict] = []
shot_names: list[str] = []


def step(name: str, ok: bool, detail: str = "") -> None:
    results.append({"step": name, "ok": bool(ok), "detail": str(detail)[:400]})
    print(("PASS " if ok else "FAIL ") + name + " :: " + str(detail)[:220], flush=True)


def api(path: str, method: str = "GET", body: dict | None = None, token: str | None = None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(API + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as exc:
        return exc.code, json.loads(exc.read() or b"{}")


def psql(sql: str) -> str:
    proc = subprocess.run(
        [PSQL, "-h", "127.0.0.1", "-p", "55432", "-U", "postgres", "-d", "dsir", "-At", "-v", "ON_ERROR_STOP=1", "-c", sql],
        capture_output=True, text=True, env={**os.environ, "PGPASSWORD": "postgres"}, timeout=30,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"psql failed: {proc.stderr.strip()[:200]}")
    return proc.stdout.strip()


def make_user(tag: str) -> dict:
    ts = int(time.time() * 1000)
    email = f"qa.weakest.chapter.{tag}.{ts}@example.com"
    password = "Str0ng!Passw0rd"
    status, tokens = api(
        "/api/v1/auth/signup", "POST",
        {"email": email, "username": f"qawc{tag}{ts % 10_000_000}", "display_name": f"QA Weak {tag}", "password": password},
    )
    assert status in (200, 201), tokens
    status, me = api("/api/v1/users/me", token=tokens["access_token"])
    assert status == 200, me
    return {"email": email, "password": password, "token": tokens["access_token"], "id": me["id"]}


def login(page, email: str, password: str) -> None:
    page.goto(BASE + "/login", wait_until="domcontentloaded")
    page.wait_for_selector("input[type=email]", timeout=20000)
    page.fill("input[type=email]", email)
    page.fill("input[type=password]", password)
    page.click("button[type=submit]")
    page.wait_for_url("**/dashboard**", timeout=30000)
    page.wait_for_load_state("networkidle")


def main() -> None:
    clean = make_user("clean")
    learner = make_user("weak")

    # ── Seeded practice chapters and submissions ──────────────────
    rows = [
        line.split("|")
        for line in psql(
            "select e.lesson_id, l.title, array_agg(e.id order by e.display_order, e.id)::text "
            "from exercises e join lessons l on l.id = e.lesson_id "
            "where e.deleted_at is null group by 1, 2 having count(*) >= 2 "
            "order by count(*) desc, l.title limit 2"
        ).splitlines()
        if line
    ]
    assert len(rows) == 2, rows
    (lesson_a, title_a, ex_a), (lesson_b, title_b, ex_b) = rows
    ex_a = ex_a.strip("{}").split(",")
    ex_b = ex_b.strip("{}").split(",")
    try:
        psql(
            "insert into submissions (user_id, exercise_id, code, language, status, score, attempt_number, submitted_at) values "
            f"('{learner['id']}', '{ex_a[0]}', 'qa', 'python', 'passed', 100, 1, now() - interval '3 hours'),"
            f"('{learner['id']}', '{ex_a[1]}', 'qa', 'python', 'failed', 40, 1, now() - interval '2 hours'),"
            f"('{learner['id']}', '{ex_b[0]}', 'qa', 'python', 'failed', 75, 1, now() - interval '1 hour')"
        )

        # ── API ───────────────────────────────────────────────────
        status, empty = api("/api/v1/practice/weakest-chapter", token=clean["token"])
        step("api a learner with no practice has no weakest chapter", status == 200 and empty is None, f"{status} {empty}")

        status, weak = api("/api/v1/practice/weakest-chapter", token=learner["token"])
        step("api weakest chapter is the one with the lowest accuracy",
             status == 200 and weak and weak.get("lesson_slug") and weak.get("lesson_title") == title_a
             and weak.get("accuracy") == 70.0 and weak.get("attempted_exercises") == 2 and weak.get("passed_exercises") == 1,
             f"{weak.get('lesson_title') if weak else weak} acc={weak.get('accuracy') if weak else None}")
        step("api the target is the unpassed question, one tap away",
             bool(weak) and weak.get("exercise_id") == ex_a[1] and weak.get("practice_href") == f"/practice/{ex_a[1]}",
             f"{weak.get('practice_href') if weak else None}")
        step("api the chapter link points at the lesson in its course",
             bool(weak) and weak.get("link") == f"/courses/{weak.get('course_slug')}/learn?lesson={weak.get('lesson_slug')}",
             str(weak.get("link") if weak else None))

        with sync_playwright() as p:
            browser = p.chromium.launch(
                env={"LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"], "FONTCONFIG_FILE": "/tmp/fonts.conf", "FONTCONFIG_PATH": "/etc/fonts"},
                args=["--disable-gpu", "--disable-dev-shm-usage"],
            )
            for vp_name, width, height, theme in [("desktop", 1440, 900, "light"), ("mobile", 390, 844, "dark")]:
                label = f"{vp_name}/{theme}"
                context = browser.new_context(viewport={"width": width, "height": height})
                page = context.new_page()
                errors: list[str] = []
                page.on("pageerror", lambda e: errors.append(str(e)[:200]))
                page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" and "favicon" not in m.text.lower() else None)
                page.goto(BASE + "/login", wait_until="domcontentloaded")
                page.evaluate(f"localStorage.setItem('theme', '{theme}')")
                login(page, learner["email"], learner["password"])
                page.wait_for_selector('[data-testid="today-plan"] li', timeout=20000)
                page.wait_for_timeout(600)

                plan_text = " ".join(page.locator('[data-testid="today-plan"]').inner_text().split())
                task = page.locator(f'[data-testid="today-plan"] a[href="/practice/{ex_a[1]}"]').first
                count = page.locator(f'[data-testid="today-plan"] a[href="/practice/{ex_a[1]}"]').count()
                step(f"{label}: Today's plan has a weakest-chapter task linking straight to the question",
                     count == 1 and f"Redo practice: {title_a}" in plan_text and "70% best score on 2 questions" in plan_text
                     and "1 of 2 passed" in plan_text,
                     f"count={count} :: {plan_text[:170]}")
                sw, iw = page.evaluate("() => [document.documentElement.scrollWidth, window.innerWidth]")
                step(f"{label}: Today has no sideways overflow", sw <= iw + 1, f"{sw}/{iw}")
                name = f"{vp_name}_{theme}_today.png"
                page.screenshot(path=os.path.join(SHOTS, name))
                shot_names.append(name)

                task.click()
                page.wait_for_url(f"**/practice/{ex_a[1]}**", timeout=20000)
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(700)
                body = " ".join(page.locator("body").inner_text().split())
                step(f"{label}: the task opens that practice question",
                     f"/practice/{ex_a[1]}" in page.url and len(body) > 120
                     and any(w in body.lower() for w in ("submit", "answer", "check", "question")),
                     f"{page.url} :: {body[:100]}")
                name2 = f"{vp_name}_{theme}_question.png"
                page.screenshot(path=os.path.join(SHOTS, name2))
                shot_names.append(name2)
                step(f"{label}: no page or console errors", not errors, str(errors[:2]))
                context.close()
            browser.close()
    finally:
        psql(f"delete from submissions where user_id = '{learner['id']}'")

    # Clean-up verified through the API: no practiced chapter left behind.
    status, gone = api("/api/v1/practice/weakest-chapter", token=learner["token"])
    step("api after the QA submissions are removed the task is gone", status == 200 and gone is None, f"{status} {gone}")

    passed = sum(1 for r in results if r["ok"])
    total = len(results)
    with open(OUT, "w") as fh:
        json.dump({"passed": passed, "total": total, "bad": [r for r in results if not r["ok"]], "results": results, "shots": shot_names}, fh, indent=2)
    print(f"\n{passed}/{total} passed", flush=True)
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
