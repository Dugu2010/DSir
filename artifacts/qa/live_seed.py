"""Live seed check and live browser verification as the demo learner.

Checks the deployed site (default https://dsir.dpdns.org):
  1. Seed data via API: Revision has 46 sheets / 584 items across all five
     subjects, Practice covers every chapter (including the new accountancy
     project/exam chapter), and every subject has at least one full mock paper
     with a stated question count and time limit.
  2. Real browser as demo@dsir.dev: Revision, Practice, one full mock exam
     through to its result screen (score, wrong answers, chapter link), and
     two new local-tutor questions, at 1440 and 390 in dark and light.

Run:
  /tmp/pgenv/bin/python artifacts/qa/live_seed.py
  /tmp/pgenv/bin/python artifacts/qa/live_seed.py --base http://127.0.0.1:3000 --api http://127.0.0.1:8010
"""
from __future__ import annotations

import argparse
import json
import os
import re
import time
import urllib.error
import urllib.request

os.environ["LD_LIBRARY_PATH"] = "/tmp/clibs/usr/lib/x86_64-linux-gnu:/tmp/clibs/lib/x86_64-linux-gnu"
from playwright.sync_api import sync_playwright  # noqa: E402

DEMO_EMAIL = "demo@dsir.dev"
DEMO_PASSWORD = "Demo@123!"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
CBSE_SLUGS = [
    "cbse-class-11-accountancy",
    "cbse-class-11-business-studies",
    "cbse-class-11-computer-science",
    "cbse-class-11-economics",
    "cbse-class-11-english-core",
]
SUBJECTS = ["Accountancy", "Business Studies", "Computer Science", "Economics", "English Core"]
NEW_PAPERS = {
    "cbse-class-11-business-studies": "Business Studies Full-Syllabus Mock Examination",
    "cbse-class-11-economics": "Economics Full-Syllabus Mock Examination",
    "cbse-class-11-computer-science": "Computer Science Full-Syllabus Mock Examination",
    "cbse-class-11-english-core": "English Core Full-Syllabus Mock Examination",
}
NEW_EXERCISES = [
    "Viva share of the project marks",
    "Minutes left for long-answer questions",
]
VIEWPORTS = [("desktop", 1440, 900), ("mobile", 390, 844)]
THEMES = ["dark", "light"]
# One different full mock paper per viewport/theme, so each subject paper and
# the result screen are checked without exhausting any paper's attempts.
COMBO_PAPERS = {
    ("desktop", "dark"): "cbse-class-11-business-studies",
    ("desktop", "light"): "cbse-class-11-economics",
    ("mobile", "dark"): "cbse-class-11-computer-science",
    ("mobile", "light"): "cbse-class-11-english-core",
}
PLAYABLE_PREFERENCE = [
    "cbse-class-11-business-studies",
    "cbse-class-11-economics",
    "cbse-class-11-computer-science",
    "cbse-class-11-english-core",
    "cbse-class-11-accountancy",
]

results: list[dict] = []
shot_names: list[str] = []


def step(name: str, ok: bool, detail: str = "") -> None:
    results.append({"step": name, "ok": bool(ok), "detail": str(detail)[:500]})
    print(("PASS " if ok else "FAIL ") + name + " :: " + str(detail)[:240], flush=True)


def skip(name: str, detail: str = "") -> None:
    """A check that could not run here, recorded as skipped (not a failure)."""
    results.append({"step": name, "ok": True, "skipped": True, "detail": str(detail)[:500]})
    print("SKIP " + name + " :: " + str(detail)[:240], flush=True)


# Local QA database, when live_seed runs against a local API (not the deployed site).
PSQL = "/tmp/pgenv/lib/python3.12/site-packages/pgserver/pginstall/bin/psql"


def reset_demo_mock_attempts() -> tuple[bool, str]:
    """Free the demo learner's mock-paper attempts before this run.

    Every mock paper is capped at 2-3 attempts and this script spends four of
    them, so a second run on the same database would find no paper left to
    open. Only the demo account's attempts on mock papers are removed; real
    learners and ordinary quizzes are not touched. Returns (done, note).
    """
    import subprocess

    sql = (
        "with gone as ("
        " delete from quiz_attempts qa using users u, quizzes q"
        " where qa.user_id = u.id and qa.quiz_id = q.id"
        " and u.email = '" + DEMO_EMAIL + "' and q.kind = 'mock_exam'"
        " returning 1"
        ") select count(*) from gone;"
    )
    try:
        proc = subprocess.run(
            [PSQL, "-h", "127.0.0.1", "-p", "55432", "-U", "postgres", "-d", "dsir", "-At", "-c", sql],
            capture_output=True, text=True, timeout=20,
            env={**os.environ, "PGPASSWORD": "postgres"},
        )
    except Exception as exc:  # noqa: BLE001
        return False, f"could not reach the QA database: {exc}"
    if proc.returncode != 0:
        return False, f"psql exited {proc.returncode}: {(proc.stderr or '').strip()[:160]}"
    removed = (proc.stdout or "").strip().splitlines()[-1:] or ["0"]
    return True, f"removed {removed[0]} spent mock attempts for {DEMO_EMAIL}"


def make_api(api_base: str):
    def api(path: str, method: str = "GET", body: dict | None = None, token: str | None = None):
        data = json.dumps(body).encode() if body is not None else None
        headers = {"Content-Type": "application/json", "User-Agent": UA}
        if token:
            headers["Authorization"] = f"Bearer {token}"
        req = urllib.request.Request(api_base + path, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                return resp.status, json.loads(resp.read() or b"{}")
        except urllib.error.HTTPError as exc:
            raw = exc.read()
            try:
                return exc.code, json.loads(raw or b"{}")
            except Exception:  # noqa: BLE001
                return exc.code, {"raw": raw.decode(errors="replace")[:300]}
    return api


def api_checks(api, api_base: str, out: dict) -> str:
    # ── Demo login ────────────────────────────────────────────────
    status, tokens = api("/api/v1/auth/login", "POST", {"email": DEMO_EMAIL, "password": DEMO_PASSWORD})
    step("api: demo learner login", status == 200 and bool(tokens.get("access_token")), f"status={status}")
    token = tokens.get("access_token", "")

    # ── Revision sheets ───────────────────────────────────────────
    status, sheets = api("/api/v1/revision/sheets", token=token)
    sheets = sheets if isinstance(sheets, list) else []
    total_items = sum(int(s.get("item_count", 0)) for s in sheets)
    by_subject: dict[str, dict] = {}
    for sheet in sheets:
        subject = sheet.get("subject", "?")
        bucket = by_subject.setdefault(subject, {"sheets": 0, "items": 0})
        bucket["sheets"] += 1
        bucket["items"] += int(sheet.get("item_count", 0))
    out["revision"] = {"status": status, "sheets": len(sheets), "items": total_items, "by_subject": by_subject}
    step("api: revision sheets count is 46", status == 200 and len(sheets) == 46, f"sheets={len(sheets)}")
    step("api: revision items count is 584", total_items == 584, f"items={total_items}")
    step(
        "api: revision covers all five subjects with items",
        set(by_subject) == set(SUBJECTS) and all(v["sheets"] > 0 and v["items"] > 0 for v in by_subject.values()),
        json.dumps(by_subject, sort_keys=True),
    )

    # ── Practice: every chapter has at least one exercise ─────────
    status, courses = api("/api/v1/courses?limit=50")
    course_items = courses.get("items", []) if isinstance(courses, dict) else []
    live_slugs = {c.get("slug") for c in course_items}
    step("api: five CBSE courses exist", status == 200 and set(CBSE_SLUGS) <= live_slugs, str(sorted(live_slugs)))

    module_lesson: dict[str, dict] = {}
    module_titles: dict[str, str] = {}
    modules_by_course: dict[str, list] = {}
    for slug in CBSE_SLUGS:
        status, modules = api(f"/api/v1/courses/{slug}/modules")
        modules = modules if isinstance(modules, list) else []
        modules_by_course[slug] = modules
        for module in modules:
            module_titles[module["id"]] = module.get("title", "")
            for lesson in module.get("lessons", []) or []:
                module_lesson[lesson["id"]] = {"module_id": module["id"], "course": slug}

    exercises: list[dict] = []
    page_no = 1
    pages = 1
    while page_no <= pages:
        status, page = api(f"/api/v1/practice/exercises?size=100&page={page_no}", token=token)
        if status != 200:
            step(f"api: practice exercises page {page_no}", False, f"status={status} {str(page)[:160]}")
            break
        exercises.extend(page.get("items", []))
        pages = int(page.get("pages", 1) or 1)
        page_no += 1
    titles = {e.get("title") for e in exercises}
    covered_modules = {module_lesson[e["lesson_id"]]["module_id"] for e in exercises if e.get("lesson_id") in module_lesson}
    all_modules = set(module_titles)
    uncovered = sorted(module_titles[m] for m in all_modules - covered_modules)
    accountancy_project = next(
        (m for m in modules_by_course["cbse-class-11-accountancy"] if m.get("slug") == "project-work-and-exam-preparation"),
        None,
    )
    project_exercises = [
        e for e in exercises
        if accountancy_project and e.get("lesson_id") in {l["id"] for l in accountancy_project.get("lessons", [])}
    ]
    out["practice"] = {
        "total_exercises": len(exercises),
        "modules": len(all_modules),
        "covered_modules": len(covered_modules),
        "uncovered": uncovered,
        "accountancy_project_exercises": [e.get("title") for e in project_exercises],
        "new_exercises_present": {t: t in titles for t in NEW_EXERCISES},
    }
    step("api: practice has exercises", status == 200 and len(exercises) >= 100, f"total={len(exercises)}")
    step(
        "api: practice covers every chapter (46 modules)",
        len(all_modules) == 46 and not uncovered,
        f"covered={len(covered_modules)}/{len(all_modules)} uncovered={uncovered}",
    )
    step(
        "api: accountancy project/exam chapter now has practice",
        accountancy_project is not None and len(project_exercises) >= 2,
        f"{[e.get('title') for e in project_exercises]}",
    )
    step(
        "api: both new exercises are seeded",
        all(t in titles for t in NEW_EXERCISES),
        str({t: t in titles for t in NEW_EXERCISES}),
    )

    # ── Mock exams: at least one full paper per subject ───────────
    status, mocks = api("/api/v1/quizzes?kind=mock_exam&size=100", token=token)
    papers = mocks.get("items", []) if isinstance(mocks, dict) else []
    by_course: dict[str, list] = {}
    for paper in papers:
        by_course.setdefault(paper.get("course_slug", "?"), []).append(paper)
    out["mocks"] = {
        "total": len(papers),
        "by_course": {
            slug: [
                {"title": p.get("title"), "questions": p.get("question_count"), "minutes": p.get("time_limit_minutes")}
                for p in items
            ]
            for slug, items in by_course.items()
        },
    }
    step(
        "api: every subject has a full mock paper",
        status == 200 and all(slug in by_course and len(by_course[slug]) >= 1 for slug in CBSE_SLUGS),
        f"total={len(papers)} courses={sorted(by_course)}",
    )
    step(
        "api: every mock paper states question count and time",
        bool(papers) and all((p.get("question_count") or 0) > 0 and (p.get("time_limit_minutes") or 0) > 0 for p in papers),
        str([(p.get("title"), p.get("question_count"), p.get("time_limit_minutes")) for p in papers])[:300],
    )
    new_ok = True
    new_detail = []
    for slug, title in NEW_PAPERS.items():
        paper = next((p for p in papers if p.get("course_slug") == slug and p.get("title") == title), None)
        ok = bool(paper) and paper.get("question_count") == 48 and paper.get("time_limit_minutes") == 90
        new_ok = new_ok and ok
        new_detail.append((slug, bool(paper), paper.get("question_count") if paper else None, paper.get("time_limit_minutes") if paper else None))
    step("api: four new full papers are 48 questions / 90 minutes", new_ok, str(new_detail))
    return token


def choose_papers(api, token: str) -> dict:
    """Pick one playable mock paper per viewport/theme combo.

    Prefers the four new full papers, then falls back to any mock paper the
    demo account still has attempts left on, so a re-run after the demo
    account has used a paper's attempts does not fail on the open step.
    """
    status, mocks = api("/api/v1/quizzes?kind=mock_exam&size=100", token=token)
    papers = mocks.get("items", []) if isinstance(mocks, dict) else []
    pool: list[dict] = []
    for paper in papers:
        st, detail = api(f"/api/v1/quizzes/{paper['id']}", token=token)
        if st != 200:
            continue
        remaining = int(detail.get("attempts_remaining") or 0)
        if detail.get("can_attempt") and remaining > 0:
            pool.append(
                {
                    "id": paper["id"],
                    "slug": paper.get("course_slug", ""),
                    "title": paper.get("title", ""),
                    "remaining": remaining,
                }
            )
    pool.sort(key=lambda p: PLAYABLE_PREFERENCE.index(p["slug"]) if p["slug"] in PLAYABLE_PREFERENCE else 99)
    assigned: dict = {}
    used_ids: set[str] = set()
    for combo in COMBO_PAPERS:
        preferred_slug = COMBO_PAPERS[combo]
        candidates = [p for p in pool if p["slug"] == preferred_slug and p["remaining"] > 0 and p["id"] not in used_ids]
        if not candidates:
            candidates = [p for p in pool if p["remaining"] > 0 and p["id"] not in used_ids]
        if not candidates:
            candidates = [p for p in pool if p["remaining"] > 0]
        if not candidates:
            continue
        pick = candidates[0]
        pick["remaining"] -= 1
        used_ids.add(pick["id"])
        assigned[combo] = pick
    return assigned


def launch(p):
    return p.chromium.launch(
        env={
            "LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"],
            "FONTCONFIG_FILE": "/tmp/fonts.conf",
            "FONTCONFIG_PATH": "/etc/fonts",
        },
        args=["--disable-gpu", "--disable-dev-shm-usage"],
    )


def login(page, base: str) -> None:
    page.goto(base + "/login", wait_until="domcontentloaded")
    page.wait_for_selector("input[type=email]", timeout=30000)
    page.fill("input[type=email]", DEMO_EMAIL)
    page.fill("input[type=password]", DEMO_PASSWORD)
    page.click("button[type=submit]")
    page.wait_for_url("**/dashboard**", timeout=45000)
    page.wait_for_load_state("networkidle")


def shot(page, shots_dir: str, name: str) -> None:
    page.screenshot(path=os.path.join(shots_dir, name))
    shot_names.append(name)


def no_overflow(page, label: str) -> None:
    dims = page.evaluate("() => ({w: document.documentElement.scrollWidth, iw: window.innerWidth})")
    step(f"{label}: no horizontal overflow", dims["w"] <= dims["iw"] + 1, f"{dims['w']} <= {dims['iw']}")


def ask_tutor(page, question: str, expected: str, label: str, shots_dir: str, shot_name: str) -> None:
    new_chat = page.get_by_role("button", name="New chat", exact=True)
    if new_chat.count() > 0:
        new_chat.first.click()
        page.wait_for_function(
            "() => { const b = document.querySelector('input[aria-label=\"Message the AI assistant\"]'); return b && !b.disabled; }",
            timeout=15000,
        )
        page.wait_for_timeout(400)
    before = page.locator('[data-testid="ai-answer-mode"]').count()
    box = page.locator('input[aria-label="Message the AI assistant"]')
    box.wait_for(state="visible", timeout=15000)
    box.fill(question)
    box.press("Enter")
    page.wait_for_function(
        "(n) => document.querySelectorAll('[data-testid=\"ai-answer-mode\"]').length > n",
        arg=before,
        timeout=45000,
    )
    page.wait_for_timeout(600)
    text = page.locator('[data-testid="ai-message-list"]').inner_text()
    badge = page.locator('[data-testid="ai-answer-mode"]').last.inner_text().strip()
    links = page.locator('[data-testid="ai-message-list"] a')
    hrefs = [links.nth(i).get_attribute("href") or "" for i in range(links.count())]
    ok = (
        expected in text
        and badge == "From your course notes"
        and any("/courses/" in h for h in hrefs)
        and any(h.startswith("/practice/") for h in hrefs)
    )
    step(f"{label}: tutor answer for '{question}'", ok, f"badge={badge} links={hrefs[:3]}")
    no_overflow(page, f"{label} tutor")
    # Bring the latest answer into view inside the message list.
    page.evaluate("() => { const l = document.querySelector('[data-testid=\"ai-message-list\"]'); if (l) l.scrollTop = l.scrollHeight; }")
    page.wait_for_timeout(250)
    shot(page, shots_dir, shot_name)


def browser_checks(base: str, shots_dir: str, papers_for_combos: dict) -> None:
    os.makedirs(shots_dir, exist_ok=True)
    with sync_playwright() as p:
        browser = launch(p)
        for vp_name, width, height in VIEWPORTS:
            for theme in THEMES:
                label = f"{vp_name}/{theme}"
                context = browser.new_context(viewport={"width": width, "height": height})
                page = context.new_page()
                errors: list[str] = []
                page.on("pageerror", lambda e: errors.append(str(e)[:200]))
                page.on(
                    "console",
                    lambda m: errors.append(m.text[:200]) if m.type == "error" and "favicon" not in m.text.lower() else None,
                )
                page.goto(base + "/login", wait_until="domcontentloaded")
                page.evaluate(f"localStorage.setItem('theme', '{theme}')")
                login(page, base)

                # ── Revision ───────────────────────────────────────
                page.goto(base + "/revision", wait_until="networkidle")
                page.get_by_text("Revision sheets", exact=True).first.click()
                page.wait_for_function(
                    "() => document.body.innerText.includes('46 sheets · 5 subjects')",
                    timeout=30000,
                )
                page.wait_for_timeout(500)
                body = page.locator("main").inner_text()
                headings_ok = all(page.get_by_role("heading", name=subject, exact=True).count() >= 1 for subject in SUBJECTS)
                item_cards = page.locator("button", has_text=re.compile(r"^\s*\d+ items")).count()
                if item_cards == 0:
                    item_cards = page.locator("button:has-text('items')").count()
                step(
                    f"{label}: revision shows 46 sheets across five subjects",
                    headings_ok and "46 sheets · 5 subjects" in body and item_cards >= 46,
                    f"headings={headings_ok} item_cards={item_cards}",
                )
                no_overflow(page, f"{label} revision")
                shot(page, shots_dir, f"{label.replace('/', '_')}_revision.png")

                # ── Practice ───────────────────────────────────────
                page.goto(base + "/practice?course=cbse-class-11-accountancy", wait_until="networkidle")
                page.wait_for_selector("h1", timeout=30000)
                page.wait_for_timeout(700)
                for _ in range(6):
                    if page.get_by_text(NEW_EXERCISES[0]).count() > 0:
                        break
                    more = page.get_by_role("button", name=re.compile("Show more"))
                    if more.count() == 0:
                        break
                    more.first.click()
                    page.wait_for_timeout(350)
                practice_text = page.locator("main").inner_text()
                step(
                    f"{label}: practice lists accountancy chapter practice (incl. project chapter)",
                    page.get_by_role("heading", name="Practice", exact=True).count() >= 1
                    and NEW_EXERCISES[0] in practice_text
                    and page.locator("a[href^='/practice/']").count() > 0,
                    f"new_exercise_visible={NEW_EXERCISES[0] in practice_text}",
                )
                no_overflow(page, f"{label} practice")
                shot(page, shots_dir, f"{label.replace('/', '_')}_practice.png")

                # ── Mock exams list + paper to result screen ───────
                pick = papers_for_combos.get((vp_name, theme))
                if pick is None:
                    # The demo account has no attempts left on any mock paper
                    # (a capped paper run on a database that could not be
                    # reset). Say so plainly instead of failing the paper run.
                    skip(
                        f"{label}: mock paper run",
                        "skipped: the demo account has no attempts left on any mock paper "
                        "(reset the demo account's mock attempts on the QA database and re-run)",
                    )
                    context.close()
                    continue
                paper_slug = pick["slug"]
                paper_title = pick["title"]
                page.goto(base + "/exams", wait_until="networkidle")
                page.wait_for_selector("article", timeout=30000)
                page.wait_for_timeout(400)
                exams_text = page.locator("main").inner_text()
                exams_ok = all(title in exams_text for title in NEW_PAPERS.values()) and "48 questions" in exams_text and "90 min" in exams_text
                step(f"{label}: mock exams list shows five subject papers with count and time", exams_ok, f"has_paper={paper_title in exams_text}")
                no_overflow(page, f"{label} exams")
                shot(page, shots_dir, f"{label.replace('/', '_')}_exams.png")

                article = page.locator("article").filter(has_text=paper_title).first
                article.get_by_role("link", name=re.compile("Open exam")).click()
                # A fresh mock paper opens on a "Before you start" screen so the
                # timed clock does not begin until the learner chooses to start.
                page.wait_for_selector("[data-quiz-option], button:has-text('Start exam now')", timeout=45000)
                start_btn = page.get_by_role("button", name=re.compile("Start exam now"))
                if start_btn.count():
                    before_text = page.locator("main").last.inner_text()
                    before_ok = "Before you start" in before_text and "Chapters in this paper" in before_text and "min" in before_text
                    step(f"{label}: mock paper opens on a before-you-start screen with chapters", before_ok, f"chapters_shown={'Chapters in this paper' in before_text}")
                    no_overflow(page, f"{label} exam start screen")
                    shot(page, shots_dir, f"{label.replace('/', '_')}_exam_start.png")
                    page.wait_for_timeout(200)
                    start_btn.first.click()
                page.wait_for_selector("[data-quiz-option]", timeout=45000)
                header = page.locator("text=/Question \\d+ of \\d+/i").first.inner_text()
                match = re.search(r"of\s+(\d+)", header, re.IGNORECASE)
                total_q = int(match.group(1)) if match else 48
                step(f"{label}: mock paper opens with {total_q} questions", total_q > 0, header)
                for idx in range(total_q):
                    page.locator("[data-quiz-option]").first.click()
                    if idx < total_q - 1:
                        page.get_by_role("button", name="Next question").click()
                        page.wait_for_timeout(45)
                page.get_by_role("button", name="Submit Quiz").click()
                page.wait_for_selector("text=Review your answers", timeout=45000)
                page.wait_for_timeout(600)
                result_text = page.locator("main").last.inner_text()
                chapter_links = page.locator('[data-testid="wrong-answer-chapter-link"]')
                link_count = chapter_links.count()
                first_href = chapter_links.first.get_attribute("href") if link_count else ""
                result_lower = result_text.lower()
                result_ok = (
                    "score" in result_lower
                    and "review your answers" in result_lower
                    and "to review" in result_lower
                    and link_count > 0
                    and bool(first_href)
                    and first_href.startswith(f"/courses/{paper_slug}/learn?lesson=")
                )
                step(
                    f"{label}: mock result shows score, wrong answers and chapter link",
                    result_ok,
                    f"wrong_chapter_links={link_count} href={first_href}",
                )
                if first_href:
                    resp = context.request.get(base + first_href)
                    step(f"{label}: chapter link opens", resp.status == 200, f"{first_href} -> {resp.status}")
                no_overflow(page, f"{label} mock result")
                shot(page, shots_dir, f"{label.replace('/', '_')}_mock_result_top.png")
                if link_count:
                    page.evaluate("() => { const el = document.querySelector('[data-testid=\"wrong-answer-chapter-link\"]'); if (el) el.scrollIntoView({block: 'center'}); }")
                    page.wait_for_timeout(350)
                    shot(page, shots_dir, f"{label.replace('/', '_')}_mock_result_wrong.png")

                # ── AI Tutor: two new questions ────────────────────
                page.goto(base + "/ai", wait_until="networkidle")
                page.wait_for_selector('input[aria-label="Message the AI assistant"]', timeout=30000)
                page.wait_for_timeout(500)
                ask_tutor(
                    page,
                    "forms of business organisation",
                    "Forms of Business Organisation Compared",
                    label,
                    shots_dir,
                    f"{label.replace('/', '_')}_tutor_forms.png",
                )
                ask_tutor(
                    page,
                    "depreciation straight line and written down value",
                    "Depreciation — Straight-Line and Written-Down-Value Methods",
                    label,
                    shots_dir,
                    f"{label.replace('/', '_')}_tutor_depreciation.png",
                )

                step(f"{label}: no page or console errors", not errors, str(errors[:2]))
                context.close()
        browser.close()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", default="https://dsir.dpdns.org")
    parser.add_argument("--api", default="https://dsir.dpdns.org")
    parser.add_argument("--out", default="artifacts/qa/live_seed.json")
    parser.add_argument("--shots", default="artifacts/qa/shots/live_seed")
    parser.add_argument("--api-only", action="store_true")
    parser.add_argument(
        "--reset-demo", choices=("auto", "yes", "no"), default="auto",
        help="Free the demo account's mock-paper attempts before the run. "
             "auto (default) does this only when --api is a local address.",
    )
    args = parser.parse_args()

    api = make_api(args.api.rstrip("/"))
    out: dict = {"base": args.base, "api": args.api, "started_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    token = api_checks(api, args.api, out)
    if not args.api_only:
        host = args.api.split("//")[-1].split("/")[0].split(":")[0].lower()
        local_api = host in ("127.0.0.1", "localhost", "::1", "[::1]")
        want_reset = args.reset_demo == "yes" or (args.reset_demo == "auto" and local_api)
        if want_reset:
            done, note = reset_demo_mock_attempts()
            out["demo_attempts_reset"] = {"done": done, "note": note}
            step("api: demo mock paper attempts freed for this run", done, note)
        papers_for_combos = choose_papers(api, token)
        out["mock_papers_available"] = len(papers_for_combos)
        out["mock_papers_used"] = {
            f"{vp}/{theme}": {"slug": p["slug"], "title": p["title"], "id": p["id"]}
            for (vp, theme), p in papers_for_combos.items()
        }
        browser_checks(args.base.rstrip("/"), args.shots, papers_for_combos)

    skipped = sum(1 for r in results if r.get("skipped"))
    total = len(results) - skipped
    passed = sum(1 for r in results if r["ok"] and not r.get("skipped"))
    out.update(
        {
            "passed": passed,
            "total": total,
            "skipped": skipped,
            "bad": [r for r in results if not r["ok"]],
            "results": results,
            "shots": shot_names,
            "finished_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        }
    )
    os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
    with open(args.out, "w") as fh:
        json.dump(out, fh, indent=2)
    note = f" ({skipped} skipped)" if skipped else ""
    print(f"\n{passed}/{total} passed{note}", flush=True)
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
