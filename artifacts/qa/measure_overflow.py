import os, sys
os.environ["LD_LIBRARY_PATH"] = "/tmp/clibs/usr/lib/x86_64-linux-gnu:/tmp/clibs/lib/x86_64-linux-gnu"
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:3000"
PATH = sys.argv[1] if len(sys.argv) > 1 else "/courses/cbse-class-11-business-studies"

with sync_playwright() as p:
    b = p.chromium.launch(env={"LD_LIBRARY_PATH": os.environ["LD_LIBRARY_PATH"], "FONTCONFIG_FILE": "/tmp/fonts.conf", "FONTCONFIG_PATH": "/etc/fonts"},
                          args=["--disable-gpu", "--disable-dev-shm-usage"])
    c = b.new_context(viewport={"width": 390, "height": 844})
    pg = c.new_page()
    pg.goto(BASE + "/login", wait_until="networkidle")
    pg.fill("input[type=email]", "demo@dsir.dev")
    pg.fill("input[type=password]", "Demo@123!")
    pg.click("button[type=submit]")
    pg.wait_for_url("**/dashboard**", timeout=30000)
    pg.wait_for_load_state("networkidle")
    pg.goto(BASE + PATH, wait_until="networkidle")
    pg.wait_for_timeout(800)
    res = pg.evaluate("""() => {
      const iw = window.innerWidth;
      const out = [];
      for (const el of document.querySelectorAll('body *')) {
        const r = el.getBoundingClientRect();
        if (r.width > 0 && r.right > iw + 1) {
          out.push({tag: el.tagName.toLowerCase(), cls: (el.className && el.className.baseVal !== undefined ? el.className.baseVal : String(el.className || '')).slice(0, 110), right: Math.round(r.right), w: Math.round(r.width), text: (el.textContent || '').trim().slice(0, 50)});
        }
      }
      return {iw, sw: document.documentElement.scrollWidth, out: out.slice(0, 25)};
    }""")
    print("innerWidth", res["iw"], "scrollWidth", res["sw"])
    for o in res["out"]:
        print(o["right"], o["w"], o["tag"], "|", o["cls"], "|", o["text"])
    pg.screenshot(path="artifacts/qa/shots/_debug_overflow.png", full_page=True)
    b.close()
