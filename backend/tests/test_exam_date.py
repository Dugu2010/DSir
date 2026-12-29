"""Tests for the saved exam date and the Today next lesson."""

import math
import uuid
from datetime import date, datetime, timedelta, timezone

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, select

from app.api.users import EXAM_START_DATE
from app.database import async_session_factory
from app.main import app
from app.models import Course, Lesson, LessonProgress, Module, User
from app.utils.security import create_access_token, hash_password

IST = timezone(timedelta(hours=5, minutes=30))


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


async def _make_user() -> dict:
    suffix = uuid.uuid4().hex[:10]
    user = User(
        id=uuid.uuid4(),
        email=f"qa.examdate.{suffix}@example.com",
        username=f"qaexam{suffix}",
        display_name="QA Exam Date",
        password_hash=hash_password("Str0ng!Passw0rd"),
    )
    async with async_session_factory() as db:
        db.add(user)
        await db.commit()
    token = create_access_token(str(user.id), "student")
    return {"id": user.id, "headers": {"Authorization": f"Bearer {token}"}}


async def _cleanup(user_id) -> None:
    async with async_session_factory() as db:
        await db.execute(delete(LessonProgress).where(LessonProgress.user_id == user_id))
        await db.execute(delete(User).where(User.id == user_id))
        await db.commit()


async def test_exam_date_defaults_and_pace_has_next_lesson(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available for the exam date check")
    user = await _make_user()
    try:
        profile = await client.get("/api/v1/auth/me", headers=user["headers"])
        assert profile.status_code == 200
        assert profile.json()["exam_date"] is None

        response = await client.get("/api/v1/users/me/exam-pace", headers=user["headers"])
        assert response.status_code == 200, response.text
        pace = response.json()
        assert pace["exam_date"] == "2027-02-14"
        assert pace["this_week_chapters"], "a fresh learner has chapters planned for this week"
        next_lesson = pace["next_lesson"]
        assert next_lesson is not None
        first = pace["this_week_chapters"][0]
        assert next_lesson["course_slug"] == first["course_slug"]
        assert next_lesson["module_title"] == first["module_title"]
        assert next_lesson["lesson_slug"] == first["lesson_slug"]
        assert next_lesson["lesson_title"]
        assert next_lesson["lesson_number"] == 1
        assert next_lesson["lessons_in_chapter"] >= 1
        assert next_lesson["description"] or next_lesson["objectives"]
    finally:
        await _cleanup(user["id"])


async def test_saved_exam_date_changes_countdown_and_pace(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available for the exam date check")
    user = await _make_user()
    try:
        target = date(2027, 3, 1)
        patch = await client.patch("/api/v1/users/me", json={"exam_date": target.isoformat()}, headers=user["headers"])
        assert patch.status_code == 200, patch.text
        assert patch.json()["exam_date"] == "2027-03-01"

        pace = (await client.get("/api/v1/users/me/exam-pace", headers=user["headers"])).json()
        today = datetime.now(IST).date()
        expected_days = max(0, (target - today).days)
        expected_weeks = max(1, math.ceil(expected_days / 7)) if expected_days else 1
        assert pace["exam_date"] == "2027-03-01"
        assert pace["days_left"] == expected_days
        assert pace["weeks_left"] == expected_weeks
        remaining = pace["total_lessons"] - pace["lessons_done"]
        assert pace["lessons_per_week"] == math.ceil(remaining / expected_weeks)

        # The saved date is on the account, so /auth/me returns it after a reload.
        me = await client.get("/api/v1/auth/me", headers=user["headers"])
        assert me.json()["exam_date"] == "2027-03-01"

        # Sending null goes back to the default date.
        reset = await client.patch("/api/v1/users/me", json={"exam_date": None}, headers=user["headers"])
        assert reset.status_code == 200, reset.text
        assert reset.json()["exam_date"] is None
        pace = (await client.get("/api/v1/users/me/exam-pace", headers=user["headers"])).json()
        assert pace["exam_date"] == EXAM_START_DATE.isoformat()
    finally:
        await _cleanup(user["id"])


async def test_invalid_exam_date_is_rejected(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available for the exam date check")
    user = await _make_user()
    try:
        for bad in ("2035-01-01", "2025-01-01", "not-a-date"):
            response = await client.patch("/api/v1/users/me", json={"exam_date": bad}, headers=user["headers"])
            assert response.status_code == 422, f"{bad} should be rejected: {response.text}"
        pace = (await client.get("/api/v1/users/me/exam-pace", headers=user["headers"])).json()
        assert pace["exam_date"] == "2027-02-14"
    finally:
        await _cleanup(user["id"])


async def test_next_lesson_is_null_when_every_chapter_is_done(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available for the exam date check")
    user = await _make_user()
    try:
        pace = (await client.get("/api/v1/users/me/exam-pace", headers=user["headers"])).json()
        lesson_ids = pace["total_lessons"]
        assert lesson_ids > 0
        async with async_session_factory() as db:
            latest = list(
                (
                    await db.execute(
                        select(Lesson)
                        .join(Module, Module.id == Lesson.module_id)
                        .join(Course, Course.id == Module.course_id)
                        .where(
                            Course.slug.in_(
                                [
                                    "cbse-class-11-accountancy",
                                    "cbse-class-11-business-studies",
                                    "cbse-class-11-economics",
                                    "cbse-class-11-english-core",
                                    "cbse-class-11-computer-science",
                                ]
                            ),
                            Lesson.status == "published",
                            Lesson.deleted_at.is_(None),
                        )
                    )
                ).scalars().all()
            )
            for lesson in latest:
                db.add(
                    LessonProgress(
                        id=uuid.uuid4(),
                        user_id=user["id"],
                        lesson_id=lesson.id,
                        is_completed=True,
                        completed_at=datetime.now(timezone.utc),
                    )
                )
            await db.commit()
            assert len(latest) == lesson_ids

        pace = (await client.get("/api/v1/users/me/exam-pace", headers=user["headers"])).json()
        assert pace["lessons_done"] == pace["total_lessons"]
        assert pace["next_lesson"] is None
        assert pace["this_week_chapters"] == []
        assert pace["lessons_per_week"] == 0
    finally:
        await _cleanup(user["id"])
