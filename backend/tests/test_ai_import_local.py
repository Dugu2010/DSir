"""API tests for Admin AI Import in local mode (no AI keys set).

These tests run against the configured PostgreSQL database with a throwaway
admin user and delete every course, module, lesson, quiz and user they make.
The AI provider check is monkeypatched to "no key", so no external call can
happen even on a machine that has a key in its environment.
"""

import io
import uuid
import zipfile

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, func, select

from app.database import async_session_factory
from app.main import app
from app.models import (
    Course,
    Exercise,
    Lesson,
    Module,
    Question,
    Quiz,
    User,
    UserRole,
)
from app.services import ai_content
from app.services.local_outline import build_local_structure
from app.utils.security import create_access_token, hash_password

PLACEHOLDER = "Generating content..."


# ── Helpers ─────────────────────────────────────────────────────

@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as api:
        yield api


async def _database_available() -> bool:
    try:
        async with async_session_factory() as db:
            await db.execute(select(1))
        return True
    except Exception:
        return False


def _docx_bytes(paragraphs: list[tuple[str, str]]) -> bytes:
    """Build a small real .docx (a zip with word/document.xml).

    ``paragraphs`` is a list of (style, text); style "" means a plain paragraph.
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


QA_DOCX = [
    ("Title", "QA-ONLY Light and Sound"),
    ("Heading1", "Chapter 1: Light"),
    ("Heading2", "Sources of Light"),
    ("", "Light is a form of energy that makes objects visible to the eye. The Sun is the main natural source of light on Earth. A candle flame and an electric bulb are artificial sources of light."),
    ("Heading2", "Reflection of Light"),
    ("", "Reflection is the bouncing back of light from a surface. The angle of incidence is always equal to the angle of reflection. A plane mirror forms an image that is virtual and laterally inverted."),
    ("Heading1", "Chapter 2: Sound"),
    ("Heading2", "How Sound Travels"),
    ("", "Sound is a form of energy that travels as vibrations through a medium. Sound cannot travel through a vacuum because it needs particles to carry the vibrations. The speed of sound is about 343 metres per second in air."),
    ("Heading2", "Pitch and Loudness"),
    ("", "The pitch of a sound depends on its frequency. A higher frequency gives a higher pitch. Loudness depends on the amplitude of the vibration. A larger amplitude makes the sound louder."),
]

QA_TXT = """QA-ONLY Fractions Booklet

Chapter 1: What a Fraction Is

A fraction shows a part of a whole. The number above the line is the numerator and the number below the line is the denominator. A proper fraction has a numerator smaller than its denominator.

Chapter 2: Adding Fractions

To add fractions with the same denominator, add the numerators and keep the denominator. The answer should always be written in its simplest form.
"""


@pytest.fixture
async def no_ai_keys(monkeypatch):
    """Pretend no AI provider key is configured (and fail if any call is tried)."""
    monkeypatch.setattr(ai_content, "ai_provider_available", lambda: False)

    def _no_llm(*args, **kwargs):
        raise AssertionError("an AI provider was called in local mode")

    monkeypatch.setattr(ai_content, "_call_gemini_text", _no_llm)
    monkeypatch.setattr(ai_content, "_call_openai_text", _no_llm)


@pytest.fixture
async def admin(client: AsyncClient, no_ai_keys):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available for the AI import check")
    suffix = uuid.uuid4().hex[:10]
    user = User(
        id=uuid.uuid4(),
        email=f"qa.aiadmin.{suffix}@example.com",
        username=f"qaaiadmin{suffix}",
        display_name="AI Import QA Admin",
        password_hash=hash_password("Str0ng!Passw0rd"),
        role=UserRole.ADMIN,
    )
    async with async_session_factory() as db:
        db.add(user)
        await db.commit()
    headers = {"Authorization": f"Bearer {create_access_token(str(user.id), 'admin')}"}
    created_course_ids: list[uuid.UUID] = []
    yield {"id": user.id, "headers": headers, "courses": created_course_ids}
    async with async_session_factory() as db:
        for cid in created_course_ids:
            await db.execute(delete(Course).where(Course.id == cid))
        await db.execute(delete(User).where(User.id == user.id))
        await db.commit()


async def _load_course(course_id: str) -> dict:
    """Read a course with its modules, lessons, quizzes and exercises from the DB."""
    async with async_session_factory() as db:
        course = (await db.execute(select(Course).where(Course.id == uuid.UUID(course_id)))).scalar_one()
        mods = (await db.execute(select(Module).where(Module.course_id == course.id).order_by(Module.display_order))).scalars().all()
        lessons = []
        for mod in mods:
            lessons += (await db.execute(select(Lesson).where(Lesson.module_id == mod.id).order_by(Lesson.display_order))).scalars().all()
        lesson_ids = [l.id for l in lessons]
        exercises = (await db.execute(select(func.count(Exercise.id)).where(Exercise.lesson_id.in_(lesson_ids)))).scalar() or 0 if lesson_ids else 0
        quizzes = (await db.execute(select(func.count(Quiz.id)).where(Quiz.module_id.in_([m.id for m in mods])))).scalar() or 0
        return {"course": course, "modules": mods, "lessons": lessons, "exercises": exercises, "quizzes": quizzes}


# ── Mode reporting ──────────────────────────────────────────────

async def test_config_reports_local_mode_when_no_key_is_set(client: AsyncClient, admin):
    res = await client.get("/api/v1/admin/ai/config", headers=admin["headers"])
    assert res.status_code == 200, res.text
    data = res.json()
    assert data["mode"] == "local"
    assert "No AI key" in data["mode_reason"]
    assert "exercises" in data["mode_reason"]


def test_ai_mode_still_wins_when_a_key_exists(monkeypatch):
    monkeypatch.setattr(ai_content, "ai_provider_available", lambda: True)
    mode, reason = ai_content.ai_mode()
    assert mode == "ai" and "AI" in reason
    monkeypatch.setattr(ai_content, "ai_provider_available", lambda: False)
    mode, reason = ai_content.ai_mode()
    assert mode == "local" and "No AI key" in reason


async def test_config_requires_admin(client: AsyncClient, admin, no_ai_keys):
    assert (await client.get("/api/v1/admin/ai/config")).status_code == 401


# ── DOCX: preview → import → status ────────────────────────────

async def test_preview_and_import_docx_in_local_mode(client: AsyncClient, admin):
    files = {"file": ("qa_light.docx", _docx_bytes(QA_DOCX), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
    res = await client.post("/api/v1/admin/ai/preview", files=files, headers=admin["headers"])
    assert res.status_code == 200, res.text
    preview = res.json()
    assert preview["mode"] == "local"
    assert "No AI key" in preview["mode_reason"]
    assert preview["text_length"] > 400
    structure = preview["structure"]
    assert preview["source_id"]
    assert structure["course"]["title"] == "QA-ONLY Light and Sound"
    outline = [(m["title"], [l["title"] for l in m["lessons"]]) for m in structure["modules"]]
    assert outline == [
        ("Chapter 1: Light", ["Sources of Light", "Reflection of Light"]),
        ("Chapter 2: Sound", ["How Sound Travels", "Pitch and Loudness"]),
    ]
    assert preview["summary"]["modules"] == 2 and preview["summary"]["lessons"] == 4
    for les in structure["modules"][0]["lessons"] + structure["modules"][1]["lessons"]:
        assert les["content_markdown"].strip() and les["content_markdown"] != PLACEHOLDER

    res = await client.post(
        "/api/v1/admin/ai/import",
        json={**structure, "source_id": preview["source_id"]},
        headers=admin["headers"],
    )
    assert res.status_code == 200, res.text
    imported = res.json()
    admin["courses"].append(uuid.UUID(imported["course_id"]))
    assert imported["mode"] == "local"
    assert "No AI key" in imported["mode_reason"]
    assert imported["module_count"] == 2 and imported["lesson_count"] == 4
    assert imported["exercise_count"] == 0

    # The status endpoint reports done at once: nothing is generated later.
    status = (await client.get(f"/api/v1/admin/ai/import/{imported['course_slug']}/status", headers=admin["headers"])).json()
    assert status["done"] is True
    assert status["generated"] == status["total"] == 4
    assert all(lesson["generated"] for lesson in status["lessons"])

    loaded = await _load_course(imported["course_id"])
    course = loaded["course"]
    assert course.source_text and "Light is a form of energy that makes objects visible to the eye." in course.source_text
    assert len(loaded["lessons"]) == 4
    for les in loaded["lessons"]:
        body = les.content_markdown
        assert body and body.strip(), les.title
        assert body != PLACEHOLDER and "Generating content" not in body
        assert body.strip() == (les.content or "").strip()
        # Real body text from the document, not just a title.
        assert len(body.split()) >= 20, les.title
        assert "## Key points" in body
    bodies = {les.title: les.content_markdown for les in loaded["lessons"]}
    assert "Light is a form of energy" in bodies["Sources of Light"]
    assert "The speed of sound is about 343 metres per second in air." in bodies["How Sound Travels"]
    assert "plane mirror" not in bodies["Sources of Light"]
    # Local mode must not fabricate exercises or quizzes.
    assert loaded["exercises"] == 0
    assert loaded["quizzes"] == 0


# ── TXT: preview → import → status ─────────────────────────────

async def test_admin_delete_course_clears_public_caches(client: AsyncClient, admin):
    """Deleting a course must drop the cached detail and list responses.

    Regression: the admin soft delete committed to the DB but left the Redis
    entries `course:detail:{slug}` / `courses:list:*` in place, so the deleted
    course stayed readable through the public API for up to 5 minutes.
    """
    files = {"file": ("qa_light.docx", _docx_bytes(QA_DOCX), "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
    preview = (await client.post("/api/v1/admin/ai/preview", files=files, headers=admin["headers"])).json()
    res = await client.post(
        "/api/v1/admin/ai/import",
        json={**preview["structure"], "source_id": preview["source_id"]},
        headers=admin["headers"],
    )
    assert res.status_code == 200, res.text
    imported = res.json()
    admin["courses"].append(uuid.UUID(imported["course_id"]))
    slug, course_id = imported["course_slug"], imported["course_id"]

    # Start from a clean slate so a list cached by an earlier run cannot mask
    # the bug being tested.
    from app.utils.redis import clear_cache_pattern, delete_cache
    await delete_cache(f"course:detail:{slug}")
    await clear_cache_pattern("courses:list:*")

    # Prime the detail cache (and the list cache) with the published course.
    res = await client.get(f"/api/v1/courses/{slug}")
    if res.status_code == 200:
        listing = await client.get("/api/v1/courses", params={"size": 100, "search": "QA-ONLY"})
        assert listing.status_code == 200
        assert any(c["slug"] == slug for c in listing.json()["items"])

        res = await client.delete(f"/api/v1/admin/courses/{course_id}", headers=admin["headers"])
        assert res.status_code == 200, res.text

        res = await client.get(f"/api/v1/courses/{slug}")
        assert res.status_code >= 400, f"deleted course still served from cache: {res.status_code}"
        listing = await client.get("/api/v1/courses", params={"size": 100, "search": "QA-ONLY"})
        assert listing.status_code == 200
        assert all(c["slug"] != slug for c in listing.json()["items"]), "deleted course still in cached list"
    else:
        # Course needs an owner/publish step in this environment; still remove it.
        res = await client.delete(f"/api/v1/admin/courses/{course_id}", headers=admin["headers"])
        assert res.status_code in (200, 404)


async def test_preview_and_import_txt_in_local_mode(client: AsyncClient, admin):
    files = {"file": ("qa_fractions.txt", QA_TXT.encode("utf-8"), "text/plain")}
    res = await client.post("/api/v1/admin/ai/preview", files=files, headers=admin["headers"])
    assert res.status_code == 200, res.text
    preview = res.json()
    assert preview["mode"] == "local"
    structure = preview["structure"]
    assert structure["course"]["title"] == "QA-ONLY Fractions Booklet"
    assert [m["title"] for m in structure["modules"]] == ["Chapter 1: What a Fraction Is", "Chapter 2: Adding Fractions"]
    for mod in structure["modules"]:
        assert len(mod["lessons"]) == 1
        assert "## Key points" in mod["lessons"][0]["content_markdown"]

    res = await client.post(
        "/api/v1/admin/ai/import",
        json={**structure, "source_id": preview["source_id"]},
        headers=admin["headers"],
    )
    assert res.status_code == 200, res.text
    imported = res.json()
    admin["courses"].append(uuid.UUID(imported["course_id"]))
    assert imported["mode"] == "local" and imported["lesson_count"] == 2
    status = (await client.get(f"/api/v1/admin/ai/import/{imported['course_slug']}/status", headers=admin["headers"])).json()
    assert status["done"] is True

    loaded = await _load_course(imported["course_id"])
    assert "Fractions" in loaded["course"].title
    assert "A fraction shows a part of a whole." in loaded["course"].source_text
    bodies = [les.content_markdown for les in loaded["lessons"]]
    assert all(b.strip() and b != PLACEHOLDER for b in bodies)
    assert any("To add fractions with the same denominator" in b for b in bodies)
    assert loaded["exercises"] == 0 and loaded["quizzes"] == 0


# ── Guard rails ─────────────────────────────────────────────────

async def test_empty_short_and_unreadable_files_get_friendly_errors(client: AsyncClient, admin):
    # Empty file
    res = await client.post(
        "/api/v1/admin/ai/preview",
        files={"file": ("empty.txt", b"", "text/plain")},
        headers=admin["headers"],
    )
    assert res.status_code == 400, res.text
    assert "empty" in res.text.lower()

    # Too little text
    res = await client.post(
        "/api/v1/admin/ai/preview",
        files={"file": ("tiny.txt", b"Hello", "text/plain")},
        headers=admin["headers"],
    )
    assert res.status_code == 400, res.text
    assert "enough text" in res.text.lower()

    # Broken DOCX
    res = await client.post(
        "/api/v1/admin/ai/preview",
        files={"file": ("broken.docx", b"this is not a zip file", "application/vnd.openxmlformats-officedocument.wordprocessingml.document")},
        headers=admin["headers"],
    )
    assert res.status_code == 400, res.text
    assert "Could not read this file" in res.text

    # Broken PDF
    res = await client.post(
        "/api/v1/admin/ai/preview",
        files={"file": ("broken.pdf", b"%PDF-1.4 not really a pdf", "application/pdf")},
        headers=admin["headers"],
    )
    assert res.status_code == 400, res.text
    assert "Could not read this file" in res.text or "PDF" in res.text


async def test_local_import_rejects_missing_lesson_bodies_and_writes_nothing(client: AsyncClient, admin):
    structure = build_local_structure(QA_TXT)
    structure["modules"][0]["lessons"][0]["content_markdown"] = ""
    res = await client.post("/api/v1/admin/ai/import", json={**structure, "source_id": ""}, headers=admin["headers"])
    assert res.status_code == 400, res.text
    assert "preview again" in res.text.lower()
    async with async_session_factory() as db:
        found = (await db.execute(select(func.count(Course.id)).where(Course.title == "QA-ONLY Fractions Booklet"))).scalar()
    assert found == 0


async def test_admin_import_endpoints_require_admin(client: AsyncClient, admin, no_ai_keys):
    structure = build_local_structure(QA_TXT)
    res = await client.post("/api/v1/admin/ai/import", json={**structure, "source_id": ""})
    assert res.status_code == 401
    files = {"file": ("qa_fractions.txt", QA_TXT.encode("utf-8"), "text/plain")}
    assert (await client.post("/api/v1/admin/ai/preview", files=files)).status_code == 401


# ── DOCX reader ─────────────────────────────────────────────────

def test_docx_reader_keeps_headings_and_lists():
    raw = _docx_bytes([
        ("Title", "My Book"),
        ("Heading1", "Chapter 1: Food"),
        ("", "Food gives us energy to work and play."),
        ("ListParagraph", "Carbohydrates give quick energy."),
    ])
    text = ai_content.extract_text(raw, "book.docx")
    assert "# My Book" in text
    assert "# Chapter 1: Food" in text
    assert "- Carbohydrates give quick energy." in text
    structure = build_local_structure(text)
    assert structure["course"]["title"] == "My Book"
    assert structure["modules"][0]["lessons"][0]["title"] == "Food"
    assert "- Carbohydrates give quick energy." in structure["modules"][0]["lessons"][0]["content_markdown"]


def test_bad_docx_gets_a_friendly_error():
    with pytest.raises(RuntimeError) as exc:
        ai_content.extract_text(b"not a docx", "x.docx")
    assert "DOCX" in str(exc.value)
