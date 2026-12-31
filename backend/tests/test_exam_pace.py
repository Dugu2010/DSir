"""Tests for GET /api/v1/users/me/exam-pace and the course exercise count.

The API tests run against the configured PostgreSQL database with a throwaway
learner and clean up the progress row and user afterwards.
"""

import math
import uuid
from datetime import date, datetime, timedelta, timezone

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, select

from app.api.users import CORE_COURSE_SLUGS, EXAM_START_DATE
from app.database import async_session_factory
from app.main import app
from app.models import (
    ContentStatus,
    Course,
    Lesson,
    LessonProgress,
    Module,
    User,
)
from app.utils.security import create_access_token, hash_password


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
        email=f"qa.pace.{suffix}@example.com",
        username=f"qapace{suffix}",
        display_name="QA Pace",
        password_hash=hash_password("Str0ng!Passw0rd"),
    )
    async with async_session_factory() as db:
        db.add(user)
        await db.commit()
    token = create_access_token(str(user.id), "student")
    return {"id": user.id, "headers": {"Authorization": f"Bearer {token}"}}


async def test_exam_pace_requires_login(client: AsyncClient):
    assert (await client.get("/api/v1/users/me/exam-pace")).status_code == 401


async def test_exam_pace_counts_the_full_class_11_syllabus(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available for the exam pace check")
    user = await _make_user()
    try:
        response = await client.get("/api/v1/users/me/exam-pace", headers=user["headers"])
        assert response.status_code == 200, response.text
        pace = response.json()

        assert pace["exam_date"] == "2027-02-14"
        assert EXAM_START_DATE == date(2027, 2, 14)
        ist = timezone(timedelta(hours=5, minutes=30))
        expected_days = max(0, (EXAM_START_DATE - datetime.now(ist).date()).days)
        assert pace["days_left"] == expected_days
        assert pace["weeks_left"] == max(1, math.ceil(expected_days / 7)) if expected_days else 1

        # Five live CBSE subjects, each with its chapters and lessons.
        assert [s["course_slug"] for s in pace["subjects"]] == CORE_COURSE_SLUGS
        assert pace["total_chapters"] == sum(s["chapter_count"] for s in pace["subjects"])
        assert pace["total_lessons"] == sum(s["lesson_count"] for s in pace["subjects"])
        assert pace["total_chapters"] >= 40
        assert pace["total_lessons"] >= 60
        assert pace["chapters_done"] == 0
        assert pace["lessons_done"] == 0

        remaining = pace["total_lessons"] - pace["lessons_done"]
        assert pace["lessons_per_week"] == math.ceil(remaining / pace["weeks_left"])
        assert pace["lessons_per_day"] == math.ceil(remaining / pace["days_left"])
        assert pace["this_week_lessons"] == sum(
            chapter["lessons_this_week"] for chapter in pace["this_week_chapters"]
        )
        assert pace["this_week_lessons"] == min(pace["lessons_per_week"], remaining)
        assert pace["this_week_chapters"], "the first week must name at least one chapter"
        for chapter in pace["this_week_chapters"]:
            assert chapter["course_slug"] in CORE_COURSE_SLUGS
            assert chapter["module_title"].strip()
            assert chapter["lessons_this_week"] >= 1
            assert chapter["remaining_lessons"] >= chapter["lessons_this_week"]
            assert chapter["lesson_slug"], "each chapter links to its next lesson"
    finally:
        async with async_session_factory() as db:
            await db.execute(delete(User).where(User.id == user["id"]))
            await db.commit()


async def test_finished_lesson_lowers_the_remaining_count(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available for the exam pace check")
    user = await _make_user()
    progress_id = None
    try:
        before = (await client.get("/api/v1/users/me/exam-pace", headers=user["headers"])).json()

        async with async_session_factory() as db:
            lesson = (
                await db.execute(
                    select(Lesson)
                    .join(Module)
                    .join(Course)
                    .where(
                        Course.slug == CORE_COURSE_SLUGS[0],
                        Course.deleted_at.is_(None),
                        Module.deleted_at.is_(None),
                        Lesson.status == ContentStatus.PUBLISHED,
                        Lesson.deleted_at.is_(None),
                    )
                    .order_by(Module.display_order, Lesson.display_order)
                    .limit(1)
                )
            ).scalar_one()
            row = LessonProgress(user_id=user["id"], lesson_id=lesson.id, is_completed=True)
            db.add(row)
            await db.commit()
            progress_id = row.id

        after = (await client.get("/api/v1/users/me/exam-pace", headers=user["headers"])).json()
        assert after["lessons_done"] == 1
        assert after["total_lessons"] - after["lessons_done"] == (
            before["total_lessons"] - before["lessons_done"] - 1
        )
        # The first chapter is no longer the first unfinished chapter.
        first_before = before["this_week_chapters"][0]
        assert not (
            first_before["course_slug"] == after["this_week_chapters"][0]["course_slug"]
            and first_before["module_title"] == after["this_week_chapters"][0]["module_title"]
            and first_before["lesson_slug"] == after["this_week_chapters"][0]["lesson_slug"]
        )
    finally:
        async with async_session_factory() as db:
            if progress_id is not None:
                await db.execute(delete(LessonProgress).where(LessonProgress.id == progress_id))
            await db.execute(delete(User).where(User.id == user["id"]))
            await db.commit()


async def test_course_detail_reports_its_practice_exercise_count(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available for the course exercise count check")
    with_exercises = (await client.get("/api/v1/courses/cbse-class-11-accountancy")).json()
    assert with_exercises["exercise_count"] > 0
    english = (await client.get("/api/v1/courses/cbse-class-11-english-core")).json()
    assert english["exercise_count"] >= 0
    assert (await client.get("/api/v1/courses/no-such-course")).status_code == 404


async def test_exam_pace_switches_to_revision_in_the_last_weeks(client: AsyncClient):
    """Inside the last three weeks before the first paper Today stops planning
    new chapters: the pace reports the revision phase, no weekly chapters and a
    zero lessons-a-day target, while the next unfinished chapter is still
    offered as optional reading. Beyond the window the learn plan returns."""
    if not await _database_available():
        pytest.skip("PostgreSQL is not available for the exam pace check")

    from app.api.users import IST, REVISION_WINDOW_DAYS

    user = await _make_user()
    try:
        far = (await client.get("/api/v1/users/me/exam-pace", headers=user["headers"])).json()
        assert far["days_left"] > REVISION_WINDOW_DAYS
        assert far["phase"] == "learn"
        assert far["lessons_per_week"] > 0 and far["this_week_chapters"], "the learn phase plans chapters for this week"

        today = datetime.now(IST).date()
        for days in (REVISION_WINDOW_DAYS, 10, 1, 0):
            target = today + timedelta(days=days)
            patched = await client.patch(
                "/api/v1/users/me", headers=user["headers"], json={"exam_date": target.isoformat()}
            )
            assert patched.status_code == 200, patched.text
            near = (await client.get("/api/v1/users/me/exam-pace", headers=user["headers"])).json()
            assert near["days_left"] == days
            assert near["phase"] == "revise", f"{days} days out should be revision, got {near['phase']}"
            assert near["lessons_per_week"] == 0 and near["lessons_per_day"] == 0
            assert near["this_week_chapters"] == [] and near["this_week_lessons"] == 0
            assert near["next_lesson"], "the next chapter is still offered as optional reading"
            assert near["total_lessons"] > near["lessons_done"]

        beyond = today + timedelta(days=REVISION_WINDOW_DAYS + 1)
        await client.patch("/api/v1/users/me", headers=user["headers"], json={"exam_date": beyond.isoformat()})
        back = (await client.get("/api/v1/users/me/exam-pace", headers=user["headers"])).json()
        assert back["phase"] == "learn"
        assert back["lessons_per_week"] > 0 and back["this_week_chapters"]
    finally:
        async with async_session_factory() as db:
            await db.execute(delete(User).where(User.id == user["id"]))
            await db.commit()
