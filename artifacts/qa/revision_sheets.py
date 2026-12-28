"""QA for the Revision sheets tab on /revision.

Real production build + real backend + real Postgres. A throwaway account
(qa.sheets.<ts>@example.com) signs up, opens Revision → Revision sheets, and
checks list, search, reading view, the "Practise this chapter" link, the
"Open flashcards" button, print media and overflow in dark and light at
1440, 834 and 390. Screenshots go to artifacts/qa/shots/sheets/.

Run: /tmp/pgenv/bin/python artifacts/qa/revision_sheets.py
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
SHOTS = "artifacts/qa/shots/sheets"
os.makedirs(SHOTS, exist_ok=True)

VIEWPORTS = [("desktop", 1440, 900), ("tablet", 834, 1112), ("mobile", 390, 844)]
THEMES = [("dark", "try{localStorage.setItem('theme','dark');}catch(e){}"),
          ("light", "try{localStorage.setItem('theme','light');}catch(e){}")]
SUBJECTS = ["Accountancy", "Business Studies", "Computer Science", "Economics", "English Core"]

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


def make_user() -> dict:
    ts = int(time.time() * 1000)
    tokens = api(
        "/api/v1/auth/signup",
        "POST",
        {
            "email": f"qa.sheets.{ts}@example.com",
            "username": f"qasheets{ts % 10_000_000}",
            "display_name": "QA Sheets",
            "password": "Str0ng!Passw0rd",
        },
    )
    tokens["email"] = f"qa.sheets.{ts}@example.com"
    return tokens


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


def settle(page, ms: int = 900) -> None:
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except Exception:  # noqa: BLE001
        pass
    page.wait_for_timeout(ms)


def overflow(page) -> int:
    return page.evaluate("document.documentElement.scrollWidth - window.innerWidth")


def main() -> None:
    tokens = make_user()

    # API facts first: 46 sheets across 5 subjects; the practice link filters.
    sheets = api("/api/v1/revision/sheets", token=tokens["access_token"])
    step("API: 46 sheets", len(sheets) == 46, f"{len(sheets)} sheets")
    subjects = []
    for sheet in sheets:
        if sheet["subject"] not in subjects:
            subjects.append(sheet["subject"])
    step("API: 5 subjects in order", subjects == SUBJECTS, str(subjects))
    accountancy = [s for s in sheets if s["course_slug"] == "cbse-class-11-accountancy"]
    step("API: Accountancy has 12 chapter sheets", len(accountancy) == 12, f"{len(accountancy)}")
    detail = api(f"/api/v1/revision/sheets/{accountancy[6]['id']}", token=tokens["access_token"])
    formulas = sum(1 for sec in detail["sections"] for it in sec["items"] if it["kind"] == "formula")
    step("API: Depreciation sheet has formulas", "Depreciation" in detail["module_title"] and formulas >= 3,
         f"{detail['module_title']} · {formulas} formula blocks")
    all_ex = api("/api/v1/practice/exercises?size=100", token=tokens["access_token"])
    acc_ex = api("/api/v1/practice/exercises?size=100&course=cbse-class-11-accountancy", token=tokens["access_token"])
    step("API: practice course filter narrows the list",
         0 < acc_ex["total"] < all_ex["total"],
         f"accountancy={acc_ex['total']} of {all_ex['total']}")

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

                resp = page.goto(BASE + "/revision", wait_until="networkidle")
                settle(page, 700)
                tab = page.get_by_role("tab", name="Revision sheets")
                step(f"[{theme}/{vp}] /revision loads with the two tabs",
                     resp is not None and resp.status == 200 and tab.count() == 1 and page.get_by_role("tab").count() == 2,
                     f"status={resp.status if resp else None}")
                tab.click()
                page.wait_for_timeout(900)

                dark = page.evaluate("document.documentElement.classList.contains('dark')")
                step(f"[{theme}/{vp}] theme active", dark == (theme == "dark"), f"dark_class={dark}")

                headings = page.locator('section[aria-labelledby^="subject-"] h2').all_inner_texts()
                step(f"[{theme}/{vp}] sheets grouped by subject", headings == SUBJECTS, str(headings))
                cards = page.locator('section[aria-labelledby^="subject-"] button')
                step(f"[{theme}/{vp}] all 46 chapter cards shown", cards.count() == 46, f"{cards.count()} cards")
                step(f"[{theme}/{vp}] list: no horizontal overflow", overflow(page) <= 0, f"overflow={overflow(page)}px")
                page.screenshot(
                    path=os.path.join(SHOTS, f"sheets_{theme}_{vp}_list.png"),
                    full_page=(vp == "desktop"),
                )

                # Search: "depreciation" finds the one Accountancy chapter.
                search = page.get_by_label("Search revision sheets")
                search.fill("depreciation")
                page.wait_for_timeout(400)
                step(f"[{theme}/{vp}] search finds one sheet and says so",
                     cards.count() == 1 and "1 of 46 sheets" in page.locator("main").inner_text(),
                     f"cards={cards.count()}")
                search.fill("zzzz-no-such-topic")
                page.wait_for_timeout(400)
                step(f"[{theme}/{vp}] empty search shows a clear message",
                     page.get_by_text("No sheets match your search").count() == 1,
                     "empty state shown")
                page.get_by_role("button", name="Clear search").first.click()
                page.wait_for_timeout(400)
                step(f"[{theme}/{vp}] clear search brings all 46 cards back", cards.count() == 46, f"{cards.count()}")

                # Reading view: open the Depreciation sheet.
                page.wait_for_timeout(300)
                cards.filter(has_text="Depreciation").first.click()
                article = page.locator("article.print-sheet")
                article.wait_for(state="visible")
                page.wait_for_timeout(500)
                heading = article.locator("h2").inner_text()
                sections = article.locator("section h3").count()
                pres = article.locator("pre").count()
                step(f"[{theme}/{vp}] reading view opens the sheet",
                     heading == "Depreciation" and sections == 3 and pres >= 3,
                     f"title={heading!r} sections={sections} formula_blocks={pres}")
                step(f"[{theme}/{vp}] reading view has no horizontal overflow",
                     overflow(page) <= 0, f"overflow={overflow(page)}px")
                body_text = article.inner_text()
                step(f"[{theme}/{vp}] formulas and points are both shown",
                     "Cost − Scrap Value" in body_text and "Depreciation is a non-cash expense" in body_text,
                     "formula + point found")
                step(f"[{theme}/{vp}] actions visible",
                     page.get_by_role("button", name="Open flashcards").count() == 1
                     and page.get_by_role("link", name="Practise this chapter").count() == 1,
                     "Open flashcards + Practise this chapter")

                # Reading-view layout: the text block must not run off the side.
                page.screenshot(path=os.path.join(SHOTS, f"sheets_{theme}_{vp}_read.png"), full_page=True)

                if vp == "desktop":
                    # Print media: sidebar, top bar and actions hidden; sheet stays.
                    page.emulate_media(media="print")
                    page.wait_for_timeout(400)
                    aside_hidden = page.locator('aside[aria-label="Primary navigation"]').is_hidden()
                    actions_hidden = page.get_by_role("button", name="Open flashcards").is_hidden()
                    title_only = page.locator("article.print-sheet h2").is_visible()
                    colours = page.evaluate(
                        """() => {
                            const el = document.querySelector('article.print-sheet h2');
                            const bg = getComputedStyle(document.querySelector('article.print-sheet')).backgroundColor;
                            return {text: getComputedStyle(el).color, bg};
                        }"""
                    )
                    dark_text_on_white = colours["text"] == "rgb(17, 17, 17)" and colours["bg"] == "rgb(255, 255, 255)"
                    step(f"[{theme}/print] print shows the sheet only, black text on white",
                         aside_hidden and actions_hidden and title_only and dark_text_on_white,
                         f"sidebar_hidden={aside_hidden} actions_hidden={actions_hidden} title={title_only} colours={colours}")
                    page.screenshot(path=os.path.join(SHOTS, f"sheets_{theme}_print.png"), full_page=False)
                    page.emulate_media(media="screen")
                    page.wait_for_timeout(200)

                    # "Practise this chapter" goes to Practice, filtered to the subject.
                    page.get_by_role("link", name="Practise this chapter").click()
                    page.wait_for_url("**/practice?course=*", timeout=15000)
                    settle(page, 1200)
                    url = page.url
                    main_text = page.locator("main").inner_text()
                    step(f"[{theme}] Practise this chapter lands on Practice for Accountancy",
                         "course=cbse-class-11-accountancy" in url and "Clear filters" in main_text,
                         f"url={url.replace(BASE, '')}")
                    step(f"[{theme}] Practice page with the filter: no overflow", overflow(page) <= 0,
                         f"overflow={overflow(page)}px")
                    page.screenshot(path=os.path.join(SHOTS, f"sheets_{theme}_practise.png"), full_page=False)

                    # Back to the sheets tab: "Open flashcards" switches to the card tab.
                    page.goto(BASE + "/revision", wait_until="networkidle")
                    settle(page, 600)
                    page.get_by_role("tab", name="Revision sheets").click()
                    page.wait_for_timeout(700)
                    page.locator('section[aria-labelledby^="subject-"] button').filter(has_text="Depreciation").first.click()
                    page.locator("article.print-sheet").wait_for(state="visible")
                    page.get_by_role("button", name="Open flashcards").click()
                    page.wait_for_timeout(500)
                    selected = page.get_by_role("tab", name="Flashcards").get_attribute("aria-selected")
                    step(f"[{theme}] Open flashcards switches back to the Flashcards tab",
                         selected == "true" and page.locator("article.print-sheet").count() == 0,
                         f"flashcards_selected={selected}")

                step(f"[{theme}/{vp}] no console errors", not bucket["console"], "; ".join(bucket["console"][:3]))
                step(f"[{theme}/{vp}] no failed API calls", not bucket["failed"], "; ".join(bucket["failed"][:3]))
                ctx.close()
        browser.close()

    passed = sum(1 for r in results if r["ok"])
    with open("artifacts/qa/revision_sheets.json", "w") as fh:
        json.dump({"total": len(results), "passed": passed, "checks": results}, fh, indent=2)
    print(f"\n{passed}/{len(results)} revision sheet checks passed")


if __name__ == "__main__":
    main()
