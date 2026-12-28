"""QA for Admin AI Import in local mode (no AI key set).

Real production build + real backend + real Postgres, with no AI keys. Logs in
as the local QA admin, opens /admin/ai, uploads a generated DOCX, checks the
preview (local-mode notice, mode badge, modules and lessons, text length),
imports, waits for the status to say done, opens the new course and one
lesson, and checks 0 console errors, 0 failed calls and 0 horizontal overflow
in dark and light at 1440, 834 and 390. It also times a generated 60-page PDF
through the API and checks the guard rails (empty file, broken DOCX).

Every QA course title starts with "QA-ONLY" and is soft-deleted right after
its checks, so students never see it. Screenshots go to artifacts/qa/shots/ai/.

Run: /tmp/pgenv/bin/python artifacts/qa/ai_import.py
"""
from __future__ import annotations

import io
import json
import os
import time
import urllib.error
import urllib.request
import zipfile

os.environ["LD_LIBRARY_PATH"] = (
    "/tmp/clibs/usr/lib/x86_64-linux-gnu:/tmp/clibs/lib/x86_64-linux-gnu"
)
from playwright.sync_api import sync_playwright  # noqa: E402

BASE = "http://127.0.0.1:3000"
SHOTS = "artifacts/qa/shots/ai"
FIXTURES = "artifacts/qa/fixtures"
os.makedirs(SHOTS, exist_ok=True)
os.makedirs(FIXTURES, exist_ok=True)

ADMIN = ("admin@dsir.dev", "Admin@123!")
VIEWPORTS = [("desktop", 1440, 900), ("tablet", 834, 1112), ("mobile", 390, 844)]
THEMES = [("dark", "try{localStorage.setItem('theme','dark');}catch(e){}"),
          ("light", "try{localStorage.setItem('theme','light');}catch(e){}")]

DOCX_PATH = os.path.join(FIXTURES, "qa_ai_sample.docx")
PDF_PATH = os.path.join(FIXTURES, "qa_ai_60_pages.pdf")

results: list[dict] = []
created_courses: list[dict] = []


def step(name: str, ok: bool, detail: str = "") -> None:
    results.append({"step": name, "ok": bool(ok), "detail": str(detail)[:500]})
    print(("PASS " if ok else "FAIL ") + name + " :: " + str(detail)[:260], flush=True)


def api_raw(path: str, method: str = "GET", body=None, token: str | None = None, raw: bytes | None = None, ctype: str = "application/json"):
    data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    headers = {"Content-Type": ctype}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(BASE + path, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            payload = resp.read() or b"{}"
            try:
                return resp.status, json.loads(payload)
            except ValueError:
                return resp.status, payload.decode("utf-8", "replace")
    except urllib.error.HTTPError as e:
        payload = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(payload)
        except ValueError:
            return e.code, payload


def api(path: str, method: str = "GET", body=None, token: str | None = None):
    status, data = api_raw(path, method, body, token)
    if status >= 400:
        raise RuntimeError(f"{method} {path} -> {status}: {str(data)[:200]}")
    return data


def multipart(field: str, filename: str, content: bytes, mime: str) -> tuple[bytes, str]:
    boundary = "----dsirqa" + str(int(time.time() * 1000))
    head = (
        f"--{boundary}\r\nContent-Disposition: form-data; name=\"{field}\"; filename=\"{filename}\"\r\n"
        f"Content-Type: {mime}\r\n\r\n"
    ).encode()
    tail = f"\r\n--{boundary}--\r\n".encode()
    return head + content + tail, f"multipart/form-data; boundary={boundary}"


# ── Sample files (made here, no external tools) ─────────────────

def make_docx(paragraphs: list[tuple[str, str]]) -> bytes:
    """Build a small real .docx (a zip with word/document.xml).

    ``paragraphs`` holds (style, text); style "" is a plain paragraph.
    """
    W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
    body = []
    for style, text in paragraphs:
        ppr = f'<w:pPr><w:pStyle w:val="{style}"/></w:pPr>' if style else ""
        body.append(f'<w:p>{ppr}<w:r><w:t xml:space="preserve">{text}</w:t></w:r></w:p>')
    document = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<w:document xmlns:w="{W}"><w:body>{"".join(body)}</w:body></w:document>'
    )
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", '<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"/>')
        zf.writestr("word/document.xml", document)
    return buf.getvalue()


DOCX_PARAGRAPHS = [
    ("Title", "QA-ONLY Light and Sound"),
    ("Heading1", "Chapter 1: Light"),
    ("Heading2", "Sources of Light"),
    ("", "Light is a form of energy that makes objects visible to the eye. The Sun is the main natural source of light on Earth. A candle flame and an electric bulb are artificial sources of light. When light falls on an object, some of it is reflected and reaches our eyes."),
    ("ListParagraph", "Natural sources include the Sun, stars and fireflies."),
    ("ListParagraph", "Artificial sources include a candle flame, an electric bulb and a torch."),
    ("Heading2", "Reflection of Light"),
    ("", "Reflection is the bouncing back of light from a surface. The angle of incidence is always equal to the angle of reflection. A plane mirror forms an image that is virtual and laterally inverted. A concave mirror can converge parallel rays of light at its focus."),
    ("Heading1", "Chapter 2: Sound"),
    ("Heading2", "How Sound Travels"),
    ("", "Sound is a form of energy that travels as vibrations through a medium. Sound cannot travel through a vacuum because it needs particles to carry the vibrations. The speed of sound is about 343 metres per second in air at room temperature."),
    ("Heading2", "Pitch and Loudness"),
    ("", "The pitch of a sound depends on its frequency. A higher frequency gives a higher pitch. Loudness depends on the amplitude of the vibration. A larger amplitude makes the sound louder."),
    ("ListParagraph", "High pitch sounds are called shrill sounds."),
    ("ListParagraph", "Low pitch sounds are called grave sounds."),
]

EXPECTED_MODULES = ["Chapter 1: Light", "Chapter 2: Sound"]
EXPECTED_LESSONS = ["Sources of Light", "Reflection of Light", "How Sound Travels", "Pitch and Loudness"]


def make_pdf(pages: list[list[str]]) -> bytes:
    """Build a valid PDF with Helvetica text, n pages, no external library."""
    objs: list = [b"<< /Type /Catalog /Pages 2 0 R >>", None, b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"]
    kids = []
    for lines in pages:
        parts = ["BT", "/F1 11 Tf", "50 790 Td", "14 TL"]
        for ln in lines:
            esc = ln.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
            parts.append(f"({esc}) Tj T*")
        parts.append("ET")
        stream = "\n".join(parts).encode("latin-1", "replace")
        objs.append(b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream")
        content_id = len(objs)
        objs.append(None)
        page_id = len(objs)
        objs[page_id - 1] = (
            b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
            b"/Resources << /Font << /F1 3 0 R >> >> /Contents %d 0 R >>" % content_id
        )
        kids.append(page_id)
    objs[1] = b"<< /Type /Pages /Kids [" + b" ".join(b"%d 0 R" % k for k in kids) + b"] /Count %d >>" % len(kids)
    out = bytearray(b"%PDF-1.4\n")
    offsets = []
    for i, o in enumerate(objs, start=1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % i + o + b"\nendobj\n"
    xref_pos = len(out)
    out += b"xref\n0 %d\n" % (len(objs) + 1)
    out += b"0000000000 65535 f \n"
    for off in offsets:
        out += b"%010d 00000 n \n" % off
    out += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref_pos)
    return bytes(out)


def make_60_page_pdf() -> bytes:
    pages = []
    for p in range(1, 61):
        chapter = (p - 1) // 6 + 1
        pages.append([
            f"Chapter {chapter}: Topic {chapter}" if (p - 1) % 6 == 0 else f"Topic {chapter} Continued",
            f"This is page {p} of the QA-ONLY sixty page sample book for the local import check.",
            "Light and sound are forms of energy that people study in school science.",
            "A medium is needed for sound to travel from one place to another place.",
        ])
    return make_pdf(pages)


# ── Browser helpers ─────────────────────────────────────────────

def attach(page, bucket: dict) -> None:
    def on_console(msg):
        if msg.type == "error" and "favicon" not in msg.text.lower():
            bucket["console"].append(msg.text[:240])

    def on_response(resp):
        if resp.status >= 400 and "/api/" in resp.url and "/config" not in resp.url:
            bucket["failed"].append(f"{resp.status} {resp.url.replace(BASE, '')}")

    page.on("console", on_console)
    page.on("response", on_response)
    page.on("pageerror", lambda e: bucket["console"].append("pageerror: " + str(e)[:240]))


def settle(page, ms: int = 700) -> None:
    try:
        page.wait_for_load_state("networkidle", timeout=15000)
    except Exception:  # noqa: BLE001
        pass
    page.wait_for_timeout(ms)


def overflow(page) -> int:
    return page.evaluate("document.documentElement.scrollWidth - window.innerWidth")


def delete_course(course_id: str, token: str) -> None:
    try:
        status, _ = api_raw(f"/api/v1/admin/courses/{course_id}", "DELETE", token=token)
        step(f"QA course deleted (soft delete, HTTP {status})", status == 200, course_id)
    except Exception as e:  # noqa: BLE001
        step("QA course deleted", False, str(e)[:150])


def list_qa_courses(token: str) -> list[dict]:
    found = []
    page = 1
    while page <= 10:
        data = api(f"/api/v1/admin/courses?size=100&page={page}", token=token)
        items = data.get("items", [])
        found += [c for c in items if str(c.get("title", "")).startswith("QA-ONLY")]
        if page >= data.get("pages", 1):
            break
        page += 1
    return found


def cleanup_stale(token: str) -> int:
    removed = 0
    for c in list_qa_courses(token):
        status, _ = api_raw(f"/api/v1/admin/courses/{c['id']}", "DELETE", token=token)
        if status == 200:
            removed += 1
    return removed


def delete_qa_courses_by_title(title: str, token: str) -> None:
    for c in list_qa_courses(token):
        if c.get("title") == title:
            api_raw(f"/api/v1/admin/courses/{c['id']}", "DELETE", token=token)


# ── Main ────────────────────────────────────────────────────────

def main() -> None:
    with open(DOCX_PATH, "wb") as fh:
        fh.write(make_docx(DOCX_PARAGRAPHS))
    pdf_bytes = make_60_page_pdf()
    with open(PDF_PATH, "wb") as fh:
        fh.write(pdf_bytes)

    status, tokens = api_raw("/api/v1/auth/login", "POST", {"email": ADMIN[0], "password": ADMIN[1]})
    step("Admin login works", status == 200 and bool(tokens.get("access_token")), f"status={status}")
    token = tokens["access_token"]

    removed = cleanup_stale(token)
    step("Stale QA-ONLY courses cleaned before the run", True, f"removed={removed}")

    # ── API facts (no browser) ─────────────────────────────────
    cfg = api("/api/v1/admin/ai/config", token=token)
    step("API: config reports local mode with no AI key",
         cfg.get("mode") == "local" and "No AI key" in cfg.get("mode_reason", "") and "exercises" in cfg.get("mode_reason", ""),
         f"{cfg.get('mode')} · {cfg.get('mode_reason')}")

    # 60-page PDF: must finish quickly without an AI key.
    body, ctype = multipart("file", "qa_ai_60_pages.pdf", pdf_bytes, "application/pdf")
    t0 = time.time()
    st, prev = api_raw("/api/v1/admin/ai/preview", "POST", raw=body, token=token, ctype=ctype)
    preview_secs = time.time() - t0
    step("API: 60-page PDF previews in local mode without timing out",
         st == 200 and isinstance(prev, dict) and prev.get("mode") == "local" and preview_secs < 20 and prev.get("text_length", 0) > 3000,
         f"status={st} secs={preview_secs:.2f} text={prev.get('text_length') if isinstance(prev, dict) else prev}")

    if st == 200:
        t0 = time.time()
        st2, imp = api_raw("/api/v1/admin/ai/import", "POST", {**prev["structure"], "source_id": prev["source_id"]}, token=token)
        import_secs = time.time() - t0
        ok = st2 == 200 and imp.get("mode") == "local" and 1 <= imp.get("module_count", 0) <= 14 and imp.get("exercise_count") == 0
        detail = f"status={st2} secs={import_secs:.2f} modules={imp.get('module_count') if isinstance(imp, dict) else imp}"
        if st2 == 200:
            created_courses.append({"id": imp["course_id"], "slug": imp["course_slug"], "title": prev["structure"]["course"]["title"]})
            sta = api(f"/api/v1/admin/ai/import/{imp['course_slug']}/status", token=token)
            ok = ok and sta.get("done") is True and sta.get("generated") == sta.get("total") == imp["lesson_count"]
            detail += f" done={sta.get('done')} lessons={imp['lesson_count']}"
            delete_course(imp["course_id"], token)
        step("API: 60-page PDF imports at once, mode local, status done, no exercises", ok, detail)

    # Guard rails through the API.
    body, ctype = multipart("file", "empty.txt", b"", "text/plain")
    st, err = api_raw("/api/v1/admin/ai/preview", "POST", raw=body, token=token, ctype=ctype)
    step("API: empty file is rejected with a friendly message", st == 400 and "empty" in str(err).lower(), f"status={st} {str(err)[:120]}")

    body, ctype = multipart("file", "broken.docx", b"this is not a word file", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")
    st, err = api_raw("/api/v1/admin/ai/preview", "POST", raw=body, token=token, ctype=ctype)
    step("API: unreadable DOCX is rejected with a friendly message", st == 400 and "Could not read" in str(err), f"status={st} {str(err)[:140]}")

    # ── Browser checks: dark and light at three widths ─────────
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

                # 1. /admin/ai with the local-mode notice.
                resp = page.goto(BASE + "/admin/ai", wait_until="networkidle")
                settle(page, 700)
                notice = page.locator('[data-testid="local-mode-notice"]')
                step(f"[{theme}/{vp}] /admin/ai loads in local mode",
                     resp is not None and resp.status == 200 and notice.count() == 1 and notice.is_visible(),
                     f"status={resp.status if resp else None} notice={notice.count()}")
                notice_text = notice.inner_text() if notice.count() else ""
                step(f"[{theme}/{vp}] notice explains local mode and no exercises",
                     "No AI key is set" in notice_text
                     and "document headings" in notice_text
                     and "No exercises are generated" in notice_text
                     and page.locator('[data-testid="ai-mode-notice"]').count() == 0,
                     notice_text.replace("\n", " ")[:140])
                dark = page.evaluate("document.documentElement.classList.contains('dark')")
                step(f"[{theme}/{vp}] theme active", dark == (theme == "dark"), f"dark_class={dark}")
                step(f"[{theme}/{vp}] upload step: no horizontal overflow", overflow(page) <= 0, f"overflow={overflow(page)}px")
                page.screenshot(path=os.path.join(SHOTS, f"ai_{theme}_{vp}_notice.png"), full_page=True)

                # 2. Upload the DOCX and build the preview.
                page.set_input_files('[data-testid="ai-file-input"]', DOCX_PATH)
                page.wait_for_timeout(400)
                step(f"[{theme}/{vp}] chosen file name is shown",
                     "qa_ai_sample.docx" in page.locator("main").inner_text(),
                     "qa_ai_sample.docx")
                page.get_by_role("button", name="Build outline from document").click()
                page.get_by_text("Review the course before import").wait_for(state="visible", timeout=25000)
                settle(page, 600)

                badge = page.locator('[data-testid="preview-mode-badge"]')
                step(f"[{theme}/{vp}] preview shows the local mode badge",
                     badge.count() == 1 and "local mode" in badge.inner_text().lower(),
                     badge.inner_text() if badge.count() else "missing")
                length_line = page.locator('[data-testid="preview-text-length"]').inner_text()
                step(f"[{theme}/{vp}] preview shows the text-length line",
                     "characters of text from qa_ai_sample.docx" in length_line and "2 modules with 4 lessons" in length_line,
                     length_line[:130])
                main_text = page.locator("main").inner_text()
                mods_ok = all(t in main_text for t in EXPECTED_MODULES)
                lessons_ok = all(t in main_text for t in EXPECTED_LESSONS)
                step(f"[{theme}/{vp}] preview lists the 2 detected modules",
                     mods_ok and page.get_by_role("button", name="Approve & Import").count() == 1, ", ".join(EXPECTED_MODULES))
                step(f"[{theme}/{vp}] preview lists all 4 detected lessons",
                     lessons_ok and "words" in main_text, ", ".join(EXPECTED_LESSONS))
                step(f"[{theme}/{vp}] preview: no horizontal overflow", overflow(page) <= 0, f"overflow={overflow(page)}px")
                page.screenshot(path=os.path.join(SHOTS, f"ai_{theme}_{vp}_preview.png"), full_page=True)

                # 3. Import and wait for status done.
                page.get_by_role("button", name="Approve & Import").click()
                try:
                    page.get_by_role("heading", name="Course imported").wait_for(state="visible", timeout=25000)
                except Exception:  # noqa: BLE001
                    pass
                settle(page, 500)
                done_text = page.locator("main").inner_text()
                done_low = done_text.lower()
                step(f"[{theme}/{vp}] import finishes and the done step shows",
                     "Course imported" in done_text and "2 modules" in done_low and "4 lessons" in done_low,
                     done_text.replace("\n", " ")[:120])
                step(f"[{theme}/{vp}] done step says lessons come from the document and no exercises were made",
                     "filled from your document" in done_text and "No exercises or quizzes were generated in local mode" in done_text
                     and "Generating content" not in done_text,
                     "text ok" if "filled from your document" in done_text else done_text[:100])
                view_link = page.get_by_role("link", name="View course")
                href = view_link.get_attribute("href") if view_link.count() else ""
                slug = href.split("/courses/")[1].split("?")[0] if href.startswith("/courses/") else ""
                step(f"[{theme}/{vp}] done step links to the new course",
                     bool(slug) and slug.startswith("qa-only-light-and-sound"), f"href={href}")
                step(f"[{theme}/{vp}] done step: no horizontal overflow", overflow(page) <= 0, f"overflow={overflow(page)}px")
                page.screenshot(path=os.path.join(SHOTS, f"ai_{theme}_{vp}_done.png"), full_page=True)

                # 4. The new course page.
                view_link.click()
                settle(page, 900)
                course_url = page.url
                course_text = page.locator("main").inner_text()
                step(f"[{theme}/{vp}] new course page opens with its title",
                     "/courses/qa-only-light-and-sound" in course_url and "QA-ONLY Light and Sound" in course_text,
                     course_url.replace(BASE, ""))
                page.screenshot(path=os.path.join(SHOTS, f"ai_{theme}_{vp}_course.png"), full_page=True)
                step(f"[{theme}/{vp}] course page: no horizontal overflow", overflow(page) <= 0, f"overflow={overflow(page)}px")
                page.screenshot(path=os.path.join(SHOTS, f"ai_{theme}_{vp}_course.png"), full_page=True)

                # 5. One lesson with real body text. The lesson is shown in steps,
                # so first check the overview step, then open the whole lesson to
                # see the Key points section.
                page.goto(f"{BASE}/courses/{slug}/learn?lesson=sources-of-light", wait_until="networkidle")
                settle(page, 1500)
                lesson_text = page.locator("main").inner_text()
                step(f"[{theme}/{vp}] lesson page shows real body text from the document",
                     "Light is a form of energy that makes objects visible to the eye." in lesson_text
                     and "Natural sources include the Sun, stars and fireflies." in lesson_text
                     and "Artificial sources include a candle flame" in lesson_text,
                     f"chars={len(lesson_text)}")
                page.screenshot(path=os.path.join(SHOTS, f"ai_{theme}_{vp}_lesson.png"), full_page=True)
                whole = page.get_by_text("Read the whole lesson", exact=False)
                if whole.count():
                    whole.first.click()
                    page.wait_for_timeout(900)
                full_text = page.locator("main").inner_text()
                step(f"[{theme}/{vp}] lesson Key points list comes from the document",
                     "Key points" in full_text
                     and "The Sun is the main natural source of light on Earth." in full_text
                     and "444" not in full_text,
                     f"chars={len(full_text)}")
                step(f"[{theme}/{vp}] lesson page has no placeholder text",
                     "Generating content" not in full_text and "Content generation failed" not in full_text,
                     "no placeholder")
                step(f"[{theme}/{vp}] lesson page: no horizontal overflow", overflow(page) <= 0, f"overflow={overflow(page)}px")
                page.screenshot(path=os.path.join(SHOTS, f"ai_{theme}_{vp}_lesson_full.png"), full_page=True)

                step(f"[{theme}/{vp}] no console errors", not bucket["console"], "; ".join(bucket["console"][:3]))
                step(f"[{theme}/{vp}] no failed API calls", not bucket["failed"], "; ".join(bucket["failed"][:3]))

                # 6. Retire every QA course made in this pass so students never see it.
                for c in list_qa_courses(token):
                    delete_course(c["id"], token)
                remaining = list_qa_courses(token)
                step(f"[{theme}/{vp}] QA course retired after the checks", len(remaining) == 0, f"remaining={len(remaining)}")
                ctx.close()
        browser.close()

    # Nothing named QA-ONLY is left for students.
    public = api("/api/v1/courses?size=100")
    public_items = public.get("items", public if isinstance(public, list) else [])
    leaked = [c.get("title") for c in public_items if str(c.get("title", "")).startswith("QA-ONLY")]
    st_after, _ = api_raw("/api/v1/courses/qa-only-light-and-sound")
    step("No QA-ONLY course is left in the public catalogue",
         not leaked and st_after >= 400, f"leaked={leaked} deleted_course_status={st_after}")
    step("No QA-ONLY course is left in the admin list", not list_qa_courses(token), f"remaining={len(list_qa_courses(token))}")

    passed = sum(1 for r in results if r["ok"])
    with open("artifacts/qa/ai_import.json", "w") as fh:
        json.dump({"total": len(results), "passed": passed, "checks": results}, fh, indent=2)
    print(f"\n{passed}/{len(results)} AI import checks passed")
    raise SystemExit(0 if passed == len(results) else 1)


if __name__ == "__main__":
    main()
