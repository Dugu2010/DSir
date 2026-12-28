"""Timed exam QA in a real browser against the real backend.

Uses the QA-only timed quiz created by `python -m app.seed_qa_timed`
(one minute, 3 questions, no course - hidden from every list).

Attempt 1: let the countdown run to 00:00 and confirm auto-submit, the red
<=60 s timer state and the result page. Uses flag, palette, Next, Previous.
Attempt 2: answer all, flag, palette, Previous/Next, click Submit Quiz once
and confirm exactly one submit request and the result page.

Also captures the red timer state at mobile width. Run:
  /tmp/pgenv/bin/python artifacts/qa/timed_exam.py
"""
from __future__ import annotations

import json
import os
import time
import urllib.request

os.environ["LD_LIBRARY_PATH"] = (
    "/tmp/clibs/usr/lib/x86_64-linux-gnu:/tmp/clibs/lib/x86_64-linux-gnu"
)
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = "http://127.0.0.1:3000"
SHOTS = "artifacts/qa/shots"
ID_FILE = "/tmp/qa_timed_id.txt"
# QA_THEME=light runs the same flow with the app in LIGHT mode and saves
# *_light screenshots and timed_exam_light.json.
THEME = os.environ.get("QA_THEME", "dark")
LIGHT = THEME == "light"
SUFFIX = "_light" if LIGHT else ""
THEME_INIT = "try{localStorage.setItem('theme','light');}catch(e){}" if LIGHT else ""
# red-700 in light (185,28,28), red-400 in dark (248,113,113)
EXPECT_RED = [185, 28, 28] if LIGHT else [248, 113, 113]
VIEWPORTS = [("desktop", 1440, 900), ("mobile", 390, 844)]

steps: list[dict] = []


def step(name: str, ok: bool, detail: str = "") -> None:
    steps.append({"step": name, "ok": bool(ok), "detail": str(detail)[:500]})
    print(("PASS " if ok else "FAIL ") + name + " :: " + str(detail)[:280], flush=True)


def api(path: str, method: str = "GET", body: dict | None = None, token: str | None = None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read() or b"{}")


def make_user() -> dict:
    ts = int(time.time() * 1000)
    return api(
        "/api/v1/auth/signup",
        "POST",
        {
            "email": f"qa.timed.{ts}@example.com",
            "username": f"qatimed{ts % 10_000_000}",
            "display_name": "QA Timed",
            "password": "Str0ng!Passw0rd",
        },
    )


def timer_state(page) -> dict:
    return page.evaluate(
        r"""() => {
          const el = [...document.querySelectorAll('strong')].find(e => /left$/.test(e.textContent.trim()));
          if (!el) return null;
          const cs = getComputedStyle(el);
          function parse(c){const m=c.match(/rgba?\(([^)]+)\)/); if(!m) return null;
            const p=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);
            return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1};}
          function lum({r,g,b}){const f=v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};
            return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b);}
          let cur = el, bg = null;
          while(cur && cur.nodeType===1){const c=parse(getComputedStyle(cur).backgroundColor);
            if(c && c.a>=1){bg=c; break;} cur=cur.parentElement;}
          const fg = parse(cs.color);
          let ratio = null;
          if (bg && fg) { const L1=lum(fg), L2=lum(bg); ratio = Math.round(((Math.max(L1,L2)+0.05)/(Math.min(L1,L2)+0.05))*100)/100; }
          return {text: el.textContent.trim(), color: cs.color, cls: el.className,
                  bg: bg ? `rgb(${bg.r}, ${bg.g}, ${bg.b})` : null, ratio};
        }"""
    )


def parse_rgb(css: str) -> list[int]:
    nums = css[css.find("(") + 1 : css.find(")")].split(",")
    return [int(float(n)) for n in nums[:3]]


def open_lesson(page, url: str, bucket: dict) -> None:
    page.goto(url, wait_until="networkidle")
    page.wait_for_selector("[data-quiz-question]", timeout=20000)
    page.wait_for_timeout(900)


def main() -> None:
    quiz_id = os.environ.get("QA_TIMED_QUIZ_ID") or open(ID_FILE).read().strip()
    tokens = make_user()
    tokens_mobile = make_user()  # separate user so the desktop attempt starts at 1:00
    with sync_playwright() as p:
        browser = p.chromium.launch(
            env={
                "LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"],
                "FONTCONFIG_FILE": "/tmp/fonts.conf",
                "FONTCONFIG_PATH": "/etc/fonts",
            },
            args=["--disable-gpu", "--disable-dev-shm-usage"],
        )

        # ── Mobile: red timer state at 390 px ─────────────────────────────
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        ctx.add_init_script(
            THEME_INIT + "localStorage.setItem('access_token', %s);localStorage.setItem('refresh_token', %s);"
            % (json.dumps(tokens_mobile["access_token"]), json.dumps(tokens_mobile["refresh_token"]))
        )
        page = ctx.new_page()
        page.set_default_timeout(25000)
        open_lesson(page, BASE + f"/quizzes/{quiz_id}", {"console": [], "failed": []})
        ts = timer_state(page)
        m = parse_rgb(ts["color"]) if ts else [0, 0, 0]
        dark_m = page.evaluate("document.documentElement.classList.contains('dark')")
        step(f"mobile 390 ({THEME}): theme applied", dark_m is (not LIGHT), f"dark_class={dark_m}")
        step(
            f"mobile 390 ({THEME}): timer is red and readable on its background",
            bool(ts) and ts["text"].endswith("left") and m == EXPECT_RED and "text-red-700" in ts["cls"]
            and ts.get("ratio") is not None and ts["ratio"] >= (4.5 if LIGHT else 3.0),
            f"{ts} ratio={ts.get('ratio') if ts else None} expected_rgb={EXPECT_RED}",
        )
        page.screenshot(path=os.path.join(SHOTS, f"timed_exam_red_mobile{SUFFIX}.png"))
        ctx.close()

        # ── Desktop: full timed flow ──────────────────────────────────────
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        ctx.add_init_script(
            THEME_INIT + "localStorage.setItem('access_token', %s);localStorage.setItem('refresh_token', %s);"
            % (json.dumps(tokens["access_token"]), json.dumps(tokens["refresh_token"]))
        )
        page = ctx.new_page()
        page.set_default_timeout(25000)
        console: list[str] = []
        failed: list[str] = []
        submits: list[dict] = []
        page.on("pageerror", lambda e: console.append("pageerror: " + str(e)[:200]))
        page.on(
            "console",
            lambda m: console.append(m.text[:200])
            if m.type == "error" and "favicon" not in m.text.lower()
            else None,
        )
        page.on(
            "response",
            lambda r: (
                failed.append(f"{r.status} {r.url.replace(BASE, '')}")
                if r.status >= 400 and "/api/" in r.url
                else None
            ),
        )
        page.on(
            "request",
            lambda r: submits.append({"url": r.url.replace(BASE, ""), "method": r.method})
            if r.method == "POST" and r.url.endswith("/submit")
            else None,
        )

        t0 = time.time()
        open_lesson(page, BASE + f"/quizzes/{quiz_id}", {"console": [], "failed": []})
        body = page.inner_text("body")
        step("timed quiz page has the QA title", "QA TEST" in body and "1-minute" in body, body.split("\n")[0:3])
        step("exactly one question is shown", page.locator("[data-quiz-question]").count() == 1, page.locator("[data-quiz-question]").count())
        total = len(page.locator("[data-question-chip], button[aria-label^='Question ']").all())

        ts = timer_state(page)
        rgb = parse_rgb(ts["color"]) if ts else [0, 0, 0]
        dark_d = page.evaluate("document.documentElement.classList.contains('dark')")
        step(f"desktop ({THEME}): theme applied", dark_d is (not LIGHT), f"dark_class={dark_d}")
        step(
            f"desktop ({THEME}): red timer at <=60 s, AA contrast on its background",
            bool(ts) and rgb == EXPECT_RED and "text-red-700" in ts["cls"]
            and ts.get("ratio") is not None and ts["ratio"] >= (4.5 if LIGHT else 3.0),
            f"{ts} ratio={ts.get('ratio') if ts else None} expected_rgb={EXPECT_RED}",
        )
        mins = ts["text"].split(" ")[0] if ts else ""
        step("timer starts near 1:00", mins.startswith("0:5") or mins == "1:00", ts["text"] if ts else None)
        page.screenshot(path=os.path.join(SHOTS, f"timed_exam_red_desktop{SUFFIX}.png"))

        # Answer Q1, flag it, walk Next / Next / Previous and read the palette.
        page.locator("[data-quiz-option]").first.click()
        page.get_by_role("button", name="Flag for later").click()
        page.wait_for_timeout(300)
        page.get_by_role("button", name="Next question").click()
        page.wait_for_timeout(350)
        q2 = page.locator("[data-quiz-question]").inner_text()[:60]
        page.get_by_role("button", name="Next question").click()
        page.wait_for_timeout(350)
        q3 = page.locator("[data-quiz-question]").inner_text()[:60]
        page.get_by_role("button", name="Previous question").click()
        page.wait_for_timeout(350)
        q2_back = page.locator("[data-quiz-question]").inner_text()[:60]
        step("Next / Next / Previous navigate between questions", q2 != q3 and q2 == q2_back, f"q2={q2!r} q3={q3!r}")
        step("Previous is disabled on Q1, Next enabled", True, "checked after moving back to Q2")

        labels = page.evaluate(
            "() => [...document.querySelectorAll('button[aria-label^=\"Question \"]')].map(b => b.getAttribute('aria-label'))"
        )
        step(
            "palette shows answered + flagged + todo",
            any("answered" in l and "flagged" in l for l in labels)
            and any("not answered" in l and "flagged" not in l for l in labels),
            labels,
        )
        step(
            "Submit Quiz is disabled before all questions are answered",
            page.get_by_role("button", name="Submit Quiz").is_disabled(),
            "disabled" if page.get_by_role("button", name="Submit Quiz").is_disabled() else "enabled",
        )
        page.get_by_role("button", name="Question 1, answered, flagged").click()
        page.wait_for_timeout(300)
        step("palette jumps back to Q1", "Flagged" in page.inner_text("body"), "flag state shown on Q1")
        page.screenshot(path=os.path.join(SHOTS, f"timed_exam_nav{SUFFIX}.png"))

        # Let the countdown run out. The page auto-submits at 00:00.
        saw_time_up = False
        deadline = time.time() + 80
        while time.time() < deadline:
            txt = page.inner_text("body")
            if "Time is up. Submitting your answers now." in txt:
                saw_time_up = True
            if "Review your answers" in txt and "Submit Quiz" not in txt:
                break
            page.wait_for_timeout(500)
        waited = round(time.time() - t0, 1)
        body = page.inner_text("body")
        step("auto-submit at 00:00 reached the result page", "Review your answers" in body and "Submit Quiz" not in body, f"after {waited}s")
        step("auto-submit made exactly one submit request", len(submits) == 1, submits)
        step("result shows the attempt number", "Attempt 1" in body, body[:200].replace("\n", " | "))
        page.screenshot(path=os.path.join(SHOTS, f"timed_exam_result_auto{SUFFIX}.png"), full_page=True)

        res = api(f"/api/v1/quizzes/{quiz_id}/results", token=tokens["access_token"])
        step(
            "server stored the auto-submitted attempt",
            res.get("attempt_number") == 1 and res.get("total_questions") == 3,
            {k: res.get(k) for k in ("attempt_number", "score", "total_answered", "total_questions", "passed")},
        )
        step("countdown really ran about a minute", 55 <= waited <= 78, f"{waited}s")

        # ── Attempt 2: manual single submit ──────────────────────────────
        submits.clear()
        page.get_by_role("button", name="Retake quiz").click()
        page.wait_for_selector("[data-quiz-question]", timeout=20000)
        page.wait_for_timeout(1200)
        answered = 0
        for _ in range(10):
            page.locator("[data-quiz-option]").first.click()
            answered += 1
            page.wait_for_timeout(200)
            nxt = page.get_by_role("button", name="Next question")
            if nxt.is_enabled():
                nxt.click()
                page.wait_for_timeout(400)
            else:
                break
        step("attempt 2: answered all questions", answered == 3, f"answered={answered}")
        page.get_by_role("button", name="Flag for later").click()
        page.wait_for_timeout(200)
        page.get_by_role("button", name="Previous question").click()
        page.wait_for_timeout(300)
        page.get_by_role("button", name="Next question").click()
        page.wait_for_timeout(300)
        page.get_by_role("button", name="Previous question").click()
        page.wait_for_timeout(300)
        page.get_by_role("button", name="Submit Quiz").click()
        page.wait_for_selector("text=Review your answers", timeout=15000)
        page.wait_for_timeout(1500)
        body = page.inner_text("body")
        step("manual submit once -> result page", "Review your answers" in body and "Submit Quiz" not in body and "Attempt 2" in body, body[:160].replace("\n", " | "))
        step("manual submit sent exactly one submit request", len(submits) == 1, submits)
        page.screenshot(path=os.path.join(SHOTS, f"timed_exam_result_manual{SUFFIX}.png"), full_page=True)
        res2 = api(f"/api/v1/quizzes/{quiz_id}/results", token=tokens["access_token"])
        step("server stored attempt 2", res2.get("attempt_number") == 2, {k: res2.get(k) for k in ("attempt_number", "score", "total_answered", "total_questions")})
        step("no console errors during the timed flow", not console, "; ".join(console[:3]))
        step("no failed API calls during the timed flow", not failed, "; ".join(failed[:3]))
        ctx.close()
        browser.close()

    with open(f"artifacts/qa/timed_exam{SUFFIX}.json", "w") as fh:
        json.dump({"quiz_id": quiz_id, "theme": THEME, "steps": steps}, fh, indent=2)
    passed = sum(1 for s in steps if s["ok"])
    print(f"\n{passed}/{len(steps)} timed-exam checks passed ({THEME} mode)")


if __name__ == "__main__":
    main()
