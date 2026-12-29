"""Browser QA for the saved exam date and the Today "Do this now" card.

Checks:
- API: default exam date (14 Feb 2027), days counted in India time, a saved
  date changes the countdown and weekly pace, reset with null, invalid dates
  are rejected, another learner keeps the default, and next_lesson is null
  when every chapter is done.
- UI at 1440x900 and 390x844 in dark and light: Today shows the exam card and
  the "Do this now" card with the next unfinished lesson, what it covers and a
  Start button; Settings saves and reloads the exam date; Today uses it;
  reset works; the done state says what to do next. Screenshots saved.

Run: /tmp/pgenv/bin/python artifacts/qa/exam_date.py
Requires local API :8010, web :3000 and PostgreSQL :55432.
"""
from __future__ import annotations

import json
import math
import os
import subprocess
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone

os.environ["LD_LIBRARY_PATH"] = "/tmp/clibs/usr/lib/x86_64-linux-gnu:/tmp/clibs/lib/x86_64-linux-gnu"
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = "http://127.0.0.1:3000"
API = "http://127.0.0.1:8010"
PSQL = "/tmp/pgenv/lib/python3.12/site-packages/pgserver/pginstall/bin/psql"
SHOTS = "artifacts/qa/shots/exam_date"
os.makedirs(SHOTS, exist_ok=True)
OUT = "artifacts/qa/exam_date.json"
IST = timezone(timedelta(hours=5, minutes=30))
DEFAULT_EXAM = date(2027, 2, 14)
VIEWPORTS = [("desktop", 1440, 900), ("mobile", 390, 844)]
THEMES = ["dark", "light"]
results: list[dict] = []
shot_names: list[str] = []


def step(name: str, ok: bool, detail: str = "") -> None:
    results.append({"step": name, "ok": bool(ok), "detail": str(detail)[:400]})
    print(("PASS " if ok else "FAIL ") + name + " :: " + str(detail)[:200], flush=True)


def sql(query: str) -> str:
    out = subprocess.run(
        [PSQL, "-h", "127.0.0.1", "-p", "55432", "-U", "postgres", "-d", "dsir", "-At", "-v", "ON_ERROR_STOP=1", "-c", query],
        capture_output=True, text=True, check=True,
    )
    return out.stdout.strip()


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
    email = f"qa.exam.date.{tag}.{ts}@example.com"
    password = "Str0ng!Passw0rd"
    status, tokens = api(
        "/api/v1/auth/signup", "POST",
        {"email": email, "username": f"qaex{tag}{ts % 10_000_000}", "display_name": f"QA Exam {tag}", "password": password},
    )
    assert status in (200, 201), tokens
    token = tokens["access_token"]
    status, me = api("/api/v1/auth/me", token=token)
    return {"email": email, "password": password, "token": token, "id": me["id"]}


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


def shot(page, name: str) -> None:
    page.screenshot(path=os.path.join(SHOTS, name))
    shot_names.append(name)


def days_to(target: date) -> int:
    return max(0, (target - datetime.now(IST).date()).days)


def overflow(page) -> tuple[int, int]:
    g = page.evaluate("() => ({sw: document.documentElement.scrollWidth, iw: window.innerWidth})")
    return g["sw"], g["iw"]


def main() -> None:
    user = make_user("a")
    other = make_user("b")
    done = make_user("done")

    # ── API checks ────────────────────────────────────────────────
    status, me = api("/api/v1/auth/me", token=user["token"])
    step("api new account has no saved exam date", status == 200 and me.get("exam_date") is None, str(me.get("exam_date")))
    status, pace = api("/api/v1/users/me/exam-pace", token=user["token"])
    step("api default exam date is 14 Feb 2027", pace.get("exam_date") == "2027-02-14", pace.get("exam_date"))
    step(f"api default countdown is {days_to(DEFAULT_EXAM)} days in India time", pace.get("days_left") == days_to(DEFAULT_EXAM), str(pace.get("days_left")))
    next_lesson = pace.get("next_lesson") or {}
    first_chapter = (pace.get("this_week_chapters") or [{}])[0]
    step(
        "api next_lesson is the first unfinished lesson of this week's chapter",
        bool(next_lesson)
        and next_lesson.get("course_slug") == first_chapter.get("course_slug")
        and next_lesson.get("module_title") == first_chapter.get("module_title")
        and next_lesson.get("lesson_slug") == first_chapter.get("lesson_slug")
        and next_lesson.get("lesson_number") == 1
        and bool(next_lesson.get("description") or next_lesson.get("objectives")),
        f"{next_lesson.get('lesson_title')} / {next_lesson.get('lesson_number')} of {next_lesson.get('lessons_in_chapter')}",
    )

    target = date(2027, 3, 1)
    status, patched = api("/api/v1/users/me", "PATCH", {"exam_date": target.isoformat()}, token=user["token"])
    step("api saves a new exam date", status == 200 and patched.get("exam_date") == "2027-03-01", str(patched.get("exam_date")))
    status, saved = api("/api/v1/auth/me", token=user["token"])
    step("api saved exam date survives a reload (/auth/me)", saved.get("exam_date") == "2027-03-01", str(saved.get("exam_date")))
    status, pace2 = api("/api/v1/users/me/exam-pace", token=user["token"])
    exp_days = days_to(target)
    exp_weeks = max(1, math.ceil(exp_days / 7)) if exp_days else 1
    remaining = pace2["total_lessons"] - pace2["lessons_done"]
    step(
        "api countdown and pace use the saved date",
        pace2["exam_date"] == "2027-03-01"
        and pace2["days_left"] == exp_days
        and pace2["weeks_left"] == exp_weeks
        and pace2["lessons_per_week"] == math.ceil(remaining / exp_weeks),
        f"days={pace2['days_left']} weeks={pace2['weeks_left']} perweek={pace2['lessons_per_week']}",
    )
    status, other_pace = api("/api/v1/users/me/exam-pace", token=other["token"])
    step("api another learner keeps the default date", other_pace.get("exam_date") == "2027-02-14" and other_pace.get("days_left") == days_to(DEFAULT_EXAM), str(other_pace.get("exam_date")))

    bad_results = []
    for bad in ("2035-01-01", "2025-01-01", "not-a-date"):
        st, _ = api("/api/v1/users/me", "PATCH", {"exam_date": bad}, token=user["token"])
        bad_results.append(st == 422)
    step("api rejects out-of-range and malformed dates", all(bad_results), str(bad_results))
    status, still = api("/api/v1/auth/me", token=user["token"])
    step("api rejected dates leave the saved date unchanged", still.get("exam_date") == "2027-03-01", str(still.get("exam_date")))

    status, reset = api("/api/v1/users/me", "PATCH", {"exam_date": None}, token=user["token"])
    step("api reset with null goes back to 14 Feb 2027", status == 200 and reset.get("exam_date") is None, str(reset.get("exam_date")))
    status, pace3 = api("/api/v1/users/me/exam-pace", token=user["token"])
    step("api countdown returns to the default after reset", pace3.get("exam_date") == "2027-02-14" and pace3.get("days_left") == days_to(DEFAULT_EXAM), str(pace3.get("days_left")))

    # Mark every core lesson complete for the done-state learner.
    sql(
        "insert into lesson_progress (id, user_id, lesson_id, is_completed, time_spent_seconds, completion_percentage, completed_at, created_at, updated_at) "
        "select gen_random_uuid(), "
        f"'{done['id']}'::uuid, l.id, true, 0, 100, now(), now(), now() "
        "from lessons l join modules m on m.id = l.module_id join courses c on c.id = m.course_id "
        "where c.slug in ('cbse-class-11-accountancy','cbse-class-11-business-studies','cbse-class-11-economics','cbse-class-11-english-core','cbse-class-11-computer-science') "
        "and l.status = 'published' and l.deleted_at is null;"
    )
    status, done_pace = api("/api/v1/users/me/exam-pace", token=done["token"])
    step(
        "api next_lesson is null when every chapter is done",
        done_pace.get("lessons_done") == done_pace.get("total_lessons") and done_pace.get("next_lesson") is None and done_pace.get("this_week_chapters") == [],
        f"done={done_pace.get('lessons_done')}/{done_pace.get('total_lessons')} next={done_pace.get('next_lesson')}",
    )

    # ── UI checks ─────────────────────────────────────────────────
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

                # ── Today: countdown, pace, Do this now ───────
                page.wait_for_selector('[data-testid="exam-pace"]', timeout=20000)
                page.wait_for_selector('[data-testid="do-this-now"]', timeout=20000)
                today = page.locator('[data-testid="exam-pace"]').inner_text()
                step(f"{label}: Today shows the default countdown", f"Exams start in {days_to(DEFAULT_EXAM)} days" in today, today[:90].replace("\n", " | "))
                card = page.locator('[data-testid="do-this-now"]')
                card_text = card.inner_text()
                step(
                    f"{label}: Do this now shows the next lesson and what it covers",
                    next_lesson.get("lesson_title", "") in card_text
                    and "WHAT IT COVERS" in card_text.upper()
                    and f"Lesson 1 of {next_lesson.get('lessons_in_chapter')}" in card_text,
                    card_text[:160].replace("\n", " | "),
                )
                start = page.locator('[data-testid="do-this-now-start"]')
                href = start.get_attribute("href") or ""
                step(f"{label}: Start points at the lesson", start.is_visible() and href == f"/courses/{next_lesson.get('course_slug')}/learn?lesson={next_lesson.get('lesson_slug')}", href)
                sw, iw = overflow(page)
                step(f"{label}: Today has no sideways overflow", sw <= iw + 1, f"{sw}/{iw}")
                shot(page, f"{vp_name}_{theme}_today.png")

                if vp_name == "desktop" and theme == "dark":
                    start.click()
                    page.wait_for_url(f"**/learn?lesson={next_lesson.get('lesson_slug')}**", timeout=20000)
                    page.wait_for_function(
                        "(t) => (document.querySelector('h1')?.innerText || '').includes(t)",
                        arg=next_lesson.get("lesson_title", ""),
                        timeout=20000,
                    )
                    body = page.locator("body").inner_text()
                    step("Start opens the lesson page", next_lesson.get("lesson_title", "") in body and next_lesson.get("lesson_slug", "") in page.url, page.url)
                    page.goto(BASE + "/dashboard", wait_until="networkidle")
                    page.wait_for_selector('[data-testid="do-this-now"]', timeout=20000)

                # ── Settings: save a new exam date ────────────
                page.goto(BASE + "/settings", wait_until="networkidle")
                page.wait_for_selector('[data-testid="exam-date-input"]', timeout=20000)
                value = page.locator('[data-testid="exam-date-input"]').input_value()
                status_text = page.locator('[data-testid="exam-date-status"]').inner_text()
                step(f"{label}: Settings shows the default exam date", value == "2027-02-14" and "Using the default date" in status_text, f"{value} / {status_text}")
                page.locator('[data-testid="exam-date-input"]').fill("2027-03-01")
                page.locator('[data-testid="exam-date-save"]').click()
                page.wait_for_function("() => (document.querySelector('[data-testid=\"exam-date-status\"]')?.innerText || '').includes('2027-03-01')", timeout=15000)
                page.wait_for_timeout(900)
                status_text = page.locator('[data-testid="exam-date-status"]').inner_text()
                step(f"{label}: Settings saves the new date", "Saved on your account: 2027-03-01" in status_text, status_text)
                step(f"{label}: reset button appears for a custom date", page.locator('[data-testid="exam-date-reset"]').is_visible())
                page.reload(wait_until="networkidle")
                page.wait_for_selector('[data-testid="exam-date-input"]', timeout=20000)
                value = page.locator('[data-testid="exam-date-input"]').input_value()
                status_text = page.locator('[data-testid="exam-date-status"]').inner_text()
                step(f"{label}: saved date survives a reload", value == "2027-03-01" and "Saved on your account: 2027-03-01" in status_text, f"{value} / {status_text}")
                sw, iw = overflow(page)
                step(f"{label}: Settings has no sideways overflow", sw <= iw + 1, f"{sw}/{iw}")
                shot(page, f"{vp_name}_{theme}_settings_saved.png")

                # ── Today uses the saved date ─────────────────
                page.goto(BASE + "/dashboard", wait_until="networkidle")
                page.wait_for_selector('[data-testid="exam-pace"]', timeout=20000)
                page.wait_for_timeout(700)
                today = page.locator('[data-testid="exam-pace"]').inner_text()
                step(
                    f"{label}: Today countdown uses the saved date",
                    f"Exams start in {days_to(target)} days" in today and "1 March 2027" in today,
                    today[:110].replace("\n", " | "),
                )
                step(
                    f"{label}: weekly pace uses the saved date",
                    f"about {math.ceil(remaining / exp_weeks)} lesson" in today,
                    today,
                )
                if vp_name == "mobile" and theme == "light":
                    shot(page, f"{vp_name}_{theme}_today_saved_date.png")

                # ── Reset back to 14 Feb 2027 ─────────────────
                page.goto(BASE + "/settings", wait_until="networkidle")
                page.wait_for_selector('[data-testid="exam-date-reset"]', timeout=20000)
                page.locator('[data-testid="exam-date-reset"]').click()
                page.wait_for_function("() => (document.querySelector('[data-testid=\"exam-date-status\"]')?.innerText || '').includes('Using the default date')", timeout=15000)
                page.wait_for_timeout(700)
                value = page.locator('[data-testid="exam-date-input"]').input_value()
                status_text = page.locator('[data-testid="exam-date-status"]').inner_text()
                step(f"{label}: reset restores the default exam date", value == "2027-02-14" and "Using the default date" in status_text, f"{value} / {status_text}")
                page.goto(BASE + "/dashboard", wait_until="networkidle")
                page.wait_for_selector('[data-testid="exam-pace"]', timeout=20000)
                page.wait_for_timeout(600)
                today = page.locator('[data-testid="exam-pace"]').inner_text()
                step(f"{label}: Today returns to the default countdown", f"Exams start in {days_to(DEFAULT_EXAM)} days" in today, today[:80].replace("\n", " | "))

                step(f"{label}: no page or console errors", not errors, str(errors[:2]))
                context.close()

        # ── Done state for a learner who finished every chapter ──
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)[:200]))
        page.goto(BASE + "/login", wait_until="domcontentloaded")
        page.evaluate("localStorage.setItem('theme', 'light')")
        login(page, done["email"], done["password"])
        page.wait_for_selector('[data-testid="do-this-now"]', timeout=20000)
        page.wait_for_timeout(600)
        card_text = page.locator('[data-testid="do-this-now"]').inner_text()
        links = page.evaluate("() => [...document.querySelectorAll('[data-testid=\"do-this-now\"] a')].map(a => a.getAttribute('href'))")
        step(
            "done state says what to do next",
            "Every chapter is done" in card_text and "/revision" in links and "/exams" in links and page.locator('[data-testid="do-this-now-start"]').count() == 0,
            f"{card_text[:100].replace(chr(10), ' | ')} links={links}",
        )
        step("done state has no page errors", not errors, str(errors[:2]))
        shot(page, "desktop_light_done.png")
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
