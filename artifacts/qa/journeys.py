"""End-to-end student journeys in a real browser against the real backend."""
from __future__ import annotations

import json
import os
import time

os.environ["LD_LIBRARY_PATH"] = (
    "/tmp/clibs/usr/lib/x86_64-linux-gnu:/tmp/clibs/lib/x86_64-linux-gnu"
)
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = "http://127.0.0.1:3000"
SHOTS = "artifacts/qa/shots"
def _db_id(sql: str) -> str:
    """Resolve a seeded row id, so the script works on a freshly seeded database."""
    import subprocess

    out = subprocess.run(
        ["/tmp/pgenv/lib/python3.12/site-packages/pgserver/pginstall/bin/psql", "-h", "127.0.0.1", "-p", "55432", "-U", "postgres", "-d", "dsir", "-At", "-c", sql],
        capture_output=True, text=True,
    )
    rows = [r.strip() for r in out.stdout.strip().splitlines() if r.strip()]
    if not rows:
        raise RuntimeError(f"No seeded row for: {sql}")
    return rows[0]


EXERCISE_ID = _db_id("select id from exercises where title = 'Insurance claim under the average clause' limit 1")
QUIZ_ID = _db_id("select id from quizzes where title = 'Module 1 Assessment — Nature and Purpose of Business' limit 1")

steps: list[dict] = []


def step(name, ok, detail=""):
    steps.append({"step": name, "ok": bool(ok), "detail": str(detail)[:400]})
    print(("PASS " if ok else "FAIL ") + name + " :: " + str(detail)[:200], flush=True)


def main():
    ts = int(time.time())
    email = f"qa.journey.{ts}@example.com"
    username = f"qajourney{ts}"
    with sync_playwright() as p:
        b = p.chromium.launch(
            env={
                "LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"],
                "FONTCONFIG_FILE": "/tmp/fonts.conf",
                "FONTCONFIG_PATH": "/etc/fonts",
            },
            args=["--disable-gpu", "--disable-dev-shm-usage"],
        )
        ctx = b.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.set_default_timeout(20000)
        errors: list[str] = []
        page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)[:200]))
        page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" else None)

        # 1. Sign up
        try:
            page.goto(BASE + "/signup", wait_until="networkidle")
            page.fill("input[placeholder='Alex Chen']", "QA Journey")
            page.fill("input[placeholder='alexchen']", username)
            page.fill("input[placeholder='you@example.com']", email)
            page.fill("input[placeholder='Min. 8 characters']", "Journey@123!")
            page.click("button[type=submit]")
            page.wait_for_timeout(3500)
            step("signup", "/dashboard" in page.url, page.url.replace(BASE, ""))
        except Exception as e:  # noqa: BLE001
            step("signup", False, e)

        # 2. Enroll in Business Studies
        try:
            page.goto(BASE + "/courses/cbse-class-11-business-studies", wait_until="networkidle")
            page.get_by_role("button", name="Enroll Now").first.click()
            page.wait_for_selector("text=Enrolled successfully", timeout=10000)
            page.wait_for_timeout(1500)
            has_continue = page.get_by_role("button", name="Continue learning").count() > 0 or page.get_by_role("link", name="Continue learning").count() > 0
            step("enroll in Business Studies", has_continue, "toast shown, continue button present" if has_continue else "continue button missing")
        except Exception as e:  # noqa: BLE001
            step("enroll in Business Studies", False, e)

        # 3. Open the player, mark lesson complete, bookmark
        try:
            page.goto(BASE + "/courses/cbse-class-11-business-studies/learn", wait_until="networkidle")
            page.wait_for_timeout(1500)
            body = page.inner_text("body")
            step("player loads non-coding lesson without sandbox", "Live sandbox" not in body and "Business: Meaning" in body, "sandbox absent" if "Live sandbox" not in body else "sandbox present")
            page.screenshot(path=os.path.join(SHOTS, "journey_learn_player.png"), full_page=False)
            page.get_by_role("button", name="Bookmark").click()
            page.wait_for_timeout(1200)
            page.get_by_role("button", name="Mark Complete").click()
            page.wait_for_timeout(2000)
            body2 = page.inner_text("body")
            step("mark lesson complete", "Completed" in body2, "button flipped to Completed" if "Completed" in body2 else body2[:120])
        except Exception as e:  # noqa: BLE001
            step("mark lesson complete", False, e)

        # 4. Bookmarks page lists the bookmark
        try:
            page.goto(BASE + "/bookmarks", wait_until="networkidle")
            page.wait_for_timeout(1200)
            body = page.inner_text("main") if page.locator("main").count() else page.inner_text("body")
            step("bookmark persisted", "Business: Meaning" in body, body[:220].replace("\n", " | "))
        except Exception as e:  # noqa: BLE001
            step("bookmark persisted", False, e)

        # 5. Numeric practice exercise — correct answer
        try:
            page.goto(BASE + f"/practice/{EXERCISE_ID}", wait_until="networkidle")
            page.wait_for_selector("#typed-answer", timeout=15000)
            page.fill("#typed-answer", "Claim = 80000 x 100000/100000\nClaim payable = 80,000")
            page.click("button[aria-label='Submit solution']")
            page.wait_for_selector("[role=status]", timeout=15000)
            txt = page.inner_text("[role=status]")[:120].replace("\n", " | ")
            page.screenshot(path=os.path.join(SHOTS, "journey_practice_result.png"), full_page=False)
            step("numeric practice exercise graded", "Passed" in txt, txt)
        except Exception as e:  # noqa: BLE001
            step("numeric practice exercise graded", False, e)

        # 6. Module quiz — one question at a time: pick an answer, Next, Submit
        try:
            page.goto(BASE + f"/quizzes/{QUIZ_ID}", wait_until="networkidle")
            page.wait_for_selector("[data-quiz-question]", timeout=20000)
            answered = 0
            for _ in range(30):
                page.locator("[data-quiz-option]").first.click()
                answered += 1
                nxt = page.get_by_role("button", name="Next question")
                if nxt.is_enabled():
                    nxt.click()
                    page.wait_for_timeout(350)
                else:
                    break
            print(f"quiz: answered {answered} questions", flush=True)
            page.get_by_role("button", name="Submit Quiz").click()
            page.wait_for_timeout(3000)
            body = page.inner_text("body")
            page.screenshot(path=os.path.join(SHOTS, "journey_quiz_result.png"), full_page=True)
            ok = "Review your answers" in body and "Submit Quiz" not in body
            step("quiz submit and results", ok, body[:200].replace("\n", " | "))
        except Exception as e:  # noqa: BLE001
            step("quiz submit and results", False, e)

        # 7. Flashcard create + review
        try:
            page.goto(BASE + "/revision", wait_until="networkidle")
            page.wait_for_timeout(1000)
            page.get_by_role("button", name="New Flashcard").click()
            page.fill("input[placeholder='Question or concept...']", "What is a business?")
            page.fill("input[placeholder='Answer or explanation...']", "An economic activity concerned with the production or exchange of goods and services for profit.")
            page.get_by_role("button", name="Create Card").click()
            page.wait_for_timeout(2000)
            body = page.inner_text("body")
            ok_create = "What is a business?" in body
            if ok_create:
                page.locator("button[aria-pressed]").first.click()
                page.wait_for_timeout(600)
                page.get_by_role("button", name="Easy").click()
                page.wait_for_timeout(1500)
                page.screenshot(path=os.path.join(SHOTS, "journey_revision.png"), full_page=False)
                step("flashcard create + review", True, "created and rated Easy")
            else:
                step("flashcard create + review", False, body[:200].replace("\n", " | "))
        except Exception as e:  # noqa: BLE001
            step("flashcard create + review", False, e)

        # 8. AI tutor — send one message
        try:
            page.goto(BASE + "/ai", wait_until="networkidle")
            page.wait_for_timeout(1500)
            # Open a new tutor chat, then send a message.
            page.get_by_role("button", name="New chat").first.click()
            ta = page.locator("input[aria-label='Message the AI assistant']")
            page.wait_for_function(
                "() => { const el = document.querySelector(\"input[aria-label='Message the AI assistant']\"); return !!el && !el.disabled; }",
                timeout=15000,
            )
            ta.fill("In one line, what is partnership deed?")
            ta.press("Enter")
            page.wait_for_timeout(15000)
            body = page.inner_text("main") if page.locator("main").count() else page.inner_text("body")
            page.screenshot(path=os.path.join(SHOTS, "journey_ai.png"), full_page=False)
            ok = "partnership" in body.lower() and "deed" in body.lower()
            step("AI tutor reply", ok, body[-400:].replace("\n", " | "))
        except Exception as e:  # noqa: BLE001
            step("AI tutor reply", False, e)

        # 9. Profile persists after reload
        try:
            page.goto(BASE + "/dashboard", wait_until="networkidle")
            page.wait_for_timeout(1500)
            body = page.inner_text("body")
            step("dashboard shows learner state", "QA Journey" in body or "QA" in body, "greeting present" if "QA" in body else body[:120])
            page.screenshot(path=os.path.join(SHOTS, "journey_dashboard.png"), full_page=True)
        except Exception as e:  # noqa: BLE001
            step("dashboard shows learner state", False, e)

        step("no browser console/page errors during journey", not errors, "; ".join(errors[:4]))
        b.close()
    with open("artifacts/qa/journeys.json", "w") as fh:
        json.dump({"email": email, "steps": steps}, fh, indent=2)
    print(f"\n{sum(1 for s in steps if s['ok'])}/{len(steps)} steps passed")


if __name__ == "__main__":
    main()
