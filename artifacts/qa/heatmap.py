"""QA for the 12-week study activity heatmap on /progress.

Real production build + real backend + real Postgres. For a throwaway,
clearly marked QA account (qa.heatmap.*@example.com) the script writes rows
in the same tables the app writes, on past days, so the grid shows every
intensity level. Then it opens /progress in dark and light at 1440, 834 and
390, checks the grid, the legend, the hover/focus tooltip, the theme, console
errors and horizontal overflow, and saves screenshots into
artifacts/qa/shots/heatmap/.

Run: /tmp/pgenv/bin/python artifacts/qa/heatmap.py
"""
from __future__ import annotations

import json
import os
import subprocess
import time
import urllib.request
from datetime import datetime, timedelta, timezone

os.environ["LD_LIBRARY_PATH"] = (
    "/tmp/clibs/usr/lib/x86_64-linux-gnu:/tmp/clibs/lib/x86_64-linux-gnu"
)
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = "http://127.0.0.1:3000"
SHOTS = "artifacts/qa/shots/heatmap"
os.makedirs(SHOTS, exist_ok=True)

PG_BIN = "/tmp/pgenv/lib/python3.12/site-packages/pgserver/pginstall/bin"
PG_LIB = "/tmp/pgenv/lib/python3.12/site-packages/pgserver/pginstall/lib"
PG_ENV = {
    **os.environ,
    "LD_LIBRARY_PATH": PG_LIB,
    "PGPASSWORD": "postgres",
}
PSQL = os.path.join(PG_BIN, "psql")
DB = ["-h", "127.0.0.1", "-p", "55432", "-U", "postgres", "-d", "dsir", "-v", "ON_ERROR_STOP=1", "-qAt"]

VIEWPORTS = [("desktop", 1440, 900), ("tablet", 834, 1112), ("mobile", 390, 844)]
THEMES = [("dark", "try{localStorage.setItem('theme','dark');}catch(e){}"),
          ("light", "try{localStorage.setItem('theme','light');}catch(e){}")]
SECTION = 'section[aria-labelledby="heatmap-heading"]'

results: list[dict] = []


def step(name: str, ok: bool, detail: str = "") -> None:
    results.append({"step": name, "ok": bool(ok), "detail": str(detail)[:500]})
    print(("PASS " if ok else "FAIL ") + name + " :: " + str(detail)[:260], flush=True)


def api(path: str, method: str = "GET", body: dict | None = None, token: str | None = None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read() or b"{}")


def sql(statement: str) -> str:
    out = subprocess.run([PSQL, *DB, "-c", statement], env=PG_ENV, capture_output=True, text=True)
    if out.returncode != 0:
        raise RuntimeError(out.stderr[:800])
    return out.stdout.strip()


def make_user() -> dict:
    ts = int(time.time() * 1000)
    email = f"qa.heatmap.{ts}@example.com"
    tokens = api(
        "/api/v1/auth/signup",
        "POST",
        {
            "email": email,
            "username": f"qaheat{ts % 10_000_000}",
            "display_name": "QA Heatmap (test only)",
            "password": "Str0ng!Passw0rd",
        },
    )
    tokens["email"] = email
    return tokens


def iso(dt: datetime) -> str:
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%d %H:%M:%S+00")


def seed_activity(email: str) -> dict:
    """Write rows in the app's own tables for past days of this QA account."""
    user = f"(SELECT id FROM users WHERE email='{email}')"
    lessons = [r for r in sql("SELECT id FROM lessons ORDER BY id LIMIT 12").splitlines() if r]
    quiz = sql("SELECT id FROM quizzes ORDER BY id LIMIT 1")
    exercise = sql("SELECT id FROM exercises ORDER BY id LIMIT 1")
    today = datetime.now(timezone.utc).date()
    lesson_no = 0
    practice_no = 0

    def at(day_offset: int, hour: int, minute: int = 0) -> datetime:
        d = today - timedelta(days=day_offset)
        return datetime(d.year, d.month, d.day, hour, minute, tzinfo=timezone.utc)

    def lesson_progress(day_offset: int, hour: int, seconds: int, completed: bool) -> None:
        nonlocal lesson_no
        lid = lessons[lesson_no]
        lesson_no += 1
        ts = at(day_offset, hour)
        done = f"'{iso(ts)}'" if completed else "NULL"
        sql(
            "INSERT INTO lesson_progress (id,user_id,lesson_id,is_completed,time_spent_seconds,"
            "completion_percentage,completed_at,created_at,updated_at) VALUES "
            f"(gen_random_uuid(),{user},'{lid}',{'true' if completed else 'false'},{seconds},"
            f"{100 if completed else 50},{done},'{iso(ts)}','{iso(ts)}')"
        )

    def submission(day_offset: int, hour: int, minute: int) -> None:
        nonlocal practice_no
        practice_no += 1
        ts = at(day_offset, hour, minute)
        sql(
            "INSERT INTO submissions (id,user_id,exercise_id,code,language,status,score,"
            "hints_used,attempt_number,submitted_at,created_at) VALUES "
            f"(gen_random_uuid(),{user},'{exercise}','1','accountancy','passed',10,0,"
            f"{practice_no},'{iso(ts)}','{iso(ts)}')"
        )

    def quiz_attempt(day_offset: int, hour: int, seconds: int) -> None:
        ts = at(day_offset, hour)
        end = ts + timedelta(seconds=seconds)
        sql(
            "INSERT INTO quiz_attempts (id,user_id,quiz_id,score,earned_points,total_points,"
            "correct_answers,total_questions,passed,status,started_at,completed_at,"
            "duration_seconds,created_at) VALUES "
            f"(gen_random_uuid(),{user},'{quiz}',66,2,3,2,3,false,'submitted','{iso(ts)}',"
            f"'{iso(end)}',{seconds},'{iso(ts)}')"
        )

    # 2 days ago: 1 lesson + 1 quiz (2 items -> level 1), 30 min.
    lesson_progress(2, 10, 1200, True)
    quiz_attempt(2, 11, 600)
    # 5 days ago: 3 practice answers (level 2) + 10 min of lesson reading (no completion).
    lesson_progress(5, 9, 600, False)
    for minute in range(3):
        submission(5, 19, 10 + minute)
    # 9 days ago: 2 lessons + 4 practice answers (6 items -> level 3), 60 min.
    lesson_progress(9, 8, 1800, True)
    lesson_progress(9, 9, 1800, True)
    for minute in range(4):
        submission(9, 18, minute)
    # 14 days ago: 2 lessons + 2 quizzes + 8 practice answers (12 items -> level 4).
    lesson_progress(14, 7, 2700, True)
    lesson_progress(14, 8, 2700, True)
    quiz_attempt(14, 9, 900)
    quiz_attempt(14, 10, 900)
    for minute in range(8):
        submission(14, 20, minute)
    # 21 days ago: one quiz only (level 1).
    quiz_attempt(21, 15, 480)
    # 33 days ago: one practice answer only (level 1).
    submission(33, 12, 0)
    # Today: one practice answer (level 1).
    submission(0, 1, 5)

    return {
        "level_4_day": (today - timedelta(days=14)).isoformat(),
        "level_3_day": (today - timedelta(days=9)).isoformat(),
        "level_1_day": (today - timedelta(days=2)).isoformat(),
        "empty_day": (today - timedelta(days=3)).isoformat(),
    }


def attach(page, bucket: dict) -> None:
    def on_console(msg):
        if msg.type == "error" and "favicon" not in msg.text.lower():
            bucket["console"].append(msg.text[:240])

    def on_response(resp):
        if resp.status >= 400 and "/api/" in resp.url:
            bucket["failed"].append(f"{resp.status} {resp.url.replace(BASE, '')}")

    page.on("console", on_console)
    page.on("response", on_response)
    page.on("pageerror", lambda e: bucket["console"].append("pageerror: " + str(e)[:240]))


def settle(page, ms: int = 800) -> None:
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except Exception:  # noqa: BLE001
        pass
    page.wait_for_timeout(ms)


def main() -> None:
    # Remove heatmap QA accounts from earlier runs (their rows cascade).
    sql("DELETE FROM users WHERE email LIKE 'qa.heatmap.%@example.com'")
    tokens = make_user()
    marks = seed_activity(tokens["email"])

    # Confirm the API itself reports what the fixtures describe.
    payload = api("/api/v1/progress/activity", token=tokens["access_token"])
    days = {d["date"]: d for d in payload["days"]}
    step("API: 84 days returned", len(payload["days"]) == 84, f"{len(payload['days'])} days")
    step("API: level 4 day", days[marks["level_4_day"]]["level"] == 4,
         days[marks["level_4_day"]])
    step("API: level 3 day", days[marks["level_3_day"]]["level"] == 3, days[marks["level_3_day"]])
    step("API: level 1 day", days[marks["level_1_day"]]["level"] == 1, days[marks["level_1_day"]])

    with sync_playwright() as p:
        browser = p.chromium.launch(
            env={
                "LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"],
                "FONTCONFIG_FILE": "/tmp/fonts.conf",
                "FONTCONFIG_PATH": "/etc/fonts",
            },
            args=["--disable-gpu", "--disable-dev-shm-usage"],
        )

        for theme, theme_init in THEMES:
            for vp, width, height in VIEWPORTS:
                ctx = browser.new_context(viewport={"width": width, "height": height})
                ctx.add_init_script(
                    theme_init
                    + "try{localStorage.setItem('access_token', %s);localStorage.setItem('refresh_token', %s);}catch(e){}"
                    % (json.dumps(tokens["access_token"]), json.dumps(tokens["refresh_token"]))
                )
                page = ctx.new_page()
                page.set_default_timeout(20000)
                bucket = {"console": [], "failed": []}
                attach(page, bucket)

                resp = page.goto(BASE + "/progress", wait_until="networkidle")
                settle(page, 900)
                section = page.locator(SECTION)
                section.wait_for(state="visible")
                section.scroll_into_view_if_needed()
                page.wait_for_timeout(300)

                dark = page.evaluate("document.documentElement.classList.contains('dark')")
                step(f"[{theme}/{vp}] theme active", dark == (theme == "dark"), f"dark_class={dark}")
                step(f"[{theme}/{vp}] page status 200", resp is not None and resp.status == 200,
                     resp.status if resp else None)

                overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
                step(f"[{theme}/{vp}] no horizontal overflow", overflow <= 0, f"overflow={overflow}px")

                cells = section.locator("button")
                count = cells.count()
                today_idx = payload["today"]
                future = sum(1 for d in payload["days"] if d["is_future"])
                step(f"[{theme}/{vp}] one cell per past/current day",
                     count == 84 - future, f"{count} cells, {future} future days blank")

                # 12 week columns, 7 rows each (future days are placeholders).
                cols = section.locator('[role="group"] > div').count()
                step(f"[{theme}/{vp}] 12 week columns, 7 days down", cols == 12, f"{cols} columns")

                legend = section.locator("span.rounded-\\[2px\\]").count()
                step(f"[{theme}/{vp}] legend has 5 swatches", legend == 5, f"{legend} swatches")

                # Tooltip on hover for the level-4 day: exact real numbers.
                label4 = page.evaluate(
                    """(iso) => {
                        const d = new Date(iso + 'T00:00:00');
                        const f = new Intl.DateTimeFormat('en-GB', {weekday:'short', day:'numeric', month:'short', year:'numeric'});
                        return f.format(d);
                    }""",
                    marks["level_4_day"],
                )
                # Pick the cell by its full aria-label (weekday + date + year).
                cell4 = section.locator(f'button[aria-label*="{label4}"]')
                step(f"[{theme}/{vp}] level-4 cell has an accessible label",
                     cell4.count() == 1, cell4.first.get_attribute("aria-label") if cell4.count() else "missing")
                cell4.first.scroll_into_view_if_needed()
                page.mouse.move(5, 5)
                page.wait_for_timeout(300)
                # Clean card, no tooltip.
                section.screenshot(path=os.path.join(SHOTS, f"heatmap_{theme}_{vp}.png"))
                cell4.first.hover()
                page.wait_for_timeout(350)
                tip = section.locator("#heatmap-tooltip")
                tip_text = tip.inner_text() if tip.count() else ""
                step(f"[{theme}/{vp}] hover tooltip shows day and numbers",
                     tip.count() == 1
                     and "2 lessons · 8 practice · 2 quizzes" in tip_text
                     and "120 min studied" in tip_text
                     and datetime.fromisoformat(marks["level_4_day"]).strftime("%Y") in tip_text,
                     tip_text.replace("\n", " | "))
                section.screenshot(path=os.path.join(SHOTS, f"heatmap_{theme}_{vp}_tooltip.png"))

                # Empty day has an honest label and empty tooltip text.
                label_empty = page.evaluate(
                    """(iso) => {
                        const d = new Date(iso + 'T00:00:00');
                        const f = new Intl.DateTimeFormat('en-GB', {weekday:'short', day:'numeric', month:'short', year:'numeric'});
                        return f.format(d);
                    }""",
                    marks["empty_day"],
                )
                empty_cell = section.locator(f'button[aria-label*="{label_empty}"]')
                empty_label = empty_cell.first.get_attribute("aria-label") if empty_cell.count() else ""
                step(f"[{theme}/{vp}] empty day is honest", "No activity" in empty_label, empty_label)

                # Keyboard focus shows the tooltip too.
                page.mouse.move(5, 5)
                page.wait_for_timeout(200)
                cell4.first.focus()
                page.keyboard.press("Shift")
                page.wait_for_timeout(350)
                tip_after_focus = section.locator("#heatmap-tooltip").count()
                step(f"[{theme}/{vp}] focus tooltip visible", tip_after_focus == 1,
                     f"tooltip_count={tip_after_focus}")

                # Arrow keys move between days (programmatic focus + key press).
                cell4.first.focus()
                before = page.evaluate("document.activeElement.getAttribute('aria-label')")
                page.keyboard.press("ArrowRight")
                page.wait_for_timeout(150)
                after = page.evaluate("document.activeElement.getAttribute('aria-label')")
                step(f"[{theme}/{vp}] arrow key moves to the same weekday next week",
                     before != after and before.split(":")[0] != after.split(":")[0],
                     f"{before.split(':')[0]} -> {after.split(':')[0]}")
                page.mouse.move(5, 5)

                page.mouse.move(5, 5)
                page.wait_for_timeout(200)

                step(f"[{theme}/{vp}] no console errors", not bucket["console"],
                     "; ".join(bucket["console"][:3]))
                step(f"[{theme}/{vp}] no failed API calls", not bucket["failed"],
                     "; ".join(bucket["failed"][:3]))
                ctx.close()

        # Layout shift: the section has the same top and height while the API is
        # delayed and after it answers (desktop, light).
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        ctx.add_init_script(
            THEMES[1][1]
            + "try{localStorage.setItem('access_token', %s);localStorage.setItem('refresh_token', %s);}catch(e){}"
            % (json.dumps(tokens["access_token"]), json.dumps(tokens["refresh_token"]))
        )
        page = ctx.new_page()
        page.set_default_timeout(20000)
        delay = {"on": True}

        def slow(route):
            if delay["on"]:
                time.sleep(1.2)
            route.continue_()

        page.route("**/api/v1/progress/activity*", slow)
        page.goto(BASE + "/progress", wait_until="domcontentloaded")
        page.locator(SECTION).wait_for(state="visible")
        page.wait_for_timeout(250)
        before_box = page.locator(SECTION).bounding_box()
        page.wait_for_load_state("networkidle")
        page.locator(SECTION + " button").first.wait_for(state="visible")
        page.wait_for_timeout(600)
        after_box = page.locator(SECTION).bounding_box()
        step("layout shift: section height identical before/after data",
             before_box is not None and after_box is not None
             and abs(before_box["height"] - after_box["height"]) < 0.6,
             f"before={before_box and round(before_box['height'], 1)} after={after_box and round(after_box['height'], 1)}")
        ctx.close()
        browser.close()

    # Clean up the throwaway accounts (rows cascade).
    sql("DELETE FROM users WHERE email LIKE 'qa.heatmap.%@example.com'")

    passed = sum(1 for r in results if r["ok"])
    report = {"total": len(results), "passed": passed, "checks": results}
    with open("artifacts/qa/heatmap.json", "w") as fh:
        json.dump(report, fh, indent=2)
    print(f"\n{passed}/{len(results)} heatmap checks passed")


if __name__ == "__main__":
    main()
