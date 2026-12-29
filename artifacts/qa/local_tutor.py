"""Browser QA for the local AI Tutor (no AI key, answers from course notes).

Checks:
- API: no AI key gives mode "local" and all six common questions get a real
  answer with definition, key points, example/format, lesson and practice links,
  saved with mode "local"; an off-topic question says it is not in the notes.
- UI at 1440x900, 834x1112 and 390x844 in dark and light:
  empty chat, short answer, long answer (trial balance format), revision-sheet
  answer (business letter), off-topic answer, empty conversation. The page
  does not scroll, only the message list does, the reply box stays at the
  bottom, links work, the mode badge reads "From your course notes", and
  nothing overflows sideways.

Run: /tmp/pgenv/bin/python artifacts/qa/local_tutor.py
Requires local API :8010, web :3000 and PostgreSQL :55432.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

os.environ["LD_LIBRARY_PATH"] = "/tmp/clibs/usr/lib/x86_64-linux-gnu:/tmp/clibs/lib/x86_64-linux-gnu"
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = "http://127.0.0.1:3000"
API = "http://127.0.0.1:8010"
SHOTS = "artifacts/qa/shots/local_tutor"
os.makedirs(SHOTS, exist_ok=True)
OUT = "artifacts/qa/local_tutor.json"

VIEWPORTS = [("desktop", 1440, 900), ("tablet", 834, 1112), ("mobile", 390, 844)]
THEMES = ["dark", "light"]
results: list[dict] = []
shot_names: list[str] = []

QUESTIONS = [
    ("what is a trial balance", ["Preparing a Trial Balance", "**Definition**", "**Key points**", "**Format**", "Trial Balance as on 31 March 2025"]),
    ("explain accounting equation", ["Source Documents and the Accounting Equation", "**Formula**", "Assets = Liabilities + Capital"]),
    ("difference between capital and revenue expenditure", ["Capital vs Revenue, and the Trading Account", "**Capital expenditure**", "**Revenue expenditure**"]),
    ("what is elasticity of demand", ["Consumer Equilibrium, Demand and Elasticity", "Ed measures how responsive", "**Formula**"]),
    ("how do I write a business letter", ["Writing Skills — Revision Sheet", "FORMAL LETTER", "Yours faithfully", "Dear Sir/Madam"]),
    ("what is a loop in Python", ["Decisions, Loops and Dry Runs", "**while loop:**", "**Example**", "print(total)"]),
    ("journal entries and posting", ["Journal Entries and Posting", "**Definition**", "**Key points**", "**Format**", "JOURNAL"]),
    ("depreciation straight line and written down value", ["Depreciation — Straight-Line and Written-Down-Value Methods", "**Definition**", "**Formula**", "Opening book value"]),
    ("what is bank reconciliation statement", ["Causes of Difference and the BRS Format", "**Definition**", "Bank Reconciliation Statement (BRS)", "**Example**"]),
    ("difference between cost accounting and financial accounting", ["Cost Accounting vs Financial Accounting", "**Definition**", "**Key points**", "**Format**", "Cost accounting"]),
    ("demand and supply shifts", ["Demand and Supply Shifts", "**Definition**", "**Key points**", "**Example**", "Equilibrium"]),
    ("forms of business organisation", ["Forms of Business Organisation Compared", "**Definition**", "**Key points**"]),
    ("sole proprietor vs partnership vs company", ["Forms of Business Organisation Compared", "**Sole proprietorship:**", "**Partnership:**", "**Joint stock company:**"]),
    ("python lists vs tuples", ["Lists, Tuples and Their Methods", "**Definition**", "**Key points**", "**Formula**", "tuple"]),
]


def step(name: str, ok: bool, detail: str = "") -> None:
    results.append({"step": name, "ok": bool(ok), "detail": str(detail)[:400]})
    print(("PASS " if ok else "FAIL ") + name + " :: " + str(detail)[:200], flush=True)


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
    email = f"qa.local.tutor.{ts}@example.com"
    password = "Str0ng!Passw0rd"
    status, tokens = api(
        "/api/v1/auth/signup", "POST",
        {"email": email, "username": f"qatutor{ts % 10_000_000}", "display_name": "QA Tutor", "password": password},
    )
    assert status in (200, 201), tokens
    return {"email": email, "password": password, "token": tokens["access_token"]}


def launch(p):
    return p.chromium.launch(
        env={"LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"], "FONTCONFIG_FILE": "/tmp/fonts.conf", "FONTCONFIG_PATH": "/etc/fonts"},
        args=["--disable-gpu", "--disable-dev-shm-usage"],
    )


def login(page, email: str, password: str) -> None:
    page.goto(BASE + "/login", wait_until="domcontentloaded")
    page.wait_for_selector("input[type=email]", timeout=20000)
    page.fill("input[type=email]", email)
    page.fill("input[type=password]", password)
    page.click("button[type=submit]")
    page.wait_for_url("**/dashboard**", timeout=30000)
    page.wait_for_load_state("networkidle")


def shot(page, name: str) -> None:
    page.screenshot(path=os.path.join(SHOTS, name))
    shot_names.append(name)


def chat_layout(page) -> dict:
    return page.evaluate(
        """() => {
          const list = document.querySelector('[data-testid="ai-message-list"]');
          const input = document.querySelector('input[aria-label="Message the AI assistant"]');
          const header = document.querySelector('section[aria-label="Chat"] > div:first-child');
          const rows = list ? [...list.querySelectorAll(':scope > div')] : [];
          const over = rows.some((row) => row.scrollWidth > row.clientWidth + 1);
          const r = input ? input.getBoundingClientRect() : null;
          const listRect = list ? list.getBoundingClientRect() : null;
          const balloons = rows.map((row) => {
            const b = row.querySelector('div');
            return b ? { sw: b.scrollWidth, cw: b.clientWidth } : null;
          }).filter(Boolean);
          return {
            docH: document.documentElement.scrollHeight, winH: window.innerHeight,
            docW: document.documentElement.scrollWidth, winW: window.innerWidth,
            listClient: list ? list.clientHeight : 0, listScroll: list ? list.scrollHeight : 0,
            listOverflowY: list ? getComputedStyle(list).overflowY : '',
            input: r ? { top: r.top, bottom: r.bottom, left: r.left, right: r.right } : null,
            headerTop: header ? header.getBoundingClientRect().top : null,
            listTop: listRect ? listRect.top : null,
            bubbleOverflow: over || balloons.some((b) => b.sw > b.cw + 1),
          };
        }"""
    )


def check_layout(label: str, g: dict, expect_scroll: bool = False) -> None:
    step(f"{label}: page does not scroll", g["docH"] <= g["winH"] + 1, f"docH={g['docH']} winH={g['winH']}")
    step(f"{label}: no horizontal overflow", g["docW"] <= g["winW"] + 1 and not g["bubbleOverflow"], f"docW={g['docW']} winW={g['winW']} bubble={g['bubbleOverflow']}")
    step(
        f"{label}: chat header at top, above the message list",
        g["headerTop"] is not None and 0 <= g["headerTop"] <= 320 and g["listTop"] is not None and g["listTop"] >= g["headerTop"],
        f"headerTop={g['headerTop']} listTop={g['listTop']}",
    )
    step(
        f"{label}: reply box visible at bottom",
        g["input"] is not None and g["input"]["top"] >= 0 and g["input"]["bottom"] <= g["winH"] + 1 and g["input"]["left"] >= 0 and g["input"]["right"] <= g["winW"] + 1,
        str(g["input"]),
    )
    step(f"{label}: message list scrolls on its own", g["listOverflowY"] in ("auto", "scroll") and (g["listScroll"] > g["listClient"] if expect_scroll else True), f"overflowY={g['listOverflowY']} scroll={g['listScroll']} client={g['listClient']}")


def ask_in_ui(page, question: str, new_chat: bool = True) -> None:
    if new_chat:
        # The page header has a "New chat" button at every size.
        page.get_by_role("button", name="New chat", exact=True).click()
        page.wait_for_function("() => { const b = document.querySelector('input[aria-label=\"Message the AI assistant\"]'); return b && !b.disabled; }", timeout=15000)
        page.wait_for_timeout(300)
    before = page.locator('[data-testid="ai-answer-mode"]').count()
    box = page.locator('input[aria-label="Message the AI assistant"]')
    box.wait_for(state="visible", timeout=10000)
    box.fill(question)
    box.press("Enter")
    page.wait_for_function(
        "(n) => document.querySelectorAll('[data-testid=\"ai-answer-mode\"]').length > n",
        arg=before,
        timeout=30000,
    )
    page.wait_for_timeout(500)


def main() -> None:
    user = make_user()
    token = user["token"]

    # ── API checks ────────────────────────────────────────────────
    status, mode = api("/api/v1/ai/mode")
    step("api mode endpoint is local", status == 200 and mode.get("mode") == "local" and mode.get("label") == "From your course notes", json.dumps(mode)[:180])
    step("api mode reason mentions no network call", "no network call" in mode.get("reason", "").lower(), mode.get("reason", ""))

    for question, expected in QUESTIONS:
        status, conv = api("/api/v1/ai/conversations", "POST", {"assistant_type": "tutor"}, token)
        status, msg = api(f"/api/v1/ai/conversations/{conv['id']}/messages", "POST", {"content": question}, token)
        text = msg.get("content", "")
        ok = status == 200 and msg.get("mode") == "local" and all(piece in text for piece in expected) and "](/courses/" in text and "](/practice/" in text
        missing = [piece for piece in expected if piece not in text]
        step(f"api answer: {question}", ok, f"mode={msg.get('mode')} missing={missing} len={len(text)}")

    status, conv = api("/api/v1/ai/conversations", "POST", {"assistant_type": "tutor"}, token)
    status, off = api(f"/api/v1/ai/conversations/{conv['id']}/messages", "POST", {"content": "who won the 2011 cricket world cup"}, token)
    off_text = off.get("content", "")
    step(
        "api off-topic says it is not in the notes",
        off.get("mode") == "local" and "I could not find this in your course notes" in off_text and "cricket" not in off_text.lower() and "2011" not in off_text,
        off_text[:160].replace("\n", " "),
    )
    status, stored = api(f"/api/v1/ai/conversations/{conv['id']}/messages", token=token)
    modes = [m.get("mode") for m in stored if isinstance(m, dict) and m.get("role") == "assistant"] if isinstance(stored, list) else stored
    step("api stores the local mode on the message", status == 200 and modes == ["local"], str(modes))

    try:
        with sync_playwright() as p:
            browser = launch(p)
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

                    # ── Empty chat ────────────────────────────────
                    page.goto(BASE + "/ai", wait_until="networkidle")
                    page.wait_for_selector('[data-testid="ai-local-note"]', timeout=20000)
                    note = page.locator('[data-testid="ai-local-note"]').inner_text()
                    step(f"{label}: empty chat shows local mode note", "Local mode" in note, note)
                    starter = page.locator("main button:visible").filter(has_text="What is a trial balance?").first
                    step(f"{label}: starters are real questions", starter.count() >= 1 and starter.is_visible(), str(starter.inner_text() if starter.count() else ""))
                    g = chat_layout(page)
                    step(f"{label}: empty chat page does not scroll", g["docH"] <= g["winH"] + 1 and g["docW"] <= g["winW"] + 1, f"{g['docH']}/{g['winH']} {g['docW']}/{g['winW']}")
                    if vp_name != "tablet":
                        shot(page, f"{vp_name}_{theme}_empty.png")

                    # ── Start with a starter → trial balance (long answer)
                    starter.click()
                    page.wait_for_selector('[data-testid="ai-answer-mode"]', timeout=30000)
                    page.wait_for_function("() => document.querySelector('[data-testid=\"ai-message-list\"]').innerText.includes('Trial Balance as on')", timeout=30000)
                    page.wait_for_timeout(700)
                    badge = page.locator('[data-testid="ai-answer-mode"]').first.inner_text()
                    step(f"{label}: answer badge says From your course notes", badge.strip() == "From your course notes", badge)
                    body_text = page.locator('[data-testid="ai-message-list"]').inner_text()
                    step(f"{label}: trial balance answer has definition and format", "Definition" in body_text and "Trial Balance as on" in body_text and "Key points" in body_text, body_text[:120].replace("\n", " | "))
                    links = page.locator('[data-testid="ai-message-list"] a')
                    hrefs = [links.nth(i).get_attribute("href") or "" for i in range(links.count())]
                    step(f"{label}: answer links to lesson and practice", any("/learn?lesson=preparing-a-trial-balance" in h for h in hrefs) and any(h.startswith("/practice/") for h in hrefs), str(hrefs)[:220])
                    g = chat_layout(page)
                    check_layout(f"{label} trial-balance", g, expect_scroll=True)
                    # Scroll the list to the top and back to the bottom.
                    page.evaluate("() => { const l = document.querySelector('[data-testid=\"ai-message-list\"]'); l.scrollTop = 0; }")
                    top = page.evaluate("() => document.querySelector('[data-testid=\"ai-message-list\"]').scrollTop")
                    page.evaluate("() => { const l = document.querySelector('[data-testid=\"ai-message-list\"]'); l.scrollTop = l.scrollHeight; }")
                    end = page.evaluate("() => { const l = document.querySelector('[data-testid=\"ai-message-list\"]'); return l.scrollTop + l.clientHeight >= l.scrollHeight - 2; }")
                    step(f"{label}: message list scrolls to top and bottom", top == 0 and end, f"top={top} end={end}")
                    if vp_name != "tablet":
                        shot(page, f"{vp_name}_{theme}_trial_balance.png")

                    # ── Business letter (revision sheet answer)
                    ask_in_ui(page, "how do I write a business letter")
                    text = page.locator('[data-testid="ai-message-list"]').inner_text()
                    step(f"{label}: business letter answer gives the format", "FORMAL LETTER" in text and "Yours faithfully" in text, text[-160:].replace("\n", " | "))
                    g = chat_layout(page)
                    check_layout(f"{label} business-letter", g, expect_scroll=True)
                    if vp_name == "mobile" and theme == "dark":
                        shot(page, f"{vp_name}_{theme}_business_letter.png")
                    if vp_name == "desktop":
                        shot(page, f"{vp_name}_{theme}_business_letter.png")

                    # ── Off-topic: no invented answer
                    ask_in_ui(page, "who won the 2011 cricket world cup")
                    text = page.locator('[data-testid="ai-message-list"]').inner_text()
                    last = page.locator('[data-testid="ai-answer-mode"]').last.inner_text()
                    step(
                        f"{label}: off-topic says not in notes and keeps the local badge",
                        "I could not find this in your course notes" in text and last.strip() == "From your course notes",
                        last,
                    )
                    g = chat_layout(page)
                    check_layout(f"{label} off-topic", g)

                    # ── Empty conversation (new chat with no messages)
                    page.get_by_role("button", name="New chat", exact=True).click()
                    page.wait_for_function("() => { const b = document.querySelector('input[aria-label=\"Message the AI assistant\"]'); return b && !b.disabled; }", timeout=15000)
                    page.wait_for_timeout(700)
                    empty_text = page.locator('[data-testid="ai-message-list"]').inner_text()
                    step(f"{label}: empty conversation shows the prompt", "Ask your first question below." in empty_text, empty_text[:80])
                    g = chat_layout(page)
                    check_layout(f"{label} empty-conversation", g)
                    if vp_name == "desktop" and theme == "dark":
                        shot(page, f"{vp_name}_{theme}_empty_conv.png")

                    step(f"{label}: no page or console errors", not errors, str(errors[:2]))
                    context.close()
            browser.close()
    finally:
        pass

    passed = sum(1 for r in results if r["ok"])
    total = len(results)
    with open(OUT, "w") as fh:
        json.dump({"passed": passed, "total": total, "bad": [r for r in results if not r["ok"]], "results": results, "shots": shot_names}, fh, indent=2)
    print(f"\n{passed}/{total} passed", flush=True)
    if passed != total:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
