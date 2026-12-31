"""Round 10: the final-week countdown wording on the dashboard.

Inside the last week before the exam the exam-countdown card must say
"N days to go" instead of rounding up to "1 week to go". This creates a
throwaway account, sets its exam date to two days away, checks the API and
the dashboard at 1440x900 and 390x844 in dark and light (the date pill reads
"2 days to go", never "week to go", and the revise-phase guidance is shown),
then sets the exam date back to the default 14 Feb 2027 and checks the
"7 weeks to go" wording returns.

Run: ~/.cache/qa/venv/bin/python artifacts/qa/countdown_days.py
Writes artifacts/qa/countdown_days.json and shots/countdown_days/.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from datetime import date, datetime, timedelta, timezone

os.environ["LD_LIBRARY_PATH"] = "/tmp/clibs/usr/lib/x86_64-linux-gnu:/tmp/clibs/lib/x86_64-linux-gnu"
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = "http://127.0.0.1:3000"
API = "http://127.0.0.1:8010"
SHOTS = "artifacts/qa/shots/countdown_days"
os.makedirs(SHOTS, exist_ok=True)
OUT = "artifacts/qa/countdown_days.json"
IST = timezone(timedelta(hours=5, minutes=30))
DEFAULT_EXAM_DATE = date(2027, 2, 14)
VIEWPORTS = [("desktop", 1440, 900), ("mobile", 390, 844)]
THEMES = ["dark", "light"]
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


def make_user() -> dict:
    ts = int(time.time() * 1000)
    email = f"qa.countdown.days.{ts}@example.com"
    password = "Str0ng!Passw0rd"
    status, tokens = api(
        "/api/v1/auth/signup", "POST",
        {"email": email, "username": f"qacd{ts % 10_000_000}", "display_name": "QA Countdown", "password": password},
    )
    assert status in (200, 201), tokens
    return {"email": email, "password": password, "token": tokens["access_token"]}


def login(page, email: str, password: str) -> None:
    page.goto(BASE + "/login", wait_until="domcontentloaded")
    page.wait_for_selector("input[type=email]", timeout=20000)
    page.fill("input[type=email]", email)
    page.fill("input[type=password]", password)
    page.click("button[type=submit]")
    page.wait_for_url("**/dashboard**", timeout=30000)
    page.wait_for_load_state("networkidle")


def main() -> None:
    user = make_user()
    today = datetime.now(IST).date()
    two_days = today + timedelta(days=2)

    # ── API: two days away ────────────────────────────────────────
    status, patched = api("/api/v1/users/me", "PATCH", {"exam_date": two_days.isoformat()}, token=user["token"])
    step("api exam date set to two days away", status == 200 and patched.get("exam_date") == two_days.isoformat(), str(patched.get("exam_date")))
    status, pace = api("/api/v1/users/me/exam-pace", token=user["token"])
    step("api pace reports 2 days left, 1 week left, revision phase",
         status == 200 and pace.get("days_left") == 2 and pace.get("weeks_left") == 1 and pace.get("phase") == "revise",
         f"days={pace.get('days_left')} weeks={pace.get('weeks_left')} phase={pace.get('phase')}")

    with sync_playwright() as p:
        browser = p.chromium.launch(
            env={"LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"], "FONTCONFIG_FILE": "/tmp/fonts.conf", "FONTCONFIG_PATH": "/etc/fonts"},
            args=["--disable-gpu", "--disable-dev-shm-usage"],
        )

        # ── Two days away: the date pill reads "2 days to go" ─────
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
                page.wait_for_timeout(500)

                pace_text = page.locator('[data-testid="exam-pace"]').inner_text()
                flat = " ".join(pace_text.split())
                step(f"{label}: countdown reads '2 days to go', not a week",
                     "Exams start in 2 days" in flat and "2 days to go" in flat and "week to go" not in flat.lower(),
                     flat[:150])
                step(f"{label}: day-before-exam guidance is shown",
                     "revising" in flat.lower() or "revise what you already know" in flat.lower(),
                     flat[:150])
                sw, iw = page.evaluate("() => [document.documentElement.scrollWidth, window.innerWidth]")
                step(f"{label}: no sideways overflow", sw <= iw + 1, f"{sw}/{iw}")
                name = f"{vp_name}_{theme}_2days.png"
                page.screenshot(path=os.path.join(SHOTS, name))
                shot_names.append(name)
                step(f"{label}: no page or console errors", not errors, str(errors[:2]))
                context.close()

        # ── Set the exam date back to the default ─────────────────
        status, restored = api("/api/v1/users/me", "PATCH", {"exam_date": DEFAULT_EXAM_DATE.isoformat()}, token=user["token"])
        step("api exam date set back to 14 Feb 2027", status == 200 and restored.get("exam_date") == DEFAULT_EXAM_DATE.isoformat(), str(restored.get("exam_date")))
        status, back = api("/api/v1/users/me/exam-pace", token=user["token"])
        step("api pace is back to the learn phase 45 days out",
             status == 200 and back.get("exam_date") == DEFAULT_EXAM_DATE.isoformat() and back.get("phase") == "learn" and back.get("days_left") == 45,
             f"exam={back.get('exam_date')} days={back.get('days_left')} phase={back.get('phase')}")

        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()
        page.goto(BASE + "/login", wait_until="domcontentloaded")
        page.evaluate("localStorage.setItem('theme', 'light')")
        login(page, user["email"], user["password"])
        page.wait_for_selector('[data-testid="exam-pace"]', timeout=20000)
        page.wait_for_timeout(500)
        flat = " ".join(page.locator('[data-testid="exam-pace"]').inner_text().split())
        step("restored: dashboard shows 45 days and '7 weeks to go' again",
             "Exams start in 45 days" in flat and "7 weeks to go" in flat and "days to go" not in flat.replace("45 days", ""),
             flat[:150])
        page.screenshot(path=os.path.join(SHOTS, "desktop_light_restored.png"))
        shot_names.append("desktop_light_restored.png")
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
