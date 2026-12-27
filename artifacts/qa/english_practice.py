"""English short-answer practice flow, courses list and archived-course state.

Runs a real Chromium browser against the local production build and the real
backend at 1440 / 834 / 390 px, captures screenshots and checks overflow.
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
EX_JSON = "/tmp/english_ex.json"
CBSE_SLUGS = {
    "cbse-class-11-accountancy",
    "cbse-class-11-business-studies",
    "cbse-class-11-economics",
    "cbse-class-11-english-core",
    "cbse-class-11-computer-science",
}
VIEWPORTS = [("desktop", 1440, 900), ("tablet", 834, 1112), ("mobile", 390, 844)]
PARTIAL_ANSWER = "Remove 'but' after although."

results: list[dict] = []


def step(name: str, ok: bool, detail: str = "") -> None:
    results.append({"step": name, "ok": bool(ok), "detail": str(detail)[:400]})
    print(("PASS " if ok else "FAIL ") + name + " :: " + str(detail)[:220], flush=True)


def signup() -> dict:
    ts = int(time.time() * 1000)
    body = json.dumps(
        {
            "email": f"qa.english.{ts}@example.com",
            "username": f"qaeng{ts % 10_000_000}",
            "display_name": "QA English",
            "password": "Str0ng!Passw0rd",
        }
    ).encode()
    req = urllib.request.Request(
        BASE + "/api/v1/auth/signup",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read())


def overflow(page) -> int:
    return page.evaluate("document.documentElement.scrollWidth - window.innerWidth")


def main() -> None:
    exercises = json.load(open(EX_JSON))
    ex = next((e for e in exercises if e["title"].lower().startswith("although")), exercises[0])
    labels = [t["label"] for t in ex["spec"]["expected"]]
    tokens = signup()

    with sync_playwright() as p:
        browser = p.chromium.launch(
            env={
                "LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"],
                "FONTCONFIG_FILE": "/tmp/fonts.conf",
                "FONTCONFIG_PATH": "/etc/fonts",
            },
            args=["--disable-gpu", "--disable-dev-shm-usage"],
        )
        for name, width, height in VIEWPORTS:
            ctx = browser.new_context(viewport={"width": width, "height": height})
            ctx.add_init_script(
                "localStorage.setItem('access_token', %s); localStorage.setItem('refresh_token', %s);"
                % (json.dumps(tokens["access_token"]), json.dumps(tokens["refresh_token"]))
            )
            page = ctx.new_page()
            page.set_default_timeout(20000)
            errors: list[str] = []
            page.on("pageerror", lambda e: errors.append("pageerror: " + str(e)[:200]))
            page.on(
                "console",
                lambda m: errors.append(m.text[:200])
                if m.type == "error" and "favicon" not in m.text.lower()
                else None,
            )

            # 1. Exercise page
            page.goto(BASE + f"/practice/{ex['id']}", wait_until="networkidle")
            page.wait_for_selector("#typed-answer")
            header = page.locator("body").inner_text().lower()
            step(
                f"[{name}] exercise page shows short-answer editor",
                "short answer" in header
                and "your written answer" in header
                and "python editor" not in header
                and "free practice" not in header,
                "header has Short Answer + written answer editor, no Python editor",
            )
            m = overflow(page)
            step(f"[{name}] exercise page no horizontal overflow", m <= 0, f"overflow={m}px")
            page.screenshot(path=os.path.join(SHOTS, f"english_exercise_{name}.png"))

            # 2. Partial answer -> matched + missed terms + model answer
            page.fill("#typed-answer", PARTIAL_ANSWER)
            page.get_by_role("button", name="Submit answer").click()
            page.wait_for_selector("#exercise-result")
            page.wait_for_function(
                "() => document.querySelector('#exercise-result')?.innerText.toLowerCase().includes('missed')"
            )
            panel = page.locator("#exercise-result").inner_text()
            low = panel.lower()
            ok_partial = (
                "failed" in low
                and "matched" in low
                and "missed" in low
                and "model answer" in low
                and "remove 'but'" in low
                and "use only one linker, never both" in low
                and "33.3%" in low
                and low.count("matched 1 of 3 key terms") == 1
            )
            step(
                f"[{name}] partial answer shows matched + missed terms, score and model answer",
                ok_partial,
                panel.replace("\n", " | "),
            )
            m = overflow(page)
            step(f"[{name}] feedback state no horizontal overflow", m <= 0, f"overflow={m}px")
            page.screenshot(path=os.path.join(SHOTS, f"english_feedback_{name}.png"))

            # 3. Retry with the model answer -> passed
            page.fill("#typed-answer", ex["model_answer"])
            page.get_by_role("button", name="Submit answer").click()
            page.wait_for_function(
                "() => document.querySelector('#exercise-result')?.innerText.toLowerCase().includes('passed')"
            )
            panel = page.locator("#exercise-result").inner_text()
            low = panel.lower()
            ok_passed = (
                "passed — 100%" in low
                and "3/3 key terms" in low
                and "matched" in low
                and "missed" not in low
                and "model answer" in low
                and all(label.lower() in low for label in labels)
            )
            step(
                f"[{name}] retry with key terms passes and shows all matched",
                ok_passed,
                panel.replace("\n", " | "),
            )
            m = overflow(page)
            step(f"[{name}] passed state no horizontal overflow", m <= 0, f"overflow={m}px")
            page.wait_for_timeout(4200)  # let the previous attempt's toast clear
            page.screenshot(path=os.path.join(SHOTS, f"english_result_{name}.png"))

            # 4. Courses list: exactly the five CBSE subjects
            page.goto(BASE + "/courses", wait_until="networkidle")
            page.wait_for_selector("a[href^='/courses/cbse-class-11-']")
            page.wait_for_timeout(400)
            links = page.eval_on_selector_all(
                "a[href^='/courses/cbse-class-11-']",
                "els => els.map(e => e.getAttribute('href'))",
            )
            slugs = sorted({l.split("?")[0].split("/")[2] for l in links})
            body = page.locator("body").inner_text()
            retired_visible = [
                word
                for word in ("HTML", "JavaScript", "Zero to Job", "python-programming")
                if word.lower() in body.lower()
            ]
            step(
                f"[{name}] courses list exposes exactly the five CBSE subjects",
                set(slugs) == CBSE_SLUGS and not retired_visible,
                f"slugs={slugs} retired_visible={retired_visible}",
            )
            m = overflow(page)
            step(f"[{name}] courses list no horizontal overflow", m <= 0, f"overflow={m}px")
            page.screenshot(path=os.path.join(SHOTS, f"courses_{name}.png"), full_page=True)

            # 5. Archived course -> friendly state
            for slug, label in (
                ("html-css-fundamentals", "course page"),
                ("python-programming/learn", "learn page"),
            ):
                page.goto(BASE + f"/courses/{slug}", wait_until="networkidle")
                try:
                    page.wait_for_function(
                        "() => document.body.innerText.toLowerCase().includes('archived')",
                        timeout=15000,
                    )
                    text = page.locator("body").inner_text()
                    ok = (
                        "archived" in text.lower()
                        and "Browse CBSE courses" in text
                        and "Something went wrong" not in text
                    )
                    step(f"[{name}] archived {label} shows friendly state", ok, text[-200:].replace("\n", " | "))
                except Exception as exc:  # noqa: BLE001
                    step(f"[{name}] archived {label} shows friendly state", False, str(exc)[:200])
                caption = "archived_learn" if slug.endswith("/learn") else "archived_course"
                if name != "tablet":
                    page.screenshot(path=os.path.join(SHOTS, f"{caption}_{name}.png"), full_page=True)
                if name == "mobile":
                    pass
            m = overflow(page)
            step(f"[{name}] archived state no horizontal overflow", m <= 0, f"overflow={m}px")

            # 6. Practice hub: Short Answer filter
            page.goto(BASE + "/practice", wait_until="networkidle")
            page.wait_for_timeout(600)
            chip = page.get_by_role("button", name="Short Answer", exact=True)
            has_chip = chip.count() > 0
            filtered_ok = False
            count_text = ""
            if has_chip:
                chip.first.click()
                page.wait_for_timeout(900)
                cards = page.locator("a[href^='/practice/']").count()
                body = page.locator("body").inner_text()
                filtered_ok = cards > 0 and "Short Answer" in body
                count_text = f"short-answer cards={cards}"
            step(
                f"[{name}] practice hub has a working Short Answer filter",
                has_chip and filtered_ok,
                count_text or "chip missing",
            )
            if name == "desktop":
                page.screenshot(path=os.path.join(SHOTS, f"practice_hub_short_answer_{name}.png"))

            real_errors = [e for e in errors if "410" not in e and "404" not in e]
            step(f"[{name}] no unexpected console errors", not real_errors, "; ".join(real_errors)[:300])
            ctx.close()
        browser.close()

    out = {"steps": results, "passed": sum(1 for r in results if r["ok"]), "total": len(results)}
    json.dump(out, open("artifacts/qa/english_practice.json", "w"), indent=2)
    print(f"\n{out['passed']}/{out['total']} checks passed")
    if out["passed"] != out["total"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
