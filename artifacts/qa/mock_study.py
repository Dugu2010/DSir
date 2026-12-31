"""Round 11: "Study this chapter now" and the weakest-chapter line on a mock result.

Each viewport/theme combo uses a throwaway learner who has used both attempts
on a seeded CBSE mock paper (two API submissions with every question left
unanswered, so the paper is all wrong). The browser then opens the paper,
presses "Review last attempt" and checks the result screen:

* the summary line "Your weakest chapter: <chapter>, accuracy 0% (<c> of <t>
  correct)" is shown and its "Practise this chapter" link points at that
  chapter's practice (a real practice question when the chapter has one);
* every wrong answer has a "Study this chapter now" button whose href is the
  chapter's lesson page and resolves to a real lesson in the course;
* no sideways overflow, no app console errors, the theme applied, screenshots.

Run: ~/.cache/qa/venv/bin/python artifacts/qa/mock_study.py
Requires local API :8010, web :3000.
Writes artifacts/qa/mock_study.json and shots/mock_study/.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

os.environ["LD_LIBRARY_PATH"] = "/tmp/clibs/usr/lib/x86_64-linux-gnu:/tmp/clibs/lib/x86_64-linux-gnu"
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = "http://127.0.0.1:3000"
API = "http://127.0.0.1:8010"
SHOTS = "artifacts/qa/shots/mock_study"
os.makedirs(SHOTS, exist_ok=True)
OUT = "artifacts/qa/mock_study.json"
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


def make_user(tag: str) -> dict:
    ts = int(time.time() * 1000)
    email = f"qa.mock.study.{tag}.{ts}@example.com"
    password = "Str0ng!Passw0rd"
    status, tokens = api(
        "/api/v1/auth/signup", "POST",
        {"email": email, "username": f"qams{tag}{ts % 10_000_000}", "display_name": f"QA Study {tag}", "password": password},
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


def take_paper_wrong(token: str, quiz_id: str) -> list[dict]:
    """Spend every attempt on unanswered (wrong) submissions; return the results."""
    out = []
    for _ in range(4):
        status, start = api(f"/api/v1/quizzes/{quiz_id}/attempts", "POST", {}, token=token)
        if status not in (200, 201):
            break
        status, result = api(
            f"/api/v1/quizzes/{quiz_id}/submit", "POST",
            {"answers": {}, "attempt_id": start["attempt_id"], "question_times": {}}, token=token,
        )
        assert status == 200, result
        out.append(result)
    return out


def lesson_exists(course_slug: str, lesson_slug: str, token: str) -> bool:
    status, structure = api(f"/api/v1/courses/{course_slug}/modules", token=token)
    if status != 200 or not isinstance(structure, list):
        return False
    for module in structure:
        for lesson in module.get("lessons") or []:
            if lesson.get("slug") == lesson_slug:
                return True
    return False


def main() -> None:
    # A seeded CBSE mock paper is the subject of the check.
    probe = make_user("probe")
    status, quiz_list = api("/api/v1/quizzes/?size=100", token=probe["token"])
    items = quiz_list.get("items", []) if isinstance(quiz_list, dict) else []
    paper = next((q for q in items if q.get("kind") == "mock_exam" and (q.get("course_slug") or "").startswith("cbse-")), None)
    assert paper, "no CBSE mock exam found"
    quiz_id = paper["id"]

    with sync_playwright() as p:
        browser = p.chromium.launch(
            env={"LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"], "FONTCONFIG_FILE": "/tmp/fonts.conf", "FONTCONFIG_PATH": "/etc/fonts"},
            args=["--disable-gpu", "--disable-dev-shm-usage"],
        )
        first_combo = True
        for vp_name, width, height in [("desktop", 1440, 900), ("mobile", 390, 844)]:
            for theme in ("dark", "light"):
                label = f"{vp_name}/{theme}"
                # The probe learner (already signed up) takes the first combo
                # to stay under the auth rate limit.
                user = probe if first_combo else make_user(f"{vp_name[:1]}{theme[:1]}")
                first_combo = False
                papers = take_paper_wrong(user["token"], quiz_id)
                assert papers, "could not submit the mock paper"
                result = papers[-1]
                weak = result.get("weakest_chapter")
                step(f"{label}: API result names the weakest chapter with a practice link",
                     bool(weak) and weak.get("accuracy") == 0.0 and weak.get("total", 0) >= 1
                     and weak.get("lesson_href", "").startswith("/courses/") and "/learn?lesson=" in weak.get("lesson_href", "")
                     and weak.get("practice_href", "").startswith("/practice"),
                     str(weak)[:180] if weak else "None")
                practice_ok = False
                if weak and weak.get("practice_href", "").startswith("/practice/"):
                    ex_id = weak["practice_href"].rsplit("/", 1)[-1]
                    ex_status, _ex = api(f"/api/v1/practice/exercises/{ex_id}", token=user["token"])
                    practice_ok = ex_status == 200
                step(f"{label}: the weakest chapter's practice link opens a real practice question",
                     bool(weak) and (practice_ok or weak.get("practice_href", "").startswith("/practice?course=")),
                     str(weak.get("practice_href") if weak else None))

                wrong_with_chapter = [f for f in result.get("feedback", []) if not f.get("correct") and f.get("chapter_href")]
                summary = {"chapter_title": weak.get("chapter_title") if weak else "", "expected_wrong": len(wrong_with_chapter)}

                context = browser.new_context(viewport={"width": width, "height": height})
                page = context.new_page()
                errors: list[str] = []
                page.on("pageerror", lambda e: errors.append(str(e)[:200]))
                page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" and "favicon" not in m.text.lower() else None)
                page.goto(BASE + "/login", wait_until="domcontentloaded")
                page.evaluate(f"localStorage.setItem('theme', '{theme}')")
                login(page, user["email"], user["password"])
                page.goto(BASE + f"/quizzes/{quiz_id}", wait_until="domcontentloaded")
                review = page.get_by_role("button", name="Review last attempt")
                review.wait_for(timeout=25000)
                review.click()
                page.wait_for_selector('[data-testid="weakest-chapter-summary"]', timeout=25000)
                page.wait_for_timeout(600)

                theme_applied = page.evaluate("() => document.documentElement.classList.contains('dark')")
                step(f"{label}: theme applied", theme_applied == (theme == "dark"), str(theme_applied))

                summary_text = " ".join(page.locator('[data-testid="weakest-chapter-summary"]').inner_text().split())
                practice_href = page.locator('[data-testid="weakest-chapter-practice"]').get_attribute("href") or ""
                step(f"{label}: summary line names the weakest chapter and its accuracy",
                     f"Your weakest chapter: {summary['chapter_title']}" in summary_text
                     and "accuracy 0%" in summary_text
                     and f"0 of {weak.get('total')} correct" in summary_text
                     and practice_href == weak.get("practice_href"),
                     f"{summary_text[:130]} href={practice_href}")

                buttons = page.locator('a[data-testid="wrong-answer-chapter-link"]')
                count = buttons.count()
                labels = buttons.all_inner_texts()
                hrefs = [buttons.nth(i).get_attribute("href") or "" for i in range(count)]
                step(f"{label}: every wrong answer has a 'Study this chapter now' button",
                     count == summary["expected_wrong"] and count > 0
                     and all("Study this chapter now" in t for t in labels)
                     and all(h.startswith("/courses/") and "/learn?lesson=" in h for h in hrefs),
                     f"{count} buttons of {summary['expected_wrong']} wrong; first={hrefs[0] if hrefs else None}")

                # The first button's href resolves to a real lesson in its course.
                first = hrefs[0] if hrefs else ""
                parsed = urllib.parse.urlparse(first)
                course_slug = parsed.path.split("/")[2] if parsed.path.startswith("/courses/") else ""
                lesson_slug = urllib.parse.parse_qs(parsed.query).get("lesson", [""])[0]
                exists = bool(course_slug and lesson_slug) and lesson_exists(course_slug, lesson_slug, user["token"])
                page_resp = context.request.get(BASE + first) if first else None
                step(f"{label}: the button's href is a real lesson and its page opens",
                     exists and page_resp is not None and page_resp.status == 200,
                     f"{first} lesson_exists={exists} status={page_resp.status if page_resp else None}")

                sw, iw = page.evaluate("() => [document.documentElement.scrollWidth, window.innerWidth]")
                step(f"{label}: mock result has no sideways overflow", sw <= iw + 1, f"{sw}/{iw}")
                name = f"{vp_name}_{theme}_mock_result.png"
                page.screenshot(path=os.path.join(SHOTS, name), full_page=True)
                shot_names.append(name)
                if count:
                    page.evaluate("() => { const el = document.querySelector('a[data-testid=\"wrong-answer-chapter-link\"]'); if (el) el.scrollIntoView({block: 'center'}); }")
                    page.wait_for_timeout(350)
                    name2 = f"{vp_name}_{theme}_study_button.png"
                    page.screenshot(path=os.path.join(SHOTS, name2))
                    shot_names.append(name2)
                step(f"{label}: no app console errors", not errors, str(errors[:2]))
                context.close()
        browser.close()

    passed = sum(1 for r in results if r["ok"])
    total = len(results)
    with open(OUT, "w") as fh:
        json.dump({"passed": passed, "total": total, "bad": [r for r in results if not r["ok"]], "results": results, "shots": shot_names, "paper": paper.get("title")}, fh, indent=2)
    print(f"\n{passed}/{total} passed", flush=True)
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
