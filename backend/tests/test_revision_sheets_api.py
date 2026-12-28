"""Tests for the Revision area's revision sheets.

The content tests are pure: they check the seed content against the curricula.
The API tests run against the configured PostgreSQL database with throwaway
learners, courses, modules and sheets that are deleted afterwards.
"""

import uuid

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, select

from app.content.curricula import CURRICULA
from app.content.revision import REVISION_SHEETS, REVISION_TAG, SUBJECT_NAMES, iter_sheets, tags_for
from app.database import async_session_factory
from app.main import app
from app.models import (
    ContentStatus,
    Course,
    DifficultyLevel,
    Module,
    RevisionSheet,
    User,
)
from app.utils.security import create_access_token, hash_password

LIVE_SUBJECTS = {
    "cbse-class-11-accountancy": "accountancy",
    "cbse-class-11-business-studies": "business-studies",
    "cbse-class-11-economics": "economics",
    "cbse-class-11-english-core": "english-core",
    "cbse-class-11-computer-science": "computer-science",
}


# ── Content tests (no database) ─────────────────────────────────

def test_every_live_cbse_subject_has_sheets():
    assert set(REVISION_SHEETS) == set(LIVE_SUBJECTS)
    for slug, subject in LIVE_SUBJECTS.items():
        assert SUBJECT_NAMES[slug]
        assert REVISION_SHEETS[slug], slug


def test_every_module_has_exactly_one_sheet():
    for subject in LIVE_SUBJECTS.values():
        curriculum = CURRICULA[subject]
        module_slugs = [module["slug"] for module in curriculum.modules]
        sheet_slugs = [sheet["module_slug"] for sheet in REVISION_SHEETS[curriculum.course_slug]]
        assert sheet_slugs == module_slugs, curriculum.course_slug


def test_every_sheet_is_short_and_exam_focused():
    for course_slug, sheet in iter_sheets():
        count = 0
        for section in sheet["sections"]:
            assert section["heading"].strip(), sheet["module_slug"]
            assert section["items"], (sheet["module_slug"], section["heading"])
            for item in section["items"]:
                assert item["kind"] in ("point", "formula"), (sheet["module_slug"], item)
                assert item["text"].strip(), (sheet["module_slug"], section["heading"])
                count += 1
        assert count == sheet["item_count"], sheet["module_slug"]
        assert 10 <= count <= 20, (sheet["module_slug"], count)
        assert sheet["title"].strip() and sheet["summary"].strip()


def test_sheets_are_tagged_revision_sheet_with_subject_and_module():
    for course_slug, sheet in iter_sheets():
        tags = tags_for(course_slug, sheet)
        assert REVISION_TAG in tags
        assert "cbse-class-11" in tags
        assert SUBJECT_NAMES[course_slug].lower().replace(" ", "-") in tags
        assert f"module:{sheet['module_slug']}" in tags
        assert len(tags) == len(set(tags))


def test_required_formulas_and_formats_are_present():
    def formulas(slug: str) -> str:
        return "\n".join(
            item["text"]
            for sheet in REVISION_SHEETS[slug]
            for section in sheet["sections"]
            for item in section["items"]
            if item["kind"] == "formula"
        )

    def by_module(slug: str, module_slug: str) -> str:
        sheet = next(s for s in REVISION_SHEETS[slug] if s["module_slug"] == module_slug)
        return "\n".join(
            item["text"] for section in sheet["sections"] for item in section["items"]
        )

    accountancy = formulas("cbse-class-11-accountancy")
    # Journal format and rules, ledger format, trial balance, depreciation, BRS, final accounts.
    journal = by_module("cbse-class-11-accountancy", "recording-transactions-journal")
    assert "Particulars" in journal and "Debit" in journal and "Credit" in journal
    assert "Debit the receiver" in journal
    assert "Dr." in by_module("cbse-class-11-accountancy", "recording-transactions-ledger-books")
    assert "Total Debit = Total Credit" in by_module("cbse-class-11-accountancy", "trial-balance-and-rectification")
    assert "Cost − Scrap Value" in accountancy and "Opening Book Value × Rate" in accountancy
    assert "Balance as per pass book" in accountancy
    assert "Gross Profit = Net Sales" in accountancy and "Balance Sheet" in accountancy

    economics = formulas("cbse-class-11-economics")
    assert "Elasticity of demand" in economics and "Elasticity of supply" in economics
    assert "Laspeyres" in economics and "Paasche" in economics and "Fisher" in economics
    assert "Mean = ΣX / N" in economics and "Median = L" in economics
    assert "r = Σxy" in economics and "ρ = 1 − (6 ΣD²)" in economics

    compsci = formulas("cbse-class-11-computer-science")
    assert "AND:" in compsci and "NAND" in compsci
    assert "s[start:stop:step]" in compsci
    assert "d.get('x', 0)" in compsci and "import math" in compsci
    assert "for i in range" in compsci

    english = formulas("cbse-class-11-english-core")
    assert "NOTICE" in english and "Dear Sir/Madam" in english


# ── API tests against the real database ─────────────────────────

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


async def _make_user(label: str) -> dict:
    suffix = uuid.uuid4().hex[:10]
    user = User(
        id=uuid.uuid4(),
        email=f"qa.sheets.{label}.{suffix}@example.com",
        username=f"qasheets{label[:4]}{suffix}",
        display_name="Sheets QA",
        password_hash=hash_password("Str0ng!Passw0rd"),
    )
    async with async_session_factory() as db:
        db.add(user)
        await db.commit()
    return {"id": user.id, "headers": {"Authorization": f"Bearer {create_access_token(str(user.id), 'student')}"}}


def _sheet_payload(module_slug: str) -> list[dict]:
    return [
        {
            "heading": "Key formulas",
            "items": [
                {"kind": "formula", "text": "Gross Profit = Net Sales − Cost of Goods Sold"},
                {"kind": "point", "text": "Direct expenses are debited to the Trading Account."},
            ],
        },
        {
            "heading": "Quick points",
            "items": [{"kind": "point", "text": "Balance Sheet totals must agree."}],
        },
    ]


@pytest.fixture
async def fixtures(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available for the revision sheets check")
    suffix = uuid.uuid4().hex[:8]
    users = [await _make_user("one"), await _make_user("two")]
    course_ids: list[uuid.UUID] = []
    sheets: dict[str, uuid.UUID] = {}

    async with async_session_factory() as db:
        async def add_course(key: str, status: ContentStatus, deleted: bool = False) -> uuid.UUID:
            course = Course(
                id=uuid.uuid4(),
                title=f"CBSE Class 11 QA Subject {suffix}",
                slug=f"qa-sheets-{key}-{suffix}",
                description="Throwaway course for the revision sheet test.",
                difficulty=DifficultyLevel.BEGINNER,
                status=status,
                deleted_at=None,
            )
            db.add(course)
            await db.flush()
            module = Module(
                id=uuid.uuid4(),
                course_id=course.id,
                title=f"QA Chapter {key}",
                slug=f"chapter-{key}",
                description="Throwaway module.",
                display_order=1,
            )
            db.add(module)
            await db.flush()
            sheet = RevisionSheet(
                id=uuid.uuid4(),
                course_id=course.id,
                module_id=module.id,
                title=f"QA Chapter {key} — Revision Sheet",
                summary="Two short sections for the API test.",
                sections=_sheet_payload(module.slug),
                item_count=3,
                tags=["revision-sheet", "cbse-class-11", "qa", f"module:{module.slug}"],
            )
            db.add(sheet)
            await db.commit()
            course_ids.append(course.id)
            sheets[key] = sheet.id
            return sheet.id

        await add_course("live", ContentStatus.PUBLISHED)
        await add_course("draft", ContentStatus.DRAFT)
        await add_course("archived", ContentStatus.ARCHIVED)
        live_course_slug = f"qa-sheets-live-{suffix}"
        live_module = (
            await db.execute(select(Module).where(Module.id == (
                await db.execute(select(RevisionSheet.module_id).where(RevisionSheet.id == sheets["live"]))
            ).scalar_one()))
        ).scalar_one()
        # Soft-deleted module in the live course: its sheet must disappear too.
        dead_module = Module(
            id=uuid.uuid4(),
            course_id=course_ids[0],
            title="QA Deleted Chapter",
            slug=f"chapter-deleted-{suffix}",
            description="Soft-deleted module.",
            deleted_at=__import__("datetime").datetime.now(__import__("datetime").timezone.utc),
        )
        db.add(dead_module)
        await db.flush()
        dead_sheet = RevisionSheet(
            id=uuid.uuid4(),
            course_id=course_ids[0],
            module_id=dead_module.id,
            title="QA Deleted Chapter — Revision Sheet",
            summary="Must not be listed.",
            sections=[],
            item_count=0,
            tags=["revision-sheet"],
        )
        db.add(dead_sheet)
        await db.commit()
        sheets["deleted-module"] = dead_sheet.id

    yield {"users": users, "sheets": sheets, "course_slug": live_course_slug, "live_module": live_module}

    async with async_session_factory() as db:
        for course_id in course_ids:
            await db.execute(delete(Course).where(Course.id == course_id))
        for user in users:
            await db.execute(delete(User).where(User.id == user["id"]))
        await db.commit()


async def test_sheets_require_login(client: AsyncClient):
    assert (await client.get("/api/v1/revision/sheets")).status_code == 401
    assert (await client.get(f"/api/v1/revision/sheets/{uuid.uuid4()}")).status_code == 401


async def test_list_by_course_returns_only_live_sheets_of_that_course(client: AsyncClient, fixtures):
    headers = fixtures["users"][0]["headers"]
    slug = fixtures["course_slug"]

    response = await client.get(f"/api/v1/revision/sheets?course={slug}", headers=headers)
    assert response.status_code == 200, response.text
    sheets = response.json()
    assert [s["id"] for s in sheets] == [str(fixtures["sheets"]["live"])]

    sheet = sheets[0]
    assert sheet["course_slug"] == slug
    assert sheet["subject"] == "QA Subject " + slug.rsplit("-", 1)[-1]
    assert sheet["module_slug"] == "chapter-live"
    assert sheet["module_title"] == "QA Chapter live"
    assert sheet["title"] == "QA Chapter live — Revision Sheet"
    assert sheet["tags"][0] == "revision-sheet"
    assert sheet["section_count"] == 2
    assert sheet["item_count"] == 3
    assert sheet["headings"] == ["Key formulas", "Quick points"]
    assert "sections" not in sheet  # the list stays light; the reading view fetches one sheet


async def test_list_shows_published_sheets_and_hides_draft_archived_and_deleted(client: AsyncClient, fixtures):
    headers = fixtures["users"][0]["headers"]
    everything = (await client.get("/api/v1/revision/sheets", headers=headers)).json()
    ids = {s["id"] for s in everything}
    assert str(fixtures["sheets"]["live"]) in ids
    assert str(fixtures["sheets"]["draft"]) not in ids
    assert str(fixtures["sheets"]["archived"]) not in ids
    assert str(fixtures["sheets"]["deleted-module"]) not in ids
    # Ordering: subject (course title) then module order.
    subjects = [s["subject"] for s in everything]
    assert subjects == sorted(subjects)


async def test_unknown_course_filter_returns_empty_list(client: AsyncClient, fixtures):
    headers = fixtures["users"][0]["headers"]
    response = await client.get("/api/v1/revision/sheets?course=no-such-course-xyz", headers=headers)
    assert response.status_code == 200
    assert response.json() == []


async def test_get_one_sheet_returns_sections_with_kinds(client: AsyncClient, fixtures):
    headers = fixtures["users"][0]["headers"]
    sheet_id = fixtures["sheets"]["live"]

    response = await client.get(f"/api/v1/revision/sheets/{sheet_id}", headers=headers)
    assert response.status_code == 200, response.text
    sheet = response.json()
    assert sheet["id"] == str(sheet_id)
    assert sheet["module_id"] == str(fixtures["live_module"].id)
    assert sheet["sections"] == _sheet_payload("chapter-live")
    assert sheet["sections"][0]["items"][0] == {
        "kind": "formula",
        "text": "Gross Profit = Net Sales − Cost of Goods Sold",
    }


async def test_unknown_or_hidden_sheet_ids(client: AsyncClient, fixtures):
    headers = fixtures["users"][0]["headers"]

    missing = await client.get(f"/api/v1/revision/sheets/{uuid.uuid4()}", headers=headers)
    assert missing.status_code == 404
    assert "Revision sheet not found" in missing.text

    # A sheet of a draft course or of a deleted module is not visible.
    for hidden in ("draft", "archived", "deleted-module"):
        response = await client.get(f"/api/v1/revision/sheets/{fixtures['sheets'][hidden]}", headers=headers)
        assert response.status_code == 404, hidden

    bad = await client.get("/api/v1/revision/sheets/not-a-uuid", headers=headers)
    assert bad.status_code == 422


async def test_sheets_have_no_per_user_state(client: AsyncClient, fixtures):
    """Sheets are shared content: both learners see exactly the same sheet."""
    first, second = fixtures["users"]
    sheet_id = fixtures["sheets"]["live"]

    one = (await client.get(f"/api/v1/revision/sheets/{sheet_id}", headers=first["headers"])).json()
    two = (await client.get(f"/api/v1/revision/sheets/{sheet_id}", headers=second["headers"])).json()
    assert one == two

    columns = set(RevisionSheet.__table__.columns.keys())
    assert not {"user_id", "is_read", "is_bookmarked", "is_favourite", "last_viewed_at"} & columns
