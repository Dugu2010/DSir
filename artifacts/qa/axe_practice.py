#!/usr/bin/env python3
"""Round 6: axe accessibility audit + screenshots of /practice at three widths,
in dark and light themes, for the signed-in demo student. Also proves the
subject chips work: picking a subject narrows the list to that subject only.

Usage: python artifacts/qa/axe_practice.py
Writes artifacts/qa/axe_practice.json and shots/practice_<theme>_<width>.png.
"""
import json
import os
import sys
import urllib.request

from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:3000"
API = "http://127.0.0.1:8010"
DEMO = ("demo@dsir.dev", "Demo@123!")
AXE = "/tmp/dsir/axe.min.js"
HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "shots")
WIDTHS = (390, 768, 1440)
THEMES = ("dark", "light")
SUBJECT_CHIPS = ("All subjects", "Accountancy", "Business Studies", "Computer Science", "Economics", "English Core")


def tokens() -> dict:
    req = urllib.request.Request(
        API + "/api/v1/auth/login",
        data=json.dumps({"email": DEMO[0], "password": DEMO[1]}).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode())


def main() -> int:
    os.makedirs(SHOTS, exist_ok=True)
    with open(AXE, encoding="utf-8") as fh:
        axe_source = fh.read()
    tok = tokens()
    results = []
    failed = 0

    def init(theme: str) -> str:
        return (
            "try{localStorage.setItem('theme', %s);"
            "localStorage.setItem('access_token', %s);"
            "localStorage.setItem('refresh_token', %s);}catch(e){}"
            % (json.dumps(theme), json.dumps(tok["access_token"]), json.dumps(tok["refresh_token"]))
        )

    with sync_playwright() as p:
        browser = p.chromium.launch()
        for theme in THEMES:
            for width in WIDTHS:
                height = 844 if width < 500 else (1024 if width < 1000 else 900)
                ctx = browser.new_context(viewport={"width": width, "height": height})
                ctx.add_init_script(init(theme))
                page = ctx.new_page()
                page.set_default_timeout(20000)
                errors = []
                page.on("console", lambda m: errors.append(m.text[:200]) if m.type == "error" else None)
                resp = page.goto(BASE + "/practice", wait_until="networkidle")
                page.wait_for_timeout(900)

                chips = page.locator('[role="group"][aria-label="Filter by subject"] button')
                chip_labels = [c.strip() for c in chips.all_inner_texts()]
                chips_ok = len(chip_labels) == len(SUBJECT_CHIPS) and all(
                    any(label.startswith(name) for label in chip_labels) for name in SUBJECT_CHIPS
                )

                # Pick Business Studies: the list must narrow to its 10 questions.
                bs = page.get_by_role("button", name="Business Studies").first
                bs.click()
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(700)
                card_texts = page.locator('a.group[href^="/practice/"]').all_inner_texts()
                filtered_cards = len(card_texts)
                filtered_text = page.locator("body").inner_text()
                heading_ok = "Business Studies · short written answers" in filtered_text
                # Every remaining card is a Business Studies question, none from another subject.
                cards_ok = bool(card_texts) and all("Business Studies" in t for t in card_texts) and not any(
                    other in t for t in card_texts for other in ("Accountancy", "Economics", "English Core", "Computer Science")
                )
                bs_pressed = bs.get_attribute("aria-pressed") == "true"

                # Back to all subjects for the audit + screenshot.
                page.get_by_role("button", name="All subjects").first.click()
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(700)
                body = page.locator("body").inner_text()
                meta = page.evaluate(
                    """() => ({
                        scrollWidth: document.documentElement.scrollWidth,
                        innerWidth: window.innerWidth,
                        dark: document.documentElement.classList.contains('dark'),
                    })"""
                )
                page.add_script_tag(content=axe_source)
                axe = page.evaluate(
                    """async () => {
                        const r = await window.axe.run(document, {
                            runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'best-practice'] }
                        });
                        return { violations: r.violations.map(v => ({ id: v.id, impact: v.impact, nodes: v.nodes.length, targets: v.nodes.slice(0, 3).map(n => n.target.join(' ')) })), passes: r.passes.length };
                    }"""
                )
                shot = f"practice_{theme}_{width}.png"
                page.screenshot(path=os.path.join(SHOTS, shot), full_page=True)
                overflow = meta["scrollWidth"] > meta["innerWidth"]
                ok = (
                    resp is not None
                    and resp.status == 200
                    and not axe["violations"]
                    and not overflow
                    and not errors
                    and "Choose a question" in body
                    and chips_ok
                    and bs_pressed
                    and heading_ok
                    and cards_ok
                    and filtered_cards == 10
                    and meta["dark"] == (theme == "dark")
                )
                if not ok:
                    failed += 1
                results.append(
                    {
                        "route": "/practice",
                        "theme": theme,
                        "width": width,
                        "status": resp.status if resp else None,
                        "theme_applied": meta["dark"],
                        "subject_chips": chip_labels,
                        "chips_ok": chips_ok,
                        "business_studies_filtered_cards": filtered_cards,
                        "business_studies_heading_ok": heading_ok,
                        "business_studies_only": cards_ok,
                        "bs_chip_pressed": bs_pressed,
                        "overflow": overflow,
                        "console_errors": errors[:3],
                        "violations": axe["violations"],
                        "passes": axe["passes"],
                        "shot": shot,
                        "ok": ok,
                    }
                )
                print(
                    f"{'PASS' if ok else 'FAIL'} /practice {theme} {width}: status={resp.status if resp else None} "
                    f"chips={len(chip_labels)} chips_ok={chips_ok} bs_filtered={filtered_cards} bs_heading={heading_ok} "
                    f"bs_only={cards_ok} pressed={bs_pressed} overflow={overflow} "
                    f"axe_violations={len(axe['violations'])} console={len(errors)}",
                    flush=True,
                )
                for v in axe["violations"]:
                    print(f"   violation {v['id']} ({v['impact']}) x{v['nodes']}: {v['targets']}", flush=True)
                if not chips_ok:
                    print(f"   chips: {chip_labels}", flush=True)
                ctx.close()
        browser.close()

    with open(os.path.join(HERE, "axe_practice.json"), "w") as fh:
        json.dump(results, fh, indent=2)
    print(f"\n{len(results) - failed}/{len(results)} passed")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
