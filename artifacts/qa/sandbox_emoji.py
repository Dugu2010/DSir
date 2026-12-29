"""Browser QA for the lesson code sandbox: controls work and emoji render.

Checks 1440x900 dark and light, and 390x844 dark:
- the inline sandbox in a Computer Science lesson becomes ready,
- typing code with an emoji and pressing Run shows it in the output,
- the output font stack falls back to emoji fonts,
- the Reset button restores the starting code,
- the page shows no console errors.

Run: /tmp/pgenv/bin/python artifacts/qa/sandbox_emoji.py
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
SHOTS = "artifacts/qa/shots/sandbox"
os.makedirs(SHOTS, exist_ok=True)
OUT = "artifacts/qa/sandbox_emoji.json"
LESSON = "/courses/cbse-class-11-computer-science/learn?lesson=python-syntax-datatypes-operators"
CODE = 'print("Hello 🙂 from Python")'

results: list[dict] = []
shot_names: list[str] = []


def step(name: str, ok: bool, detail: str = "") -> None:
    results.append({"step": name, "ok": bool(ok), "detail": str(detail)[:400]})
    print(("PASS " if ok else "FAIL ") + name + " :: " + str(detail)[:220], flush=True)


def sql(query: str) -> None:
    subprocess.run(
        [PSQL, "-h", "127.0.0.1", "-p", "55432", "-U", "postgres", "-d", "dsir", "-At", "-v", "ON_ERROR_STOP=1", "-c", query],
        capture_output=True, text=True, check=True,
    )


def api(path: str, method: str = "GET", body: dict | None = None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(API + path, data=data, headers={"Content-Type": "application/json"}, method=method)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read() or b"{}")


def make_fixture() -> dict:
    ts = int(time.time() * 1000)
    email = f"qa.sandbox.{ts}@example.com"
    password = "Str0ng!Passw0rd"
    api("/api/v1/auth/signup", "POST", {"email": email, "username": f"qasandbox{ts % 10_000_000}", "display_name": "QA Sandbox", "password": password})
    return {"email": email, "password": password}


def main() -> None:
    fx = make_fixture()
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(
                env={"LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"], "FONTCONFIG_FILE": "/tmp/fonts.conf", "FONTCONFIG_PATH": "/etc/fonts"},
                args=["--disable-gpu", "--disable-dev-shm-usage"],
            )
            for theme, vp_name, w, h in (("dark", "desktop", 1440, 900), ("light", "desktop", 1440, 900), ("dark", "mobile", 390, 844)):
                context = browser.new_context(viewport={"width": w, "height": h})
                page = context.new_page()
                errors: list[str] = []
                page.on("pageerror", lambda e: errors.append(str(e)[:200]))
                page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" and "favicon" not in m.text.lower() else None)
                page.goto(BASE + "/login", wait_until="domcontentloaded")
                page.evaluate(f"localStorage.setItem('theme', '{theme}')")
                page.goto(BASE + "/login", wait_until="networkidle")
                page.wait_for_selector("input[type=email]", timeout=20000)
                page.fill("input[type=email]", fx["email"])
                page.fill("input[type=password]", fx["password"])
                page.click("button[type=submit]")
                page.wait_for_url("**/dashboard**", timeout=30000)

                page.goto(BASE + LESSON, wait_until="networkidle")
                page.wait_for_timeout(900)
                page.get_by_role("button", name="Read the whole lesson").click()
                page.wait_for_selector("textarea[aria-label='Code editor']", timeout=15000)
                page.wait_for_function(
                    "() => { const b = document.querySelector(\"button[aria-label='Run code']\"); return b && !b.disabled; }",
                    timeout=60000,
                )
                tag = f"sandbox/{theme}/{vp_name}"
                step(f"{tag}: inline sandbox is ready", page.locator("button[aria-label='Run code']").count() == 1)
                ta = page.locator("textarea[aria-label='Code editor']").first
                initial = ta.input_value()
                ta.scroll_into_view_if_needed()
                ta.fill(CODE)
                page.locator("button[aria-label='Run code']").first.click()
                out = page.locator("[aria-label='Program output']").first
                page.wait_for_function(
                    """() => { const o = document.querySelector("[aria-label='Program output'] pre"); return o && o.innerText.includes('Hello'); }""",
                    timeout=60000,
                )
                output = out.inner_text()
                step(f"{tag}: Run shows the code output with the emoji", "Hello 🙂 from Python" in output, output[:80])
                font = out.locator("pre").evaluate("el => getComputedStyle(el).fontFamily")
                step(f"{tag}: output font stack falls back to emoji fonts", "Noto Color Emoji" in font and "Segoe UI Emoji" in font, font)
                step(f"{tag}: no horizontal overflow", page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1"))
                out.scroll_into_view_if_needed()
                page.wait_for_timeout(250)
                shot_path = f"sandbox_{theme}_{vp_name}_emoji.png"
                out.screenshot(path=os.path.join(SHOTS, shot_path))
                shot_names.append(shot_path)
                page.screenshot(path=os.path.join(SHOTS, f"sandbox_{theme}_{vp_name}_page.png"))
                shot_names.append(f"sandbox_{theme}_{vp_name}_page.png")

                # Reset works (the control is clickable through the lesson wrapper).
                page.locator("button[title='Reset']").first.click()
                page.wait_for_timeout(300)
                step(f"{tag}: Reset restores the starting code", ta.input_value() == initial and ta.input_value() != CODE, ta.input_value()[:60])
                step(f"{tag}: no console or page errors", not errors, "; ".join(errors[:3]))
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
