"""Browser QA for Today's plan on the exam countdown (round 7).

A Class 11 learner with no progress yet should see Today's plan start with the
same lesson the exam countdown paces to ("Do this now"), with the daily target
worked out from the exam date, instead of an unrelated quick quiz.

Checks:
- API: exam-pace has a next lesson and a daily target.
- UI at 1440x900 and 390x844 in dark and light: the first plan task is the
  pace's next lesson, marked "Start here", linking to the same lesson as the
  Do this now Start button; the plan states the lessons-a-day target for the
  exam date; no sideways overflow; no console/page errors. Screenshots saved.

Run: ~/.cache/qa/venv/bin/python artifacts/qa/today_plan.py
Requires local API :8010, web :3000 and PostgreSQL :55432.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

os.environ["LD_LIBRARY_PATH"] = "/tmp/clibs/usr/lib/x86_64-linux-gnu:/tmp/clibs/lib/x86_64-linux-gnu"
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = "http://127.0.0.1:3000"
API = "http://127.0.0.1:8010"
SHOTS = "artifacts/qa/shots/today_plan"
os.makedirs(SHOTS, exist_ok=True)
OUT = "artifacts/qa/today_plan.json"
VIEWPORTS = [("desktop", 1440, 900), ("mobile", 390, 844)]
THEMES = ["dark", "light"]
results: list[dict] = []
shot_names: list[str] = []


def step(name: str, ok: bool, detail: str = "") -> None:
    results.append({"step": name, "ok": bool(ok), "detail": str(detail)[:400]})
    print(("PASS " if ok else "FAIL ") + name + " :: " + str(detail)[:200], flush=True)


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


def make_user(tag: str) -> dict:
    ts = int(time.time() * 1000)
    email = f"qa.today.plan.{tag}.{ts}@example.com"
    password = "Str0ng!Passw0rd"
    status, tokens = api(
        "/api/v1/auth/signup", "POST",
        {"email": email, "username": f"qatp{tag}{ts % 10_000_000}", "display_name": f"QA Plan {tag}", "password": password},
    )
    assert status in (200, 201), tokens
    return {"email": email, "password": password, "token": tokens["access_token"]}


def launch(p):
    return p.chromium.launch(
        env={"LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"], "FONTCONFIG_FILE": "/tmp/fonts.conf", "FONTCONFIG_PATH": "/etc/fonts"},
        args=["--disable-gpu", "--disable-dev-shm-usage"],
    )


def login(page, email: str, password: str) -> None:
    page.goto(BASE + "/login", wait_until="domcontentloaded")
    page.wait_for_selector("input[type=email]", timeout=20000)
    page.fill("input[type=email]", email)
    page.fill("input[type=password]", password)
    page.click("button[type=submit]")
    page.wait_for_url("**/dashboard**", timeout=30000)
    page.wait_for_load_state("networkidle")


def overflow(page) -> tuple[int, int]:
    g = page.evaluate("() => ({sw: document.documentElement.scrollWidth, iw: window.innerWidth})")
    return g["sw"], g["iw"]


def main() -> None:
    user = make_user("a")
    status, pace = api("/api/v1/users/me/exam-pace", token=user["token"])
    nxt = pace.get("next_lesson") or {}
    per_day = pace.get("lessons_per_day", 0)
    step("api exam pace has a next lesson and daily target", status == 200 and bool(nxt.get("lesson_slug")) and per_day > 0,
         f"lesson={nxt.get('lesson_title')} per_day={per_day} exam={pace.get('exam_date')}")
    target_text = f"{per_day} lesson{'s' if per_day != 1 else ''} a day to finish before 14 Feb"
    lesson_href = f"/courses/{nxt.get('course_slug')}/learn?lesson={nxt.get('lesson_slug')}"

    with sync_playwright() as p:
        browser = launch(p)
        for vp_name, width, height in VIEWPORTS:
            for theme in THEMES:
                label = f"{vp_name}/{theme}"
                context = browser.new_context(viewport={"width": width, "height": height})
                page = context.new_page()
                errors: list[str] = []
                page.on("pageerror", lambda e: errors.append(str(e)[:200]))
                page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" and "favicon" not in m.text.lower() else None)
                page.goto(BASE + "/login", wait_until="domcontentloaded")
                page.evaluate(f"localStorage.setItem('theme', '{theme}')")
                login(page, user["email"], user["password"])

                page.wait_for_selector('[data-testid="exam-pace"]', timeout=20000)
                page.wait_for_selector('[data-testid="do-this-now"]', timeout=20000)
                page.wait_for_selector('[data-testid="today-plan"] li', timeout=20000)
                page.wait_for_timeout(500)

                plan = page.locator('[data-testid="today-plan"]')
                lead = plan.locator("li").first
                lead_text = lead.inner_text()
                lead_href = lead.locator("a").first.get_attribute("href") or ""
                # The badge is styled uppercase, so inner_text returns "START HERE".
                step(f"{label}: Today's plan starts with the lesson the countdown paces to",
                     nxt.get("lesson_title", "") in lead_text and "start here" in lead_text.lower() and lead_href == lesson_href,
                     f"{lead_text[:110].replace(chr(10), ' | ')} href={lead_href}")
                now_href = page.locator('[data-testid="do-this-now-start"]').get_attribute("href") or ""
                step(f"{label}: plan and Do this now point at the same lesson", now_href == lesson_href and now_href == lead_href, now_href)

                body = page.locator("main").first.inner_text()
                step(f"{label}: plan states today's pace for the exam date", target_text in body and "14 Feb" in body, target_text)
                step(f"{label}: plan no longer starts with an unpractised quiz",
                     "start here" in lead_text.lower() and "Try a quick quiz" not in lead_text, lead_text[:80].replace("\n", " | "))

                sw, iw = overflow(page)
                step(f"{label}: Today has no sideways overflow", sw <= iw + 1, f"{sw}/{iw}")
                name = f"{vp_name}_{theme}_today_plan.png"
                page.screenshot(path=os.path.join(SHOTS, name))
                shot_names.append(name)
                step(f"{label}: no page or console errors", not errors, str(errors[:2]))
                context.close()
        browser.close()

    passed = sum(1 for r in results if r["ok"])
    total = len(results)
    with open(OUT, "w") as fh:
        json.dump({"passed": passed, "total": total, "bad": [r for r in results if not r["ok"]], "results": results, "shots": shot_names}, fh, indent=2)
    print(f"\n{passed}/{total} passed", flush=True)
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
