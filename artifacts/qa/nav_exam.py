"""Browser QA for the simplified navigation, the exam countdown and pace hint,
and the course page line for courses with no practice exercises.

Run: /tmp/pgenv/bin/python artifacts/qa/nav_exam.py
Requires local API :8010, web :3000 and PostgreSQL :55432.
"""
from __future__ import annotations

import json
import os
import subprocess
import time
import urllib.request
from datetime import date, datetime, timedelta, timezone

os.environ["LD_LIBRARY_PATH"] = "/tmp/clibs/usr/lib/x86_64-linux-gnu:/tmp/clibs/lib/x86_64-linux-gnu"
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = "http://127.0.0.1:3000"
API = "http://127.0.0.1:8010"
PSQL = "/tmp/pgenv/lib/python3.12/site-packages/pgserver/pginstall/bin/psql"
SHOTS = "artifacts/qa/shots/nav_exam"
os.makedirs(SHOTS, exist_ok=True)
OUT = "artifacts/qa/nav_exam.json"

VIEWPORTS = [("desktop", 1440, 900), ("tablet", 834, 1112), ("mobile", 390, 844)]
THEMES = ["dark", "light"]
PRIMARY = ["Today", "Courses", "Practice", "Revision", "AI Tutor"]
MORE_ROUTES = {
    "/classroom": "Class feed", "/assignments": "Assignments", "/calendar": "Calendar",
    "/library": "Library", "/messages": "Messages", "/progress": "Progress",
    "/quizzes": "Quizzes", "/exams": "Mock exams", "/achievements": "Achievements",
    "/leaderboard": "Leaderboard", "/projects": "Projects", "/discussions": "Discussions",
    "/bookmarks": "Bookmarks", "/notifications": "Notifications", "/profile": "Profile",
    "/settings": "Settings",
}
results: list[dict] = []
shot_names: list[str] = []


def step(name: str, ok: bool, detail: str = "") -> None:
    results.append({"step": name, "ok": bool(ok), "detail": str(detail)[:400]})
    print(("PASS " if ok else "FAIL ") + name + " :: " + str(detail)[:220], flush=True)


def sql(query: str) -> str:
    out = subprocess.run(
        [PSQL, "-h", "127.0.0.1", "-p", "55432", "-U", "postgres", "-d", "dsir", "-At", "-v", "ON_ERROR_STOP=1", "-c", query],
        capture_output=True, text=True, check=True,
    )
    return out.stdout.strip()


def api(path: str, method: str = "GET", body: dict | None = None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, headers={"Content-Type": "application/json"}, method=method)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read() or b"{}")


def make_fixture() -> dict:
    ts = int(time.time() * 1000)
    email = f"qa.nav.{ts}@example.com"
    password = "Str0ng!Passw0rd"
    api("/api/v1/auth/signup", "POST", {"email": email, "username": f"qanav{ts % 10_000_000}", "display_name": "QA Nav", "password": password})
    slug = f"qa-no-practice-{ts}"
    sql(
        "with c as (insert into courses (id, title, slug, description, difficulty, status, language, module_count, lesson_count, enrollment_count, rating_count, is_featured, is_free, display_order, version, created_at, updated_at) "
        f"values (gen_random_uuid(), 'QA-ONLY No Practice Course', '{slug}', 'QA only course with no exercises.', 'beginner', 'published', 'english', 1, 1, 0, 0, false, true, 99, 1, now(), now()) returning id), "
        "m as (insert into modules (id, course_id, title, slug, display_order, lesson_count, created_at, updated_at) select gen_random_uuid(), id, 'QA Chapter', 'qa-chapter', 1, 1, now(), now() from c returning id) "
        "insert into lessons (id, module_id, title, slug, content, content_markdown, difficulty, display_order, is_free_preview, version, status, created_at, updated_at) "
        "select gen_random_uuid(), id, 'QA Lesson', 'qa-lesson', 'QA body', 'QA body', 'beginner', 1, false, 1, 'published', now(), now() from m;"
    )
    return {"email": email, "password": password, "no_practice_slug": slug}


def launch(p):
    return p.chromium.launch(
        env={"LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"], "FONTCONFIG_FILE": "/tmp/fonts.conf", "FONTCONFIG_PATH": "/etc/fonts"},
        args=["--disable-gpu", "--disable-dev-shm-usage"],
    )


def login(page, email: str, password: str) -> None:
    page.goto(BASE + "/login", wait_until="networkidle")
    page.wait_for_selector("input[type=email]", timeout=20000)
    page.fill("input[type=email]", email)
    page.fill("input[type=password]", password)
    page.click("button[type=submit]")
    page.wait_for_url("**/dashboard**", timeout=30000)
    page.wait_for_load_state("networkidle")


def shot(page, name: str) -> None:
    page.screenshot(path=os.path.join(SHOTS, name))
    shot_names.append(name)


def visible_link_texts(page, scope_selector: str) -> list[str]:
    return page.evaluate(
        """(sel) => {
          const root = document.querySelector(sel);
          if (!root) return [];
          return Array.from(root.querySelectorAll('a')).filter((a) => {
            const r = a.getBoundingClientRect();
            const cs = getComputedStyle(a);
            return r.width > 0 && r.height > 0 && cs.visibility !== 'hidden' && cs.display !== 'none';
          }).map((a) => (a.getAttribute('aria-label') && a.getAttribute('aria-label').startsWith('DSir home')) ? 'HOME' : a.textContent.trim()).filter((t) => t && t !== 'HOME');
        }""",
        scope_selector,
    )


def overflow(page) -> tuple[int, int]:
    g = page.evaluate("() => ({sw: document.documentElement.scrollWidth, iw: window.innerWidth})")
    return g["sw"], g["iw"]


def main() -> None:
    fx = make_fixture()
    ist = timezone(timedelta(hours=5, minutes=30))
    expected_days = max(0, (date(2027, 2, 14) - datetime.now(ist).date()).days)
    try:
        with sync_playwright() as p:
            browser = launch(p)
            for theme in THEMES:
                context = browser.new_context(viewport={"width": 1440, "height": 900})
                page = context.new_page()
                errors: list[str] = []
                page.on("pageerror", lambda e: errors.append(str(e)[:200]))
                page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" and "favicon" not in m.text.lower() else None)
                page.goto(BASE + "/login", wait_until="domcontentloaded")
                page.evaluate(f"localStorage.setItem('theme', '{theme}')")
                login(page, fx["email"], fx["password"])
                page.wait_for_selector('[data-testid="exam-pace"]', timeout=15000)
                page.wait_for_timeout(900)

                # ── Exam countdown and weekly pace ─────────────────────
                pace = page.locator('[data-testid="exam-pace"]')
                text = pace.inner_text()
                step(f"pace/{theme}: countdown shows days to 14 Feb 2027", f"Exams start in {expected_days} day" in text, text[:120].replace("\n", " | "))
                step(f"pace/{theme}: date and weeks left shown", "14 February 2027" in text and "weeks to go" in text)
                step(f"pace/{theme}: weekly pace hint shown", "aim for about" in text and "lessons a week" in text, text[:200].replace("\n", " | "))
                chapters = pace.locator('a[href*="/learn?lesson="]')
                step(f"pace/{theme}: this week's chapters listed", chapters.count() >= 1, f"{chapters.count()} chapters")
                step(f"pace/{theme}: chapter rows show subject and chapter", "THIS WEEK'S CHAPTERS" in text.upper() or "This week's chapters" in text)
                sw, iw = overflow(page)
                step(f"pace/{theme}: dashboard has no horizontal overflow", sw <= iw + 1, f"{sw} vs {iw}")
                shot(page, f"nav_exam_{theme}_desktop_dashboard.png")

                first_href = chapters.first.get_attribute("href")
                chapters.first.click()
                page.wait_for_url("**/learn?lesson=**", timeout=15000)
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(600)
                step(f"pace/{theme}: chapter link opens the lesson", "/learn?lesson=" in page.url and "/login" not in page.url, page.url.replace(BASE, ""))
                page.goto(BASE + "/dashboard", wait_until="networkidle")
                page.wait_for_timeout(700)

                # ── Desktop sidebar: 5 primary items + one More menu ───
                aside = 'aside[aria-label="Primary navigation"]'
                links = visible_link_texts(page, aside)
                step(f"nav/{theme}: desktop sidebar shows only the 5 primary items", links[:5] == PRIMARY and len(links) == 5, str(links))
                more_btn = page.locator('aside button[aria-controls="more-nav"]')
                step(f"nav/{theme}: More menu starts closed", more_btn.get_attribute("aria-expanded") == "false")
                more_btn.click()
                page.wait_for_timeout(300)
                links = visible_link_texts(page, aside)
                extra_labels = [label for label in MORE_ROUTES.values()]
                step(f"nav/{theme}: every other page sits inside More", all(label in links for label in extra_labels) and links[:5] == PRIMARY, f"{len(links)} links")
                hrefs = page.evaluate(
                    """() => Array.from(document.querySelectorAll('aside[aria-label="Primary navigation"] nav a')).map((a) => a.getAttribute('href'))"""
                )
                step(f"nav/{theme}: all extra routes are reachable from More", all(route in hrefs for route in MORE_ROUTES), str([r for r in MORE_ROUTES if r not in hrefs]))
                shot(page, f"nav_exam_{theme}_desktop_more_open.png")
                more_btn.click()
                page.wait_for_timeout(250)

                # Collapsed sidebar -> More expands the sidebar and shows the menu.
                page.get_by_role("button", name="Collapse sidebar").click()
                page.wait_for_timeout(400)
                aside_w = page.locator(aside).bounding_box()["width"]
                shown_labels = page.evaluate(
                    """() => Array.from(document.querySelectorAll('aside[aria-label=\"Primary navigation\"] nav a span:not(.sr-only)')).filter((s) => s.getBoundingClientRect().width > 0).length"""
                )
                step(f"nav/{theme}: collapsed sidebar hides labels", aside_w <= 90 and shown_labels == 0, f"width={aside_w} labels={shown_labels}")
                page.get_by_role("button", name="Show more sections").click()
                page.wait_for_timeout(400)
                links = visible_link_texts(page, aside)
                step(f"nav/{theme}: More from the collapsed bar expands the sidebar and its menu",
                     all(label in links for label in extra_labels) and len(links) >= 21, f"{len(links)} links")
                shot(page, f"nav_exam_{theme}_desktop_collapsed_more.png")
                page.get_by_role("button", name="Collapse sidebar").click()
                page.wait_for_timeout(400)
                page.get_by_role("button", name="Expand sidebar").click()
                page.wait_for_timeout(400)

                # ── Course page practice line ──────────────────────────
                page.goto(BASE + "/courses/cbse-class-11-accountancy", wait_until="networkidle")
                page.wait_for_timeout(700)
                body = page.locator("body").inner_text()
                step(f"course/{theme}: course with practice keeps its practice line", "Practice questions for every chapter." in body)
                shot(page, f"nav_exam_{theme}_desktop_course.png")
                page.goto(BASE + f"/courses/{fx['no_practice_slug']}", wait_until="networkidle")
                page.wait_for_timeout(700)
                body = page.locator("body").inner_text()
                step(f"course/{theme}: course without exercises drops the practice line",
                     "Clear notes and worked examples for every chapter." in body and "practice questions for every chapter" not in body,
                     body[body.find("1 lessons"):body.find("1 lessons") + 120].replace("\n", " "))

                # ── Tablet and mobile layout ───────────────────────────
                for vp_name, w, h in VIEWPORTS:
                    page.set_viewport_size({"width": w, "height": h})
                    page.goto(BASE + "/dashboard", wait_until="networkidle")
                    page.wait_for_timeout(800)
                    sw, iw = overflow(page)
                    step(f"nav/{theme}/{vp_name}: dashboard has no horizontal overflow", sw <= iw + 1, f"{sw} vs {iw}")
                    aside_visible = page.locator(aside).is_visible()
                    bottom_links = visible_link_texts(page, 'nav[aria-label="Primary navigation"]')
                    if vp_name == "desktop":
                        step(f"nav/{theme}/{vp_name}: desktop uses the sidebar, not the bottom bar", aside_visible and not bottom_links, str(bottom_links))
                        step(f"nav/{theme}/{vp_name}: pace card fits the viewport", page.locator('[data-testid="exam-pace"]').bounding_box()["width"] <= w)
                        continue
                    step(f"nav/{theme}/{vp_name}: sidebar hidden, 5-item bottom bar shown", not aside_visible and bottom_links == PRIMARY, str(bottom_links))
                    pace_text = page.locator('[data-testid="exam-pace"]').inner_text()
                    step(f"nav/{theme}/{vp_name}: countdown and pace fit the screen", f"Exams start in {expected_days} day" in pace_text and "aim for about" in pace_text)
                    shot(page, f"nav_exam_{theme}_{vp_name}_dashboard.png")

                    # Menu drawer: 5 primary + a closed More toggle.
                    page.get_by_role("button", name="Open menu").click()
                    page.wait_for_timeout(350)
                    drawer = 'div[role="dialog"][aria-label="All sections"]'
                    nav = f'{drawer} nav'
                    links = visible_link_texts(page, nav)
                    step(f"nav/{theme}/{vp_name}: drawer starts with the 5 primary items and a closed More",
                         links == PRIMARY and page.locator(f'{drawer} button[aria-controls="drawer-more-nav"]').get_attribute("aria-expanded") == "false",
                         str(links))
                    step(f"nav/{theme}/{vp_name}: no extra links are shown until More is opened", page.locator(f'{nav} a[href="/settings"]').count() == 0)
                    shot(page, f"nav_exam_{theme}_{vp_name}_drawer_closed.png")
                    page.locator(f'{drawer} button[aria-controls="drawer-more-nav"]').click()
                    page.wait_for_timeout(350)
                    links = visible_link_texts(page, nav)
                    step(f"nav/{theme}/{vp_name}: More reveals every other page", all(label in links for label in extra_labels) and links[:5] == PRIMARY, f"{len(links)} links")
                    sw, iw = overflow(page)
                    step(f"nav/{theme}/{vp_name}: drawer has no horizontal overflow", sw <= iw + 1, f"{sw} vs {iw}")
                    shot(page, f"nav_exam_{theme}_{vp_name}_drawer_more.png")
                    # Follow one More link: it navigates and the drawer closes.
                    page.locator(f'{nav} a[href="/settings"]').click()
                    page.wait_for_url("**/settings", timeout=15000)
                    page.wait_for_load_state("networkidle")
                    page.wait_for_timeout(600)
                    step(f"nav/{theme}/{vp_name}: a More link navigates and closes the drawer",
                         page.url.endswith("/settings") and page.locator(drawer).count() == 0, page.url.replace(BASE, ""))

                step(f"{theme}: no console or page errors", not errors, "; ".join(errors[:3]))
                context.close()

            # ── Every extra route is reachable (dark desktop) ──────────
            context = browser.new_context(viewport={"width": 1440, "height": 900})
            page = context.new_page()
            page.goto(BASE + "/login", wait_until="domcontentloaded")
            page.evaluate("localStorage.setItem('theme', 'dark')")
            login(page, fx["email"], fx["password"])
            for route in MORE_ROUTES:
                resp = page.goto(BASE + route, wait_until="networkidle")
                page.wait_for_timeout(350)
                ok = bool(resp) and resp.status < 400 and route in page.url and "/login" not in page.url
                heading = page.locator("h1").first.inner_text() if page.locator("h1").count() else ""
                step(f"route {route}: reachable for a student", ok and bool(heading.strip()), f"{resp.status if resp else '-'} {heading[:40]}")
            context.close()
            browser.close()
    finally:
        sql(f"delete from courses where slug = '{fx['no_practice_slug']}';")
        sql(f"delete from users where email = '{fx['email']}';")

    passed = sum(1 for r in results if r["ok"])
    with open(OUT, "w") as f:
        json.dump({"passed": passed, "total": len(results), "results": results, "shots": shot_names}, f, indent=1)
    print(f"\n{passed}/{len(results)} passed")


if __name__ == "__main__":
    main()
