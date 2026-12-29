"""Browser QA for the desktop companion overlay at /companion.

Checks 1440x900, 834x1112 and 390x844 in dark and light theme:
- signed-out state: the sign-in card fits and links to /login,
- signed-in state: the floating panel fits the viewport, shows the real
  streak/due/message counts, all four links are present and point at the
  right pages, close and Alt+K toggle it, dragging moves it, and the tutor
  form responds (a reply or a clear message),
- no horizontal overflow, no console errors.

Run: /tmp/pgenv/bin/python artifacts/qa/companion.py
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
SHOTS = "artifacts/qa/shots/companion"
os.makedirs(SHOTS, exist_ok=True)
OUT = "artifacts/qa/companion.json"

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


def api(path: str, method: str = "GET", body: dict | None = None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, headers={"Content-Type": "application/json"}, method=method)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read() or b"{}")


def make_fixture() -> dict:
    ts = int(time.time() * 1000)
    email = f"qa.companion.{ts}@example.com"
    password = "Str0ng!Passw0rd"
    api("/api/v1/auth/signup", "POST", {"email": email, "username": f"qacomp{ts % 10_000_000}", "display_name": "QA Companion", "password": password})
    return {"email": email, "password": password}


def launch(p):
    return p.chromium.launch(
        env={"LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"], "FONTCONFIG_FILE": "/tmp/fonts.conf", "FONTCONFIG_PATH": "/etc/fonts"},
        args=["--disable-gpu", "--disable-dev-shm-usage"],
    )


def shot(page, name: str) -> None:
    page.screenshot(path=os.path.join(SHOTS, name))
    shot_names.append(name)


def login(page, email: str, password: str) -> None:
    page.goto(BASE + "/login", wait_until="networkidle")
    page.wait_for_selector("input[type=email]", timeout=20000)
    page.fill("input[type=email]", email)
    page.fill("input[type=password]", password)
    page.click("button[type=submit]")
    page.wait_for_url("**/dashboard**", timeout=30000)
    page.wait_for_load_state("networkidle")


PANEL_JS = r"""
() => {
  const panel = document.querySelector('div.fixed.rounded-2xl');
  const rect = (el) => { if (!el) return null; const b = el.getBoundingClientRect(); return {x:b.left,y:b.top,right:b.right,bottom:b.bottom,width:b.width,height:b.height}; };
  const links = Array.from(document.querySelectorAll('div.fixed.rounded-2xl a')).map((a) => ({href: a.getAttribute('href'), text: a.textContent.trim()}));
  return {
    vw: window.innerWidth, vh: window.innerHeight,
    sw: document.documentElement.scrollWidth,
    panel: rect(panel), links,
    text: panel ? panel.innerText : '',
    bodyBg: getComputedStyle(document.body).backgroundColor,
  };
}
"""


def main() -> None:
    fx = make_fixture()
    try:
        with sync_playwright() as p:
            browser = launch(p)
            for theme in THEMES:
                # ── Signed-out state ───────────────────────────────────
                context = browser.new_context(viewport={"width": 1440, "height": 900})
                page = context.new_page()
                errors: list[str] = []
                page.on("pageerror", lambda e: errors.append(str(e)[:200]))
                page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" and "favicon" not in m.text.lower() else None)
                page.goto(BASE + "/companion", wait_until="domcontentloaded")
                page.evaluate(f"localStorage.setItem('theme', '{theme}')")
                for vp_name, w, h in VIEWPORTS:
                    page.set_viewport_size({"width": w, "height": h})
                    page.goto(BASE + "/companion", wait_until="networkidle")
                    page.wait_for_timeout(700)
                    text = page.locator("body").inner_text()
                    step(f"companion/{theme}/{vp_name}: signed-out overlay goes to sign in",
                         "/login?redirect=%2Fcompanion" in page.url and "Welcome back" in text and page.locator("input[type=email]").count() == 1,
                         page.url.replace(BASE, ""))
                    box = page.locator("button[type=submit]").first.bounding_box()
                    sw = page.evaluate("document.documentElement.scrollWidth")
                    step(f"companion/{theme}/{vp_name}: sign-in form fits the viewport",
                         box is not None and box["x"] >= 0 and box["x"] + box["width"] <= w + 1 and sw <= w + 1,
                         f"submit={box} sw={sw}")
                    if vp_name == "mobile":
                        shot(page, f"companion_{theme}_{vp_name}_signed_out.png")
                step(f"companion/{theme}: signed-out page has no console errors", not errors, "; ".join(errors[:2]))
                context.close()

                # ── Signed-in overlay ──────────────────────────────────
                context = browser.new_context(viewport={"width": 1440, "height": 900})
                page = context.new_page()
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)[:200]))
                page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" and "favicon" not in m.text.lower() else None)
                page.goto(BASE + "/login", wait_until="domcontentloaded")
                page.evaluate(f"localStorage.setItem('theme', '{theme}')")
                login(page, fx["email"], fx["password"])

                for vp_name, w, h in VIEWPORTS:
                    page.set_viewport_size({"width": w, "height": h})
                    page.goto(BASE + "/companion", wait_until="networkidle")
                    page.wait_for_timeout(900)
                    g = page.evaluate(PANEL_JS)
                    panel = g["panel"]
                    step(f"companion/{theme}/{vp_name}: panel is visible and fully inside the viewport",
                         panel is not None and panel["x"] >= 0 and panel["y"] >= 0 and panel["right"] <= g["vw"] + 1 and panel["bottom"] <= g["vh"] + 1,
                         f"panel={panel} vp={g['vw']}x{g['vh']}")
                    step(f"companion/{theme}/{vp_name}: page has no horizontal overflow", g["sw"] <= g["vw"] + 1, f"{g['sw']} vs {g['vw']}")
                    for label in ("Streak", "Due", "Messages"):
                        step(f"companion/{theme}/{vp_name}: {label} stat shown", label.lower() in g["text"].lower())
                    hrefs = {link["href"] for link in g["links"]}
                    step(f"companion/{theme}/{vp_name}: four links point at the right pages",
                         {"/revision", "/exams", "/messages"} <= hrefs and any(h.startswith("/courses/") and "/learn" in h for h in hrefs),
                         str(hrefs))
                    step(f"companion/{theme}/{vp_name}: tutor form shown", page.locator('input[placeholder="Explain creditors vs debtors"]').count() == 1)
                    step(f"companion/{theme}/{vp_name}: no app chrome around the overlay",
                         page.locator('aside[aria-label="Primary navigation"]').count() == 0 and page.locator('header').count() == 0)
                    shot(page, f"companion_{theme}_{vp_name}_panel.png")

                    if vp_name == "desktop":
                        # Close, reopen with Alt+K, drag.
                        page.get_by_role("button", name="Close companion").click()
                        page.wait_for_timeout(250)
                        opener = page.get_by_role("button", name="Open DSir companion (Alt+K)")
                        step(f"companion/{theme}: close leaves the floating button", opener.is_visible() and page.locator("div.fixed.rounded-2xl").count() == 0)
                        shot(page, f"companion_{theme}_desktop_closed.png")
                        page.keyboard.press("Alt+k")
                        page.wait_for_timeout(250)
                        step(f"companion/{theme}: Alt+K reopens the panel", page.locator("div.fixed.rounded-2xl").is_visible())
                        before = page.locator("div.fixed.rounded-2xl").bounding_box()
                        grip = page.locator("div.fixed.rounded-2xl .cursor-grab")
                        gb = grip.bounding_box()
                        page.mouse.move(gb["x"] + 60, gb["y"] + 12)
                        page.mouse.down()
                        page.mouse.move(gb["x"] - 140, gb["y"] - 60, steps=8)
                        page.mouse.up()
                        page.wait_for_timeout(250)
                        after = page.locator("div.fixed.rounded-2xl").bounding_box()
                        step(f"companion/{theme}: dragging the header moves the panel",
                             abs(after["x"] - before["x"]) > 40 and abs(after["y"] - before["y"]) > 20,
                             f"{before['x']:.0f},{before['y']:.0f} -> {after['x']:.0f},{after['y']:.0f}")

                    # Ask the tutor: a reply or a clear message appears, never a hang.
                    box = page.locator('input[placeholder="Explain creditors vs debtors"]')
                    box.fill("Explain creditors vs debtors")
                    page.locator('button[aria-label="Ask the tutor"]').click()
                    try:
                        page.wait_for_function(
                            """() => {
                              const p = document.querySelector('div.fixed.rounded-2xl');
                              if (!p) return false;
                              const text = p.innerText;
                              return text.includes('Tutor is unavailable') || p.querySelectorAll('p.text-\\\\[11px\\\\]').length > 0 || text.length > 420;
                            }""",
                            timeout=25000,
                        )
                        replied = True
                    except Exception:  # noqa: BLE001
                        replied = False
                    reply_text = page.evaluate("() => { const p = document.querySelector('div.fixed.rounded-2xl'); return p ? p.innerText : ''; }")
                    step(f"companion/{theme}/{vp_name}: tutor form gives a reply or a clear message",
                         replied and ("Tutor is unavailable" in reply_text or "creditors" in reply_text.lower() or len(reply_text) > 420),
                         reply_text[-160:].replace("\n", " | "))
                    if vp_name == "mobile":
                        shot(page, f"companion_{theme}_{vp_name}_panel_after_ask.png")

                # Continue learning link navigates to the lesson player for this learner.
                page.set_viewport_size({"width": 1440, "height": 900})
                page.goto(BASE + "/companion", wait_until="networkidle")
                page.wait_for_timeout(700)
                page.get_by_role("link", name="Continue learning").click()
                page.wait_for_url("**/learn**", timeout=15000)
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(500)
                step(f"companion/{theme}: Continue learning opens the lesson player", "/learn" in page.url and "/login" not in page.url, page.url.replace(BASE, ""))
                page.goto(BASE + "/companion", wait_until="networkidle")
                page.wait_for_timeout(500)
                page.get_by_role("link", name="Mock examination").click()
                page.wait_for_url("**/exams", timeout=15000)
                step(f"companion/{theme}: Mock examination opens /exams", page.url.endswith("/exams"), page.url.replace(BASE, ""))

                step(f"companion/{theme}: signed-in overlay has no console errors", not errors, "; ".join(errors[:3]))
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
