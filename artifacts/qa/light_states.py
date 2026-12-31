"""Light-mode hover and keyboard-focus states for the main interactive elements.

Real mouse hover (Playwright `hover`) and real focus (`element.focus()` after a
keyboard event so `:focus-visible` matches). For each target it checks:
  - hover changes something visible (background, border, ring, colour, underline),
  - text stays readable in the hover state (WCAG AA; white on the coral brand
    fill is counted separately, as in light_mode.py),
  - the focus indicator is at least 2 px and has >= 3:1 contrast against what
    sits next to it (WCAG non-text contrast).
Clipped screenshots of the main states go to artifacts/qa/shots/light/.

Run: /tmp/pgenv/bin/python artifacts/qa/light_states.py
"""
from __future__ import annotations

import json
import os
import re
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
EXERCISE_ID = _db_id("select id from exercises where title = 'Although and but' limit 1")
COURSE = "cbse-class-11-business-studies"
TAG = "[data-qa-target='1']"

STYLE_JS = r"""
(sel) => {
  const el = document.querySelector(sel);
  if (!el) return null;
  const cs = getComputedStyle(el);
  function parse(c){const m=c.match(/rgba?\(([^)]+)\)/); if(!m) return null;
    const p=m[1].split(/[ ,\/]+/).filter(Boolean).map(Number);
    return {r:p[0],g:p[1],b:p[2],a:p.length>3?p[3]:1};}
  function blend(fg,bg){const a=fg.a; return {r:fg.r*a+bg.r*(1-a),g:fg.g*a+bg.g*(1-a),b:fg.b*a+bg.b*(1-a),a:1};}
  function bgOf(el){let cur=el; const layers=[];
    while(cur && cur.nodeType===1){const c=parse(getComputedStyle(cur).backgroundColor);
      if(c && c.a>0){layers.push(c); if(c.a>=1) break;} cur=cur.parentElement;}
    let base={r:255,g:255,b:255,a:1};
    for(let i=layers.length-1;i>=0;i--) base=blend(layers[i],base); return base;}
  const bg = bgOf(el);
  const pbg = el.parentElement ? bgOf(el.parentElement) : bg;
  let fv = null;
  try { fv = el.matches(':focus-visible'); } catch (e) {}
  return {
    color: cs.color, bg: `rgb(${bg.r}, ${bg.g}, ${bg.b})`,
    parentBg: `rgb(${pbg.r}, ${pbg.g}, ${pbg.b})`,
    borderColor: cs.borderTopColor, borderWidth: cs.borderTopWidth,
    outlineColor: cs.outlineColor, outlineStyle: cs.outlineStyle, outlineWidth: cs.outlineWidth,
    boxShadow: cs.boxShadow, textDecoration: cs.textDecorationLine,
    fontSize: cs.fontSize, fontWeight: cs.fontWeight, focusVisible: fv,
  };
}
"""

results: list[dict] = []


def rgb(css: str):
    m = re.search(r"rgba?\(([^)]+)\)", css or "")
    if not m:
        return None
    parts = [float(x) for x in m.group(1).replace(",", " ").split() if x not in ("/",)]
    return int(parts[0]), int(parts[1]), int(parts[2])


def lum(c) -> float:
    f = lambda v: (v / 255 / 12.92) if v / 255 <= 0.03928 else (((v / 255 + 0.055) / 1.055) ** 2.4)
    return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2])


def contrast(a: str, b: str) -> float:
    ca, cb = rgb(a), rgb(b)
    if not ca or not cb:
        return 0.0
    la, lb = lum(ca), lum(cb)
    hi, lo = max(la, lb), min(la, lb)
    return round((hi + 0.05) / (lo + 0.05), 2)


def visible_css(css: str) -> bool:
    """True when a css colour exists and is not nearly transparent."""
    m = re.search(r"rgba?\(([^)]+)\)", css or "")
    if not m:
        return False
    parts = [x for x in m.group(1).replace(",", " ").split() if x not in ("/",)]
    alpha = float(parts[3]) if len(parts) > 3 else 1.0
    return alpha >= 0.5


def is_coral_fill(css: str) -> bool:
    return (css or "").replace(" ", "") in ("rgb(249,87,56)", "rgb(226,68,40)")


def step(group: str, name: str, ok: bool, detail: str = "") -> None:
    results.append({"group": group, "target": name, "ok": bool(ok), "detail": str(detail)[:500]})
    print(("PASS " if ok else "FAIL ") + f"{group} / {name} :: {detail}"[:320], flush=True)


def read(page, sel: str = TAG) -> dict | None:
    return page.evaluate(STYLE_JS, sel)


def bring_into_view(loc, timeout: int = 15000) -> None:
    """Scroll a target into view, waiting for it first.

    A plain 5 s scroll timed out once on a lesson row inside the freshly opened
    lesson-list drawer while it was still animating. Wait for the element to be
    attached and visible, scroll with a longer timeout, and fall back to an
    in-page scrollIntoView if Playwright still cannot reach it.
    """
    loc.wait_for(state="attached", timeout=timeout)
    try:
        loc.wait_for(state="visible", timeout=timeout)
    except Exception:  # noqa: BLE001 - hover targets may be visually hidden until focused
        pass
    for attempt in range(3):
        try:
            loc.scroll_into_view_if_needed(timeout=timeout)
            return
        except Exception:  # noqa: BLE001
            try:
                loc.evaluate("el => el.scrollIntoView({block: 'center', inline: 'nearest'})")
            except Exception:  # noqa: BLE001
                pass
            loc.page.wait_for_timeout(300 * (attempt + 1))


def check(page, group: str, name: str, loc, shot: bool = False,
          focus_loc=None, hover_optional: bool = False, hover_read: str | None = None) -> dict:
    """Hover `loc` with the mouse, focus `focus_loc` (or `loc`) via keyboard-like focus.

    `hover_read` reads the hover style from a descendant when the style is set
    with `group-hover:` on it (flip-card faces).
    """
    out = {"name": name, "group": group}
    fl = focus_loc or loc
    try:
        page.mouse.move(2, 2)
        bring_into_view(loc)
        page.wait_for_timeout(200)
        box = loc.bounding_box() or {"x": 0, "y": 0, "width": 200, "height": 40}
        if hover_read:
            base = read(page, hover_read)
        else:
            loc.evaluate("el => el.setAttribute('data-qa-target','1')", timeout=5000)
            base = read(page)

        # ── hover ────────────────────────────────────────────────────────
        loc.hover(timeout=5000)
        page.wait_for_timeout(250)
        hov = read(page, hover_read) if hover_read else read(page)
        if shot:
            clip = {
                "x": max(0, box["x"] - 24), "y": max(0, box["y"] - 24),
                "width": box["width"] + 48, "height": box["height"] + 48,
            }
            page.screenshot(path=os.path.join(SHOTS, f"states_{name}_hover.png"), clip=clip)
        page.mouse.move(2, 2)
        if not hover_read:
            loc.evaluate("el => el.removeAttribute('data-qa-target')")
        page.wait_for_timeout(150)

        changed = [k for k in ("bg", "borderColor", "color", "boxShadow", "outlineColor", "textDecoration", "opacity")
                   if base and hov and base.get(k) != hov.get(k)]
        hover_ratio = contrast(hov["color"], hov["bg"]) if hov else 0.0
        size = float(hov["fontSize"].replace("px", "")) if hov else 16.0
        need = 3.0 if (size >= 24 or (size >= 18.66 and int(hov["fontWeight"]) >= 700)) else 4.5
        brand = bool(hov) and hov["color"].startswith("rgb(255, 255, 255)") and is_coral_fill(hov["bg"])
        hover_ok = (bool(changed) or hover_optional) and (hover_ratio >= need - 0.05 or brand)
        hov_shot = f"states_{name}_hover.png" if shot else None
        step(group, f"{name}: hover", hover_ok,
             f"changed={changed or 'nothing'} text_contrast={hover_ratio} need={need}"
             + (" (white on coral brand fill)" if brand else "")
             + (" (hover optional for a text box)" if hover_optional and not changed else "")
             + (f" shot={hov_shot}" if hov_shot else ""))
        out["hover"] = {"changed": changed, "contrast": hover_ratio, "brand": brand, "shot": hov_shot}

        # ── keyboard focus (:focus-visible) ──────────────────────────────
        if fl is not loc:
            bring_into_view(fl)
            page.wait_for_timeout(150)
            box = fl.bounding_box() or box
        fl.evaluate("el => el.setAttribute('data-qa-target','1')", timeout=5000)
        # A key press before focus makes Chromium treat it as keyboard focus.
        page.keyboard.press("Shift")
        fl.focus(timeout=5000)
        page.wait_for_timeout(250)
        foc = read(page)
        if shot:
            clip = {
                "x": max(0, box["x"] - 24), "y": max(0, box["y"] - 24),
                "width": box["width"] + 48, "height": box["height"] + 48,
            }
            page.screenshot(path=os.path.join(SHOTS, f"states_{name}_focus.png"), clip=clip)
        fl.evaluate("el => { el.blur(); el.removeAttribute('data-qa-target'); }")
        page.wait_for_timeout(120)

        indicator = None
        ratio = 0.0
        ow = float(str(foc["outlineWidth"]).replace("px", "") or 0)
        if foc["outlineStyle"] not in ("none", "") and ow >= 2 and visible_css(foc["outlineColor"]):
            indicator = f"outline {foc['outlineWidth']} {foc['outlineColor']}"
            ratio = contrast(foc["outlineColor"], foc["parentBg"])
        # No outline: look for a focus ring in box-shadow (non-inset, visible
        # colour, non-zero size). Base inset borders do not count.
        if indicator is None and foc["boxShadow"] and foc["boxShadow"] != "none":
            layers = re.findall(r"(rgba?\([^)]+\))\s+([^,]+)", foc["boxShadow"])
            ring = []
            for colour, rest in layers:
                sizes = [float(x) for x in re.findall(r"(-?[0-9.]+)px", rest)]
                if not visible_css(colour) or "inset" in rest or max(sizes or [0]) <= 0:
                    continue
                ring.append((colour, contrast(colour, foc["parentBg"])))
            if ring:
                best = max(ring, key=lambda r: r[1])
                if best[1] > ratio:
                    indicator = f"ring {best[0]} (box-shadow)"
                    ratio = best[1]
        focus_ok = indicator is not None and ratio >= 3.0
        foc_shot = f"states_{name}_focus.png" if shot else None
        step(group, f"{name}: focus", focus_ok,
             f"focus_visible={foc.get('focusVisible')} {indicator or 'no 2px indicator'} contrast={ratio} need=3"
             + (f" shot={foc_shot}" if foc_shot else ""))
        out["focus"] = {"indicator": indicator, "contrast": ratio, "shot": foc_shot,
                        "focus_visible": foc.get("focusVisible")}
    except Exception as exc:  # noqa: BLE001
        step(group, f"{name}: check", False, f"error: {exc}"[:200])
        out["error"] = str(exc)[:200]
    return out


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
        "/api/v1/auth/signup", "POST",
        {
            "email": f"qa.states.{ts}@example.com",
            "username": f"qastates{ts % 10_000_000}",
            "display_name": "QA States",
            "password": "Str0ng!Passw0rd",
        },
    )
    course = api(f"/api/v1/courses/{COURSE}")
    api(f"/api/v1/users/me/enrollments/{course['id']}", "POST", {}, tokens["access_token"])
    return tokens


LIGHT_INIT = "try{localStorage.setItem('theme','light');}catch(e){}"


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

        # ── Logged-out: landing header, hero, FAQ, footer, login form ──────
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        ctx.add_init_script(LIGHT_INIT)
        page = ctx.new_page()
        page.set_default_timeout(10000)
        page.goto(BASE + "/", wait_until="networkidle")
        page.wait_for_timeout(700)
        dark = page.evaluate("document.documentElement.classList.contains('dark')")
        step("landing", "light theme active", dark is False, f"dark_class={dark}")
        check(page, "landing", "header_signup_primary", page.locator("a[href='/signup']").first, shot=True)
        check(page, "landing", "hero_browse_secondary", page.get_by_role("link", name="Browse Courses").first, shot=True)
        faq = page.get_by_role("button", name="How does the AI tutor work?")
        faq_card = page.locator("div.rounded-2xl.border", has_text="How does the AI tutor work?")
        check(page, "landing", "faq_row", faq_card, shot=True, focus_loc=faq)
        check(page, "landing", "footer_link", page.locator("footer a[href='/practice']").first)

        page.goto(BASE + "/login", wait_until="networkidle")
        page.wait_for_timeout(600)
        check(page, "auth", "login_email_input", page.locator("input[type=email]").first, shot=True)
        check(page, "auth", "login_primary_button", page.locator("button[type=submit]").first, shot=True)
        check(page, "auth", "login_create_link", page.get_by_role("link", name="Create one free"), shot=True)
        ctx.close()

        # ── Logged-in student ──────────────────────────────────────────────
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        ctx.add_init_script(
            LIGHT_INIT
            + "try{localStorage.setItem('access_token', %s);localStorage.setItem('refresh_token', %s);}catch(e){}"
            % (json.dumps(tokens["access_token"]), json.dumps(tokens["refresh_token"]))
        )
        page = ctx.new_page()
        page.set_default_timeout(10000)

        # Today
        page.goto(BASE + "/dashboard", wait_until="networkidle")
        page.wait_for_timeout(900)
        check(page, "nav", "sidebar_item", page.locator("aside a[href='/practice']").first, shot=True)
        check(page, "buttons", "primary_start_studying", page.get_by_role("button", name="Start studying").first, shot=True)
        check(page, "buttons", "outline_start_quiz", page.get_by_role("button", name="Start quiz").first, shot=True)

        # Courses
        page.goto(BASE + "/courses", wait_until="networkidle")
        page.wait_for_timeout(900)
        course_link = page.locator("a[href^='/courses/cbse-']").first
        check(page, "cards", "course_card", course_link.locator("div.rounded-2xl").first, shot=True, focus_loc=course_link)
        check(page, "buttons", "secondary_filters", page.get_by_role("button", name="Filters").first, shot=True)

        # Lesson player
        page.goto(BASE + f"/courses/{COURSE}/learn", wait_until="networkidle")
        page.wait_for_timeout(1200)
        check(page, "lesson", "topbar_lessons_button", page.locator("button[aria-label='Open lesson list']").first, shot=True)
        check(page, "buttons", "outline_mark_complete", page.get_by_role("button", name="Mark Complete").first, shot=True)
        check(page, "buttons", "primary_next_step", page.get_by_role("button", name="Next step").first, shot=True)
        page.locator("button[aria-label='Open lesson list']").first.click()
        page.wait_for_timeout(600)
        # Lesson rows are links (the same list appears in the page and in the
        # drawer), so target the visible ones inside the open drawer instead of
        # the old button markup or the list behind the backdrop.
        rows = page.locator("[role='dialog'][aria-label='Lessons'] nav[aria-label='Course lessons'] a:visible")
        rows.first.wait_for(state="visible", timeout=15000)
        page.wait_for_timeout(300)
        check(page, "lesson", "lesson_step_row", rows.nth(1), shot=True)

        # Practice hub
        page.goto(BASE + "/practice", wait_until="networkidle")
        page.wait_for_timeout(900)
        check(page, "practice", "filter_pill", page.locator("[role=group][aria-label='Filter by level'] button[aria-pressed='false']").first, shot=True)
        practice_link = page.locator("a.group.block[href^='/practice/']").first
        check(page, "cards", "practice_card", practice_link.locator("div.rounded-2xl").first, shot=True, focus_loc=practice_link)

        # Practice exercise: answer box + primary button
        page.goto(BASE + f"/practice/{EXERCISE_ID}", wait_until="networkidle")
        page.wait_for_selector("#typed-answer")
        page.wait_for_timeout(500)
        check(page, "practice", "answer_box", page.locator("#typed-answer"), shot=True, hover_optional=True)
        check(page, "buttons", "primary_submit_answer", page.get_by_role("button", name="Submit answer").first, shot=True)

        # Revision: create one card, then flip card + ratings
        page.goto(BASE + "/revision", wait_until="networkidle")
        page.wait_for_timeout(900)
        try:
            page.get_by_role("button", name="New Flashcard").first.click()
            page.fill("input[placeholder='Question or concept...']", "What is a business?")
            page.fill("input[placeholder='Answer or explanation...']", "An economic activity that produces or exchanges goods and services for profit.")
            page.get_by_role("button", name="Create Card").click()
            page.wait_for_timeout(2000)
            page.goto(BASE + "/revision", wait_until="networkidle")
            page.wait_for_timeout(1000)
        except Exception as exc:  # noqa: BLE001
            step("revision", "setup card", False, str(exc)[:160])
        front_btn = page.locator("button[aria-label='Show answer']").first
        check(page, "cards", "flashcard_front", front_btn, shot=True,
              hover_read="button[aria-label='Show answer'] > div > div:first-child")
        page.locator("button[aria-label='Show answer']").first.click()
        page.wait_for_timeout(700)
        back_btn = page.locator("button[aria-label='Show question']").first
        check(page, "cards", "flashcard_back", back_btn, shot=True,
              hover_read="button[aria-label='Show question'] > div > div:nth-child(2)")
        check(page, "revision", "rating_good", page.get_by_role("button", name="Good").first, shot=True)
        check(page, "revision", "rating_again", page.get_by_role("button", name="Again").first, shot=True)

        # Exam runner: palette, answer option, flag, Next
        page.goto(BASE + f"/quizzes/{QUIZ_ID}", wait_until="networkidle")
        page.wait_for_selector("[data-quiz-question]")
        page.wait_for_timeout(1200)
        check(page, "exam", "palette_current", page.locator("button[aria-current='true']").first, shot=True)
        check(page, "exam", "palette_todo", page.locator("button[aria-label='Question 2, not answered']").first, shot=True)
        check(page, "exam", "answer_option", page.locator("[data-quiz-option]").first, shot=True)
        check(page, "exam", "flag_button", page.get_by_role("button", name="Flag for later").first, shot=True)
        check(page, "exam", "next_button", page.locator("button[aria-label='Next question']").first, shot=True)
        ctx.close()
        browser.close()

    with open("artifacts/qa/light_states.json", "w") as fh:
        json.dump({"results": results}, fh, indent=2)
    passed = sum(1 for r in results if r["ok"])
    print(f"\n{passed}/{len(results)} light state checks passed")


if __name__ == "__main__":
    main()
