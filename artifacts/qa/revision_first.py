"""Browser QA for the revision-first plan in the last weeks before the exam (round 9).

Inside the final three weeks before the first paper (14 Feb 2027 by default)
Today must lead with revision instead of new chapters: the countdown card
drops the lessons-a-week target and the this-week chapter list and offers
flashcards and a mock exam; "Do this now" and the first plan task are the best
revision move for the learner (a mock paper when nothing is due), never a new
lesson. More than three weeks out the learn-phase plan is unchanged.

Run: ~/.cache/qa/venv/bin/python artifacts/qa/revision_first.py
Requires local API :8010, web :3000 and PostgreSQL :55432.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone

os.environ["LD_LIBRARY_PATH"] = "/tmp/clibs/usr/lib/x86_64-linux-gnu:/tmp/clibs/lib/x86_64-linux-gnu"
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = "http://127.0.0.1:3000"
API = "http://127.0.0.1:8010"
SHOTS = "artifacts/qa/shots/revision_first"
os.makedirs(SHOTS, exist_ok=True)
OUT = "artifacts/qa/revision_first.json"
IST = timezone(timedelta(hours=5, minutes=30))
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
    email = f"qa.revision.first.{tag}.{ts}@example.com"
    password = "Str0ng!Passw0rd"
    status, tokens = api(
        "/api/v1/auth/signup", "POST",
        {"email": email, "username": f"qarf{tag}{ts % 10_000_000}", "display_name": f"QA Rev {tag}", "password": password},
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
    far = make_user("learn")
    near = make_user("revise")

    # ── API: phases ────────────────────────────────────────────────
    status, far_pace = api("/api/v1/users/me/exam-pace", token=far["token"])
    step("api default date (45 days out) is the learn phase",
         status == 200 and far_pace.get("phase") == "learn" and far_pace.get("days_left") > 21 and far_pace.get("lessons_per_week", 0) > 0 and bool(far_pace.get("this_week_chapters")),
         f"phase={far_pace.get('phase')} days={far_pace.get('days_left')} per_week={far_pace.get('lessons_per_week')}")

    tomorrow = datetime.now(IST).date() + timedelta(days=1)
    patched = api("/api/v1/users/me", "PATCH", {"exam_date": tomorrow.isoformat()}, token=near["token"])
    step("api exam date can be set to the day before the first paper", patched[0] == 200, str(patched[1].get("exam_date")))
    status, pace = api("/api/v1/users/me/exam-pace", token=near["token"])
    step("api the day before the exam is the revision phase",
         status == 200 and pace.get("phase") == "revise" and pace.get("days_left") == 1
         and pace.get("lessons_per_week") == 0 and pace.get("lessons_per_day") == 0
         and pace.get("this_week_chapters") == [] and pace.get("this_week_lessons") == 0,
         f"phase={pace.get('phase')} days={pace.get('days_left')} chapters={len(pace.get('this_week_chapters') or [])}")
    next_lesson = pace.get("next_lesson") or {}
    step("api the next chapter is still offered as optional reading", bool(next_lesson.get("lesson_title")), str(next_lesson.get("lesson_title")))

    with sync_playwright() as p:
        browser = launch(p)

        # ── Revision phase UI ─────────────────────────────────────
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
                login(page, near["email"], near["password"])

                page.wait_for_selector('[data-testid="exam-pace"]', timeout=20000)
                page.wait_for_selector('[data-testid="do-this-now"]', timeout=20000)
                page.wait_for_selector('[data-testid="today-plan"] li', timeout=20000)
                page.wait_for_timeout(500)

                pace_text = page.locator('[data-testid="exam-pace"]').inner_text()
                pace_links = page.evaluate("() => [...document.querySelectorAll('[data-testid=exam-pace] a')].map(a => a.getAttribute('href'))")
                step(f"{label}: countdown card switches to revision guidance",
                     "Exams start in 1 day" in pace_text
                     and ("revising" in pace_text.lower() or "revise what you already know" in pace_text.lower())
                     and "/revision" in pace_links and "/exams" in pace_links,
                     f"{pace_text[:120].replace(chr(10), ' | ')} links={pace_links}")
                step(f"{label}: countdown card drops the lessons-a-week target and chapter plan",
                     "aim for about" not in pace_text and "This week's chapters" not in pace_text and "THIS WEEK'S CHAPTERS" not in pace_text,
                     pace_text[:100].replace("\n", " | "))

                now_text = page.locator('[data-testid="do-this-now"]').inner_text()
                now_href = page.locator('[data-testid="do-this-now-start"]').get_attribute("href") or ""
                step(f"{label}: Do this now leads with revision, not a new chapter",
                     "Take a mock exam today" in now_text and now_href == "/exams" and next_lesson.get("lesson_title", "@@") not in now_text
                     and "revise, don" in now_text.lower(),
                     f"{now_text[:130].replace(chr(10), ' | ')} href={now_href}")

                lead = page.locator('[data-testid="today-plan"] li').first
                lead_text = lead.inner_text()
                lead_href = lead.locator("a").first.get_attribute("href") or ""
                step(f"{label}: first plan task is the mock paper, marked Start here",
                     "Take a mock exam" in lead_text and "start here" in lead_text.lower() and lead_href.startswith("/quizzes/") and lead_href != "/exams",
                     f"{lead_text[:110].replace(chr(10), ' | ')} href={lead_href}")

                sw, iw = overflow(page)
                step(f"{label}: Today has no sideways overflow", sw <= iw + 1, f"{sw}/{iw}")
                name = f"{vp_name}_{theme}_revision_today.png"
                page.screenshot(path=os.path.join(SHOTS, name))
                shot_names.append(name)
                step(f"{label}: no page or console errors", not errors, str(errors[:2]))
                context.close()

        # ── Learn phase is unchanged ──────────────────────────────
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        page.goto(BASE + "/login", wait_until="domcontentloaded")
        page.evaluate("localStorage.setItem('theme', 'light')")
        login(page, far["email"], far["password"])
        page.wait_for_selector('[data-testid="exam-pace"]', timeout=20000)
        page.wait_for_selector('[data-testid="do-this-now"]', timeout=20000)
        page.wait_for_timeout(500)
        pace_text = page.locator('[data-testid="exam-pace"]').inner_text()
        step("45 days out: countdown still plans this week's chapters and lessons a week",
             "aim for about" in pace_text and "THIS WEEK'S CHAPTERS" in pace_text.upper(),
             pace_text[:120].replace("\n", " | "))
        now_href = page.locator('[data-testid="do-this-now-start"]').get_attribute("href") or ""
        step("45 days out: Do this now still starts the next lesson",
             now_href.startswith("/courses/") and "lesson=" in now_href, now_href)
        page.screenshot(path=os.path.join(SHOTS, "desktop_light_learn_today.png"))
        shot_names.append("desktop_light_learn_today.png")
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
