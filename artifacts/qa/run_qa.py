"""Real-browser QA for DSir: login, visit every page, screenshot, log errors.

Run with /tmp/pgenv/bin/python artifacts/qa/run_qa.py
Requires the local Next server on :3000 and API on :8010.
"""
from __future__ import annotations

import json
import os
import urllib.request

os.environ["LD_LIBRARY_PATH"] = (
    "/tmp/clibs/usr/lib/x86_64-linux-gnu:/tmp/clibs/lib/x86_64-linux-gnu"
)

from playwright.sync_api import sync_playwright  # noqa: E402

BASE = "http://127.0.0.1:3000"
SHOTS = "artifacts/qa/shots"
os.makedirs(SHOTS, exist_ok=True)

ADMIN = ("admin@dsir.dev", "Admin@123!")
STUDENT = ("demo@dsir.dev", "Demo@123!")

DESKTOP = {"width": 1440, "height": 900}
TABLET = {"width": 834, "height": 1112}
MOBILE = {"width": 390, "height": 844}
KEY_FOR_TABLET = {"/", "/courses", "/dashboard", "/classroom", "/assignments"}


def slugify(name: str) -> str:
    return name.replace("/", "_").replace("?", "").replace("=", "")


def launch(p):
    return p.chromium.launch(
        env={
            "LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"],
            "FONTCONFIG_FILE": "/tmp/fonts.conf",
            "FONTCONFIG_PATH": "/etc/fonts",
        },
        args=["--disable-gpu", "--disable-dev-shm-usage"],
    )


def login(page, email: str, password: str):
    page.goto(BASE + "/login", wait_until="networkidle")
    try:
        page.wait_for_selector("input[type=email]", timeout=15000)
    except Exception:  # noqa: BLE001
        page.reload(wait_until="networkidle")
        page.wait_for_selector("input[type=email]", timeout=20000)
    page.fill("input[type=email]", email)
    page.fill("input[type=password]", password)
    page.click("button[type=submit]")
    page.wait_for_url("**/dashboard**", timeout=30000)
    page.wait_for_load_state("networkidle")


def visit(page, path: str, viewport_name: str, report: list):
    entry = {"path": path, "viewport": viewport_name, "console": [], "failed": [], "status": None}
    console_errors: list[str] = []
    failed: list[str] = []

    def on_console(msg):
        if msg.type == "error":
            console_errors.append(msg.text[:300])

    def on_response(resp):
        if resp.status >= 400 and "/api/" in resp.url:
            failed.append(f"{resp.status} {resp.url.replace(BASE, '')}")

    def on_pageerror(err):
        console_errors.append("pageerror: " + str(err)[:300])

    page.on("console", on_console)
    page.on("response", on_response)
    page.on("pageerror", on_pageerror)
    try:
        resp = page.goto(BASE + path, wait_until="networkidle", timeout=45000)
        entry["status"] = resp.status if resp else None
    except Exception as exc:  # noqa: BLE001
        entry["console"].append(f"navigation error: {exc}"[:300])
    page.wait_for_timeout(900)
    entry["console"] = sorted(set(console_errors))
    entry["failed"] = sorted(set(failed))
    try:
        entry["title"] = page.title()
        entry["final_url"] = page.url.replace(BASE, "")
    except Exception:  # noqa: BLE001
        entry["final_url"] = path
    try:
        overflow = page.evaluate(
            "() => ({sw: document.documentElement.scrollWidth, iw: window.innerWidth})"
        )
        entry["overflow"] = overflow["sw"] > overflow["iw"] + 1
        entry["scrollWidth"] = overflow["sw"]
        entry["innerWidth"] = overflow["iw"]
    except Exception:  # noqa: BLE001
        entry["overflow"] = None

    name = f"{viewport_name}__{slugify(path.strip('/') or 'home')}.png"
    try:
        page.screenshot(path=os.path.join(SHOTS, name), full_page=True)
        entry["shot"] = name
    except Exception as exc:  # noqa: BLE001
        entry["shot"] = None
        entry["console"].append("screenshot failed: " + str(exc)[:200])
    report.append(entry)
    for event, fn in (("console", on_console), ("response", on_response), ("pageerror", on_pageerror)):
        try:
            page.remove_listener(event, fn)
        except Exception:  # noqa: BLE001
            pass


def run_role(p, label, creds, paths, extra_tablet_paths, report, state):
    for vp_name, vp in (("desktop", DESKTOP), ("mobile", MOBILE), ("tablet", TABLET)):
        modelist = [(vp_name, vp)]
        for name, view in modelist:
            context = None
            page = None
            try:
                if not state["browser"].is_connected():
                    state["browser"] = launch(p)
                context = state["browser"].new_context(viewport=view)
                page = context.new_page()
                login(page, *creds)
            except Exception as exc:  # noqa: BLE001
                report.append({"path": "__login__", "viewport": name, "role": label,
                               "console": [f"login/browser error: {exc}"[:300]], "failed": [],
                               "status": None, "overflow": None})
                try:
                    if context:
                        context.close()
                except Exception:  # noqa: BLE001
                    pass
                try:
                    state["browser"] = launch(p)
                except Exception:  # noqa: BLE001
                    pass
                continue
            for path in paths:
                if name == "tablet" and path not in extra_tablet_paths:
                    continue
                if not state["browser"].is_connected():
                    # Browser died on the previous page: record and restart.
                    report.append({"path": path, "viewport": name, "role": label,
                                   "console": ["browser process died on previous page"],
                                   "failed": [], "status": None, "overflow": None})
                    try:
                        context.close()
                    except Exception:  # noqa: BLE001
                        pass
                    state["browser"] = launch(p)
                    try:
                        context = state["browser"].new_context(viewport=view)
                        page = context.new_page()
                        login(page, *creds)
                    except Exception:  # noqa: BLE001
                        break
                visit(page, path, name, report)
            try:
                context.close()
            except Exception:  # noqa: BLE001
                pass
        print(f"[{label}] {vp_name} done", flush=True)


def main():
    report: list = []
    console_paths = [
        "/dashboard",
        "/progress",
        "/courses",
        "/courses/cbse-class-11-business-studies",
        "/courses/cbse-class-11-business-studies/learn",
        "/practice",
        "/quizzes",
        "/exams",
        "/revision",
        "/classroom",
        "/assignments",
        "/calendar",
        "/messages",
        "/library",
        "/discussions",
        "/projects",
        "/ai",
        "/achievements",
        "/leaderboard",
        "/bookmarks",
        "/profile",
        "/profile/certificates",
        "/settings",
        "/notifications",
        "/practice/workspace",
    ]
    admin_paths = ["/dashboard", "/admin", "/admin/ai"]
    state = {}

    with sync_playwright() as p:
        state["browser"] = launch(p)
        # Public home
        context = state["browser"].new_context(viewport=DESKTOP)
        page = context.new_page()
        visit(page, "/", "desktop", report)
        context.close()
        for vp_name, vp in (("mobile", MOBILE), ("tablet", TABLET)):
            context = state["browser"].new_context(viewport=vp)
            page = context.new_page()
            visit(page, "/", vp_name, report)
            context.close()

        # Resolve the first lesson of the new Business Studies course.
        context = state["browser"].new_context(viewport=DESKTOP)
        page = context.new_page()
        login(page, *STUDENT)
        page.goto(BASE + "/courses/cbse-class-11-business-studies/learn", wait_until="networkidle")
        hrefs = page.eval_on_selector_all("a[href*='/learn/']", "els => els.map(e => e.getAttribute('href'))")
        lesson_path = hrefs[0] if hrefs else None
        lesson_title = None
        if lesson_path:
            # Follow the link once to prove it opens the named lesson.
            page.goto(BASE + lesson_path, wait_until="networkidle")
            try:
                page.wait_for_selector("h1", timeout=8000)
                lesson_title = (page.locator("h1").first.inner_text() or "").strip()[:120]
            except Exception:  # noqa: BLE001
                lesson_title = None
            print("lesson opened:", lesson_path, "->", page.url.replace(BASE, ""), "|", lesson_title, flush=True)
        else:
            print("lesson path: None (no lesson links on the course player page)", flush=True)
        print("lesson path:", lesson_path, flush=True)
        report.append({
            "resolved_lesson": lesson_path,
            "resolved_lesson_title": lesson_title,
            "lesson_links": len(hrefs),
        })
        context.close()

        paths = list(console_paths)
        if lesson_path:
            paths.append(lesson_path)
        # The CS course player DOES contain Python code; include it too.
        paths.append("/courses/cbse-class-11-computer-science/learn")
        run_role(p, "student", STUDENT, paths, KEY_FOR_TABLET, report, state)
        run_role(p, "admin", ADMIN, admin_paths, set(admin_paths), report, state)
        try:
            state["browser"].close()
        except Exception:  # noqa: BLE001
            pass

    with open("artifacts/qa/report.json", "w") as fh:
        json.dump(report, fh, indent=2)

    print("\n=== SUMMARY ===", flush=True)
    for entry in report:
        if "path" not in entry:
            print("meta:", entry, flush=True)
            continue
        flags = []
        if entry.get("status") and entry["status"] >= 400:
            flags.append(f"HTTP {entry['status']}")
        if entry.get("overflow"):
            flags.append(f"OVERFLOW {entry.get('scrollWidth')}>{entry.get('innerWidth')}")
        if entry.get("console"):
            flags.append(f"console x{len(entry['console'])}: {entry['console'][:2]}")
        if entry.get("failed"):
            flags.append(f"failed: {entry['failed'][:3]}")
        # A lesson deep link (/learn/<module>/<lesson>) hands over to the single
        # course player (/learn?lesson=<slug>): landing there is expected.
        ends_in_player = (
            "/learn/" in (entry.get("path") or "")
            and "/learn" in (entry.get("final_url") or "")
            and (entry.get("final_url") or "").startswith("/courses/")
        )
        if entry.get("final_url") and entry["final_url"] != entry["path"] and not ends_in_player:
            flags.append(f"ended at {entry['final_url']}")
        if flags:
            print(f"{entry['viewport']:8} {entry['path']}: " + "; ".join(flags), flush=True)
    print("=== END ===", flush=True)


if __name__ == "__main__":
    main()
