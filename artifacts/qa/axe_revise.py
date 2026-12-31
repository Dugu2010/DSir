#!/usr/bin/env python3
"""Round 10: axe accessibility audit of the revise-phase dashboard.

The same way axe_practice.py audits /practice: a fresh learner whose exam date
is two days away is signed in, and /dashboard is audited at 390, 768 and 1440
pixels in dark and light themes. Besides zero axe violations it proves the
page is actually in the revision phase (countdown guidance, "2 days to go",
the revision links, "Take a mock exam today" as the first move, no lessons
a week / this-week chapters), has no sideways overflow, no console errors and
the chosen theme applied.

Usage: ~/.cache/qa/venv/bin/python artifacts/qa/axe_revise.py
Writes artifacts/qa/axe_revise.json and shots/dashboard_revise_<theme>_<width>.png.
"""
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
AXE = "/tmp/dsir/axe.min.js"
HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
OUT = os.path.join(HERE, "axe_revise.json")
IST = timezone(timedelta(hours=5, minutes=30))
WIDTHS = (390, 768, 1440)
THEMES = ("dark", "light")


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
    email = f"qa.axe.revise.{ts}@example.com"
    password = "Str0ng!Passw0rd"
    status, tokens = api(
        "/api/v1/auth/signup", "POST",
        {"email": email, "username": f"qaax{ts % 10_000_000}", "display_name": "QA Axe Revise", "password": password},
    )
    assert status in (200, 201), tokens
    return {"email": email, "token": tokens["access_token"], "refresh_token": tokens["refresh_token"]}


def main() -> int:
    os.makedirs(SHOTS, exist_ok=True)
    with open(AXE, encoding="utf-8") as fh:
        axe_source = fh.read()

    user = make_user()
    two_days = datetime.now(IST).date() + timedelta(days=2)
    status, patched = api("/api/v1/users/me", "PATCH", {"exam_date": two_days.isoformat()}, token=user["token"])
    assert status == 200, patched

    results = []
    failed = 0

    def init(theme: str) -> str:
        return (
            "try{localStorage.setItem('theme', %s);"
            "localStorage.setItem('access_token', %s);"
            "localStorage.setItem('refresh_token', %s);}catch(e){}"
            % (json.dumps(theme), json.dumps(user["token"]), json.dumps(user["refresh_token"]))
        )

    with sync_playwright() as p:
        browser = p.chromium.launch(
            env={"LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"], "FONTCONFIG_FILE": "/tmp/fonts.conf", "FONTCONFIG_PATH": "/etc/fonts"},
            args=["--disable-gpu", "--disable-dev-shm-usage"],
        )
        for theme in THEMES:
            for width in WIDTHS:
                height = 844 if width < 500 else (1024 if width < 1000 else 900)
                ctx = browser.new_context(viewport={"width": width, "height": height})
                ctx.add_init_script(init(theme))
                page = ctx.new_page()
                page.set_default_timeout(20000)
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)[:200]))
                page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" and "favicon" not in m.text.lower() else None)
                resp = page.goto(BASE + "/dashboard", wait_until="networkidle")
                page.wait_for_selector('[data-testid="exam-pace"]', timeout=20000)
                page.wait_for_selector('[data-testid="do-this-now"]', timeout=20000)
                page.wait_for_selector('[data-testid="today-plan"] li', timeout=20000)
                page.wait_for_timeout(900)

                pace_text = " ".join(page.locator('[data-testid="exam-pace"]').inner_text().split())
                pace_links = page.evaluate("() => [...document.querySelectorAll('[data-testid=exam-pace] a')].map(a => a.getAttribute('href'))")
                now_text = " ".join(page.locator('[data-testid="do-this-now"]').inner_text().split())
                now_href = page.locator('[data-testid="do-this-now-start"]').get_attribute("href") or ""
                lead_text = " ".join(page.locator('[data-testid="today-plan"] li').first.inner_text().split())
                lead_href = page.locator('[data-testid="today-plan"] li').first.locator("a").first.get_attribute("href") or ""
                revise_ok = (
                    "Exams start in 2 days" in pace_text
                    and "2 days to go" in pace_text
                    and "week to go" not in pace_text.lower()
                    and "aim for about" not in pace_text
                    and "this week's chapters" not in pace_text.lower()
                    and "/revision" in pace_links and "/exams" in pace_links
                    and "Take a mock exam today" in now_text and now_href == "/exams"
                    and "Take a mock exam" in lead_text and "start here" in lead_text.lower()
                    and lead_href.startswith("/quizzes/")
                )
                meta = page.evaluate(
                    """() => ({
                        scrollWidth: document.documentElement.scrollWidth,
                        innerWidth: window.innerWidth,
                        dark: document.documentElement.classList.contains('dark'),
                    })"""
                )
                page.add_script_tag(content=axe_source)
                axe = page.evaluate(
                    """async () => {
                        const r = await window.axe.run(document, {
                            runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'best-practice'] }
                        });
                        return { violations: r.violations.map(v => ({ id: v.id, impact: v.impact, nodes: v.nodes.length, targets: v.nodes.slice(0, 3).map(n => n.target.join(' ')) })) };
                    }"""
                )
                shot = f"dashboard_revise_{theme}_{width}.png"
                page.screenshot(path=os.path.join(SHOTS, shot), full_page=True)
                overflow = meta["scrollWidth"] > meta["innerWidth"]
                ok = (
                    resp is not None
                    and resp.status == 200
                    and not axe["violations"]
                    and not overflow
                    and not errors
                    and meta["dark"] == (theme == "dark")
                    and revise_ok
                )
                if not ok:
                    failed += 1
                results.append(
                    {
                        "route": "/dashboard",
                        "phase": "revise",
                        "theme": theme,
                        "width": width,
                        "status": resp.status if resp else None,
                        "theme_applied": meta["dark"],
                        "violations": axe["violations"],
                        "violation_count": len(axe["violations"]),
                        "overflow": overflow,
                        "scroll_width": meta["scrollWidth"],
                        "inner_width": meta["innerWidth"],
                        "console_errors": errors,
                        "revise_phase_markers_ok": revise_ok,
                        "pace_text": pace_text[:220],
                        "do_this_now": now_text[:160],
                        "do_this_now_href": now_href,
                        "first_plan_task": lead_text[:160],
                        "first_plan_href": lead_href,
                        "screenshot": f"artifacts/qa/shots/{shot}",
                        "ok": ok,
                    }
                )
                print(
                    f"{'PASS' if ok else 'FAIL'} {theme}/{width}: violations={len(axe['violations'])} overflow={overflow} "
                    f"errors={len(errors)} theme={meta['dark']} revise={revise_ok}",
                    flush=True,
                )
                ctx.close()
        browser.close()

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump({"route": "/dashboard", "phase": "revise", "widths": list(WIDTHS), "themes": list(THEMES), "results": results}, fh, indent=2)
    print(f"\n{len(results) - failed}/{len(results)} combos clean", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
