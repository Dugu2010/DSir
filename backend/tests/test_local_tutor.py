"""Tests for the local AI Tutor (no AI key, answers from course notes)."""

import uuid

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, select

from app.config import get_settings
from app.database import async_session_factory
from app.main import app
from app.models import AIConversation, Course, User
from app.services.local_tutor import EMPTY_MATCH_INTRO, answer_from_notes


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c


async def _database_available() -> bool:
    try:
        async with async_session_factory() as db:
            await db.execute(select(Course.id).limit(1))
        return True
    except Exception:  # noqa: BLE001
        return False


def _any_ai_key_set() -> bool:
    settings = get_settings()
    return bool(settings.GEMINI_API_KEY or settings.OPENAI_API_KEY or settings.ANTHROPIC_API_KEY)


# ── Pure tests (no database) ────────────────────────────────────

SAMPLE_LESSON = {
    "title": "Photosynthesis in Plants",
    "lesson_slug": "photosynthesis-in-plants",
    "course_title": "Class 11 Biology",
    "course_slug": "class-11-biology",
    "module_title": "Plant Processes",
    "description": "How green plants make food.",
    "learning_objectives": ["Write the photosynthesis equation"],
    "content_markdown": (
        "# Photosynthesis in Plants\n\n"
        "## What happens\n\n"
        "Photosynthesis is the process by which green plants use sunlight, water and carbon dioxide "
        "to make glucose and release oxygen.\n\n"
        "## Formula\n\n"
        "```text\n6CO2 + 6H2O = C6H12O6 + 6O2\n```\n\n"
        "## Quick revision\n\n"
        "Plants use light energy to turn carbon dioxide and water into glucose. Chlorophyll captures the light.\n"
    ),
    "exercises": [{"id": "ex-1", "title": "Name the gas released"}],
}


def test_local_answer_uses_definition_key_points_formula_and_links():
    answer = answer_from_notes("what is photosynthesis", [SAMPLE_LESSON])
    assert answer.matched is True
    assert answer.source == "lesson"
    assert "Photosynthesis is the process by which green plants" in answer.text
    assert "**Key points**" in answer.text
    assert "**Formula**" in answer.text
    assert "6CO2 + 6H2O = C6H12O6 + 6O2" in answer.text
    assert "[Lesson: Photosynthesis in Plants](/courses/class-11-biology/learn?lesson=photosynthesis-in-plants)" in answer.text
    assert "[Practice: Name the gas released](/practice/ex-1)" in answer.text


def test_local_answer_says_when_nothing_is_close():
    answer = answer_from_notes("who won the 2011 cricket world cup", [SAMPLE_LESSON])
    assert answer.matched is False
    assert answer.text.startswith(EMPTY_MATCH_INTRO)
    # No invented facts from outside the notes.
    assert "cricket" not in answer.text.lower() or "not find" in answer.text.lower()
    assert "world cup" not in answer.text.lower()


def test_local_answer_points_to_the_closest_chapter():
    answer = answer_from_notes("what is photosynthesis process", [SAMPLE_LESSON])
    # "process" is a soft word; photosynthesis matches the chapter, so this is
    # either answered from the notes or points at the closest chapter.
    if answer.matched:
        assert answer.source == "lesson"
    else:
        assert "closest chapter" in answer.text.lower()
        assert "[Open the chapter](/courses/class-11-biology/learn?lesson=photosynthesis-in-plants)" in answer.text


def test_local_answer_greets_without_guessing():
    answer = answer_from_notes("hello", [SAMPLE_LESSON])
    assert answer.matched is False
    assert "course notes" in answer.text


def test_local_answer_uses_revision_sheet_format_when_matching():
    sheet = {
        "title": "Writing Skills — Revision Sheet",
        "summary": "Formats and marking points for notices, letters and reports.",
        "course_title": "Class 11 English",
        "course_slug": "class-11-english",
        "module_title": "Writing Skills",
        "tags": ["letter"],
        "sections": [
            {
                "heading": "Formats",
                "items": [
                    {
                        "kind": "formula",
                        "text": "FORMAL LETTER (business / letter to the editor)\n\nSender's address\nDate\nYours faithfully,\nName",
                    }
                ],
            },
            {
                "heading": "Marking and language",
                "items": [
                    {"kind": "point", "text": "Letter: formal letters follow the given points."},
                    {"kind": "point", "text": "Marking: format 1, content 2, expression 2."},
                ],
            },
        ],
        "module_lessons": [{"title": "Writing Skills", "slug": "writing-skills"}],
        "module_exercises": [{"id": "ex-9", "title": "Formal letter format"}],
    }
    answer = answer_from_notes("how do I write a business letter", [SAMPLE_LESSON], [sheet])
    assert answer.matched is True
    assert answer.source == "revision"
    assert "FORMAL LETTER" in answer.text
    assert "Yours faithfully" in answer.text
    assert "[Chapter: Writing Skills](/courses/class-11-english/learn?lesson=writing-skills)" in answer.text
    assert "[Practice: Formal letter format](/practice/ex-9)" in answer.text


def _lesson(title: str, module_title: str, body: str) -> dict:
    return {
        "title": title,
        "lesson_slug": title.lower().replace(" ", "-"),
        "course_title": "Class 11 Test",
        "course_slug": "class-11-test",
        "module_title": module_title,
        "description": "",
        "learning_objectives": [],
        "content_markdown": body,
        "exercises": [{"id": "ex-1", "title": "Try it"}],
    }


def test_question_terms_keep_hyphenated_compounds():
    from app.services.local_tutor import question_terms

    assert "ebusiness" in question_terms("meaning of e-business")
    assert "ecommerce" in question_terms("what is e-commerce")


def test_local_answer_keeps_e_business_apart_from_business():
    business = _lesson(
        "Nature and Purpose of Business",
        "Nature of Business",
        "## Business\n\nBusiness is any economic activity. Business earns profit. "
        "Business risk is part of business. Business, business, business.",
    )
    ebusiness = _lesson(
        "e-Business, e-Commerce and Outsourcing",
        "Emerging Modes",
        "## e-business\n\ne-business is the use of electronic networks to conduct business. "
        "e-commerce is a part of e-business.",
    )
    answer = answer_from_notes("meaning of e-business", [business, ebusiness], [])
    assert answer.matched is True
    assert answer.title == "e-Business, e-Commerce and Outsourcing"
    assert "e-business is the use of electronic networks" in answer.text


def test_local_answer_keeps_a_two_word_phrase_together():
    cash_book = _lesson(
        "Cash Book and Petty Cash",
        "Recording of Transactions",
        "## Cash Book\n\nA cash book records cash receipts and payments. "
        "Keep the cash book up to date. Book every receipt. Book every payment.",
    )
    intro = _lesson(
        "Meaning, Objectives and Users of Accounting",
        "Introduction to Accounting",
        "## Book-keeping\n\nBook-keeping is the first stage of accounting. "
        "Book-keeping records transactions in a systematic way.",
    )
    answer = answer_from_notes("what is meant by book keeping", [cash_book, intro], [])
    assert answer.matched is True
    assert answer.title == "Meaning, Objectives and Users of Accounting"


def test_local_answer_does_not_answer_from_one_shared_word():
    market = _lesson(
        "Market Equilibrium and Price Controls",
        "Perfect Competition",
        "## Market equilibrium\n\nMarket demand equals market supply at the equilibrium price. "
        "The market clears at this price.",
    )
    answer = answer_from_notes("what is the money market", [market], [])
    assert answer.matched is False
    assert answer.text.startswith(EMPTY_MATCH_INTRO)


# ── API tests (seeded database, no AI key) ──────────────────────

async def _make_user() -> dict:
    from app.utils.security import create_access_token, hash_password

    suffix = uuid.uuid4().hex[:10]
    user = User(
        id=uuid.uuid4(),
        email=f"qa.tutor.{suffix}@example.com",
        username=f"qatutor{suffix}",
        display_name="QA Tutor",
        password_hash=hash_password("Str0ng!Passw0rd"),
    )
    async with async_session_factory() as db:
        db.add(user)
        await db.commit()
    token = create_access_token(str(user.id), "student")
    return {"id": user.id, "headers": {"Authorization": f"Bearer {token}"}}


async def _cleanup(user_id) -> None:
    async with async_session_factory() as db:
        await db.execute(delete(AIConversation).where(AIConversation.user_id == user_id))
        await db.execute(delete(User).where(User.id == user_id))
        await db.commit()


async def test_tutor_mode_endpoint_reports_local_without_key(client: AsyncClient):
    response = await client.get("/api/v1/ai/mode")
    assert response.status_code == 200
    body = response.json()
    if _any_ai_key_set():
        assert body["mode"] == "ai"
    else:
        assert body["mode"] == "local"
        assert body["label"] == "From your course notes"
        assert "no network call" in body["reason"].lower()


@pytest.mark.parametrize(
    "question,expected",
    [
        ("what is a trial balance", ["Preparing a Trial Balance", "**Definition**", "**Key points**", "**Format**"]),
        ("explain accounting equation", ["Source Documents and the Accounting Equation", "**Formula**", "Assets = Liabilities + Capital"]),
        (
            "difference between capital and revenue expenditure",
            ["Capital vs Revenue, and the Trading Account", "**Capital expenditure**", "**Revenue expenditure**"],
        ),
        ("what is elasticity of demand", ["Consumer Equilibrium, Demand and Elasticity", "Ed measures how responsive", "**Formula**"]),
        ("how do I write a business letter", ["Writing Skills — Revision Sheet", "FORMAL LETTER", "Yours faithfully"]),
        ("what is a loop in Python", ["Decisions, Loops and Dry Runs", "**while loop:**", "**Example**", "print(total)"]),
        (
            "journal entries and posting",
            ["Journal Entries and Posting", "**Definition**", "**Key points**", "**Format**", "JOURNAL"],
        ),
        (
            "depreciation straight line and written down value",
            [
                "Depreciation — Straight-Line and Written-Down-Value Methods",
                "**Definition**",
                "**Formula**",
                "Opening book value",
            ],
        ),
        (
            "what is bank reconciliation statement",
            ["Causes of Difference and the BRS Format", "**Definition**", "Bank Reconciliation Statement (BRS)", "**Example**"],
        ),
        (
            "difference between cost accounting and financial accounting",
            ["Cost Accounting vs Financial Accounting", "**Definition**", "**Key points**", "**Format**", "Cost accounting"],
        ),
        (
            "demand and supply shifts",
            ["Demand and Supply Shifts", "**Definition**", "**Key points**", "**Example**", "Equilibrium"],
        ),
        (
            "forms of business organisation",
            ["Forms of Business Organisation Compared", "**Definition**", "**Key points**"],
        ),
        (
            "sole proprietor vs partnership vs company",
            [
                "Forms of Business Organisation Compared",
                "**Sole proprietorship:**",
                "**Partnership:**",
                "**Joint stock company:**",
            ],
        ),
        (
            "python lists vs tuples",
            ["Lists, Tuples and Their Methods", "**Definition**", "**Key points**", "**Formula**", "tuple"],
        ),
        (
            "meaning of e-business",
            ["e-Business, e-Commerce and Outsourcing", "**Definition**", "use of electronic networks"],
        ),
        (
            "what is meant by book keeping",
            ["Meaning, Objectives and Users of Accounting", "**Definition**", "Book-keeping"],
        ),
        (
            "what is a multinational company",
            ["Public, Private and Global Enterprises", "**Definition**", "multinational"],
        ),
    ],
)
async def test_local_tutor_answers_common_questions(client: AsyncClient, question: str, expected: list[str]):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available for the local tutor check")
    if _any_ai_key_set():
        pytest.skip("An AI key is set, so the tutor is not in local mode")
    user = await _make_user()
    try:
        conv = await client.post("/api/v1/ai/conversations", json={"assistant_type": "tutor"}, headers=user["headers"])
        assert conv.status_code == 201, conv.text
        conv_id = conv.json()["id"]

        response = await client.post(
            f"/api/v1/ai/conversations/{conv_id}/messages",
            json={"content": question},
            headers=user["headers"],
        )
        assert response.status_code == 200, response.text
        message = response.json()
        assert message["role"] == "assistant"
        assert message["mode"] == "local"
        for piece in expected:
            assert piece in message["content"], f"missing {piece!r} in: {message['content']}"
        # A link to a lesson (or chapter) and to practice.
        assert "](/courses/" in message["content"]
        assert "](/practice/" in message["content"]

        stored = await client.get(f"/api/v1/ai/conversations/{conv_id}/messages", headers=user["headers"])
        modes = [m["mode"] for m in stored.json() if m["role"] == "assistant"]
        assert modes == ["local"]
    finally:
        await _cleanup(user["id"])


async def test_local_tutor_does_not_invent_an_answer(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available for the local tutor check")
    if _any_ai_key_set():
        pytest.skip("An AI key is set, so the tutor is not in local mode")
    user = await _make_user()
    try:
        conv = await client.post("/api/v1/ai/conversations", json={"assistant_type": "tutor"}, headers=user["headers"])
        conv_id = conv.json()["id"]
        response = await client.post(
            f"/api/v1/ai/conversations/{conv_id}/messages",
            json={"content": "who won the 2011 cricket world cup"},
            headers=user["headers"],
        )
        body = response.json()
        assert body["mode"] == "local"
        assert "I could not find this in your course notes" in body["content"]
        assert "cricket" not in body["content"].lower()
        assert "2011" not in body["content"]
    finally:
        await _cleanup(user["id"])
