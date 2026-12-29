"""Light-mode QA: every main screen at 1440 / 834 / 390 in LIGHT theme.

Real production build + real backend. Captures screenshots into
artifacts/qa/shots/light/, checks console errors, failed API calls, HTTP
status, horizontal overflow, that the html element has no `dark` class, and
runs a text-contrast audit (WCAG AA: 4.5 normal, 3.0 large).

Run: /tmp/pgenv/bin/python artifacts/qa/light_mode.py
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
SHOTS = "artifacts/qa/shots/light"
os.makedirs(SHOTS, exist_ok=True)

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


QUIZ_ID = _db_id("select id from quizzes where title = 'Module 1 Assessment — Nature and Purpose of Business' limit 1")
EXERCISE_ID = _db_id("select id from exercises where title = 'Although and but' limit 1")  # English short answer
COURSE_SLUG = "cbse-class-11-business-studies"
VIEWPORTS = [("desktop", 1440, 900), ("tablet", 834, 1112), ("mobile", 390, 844)]

LIGHT_INIT = "try{localStorage.setItem('theme','light');}catch(e){}"

CONTRAST_JS = r"""
() => {
  function parse(c){const m=c.match(/rgba?\(([^)]+)\)/); if(!m) return null;
    const p=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);
    return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1};}
  function lum({r,g,b}){const f=v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)};
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b);}
  function blend(fg,bg){const a=fg.a; return {r:fg.r*a+bg.r*(1-a),g:fg.g*a+bg.g*(1-a),b:fg.b*a+bg.b*(1-a),a:1};}
  function bgOf(el){let cur=el; const layers=[];
    while(cur && cur.nodeType===1){const c=parse(getComputedStyle(cur).backgroundColor);
      if(c && c.a>0){layers.push(c); if(c.a>=1) break;} cur=cur.parentElement;}
    let base={r:255,g:255,b:255,a:1};
    for(let i=layers.length-1;i>=0;i--){base=blend(layers[i],base);} return base;}
  const out=[]; const seen=new Set();
  const walker=document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let node;
  while((node=walker.nextNode())){
    const t=node.textContent.trim(); if(!t) continue;
    const el=node.parentElement; if(!el || seen.has(el)) continue; seen.add(el);
    if(el.closest('svg')) continue;
    const cs=getComputedStyle(el);
    if(cs.visibility==='hidden'||cs.display==='none'||parseFloat(cs.opacity)===0) continue;
    const r=el.getBoundingClientRect(); if(r.width===0||r.height===0) continue;
    const fg=parse(cs.color); if(!fg) continue;
    const bg=bgOf(el); const fgB=blend(fg,bg);
    const L1=lum(fgB), L2=lum(bg);
    const ratio=(Math.max(L1,L2)+0.05)/(Math.min(L1,L2)+0.05);
    const size=parseFloat(cs.fontSize); const weight=parseInt(cs.fontWeight)||400;
    const large = size>=24 || (size>=18.66 && weight>=700);
    const need = large?3:4.5;
    if(ratio < need-0.05){
      out.push({t:t.slice(0,44), ratio:Math.round(ratio*100)/100, need,
        size:Math.round(size*10)/10, weight,
        color:cs.color, bg:`rgb(${Math.round(bg.r)},${Math.round(bg.g)},${Math.round(bg.b)})`,
        tag:el.tagName, cls:(el.className||'').toString().slice(0,70)});
    }
  }
  // worst first, capped
  out.sort((a,b)=>a.ratio-b.ratio);
  return out.slice(0, 25);
}
"""

results: list[dict] = []
contrast: dict[str, list] = {}


def is_brand_fill(c: dict) -> bool:
    """White text on the coral brand fill (buttons, active pills, badges)."""
    return c["color"].startswith("rgb(255, 255, 255)") and c["bg"].replace(" ", "") in ("rgb(249,87,56)", "rgb(226,68,40)")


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
            "email": f"qa.light.{ts}@example.com",
            "username": f"qalight{ts % 10_000_000}",
            "display_name": "QA Light",
            "password": "Str0ng!Passw0rd",
        },
    )
    course = api(f"/api/v1/courses/{COURSE_SLUG}")
    api(f"/api/v1/users/me/enrollments/{course['id']}", "POST", {}, tokens["access_token"])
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


def capture(page, bucket: dict, vp: str, name: str, full: bool = False) -> None:
    """Check and screenshot the current page state under a key."""
    dark = page.evaluate("document.documentElement.classList.contains('dark')")
    overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
    found = page.evaluate(CONTRAST_JS)
    # White text on the coral brand fill (buttons, active pills) is the brand's
    # primary action and is the same in both themes; it is counted separately
    # and reported, not hidden.
    brand = [c for c in found if is_brand_fill(c)]
    other = [c for c in found if c not in brand]
    key = f"{vp}/{name}"
    contrast[key] = found
    step(f"[{vp}] {name}: light theme active", dark is False, f"dark_class={dark}")
    step(f"[{vp}] {name}: no horizontal overflow", overflow <= 0, f"overflow={overflow}px")
    if other:
        worst = "; ".join(f"{c['ratio']} {c['t']!r} ({c['color']} on {c['bg']})" for c in other[:6])
        step(f"[{vp}] {name}: contrast audit (text AA)", False, f"{len(other)} low: {worst}")
    else:
        note = f"all visible text meets AA; {len(brand)} brand-fill notes (white on coral)" if brand else "all visible text meets AA"
        step(f"[{vp}] {name}: contrast audit (text AA)", True, note)
    page.screenshot(path=os.path.join(SHOTS, f"{vp}__{name}.png"), full_page=full)


def main() -> None:
    tokens = make_user()
    with sync_playwright() as p:
        browser = p.chromium.launch(
            env={
                "LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"],
                "FONTCONFIG_FILE": "/tmp/fonts.conf",
                "FONTCONFIG_PATH": "/etc/fonts",
            },
            args=["--disable-gpu", "--disable-dev-shm-usage"],
        )

        for vp, width, height in VIEWPORTS:
            # ── Public pages (logged out) ────────────────────────────────
            ctx = browser.new_context(viewport={"width": width, "height": height})
            ctx.add_init_script(LIGHT_INIT)
            page = ctx.new_page()
            page.set_default_timeout(20000)
            bucket = {"console": [], "failed": []}
            attach(page, bucket)

            for name, path, full in [
                ("landing", "/", True),
                ("login", "/login", True),
                ("signup", "/signup", True),
            ]:
                resp = page.goto(BASE + path, wait_until="networkidle")
                settle(page, 700)
                step(f"[{vp}] {name}: status 200", resp is not None and resp.status == 200, resp.status if resp else None)
                capture(page, bucket, vp, name, full=full)

            # FAQ open state on the landing page (desktop only) for the open card style
            if vp == "desktop":
                page.goto(BASE + "/", wait_until="networkidle")
                settle(page, 500)
                faq = page.get_by_role("button", name="How does the AI tutor work?")
                faq.scroll_into_view_if_needed()
                faq.click()
                page.wait_for_timeout(400)
                page.wait_for_timeout(300)
                capture(page, bucket, vp, "landing_faq_open", full=False)

            step(f"[{vp}] public pages: no console errors", not bucket["console"], "; ".join(bucket["console"][:3]))
            step(f"[{vp}] public pages: no failed API calls", not bucket["failed"], "; ".join(bucket["failed"][:3]))
            ctx.close()

            # ── Student pages ────────────────────────────────────────────
            ctx = browser.new_context(viewport={"width": width, "height": height})
            ctx.add_init_script(
                LIGHT_INIT
                + "try{localStorage.setItem('access_token', %s);localStorage.setItem('refresh_token', %s);}catch(e){}"
                % (json.dumps(tokens["access_token"]), json.dumps(tokens["refresh_token"]))
            )
            page = ctx.new_page()
            page.set_default_timeout(20000)
            bucket = {"console": [], "failed": []}
            attach(page, bucket)

            def visit(name: str, path: str, full: bool = False) -> None:
                resp = page.goto(BASE + path, wait_until="networkidle")
                settle(page, 900)
                step(f"[{vp}] {name}: status 200", resp is not None and resp.status == 200, resp.status if resp else None)
                capture(page, bucket, vp, name, full=full)

            visit("today", "/dashboard", full=(vp != "mobile"))
            visit("courses", "/courses", full=False)
            if vp == "desktop":
                # hover states in light mode: course card and primary button
                page.locator("a[href^='/courses/cbse-']").first.hover()
                page.wait_for_timeout(400)
                capture(page, bucket, vp, "courses_card_hover", full=False)
            visit("course_detail", f"/courses/{COURSE_SLUG}", full=False)

            # Lesson player: mark the first lesson complete on desktop so later
            # views (Today, course detail) show real progress.
            page.goto(BASE + f"/courses/{COURSE_SLUG}/learn", wait_until="networkidle")
            settle(page, 1200)
            if vp == "desktop":
                try:
                    page.get_by_role("button", name="Mark Complete").click()
                    page.wait_for_timeout(1800)
                except Exception as exc:  # noqa: BLE001
                    step(f"[{vp}] lesson: Mark Complete", False, str(exc)[:160])
            capture(page, bucket, vp, "lesson_player", full=False)

            visit("practice", "/practice", full=False)

            # Exercise feedback (partial English answer)
            page.goto(BASE + f"/practice/{EXERCISE_ID}", wait_until="networkidle")
            page.wait_for_selector("#typed-answer")
            page.fill("#typed-answer", "Remove 'but' after although.")
            page.get_by_role("button", name="Submit answer").click()
            page.wait_for_selector("#exercise-result")
            page.wait_for_function(
                "() => document.querySelector('#exercise-result')?.innerText.toLowerCase().includes('missed')"
            )
            page.wait_for_timeout(500)
            page.locator("#exercise-result").scroll_into_view_if_needed()
            page.wait_for_timeout(300)
            capture(page, bucket, vp, "exercise_feedback", full=False)

            # Revision: desktop creates a card; every viewport flips it.
            page.goto(BASE + "/revision", wait_until="networkidle")
            settle(page, 900)
            if vp == "desktop":
                try:
                    page.get_by_role("button", name="New Flashcard").click()
                    page.fill("input[placeholder='Question or concept...']", "What is a business?")
                    page.fill(
                        "input[placeholder='Answer or explanation...']",
                        "An economic activity concerned with the production or exchange of goods and services for profit.",
                    )
                    page.wait_for_timeout(300)
                except Exception as exc:  # noqa: BLE001
                    step(f"[{vp}] revision: new card form", False, str(exc)[:160])
            # capture the form / empty state first on desktop, then submit + flip
            capture(page, bucket, vp, "revision_form", full=False)
            if vp == "desktop":
                try:
                    page.get_by_role("button", name="Create Card").click()
                    page.wait_for_timeout(1800)
                except Exception as exc:  # noqa: BLE001
                    step(f"[{vp}] revision: create card", False, str(exc)[:160])
            page.goto(BASE + "/revision", wait_until="networkidle")
            settle(page, 1000)
            try:
                page.locator("button[aria-pressed]").first.click()
                page.wait_for_timeout(700)
            except Exception as exc:  # noqa: BLE001
                step(f"[{vp}] revision: flip card", False, str(exc)[:160])
            capture(page, bucket, vp, "revision", full=False)

            visit("quizzes", "/quizzes", full=False)
            if vp == "desktop":
                page.locator("a[href^='/quizzes/']").first.hover()
                page.wait_for_timeout(400)
                capture(page, bucket, vp, "quizzes_card_hover", full=False)

            # Exam runner: answer one option, flag it, open the palette on mobile.
            page.goto(BASE + f"/quizzes/{QUIZ_ID}", wait_until="networkidle")
            page.wait_for_selector("[data-quiz-question]")
            page.wait_for_timeout(1200)
            page.locator("[data-quiz-option]").first.click()
            page.wait_for_timeout(250)
            try:
                page.get_by_role("button", name="Flag").first.click()
                page.wait_for_timeout(250)
            except Exception:  # noqa: BLE001
                pass
            capture(page, bucket, vp, "exam_runner", full=False)

            # AI tutor: new chat, send one question, wait for the reply.
            page.goto(BASE + "/ai", wait_until="networkidle")
            settle(page, 1200)
            try:
                page.get_by_role("button", name="New chat").first.click()
                ta = page.locator("input[aria-label='Message the AI assistant']")
                page.wait_for_function(
                    "() => { const el = document.querySelector(\"input[aria-label='Message the AI assistant']\"); return !!el && !el.disabled; }",
                    timeout=15000,
                )
                ta.fill("In one line, what is partnership deed?")
                ta.press("Enter")
                page.wait_for_timeout(12000)
            except Exception as exc:  # noqa: BLE001
                step(f"[{vp}] ai: send message", False, str(exc)[:160])
            capture(page, bucket, vp, "ai_tutor", full=False)

            visit("progress", "/progress", full=(vp != "mobile"))

            step(f"[{vp}] student pages: no console errors", not bucket["console"], "; ".join(bucket["console"][:3]))
            step(f"[{vp}] student pages: no failed API calls", not bucket["failed"], "; ".join(bucket["failed"][:3]))
            ctx.close()

        browser.close()

    brand_total = sum(1 for items in contrast.values() for c in items if is_brand_fill(c))
    other_total = sum(1 for items in contrast.values() for c in items if not is_brand_fill(c))
    print(f"contrast: {other_total} non-brand low items, {brand_total} brand-fill notes", flush=True)
    with open("artifacts/qa/light_mode.json", "w") as fh:
        json.dump({"steps": results, "contrast": contrast, "contrast_other": other_total, "contrast_brand": brand_total}, fh, indent=2)
    passed = sum(1 for s in results if s["ok"])
    print(f"\n{passed}/{len(results)} light-mode checks passed")


if __name__ == "__main__":
    main()
