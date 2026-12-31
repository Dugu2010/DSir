"""Tests for the weakest-chapter summary on a quiz/mock result (round 11).

The result payload groups the paper's questions by chapter, scores each
chapter by the share answered correctly, and reports the weakest chapter with
at least one wrong answer plus a practice link for it. These tests use a
throwaway learner on a seeded mock paper and remove the learner afterwards.
"""

import uuid

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, select

from app.api.quizzes import _weakest_chapter
from app.database import async_session_factory
from app.main import app
from app.models import Quiz, User
from app.utils.security import create_access_token, hash_password


@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


async def _database_available() -> bool:
    try:
        async with async_session_factory() as db:
            await db.execute(select(Quiz.id).limit(1))
        return True
    except Exception:  # noqa: BLE001
        return False


async def _make_user() -> dict:
    suffix = uuid.uuid4().hex[:10]
    user = User(
        id=uuid.uuid4(),
        email=f"qa.mockstudy.{suffix}@example.com",
        username=f"qamock{suffix}",
        display_name="QA Mock Study",
        password_hash=hash_password("Str0ng!Passw0rd"),
    )
    async with async_session_factory() as db:
        db.add(user)
        await db.commit()
    token = create_access_token(str(user.id), "student")
    return {"id": user.id, "headers": {"Authorization": f"Bearer {token}"}}


# ── Pure helper ────────────────────────────────────────────────

class _FakeResult:
    def __init__(self, value):
        self._value = value

    def scalar_one_or_none(self):
        return self._value


class _FakeDb:
    """Stands in for the AsyncSession: the only query is the practice lookup."""

    def __init__(self, exercise_id):
        self.exercise_id = exercise_id

    async def execute(self, _stmt):
        return _FakeResult(self.exercise_id)


def _chapters():
    la, lb, lc = (str(uuid.uuid4()) for _ in range(3))
    return {
        "q1": {"chapter_title": "Chapter A", "chapter_href": "/courses/c/learn?lesson=la", "course_slug": "c", "lesson_id": la},
        "q2": {"chapter_title": "Chapter A", "chapter_href": "/courses/c/learn?lesson=la", "course_slug": "c", "lesson_id": la},
        "q3": {"chapter_title": "Chapter B", "chapter_href": "/courses/c/learn?lesson=lb", "course_slug": "c", "lesson_id": lb},
        "q4": {"chapter_title": "Chapter C", "chapter_href": "/courses/c/learn?lesson=lc", "course_slug": "c", "lesson_id": lc},
        "q5": {"chapter_title": "Chapter C", "chapter_href": "/courses/c/learn?lesson=lc", "course_slug": "c", "lesson_id": lc},
    }


@pytest.mark.asyncio
async def test_weakest_chapter_summary_picks_lowest_accuracy_and_practice_link():
    feedback = [
        {"question_id": "q1", "correct": True},
        {"question_id": "q2", "correct": False},   # A: 1 of 2 = 50%
        {"question_id": "q3", "correct": False},   # B: 0 of 1 = 0%
        {"question_id": "q4", "correct": True},
        {"question_id": "q5", "correct": True},    # C: fully correct -> not a candidate
    ]
    exercise_id = uuid.uuid4()
    summary = await _weakest_chapter(_FakeDb(exercise_id), _chapters(), feedback)
    assert summary is not None
    assert summary.chapter_title == "Chapter B"
    assert (summary.correct, summary.total, summary.accuracy) == (0, 1, 0.0)
    assert summary.lesson_href == "/courses/c/learn?lesson=lb"
    assert summary.practice_href == f"/practice/{exercise_id}"

    # Without a practice exercise for the chapter, fall back to the subject list.
    fallback = await _weakest_chapter(_FakeDb(None), _chapters(), feedback)
    assert fallback.practice_href == "/practice?course=c"

    # A perfect paper has no weakest chapter.
    all_right = [{"question_id": k, "correct": True} for k in ("q1", "q2", "q3")]
    assert await _weakest_chapter(_FakeDb(exercise_id), _chapters(), all_right) is None


# ── End to end on a seeded mock paper ──────────────────────────

async def test_mock_result_reports_weakest_chapter_with_lesson_and_practice(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available for the mock result check")

    async with async_session_factory() as db:
        quiz = (
            await db.execute(
                select(Quiz).where(Quiz.kind == "mock_exam", Quiz.course_id.is_not(None)).order_by(Quiz.title).limit(1)
            )
        ).scalar_one_or_none()
    if quiz is None:
        pytest.skip("No seeded mock exam with a course is available")

    user = await _make_user()
    try:
        start = await client.post(f"/api/v1/quizzes/{quiz.id}/attempts", headers=user["headers"])
        assert start.status_code in (200, 201), start.text
        attempt_id = start.json()["attempt_id"]

        # Leave every question unanswered: the paper is all wrong, so the
        # weakest chapter must be reported with links that resolve.
        submit = await client.post(
            f"/api/v1/quizzes/{quiz.id}/submit",
            headers=user["headers"],
            json={"answers": {}, "attempt_id": attempt_id, "question_times": {}},
        )
        assert submit.status_code == 200, submit.text
        result = submit.json()
        assert result["correct_answers"] == 0 and result["total_questions"] > 0
        weak = result["weakest_chapter"]
        assert weak is not None, "a paper with wrong answers must name a weakest chapter"
        assert weak["chapter_title"]
        assert weak["accuracy"] == 0.0 and weak["correct"] == 0 and weak["total"] >= 1
        assert weak["lesson_href"].startswith(f"/courses/") and "/learn?lesson=" in weak["lesson_href"]
        assert weak["practice_href"].startswith("/practice")
        # Every feedback item still carries its chapter link (the study button).
        with_chapter = [f for f in result["feedback"] if f.get("chapter_href")]
        assert with_chapter and all(f["chapter_href"].startswith("/courses/") for f in with_chapter)

        # Re-reading the stored attempt returns the same summary.
        stored = await client.get(f"/api/v1/quizzes/{quiz.id}/results", headers=user["headers"])
        assert stored.status_code == 200, stored.text
        assert stored.json()["weakest_chapter"] == weak
    finally:
        async with async_session_factory() as db:
            await db.execute(delete(User).where(User.id == user["id"]))
            await db.commit()
