"""Browser QA for the AI Tutor chat layout.

Checks at 1440x900, 834x1112 and 390x844 in dark and light theme:
- the page itself does not scroll; the message list scrolls on its own,
- header at the top, reply box visible at the bottom, nothing cut off,
- long replies scroll cleanly and do not overflow sideways,
- short thread, long thread, empty conversation,
- sidebar collapsed/expanded on desktop, chats drawer on mobile.

Run: /tmp/pgenv/bin/python artifacts/qa/ai_chat.py
Requires local API :8010, web :3000 and PostgreSQL :55432.
"""
from __future__ import annotations

import json
import os
import subprocess
import time
import urllib.request

os.environ["LD_LIBRARY_PATH"] = "/tmp/clibs/usr/lib/x86_64-linux-gnu:/tmp/clibs/lib/x86_64-linux-gnu"
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = "http://127.0.0.1:3000"
API = "http://127.0.0.1:8010"
PSQL = "/tmp/pgenv/lib/python3.12/site-packages/pgserver/pginstall/bin/psql"
SHOTS = "artifacts/qa/shots/ai_chat"
os.makedirs(SHOTS, exist_ok=True)
OUT = "artifacts/qa/ai_chat.json"

VIEWPORTS = [("desktop", 1440, 900), ("tablet", 834, 1112), ("mobile", 390, 844)]
THEMES = ["dark", "light"]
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


def api(path: str, method: str = "GET", body: dict | None = None, token: str | None = None):
    data = json.dumps(body).encode() if body is not None else None
    headers = {"Content-Type": "application/json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(API + path, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read() or b"{}")


def make_fixture() -> dict:
    ts = int(time.time() * 1000)
    email = f"qa.ai.chat.{ts}@example.com"
    password = "Str0ng!Passw0rd"
    tokens = api(
        "/api/v1/auth/signup", "POST",
        {"email": email, "username": f"qaichat{ts % 10_000_000}", "display_name": "QA Chat", "password": password},
    )
    token = tokens["access_token"]

    short = api("/api/v1/ai/conversations", "POST", {"assistant_type": "tutor", "title": "QA short thread"}, token)
    sql(
        "insert into ai_messages (conversation_id, role, content) values "
        f"('{short['id']}', 'user', 'Explain the accounting equation in simple words.'), "
        f"('{short['id']}', 'assistant', 'The accounting equation says **Assets = Liabilities + Capital**. "
        "Everything a business owns is paid for either by what it owes or by what the owner put in.');"
    )

    long_conv = api("/api/v1/ai/conversations", "POST", {"assistant_type": "tutor", "title": "QA long thread"}, token)
    long_reply = "\n\n".join([
        "**Step 1 — Read the question.** " + "Start by listing the given figures: assets, liabilities and capital. " * 6,
        "**Step 2 — Pick the formula.** Assets = Liabilities + Capital. Rearrange it to find the missing figure. " * 5,
        "**Step 3 — Show your working.** Write one line for each value so the examiner can follow your method. " * 5,
        "**Step 4 — Check the total.** Both sides of the equation must agree. If they do not, look for a transposed number or a missing entry. " * 5,
        "**Key points**\n- Every transaction keeps the equation balanced.\n- Capital is the owner's claim on the assets.\n- Drawings reduce capital.",
    ])
    rows = []
    for i in range(6):
        rows.append(f"('{long_conv['id']}', 'user', 'Practice question {i + 1}: find the missing capital figure.')")
        rows.append(f"('{long_conv['id']}', 'assistant', '{long_reply.replace(chr(39), chr(39) * 2)}')")
    sql("insert into ai_messages (conversation_id, role, content) values " + ", ".join(rows) + ";")

    empty = api("/api/v1/ai/conversations", "POST", {"assistant_type": "tutor", "title": "QA empty chat"}, token)
    return {"email": email, "password": password, "short": short["id"], "long": long_conv["id"], "empty": empty["id"]}


def launch(p):
    return p.chromium.launch(
        env={
            "LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"],
            "FONTCONFIG_FILE": "/tmp/fonts.conf",
            "FONTCONFIG_PATH": "/etc/fonts",
        },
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


def set_theme(page, theme: str) -> None:
    page.evaluate(f"localStorage.setItem('theme', '{theme}')")


GEOM_JS = r"""
() => {
  const q = (s) => document.querySelector(s);
  const rect = (el) => { if (!el) return null; const b = el.getBoundingClientRect(); return {top:b.top, bottom:b.bottom, left:b.left, right:b.right, width:b.width, height:b.height}; };
  const list = q('[data-testid="ai-message-list"]');
  const input = q('input[aria-label="Message the AI assistant"]');
  const h1 = q('h1');
  const chat = q('section[aria-label="Chat"]');
  const card = chat ? chat.parentElement : null;
  const header = document.querySelector('header');
  const bubbles = list ? Array.from(list.querySelectorAll(':scope > div')) : [];
  const last = bubbles.filter((el) => el.getBoundingClientRect().height > 0).slice(-1)[0];
  const nav = Array.from(document.querySelectorAll('nav')).filter((n) => n.getAttribute('aria-label') === 'Primary navigation' && n.getBoundingClientRect().height > 0).slice(-1)[0];
  return {
    vw: window.innerWidth, vh: window.innerHeight,
    scrollY: window.scrollY,
    docScrollH: document.documentElement.scrollHeight,
    docScrollW: document.documentElement.scrollWidth,
    h1: rect(h1), header: rect(header), card: rect(card), list: rect(list), input: rect(input), last: rect(last),
    nav: rect(nav),
    listScrollH: list ? list.scrollHeight : 0,
    listClientH: list ? list.clientHeight : 0,
    listScrollTop: list ? list.scrollTop : 0,
    listOverflowX: list ? list.scrollWidth - list.clientWidth : 0,
    bubbleOverflowX: bubbles.reduce((m, el) => Math.max(m, el.scrollWidth - el.clientWidth), 0),
  };
}
"""


def check_layout(page, tag: str, context: str, theme: str, mobile: bool, long: bool) -> dict:
    page.wait_for_timeout(350)
    g = page.evaluate(GEOM_JS)
    step(f"{context}/{tag}/{theme}: page does not scroll", g["docScrollH"] <= g["vh"] + 1 and g["scrollY"] == 0, f"docH={g['docScrollH']} vh={g['vh']}")
    step(f"{context}/{tag}/{theme}: no horizontal overflow", g["docScrollW"] <= g["vw"] + 1, f"{g['docScrollW']} vs {g['vw']}")
    step(f"{context}/{tag}/{theme}: title at the top", bool(g["h1"]) and 0 <= g["h1"]["top"] < 140, str(g["h1"]))
    safe_bottom = g["vh"] - (g["nav"]["height"] if g["nav"] else 0)
    step(f"{context}/{tag}/{theme}: reply box visible at the bottom", bool(g["input"]) and g["input"]["bottom"] <= safe_bottom + 1 and g["input"]["top"] > 120,
         f"input={g['input']} safe={safe_bottom}")
    step(f"{context}/{tag}/{theme}: chat card fills the space", bool(g["card"]) and g["card"]["height"] > 260 and g["card"]["bottom"] <= safe_bottom + 1,
         f"card={g['card']}")
    if g["list"] and g["input"]:
        step(f"{context}/{tag}/{theme}: message list sits between title and reply box",
             g["list"]["top"] >= g["h1"]["bottom"] and g["list"]["bottom"] <= g["input"]["top"] + 2 and g["list"]["height"] > 80,
             f"list={g['list']}")
        step(f"{context}/{tag}/{theme}: long replies do not overflow sideways", g["listOverflowX"] <= 1 and g["bubbleOverflowX"] <= 1,
             f"listX={g['listOverflowX']} bubbleX={g['bubbleOverflowX']}")
        if long:
            step(f"{context}/{tag}/{theme}: long thread scrolls inside the list", g["listScrollH"] > g["listClientH"] + 40,
                 f"scrollH={g['listScrollH']} clientH={g['listClientH']}")
            step(f"{context}/{tag}/{theme}: list is scrolled to the newest message",
                 g["listScrollTop"] + g["listClientH"] >= g["listScrollH"] - 8, f"top={g['listScrollTop']}")
            last_fits = (
                bool(g["last"])
                and g["last"]["bottom"] <= g["list"]["bottom"] + 2
                and g["last"]["top"] >= g["list"]["top"] - 2
            ) if (g["last"] and g["last"]["height"] <= g["list"]["height"]) else (
                bool(g["last"])
                and g["last"]["bottom"] <= g["list"]["bottom"] + 2
                and g["last"]["top"] < g["list"]["bottom"]
            )
            step(f"{context}/{tag}/{theme}: newest message end is inside the list", last_fits,
                 f"last={g['last']} list={g['list']}")
            # Scroll up to the first message: list scrolls, page stays put.
            page.evaluate("() => { const l = document.querySelector('[data-testid=\"ai-message-list\"]'); l.scrollTop = 0; }")
            page.wait_for_timeout(150)
            g2 = page.evaluate(GEOM_JS)
            step(f"{context}/{tag}/{theme}: scrolling the list up keeps the page still",
                 g2["listScrollTop"] == 0 and g2["scrollY"] == 0 and g2["input"]["bottom"] <= safe_bottom + 1,
                 f"top={g2['listScrollTop']} scrollY={g2['scrollY']}")
            page.evaluate("() => { const l = document.querySelector('[data-testid=\"ai-message-list\"]'); l.scrollTop = l.scrollHeight; }")
            page.wait_for_timeout(150)
        else:
            step(f"{context}/{tag}/{theme}: short thread needs no scrolling", g["listScrollH"] <= g["listClientH"] + 2,
                 f"scrollH={g['listScrollH']} clientH={g['listClientH']}")
    return g


def shot(page, name: str) -> None:
    path = os.path.join(SHOTS, name)
    page.screenshot(path=path)
    shot_names.append(name)


def open_chat(page, conv_id: str, title: str) -> None:
    page.get_by_role("button", name=title).first.click()
    page.wait_for_load_state("networkidle")
    page.wait_for_selector('[data-testid="ai-message-list"]', timeout=15000)
    page.wait_for_timeout(400)


def main() -> None:
    fx = make_fixture()
    try:
        with sync_playwright() as p:
            browser = launch(p)
            for theme in THEMES:
                context = browser.new_context(viewport={"width": 1440, "height": 900})
                page = context.new_page()
                errors: list[str] = []
                page.on("pageerror", lambda e: errors.append(str(e)[:200]))
                page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" else None)
                goto = lambda path: page.goto(BASE + path, wait_until="networkidle")
                page.goto(BASE + "/login", wait_until="domcontentloaded")
                page.evaluate(f"localStorage.setItem('theme', '{theme}')")
                login(page, fx["email"], fx["password"])
                goto("/ai")
                page.wait_for_timeout(500)

                # Empty state (no active conversation).
                step(f"empty/{theme}: starter list shown", page.locator("text=What are you studying?").count() == 1)
                g = page.evaluate(GEOM_JS)
                step(f"empty/{theme}: reply area visible at bottom", bool(g["input"]) and g["input"]["bottom"] <= g["vh"] - (g["nav"]["height"] if g["nav"] else 0) + 1, str(g["input"]))
                step(f"empty/{theme}: page does not scroll", g["docScrollH"] <= g["vh"] + 1, f"{g['docScrollH']} vs {g['vh']}")
                shot(page, f"ai_chat_{theme}_empty_desktop.png")

                for vp_name, w, h in VIEWPORTS:
                    page.set_viewport_size({"width": w, "height": h})
                    goto("/ai")
                    page.wait_for_timeout(400)
                    mobile = vp_name == "mobile"
                    if mobile:
                        # Menu drawer opens and closes.
                        page.get_by_role("button", name="Open menu").click()
                        page.wait_for_timeout(250)
                        dialog = page.locator('[role="dialog"][aria-label="All sections"]')
                        step(f"{vp_name}/{theme}: menu drawer opens", dialog.is_visible())
                        page.get_by_role("button", name="Close menu").click()
                        page.wait_for_timeout(200)
                        page.get_by_role("button", name="Chats").click()
                        page.wait_for_timeout(250)
                        step(f"{vp_name}/{theme}: chats drawer opens", page.locator('[role="dialog"][aria-label="Your chats"]').is_visible())
                        shot(page, f"ai_chat_{theme}_{vp_name}_chats_drawer.png")
                        page.get_by_role("button", name="Close chats").click()
                        page.wait_for_timeout(200)

                    # Open the short thread from the list / drawer.
                    if mobile:
                        page.get_by_role("button", name="Chats").click()
                        page.wait_for_selector('[role="dialog"][aria-label="Your chats"]', timeout=5000)
                        page.wait_for_timeout(300)
                    page.get_by_role("button", name="QA short thread", exact=True).click()
                    page.wait_for_selector('[data-testid="ai-message-list"]', timeout=15000)
                    page.wait_for_timeout(450)
                    check_layout(page, vp_name, "short", theme, mobile, long=False)
                    shot(page, f"ai_chat_{theme}_{vp_name}_short.png")

                    # Long thread.
                    if mobile:
                        page.get_by_role("button", name="Chats").click()
                        page.wait_for_selector('[role="dialog"][aria-label="Your chats"]', timeout=5000)
                        page.wait_for_timeout(300)
                    page.get_by_role("button", name="QA long thread", exact=True).click()
                    page.wait_for_selector('[data-testid="ai-message-list"]', timeout=15000)
                    page.wait_for_timeout(500)
                    check_layout(page, vp_name, "long", theme, mobile, long=True)
                    shot(page, f"ai_chat_{theme}_{vp_name}_long.png")

                    # Empty conversation.
                    if mobile:
                        page.get_by_role("button", name="Chats").click()
                        page.wait_for_selector('[role="dialog"][aria-label="Your chats"]', timeout=5000)
                        page.wait_for_timeout(300)
                    page.get_by_role("button", name="QA empty chat", exact=True).click()
                    page.wait_for_timeout(600)
                    g = page.evaluate(GEOM_JS)
                    safe = g["vh"] - (g["nav"]["height"] if g["nav"] else 0)
                    step(f"{vp_name}/{theme}: empty conversation keeps reply box visible",
                         bool(g["input"]) and g["input"]["bottom"] <= safe + 1 and g["docScrollH"] <= g["vh"] + 1,
                         f"input={g['input']} docH={g['docScrollH']}")
                    shot(page, f"ai_chat_{theme}_{vp_name}_empty_chat.png")

                    # Type into the reply box: nothing overlaps it.
                    page.fill('input[aria-label="Message the AI assistant"]', "Explain one step in simple words.")
                    page.wait_for_timeout(150)
                    g = page.evaluate(GEOM_JS)
                    safe = g["vh"] - (g["nav"]["height"] if g["nav"] else 0)
                    step(f"{vp_name}/{theme}: typing keeps the reply box in place",
                         g["input"]["bottom"] <= safe + 1 and g["docScrollH"] <= g["vh"] + 1)
                    page.fill('input[aria-label="Message the AI assistant"]', "")

                    if vp_name == "desktop":
                        # Sidebar open and collapsed.
                        goto("/ai")
                        page.wait_for_timeout(400)
                        open_chat(page, fx["long"], "QA long thread")
                        check_layout(page, "sidebar-open", "long", theme, False, long=True)
                        page.get_by_role("button", name="Collapse sidebar").click()
                        page.wait_for_timeout(450)
                        check_layout(page, "sidebar-collapsed", "long", theme, False, long=True)
                        shot(page, f"ai_chat_{theme}_desktop_sidebar_collapsed.png")
                        page.get_by_role("button", name="Expand sidebar").click()
                        page.wait_for_timeout(450)
                        check_layout(page, "sidebar-expanded", "long", theme, False, long=True)

                step(f"{theme}: no console or page errors", not errors, "; ".join(errors[:3]))
                context.close()
            browser.close()
    finally:
        sql(f"delete from users where email = '{fx['email']}';")

    passed = sum(1 for r in results if r["ok"])
    with open(OUT, "w") as f:
        json.dump({"passed": passed, "total": len(results), "results": results, "shots": shot_names}, f, indent=1)
    print(f"\n{passed}/{len(results)} passed")


if __name__ == "__main__":
    main()
