"""Tests for GET /api/v1/progress/activity — the 12-week study heatmap.

Pure tests cover the calendar and timezone rules without a database.
The API tests run against the configured PostgreSQL database: they insert
throwaway learners and rows in the real tables (the same rows the app writes)
and delete them afterwards. The endpoint itself is driven over HTTP with a
real access token.
"""

import uuid
from datetime import date, datetime, time, timedelta, timezone

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, select

from app.database import async_session_factory
from app.main import app
from app.models import (
    Exercise,
    ExerciseDifficulty,
    ExerciseType,
    Lesson,
    LessonProgress,
    Quiz,
    QuizAttempt,
    Submission,
    User,
)
from app.services import activity as heat
from app.utils.security import create_access_token, hash_password

# A Monday and the Sunday that ends its week.
MONDAY = date(2026, 10, 5)
SUNDAY = date(2026, 10, 11)


# ── Pure calendar / timezone rules ──────────────────────────────

def test_window_is_whole_monday_to_sunday_weeks_ending_with_today():
    # Wednesday 28 Oct 2026 -> current week is Mon 26 Oct .. Sun 1 Nov.
    start, end = heat.window_for(date(2026, 10, 28), 12)
    assert start.weekday() == 0
    assert end.weekday() == 6
    assert end == date(2026, 11, 1)
    assert (end - start).days + 1 == 84
    assert start == date(2026, 8, 10)


def test_window_uses_the_week_of_a_monday_and_of_a_sunday():
    start_monday, end_monday = heat.window_for(date(2026, 10, 5), 12)
    start_sunday, end_sunday = heat.window_for(date(2026, 10, 11), 12)
    assert (start_monday, end_monday) == (start_sunday, end_sunday) == (date(2026, 7, 20), date(2026, 10, 11))


def test_local_date_shifts_across_midnight_for_positive_and_negative_offsets():
    moment = datetime(2026, 12, 27, 20, 0, tzinfo=timezone.utc)
    # India (+330): 01:30 on 28 Dec.
    assert heat.local_date(moment, 330) == date(2026, 12, 28)
    # New York (-300): 15:00 on 27 Dec.
    assert heat.local_date(moment, -300) == date(2026, 12, 27)
    # One minute before local midnight in India is still the 27th.
    assert heat.local_date(datetime(2026, 12, 27, 18, 29, tzinfo=timezone.utc), 330) == date(2026, 12, 27)


def test_local_date_accepts_naive_database_datetimes_as_utc():
    assert heat.local_date(datetime(2026, 12, 27, 20, 0), 330) == date(2026, 12, 28)


def test_utc_window_covers_exactly_the_local_days():
    start, end = heat.utc_window(date(2026, 12, 27), date(2026, 12, 28), 330)
    assert start == datetime(2026, 12, 26, 18, 30, tzinfo=timezone.utc)
    assert end == datetime(2026, 12, 28, 18, 30, tzinfo=timezone.utc)
    assert heat.local_date(start, 330) == date(2026, 12, 27)
    assert heat.local_date(end - timedelta(seconds=1), 330) == date(2026, 12, 28)
    assert heat.local_date(end, 330) == date(2026, 12, 29)


def test_heat_level_thresholds():
    assert [heat.heat_level(n) for n in (0, 1, 2, 3, 5, 6, 9, 10, 40)] == [0, 1, 1, 2, 2, 3, 3, 4, 4]


def test_build_activity_sums_counts_minutes_and_flags():
    now = datetime(2026, 10, 7, 9, 0, tzinfo=timezone.utc)  # Wednesday
    result = heat.build_activity(
        now=now,
        weeks=12,
        tz_offset_minutes=0,
        lesson_completions=[datetime(2026, 10, 5, 10, 0), datetime(2026, 10, 5, 11, 0)],
        lesson_time=[(datetime(2026, 10, 5, 11, 0), 900), (datetime(2026, 10, 6, 8, 0), 40)],
        practice_answers=[datetime(2026, 10, 5, 12, 0)] * 3,
        quiz_attempts=[(datetime(2026, 10, 5, 13, 0), 600), (datetime(2026, 10, 5, 14, 0), None)],
    )
    days = {d.date: d for d in result.days}
    monday = days[date(2026, 10, 5)]
    assert (monday.lessons_completed, monday.practice_answered, monday.quiz_attempts) == (2, 3, 2)
    assert monday.minutes_studied == 25  # (900 + 600) seconds
    assert monday.level == 3  # 7 items (6 or more)
    tuesday = days[date(2026, 10, 6)]
    assert tuesday.minutes_studied == 1  # 40 s rounds to 1 minute
    assert tuesday.level == 0  # time alone is not an item
    assert days[date(2026, 10, 7)].is_today is True
    assert days[date(2026, 10, 8)].is_future is True
    assert all(d.is_future for d in result.days if d.date > date(2026, 10, 7))
    assert all(not d.is_future for d in result.days if d.date <= date(2026, 10, 7))


def test_build_activity_buckets_by_local_day_not_utc_day():
    now = datetime(2026, 10, 7, 9, 0, tzinfo=timezone.utc)  # Wednesday
    # 20:00 UTC on 5 Oct is 01:30 on 6 Oct in India; 18:00 UTC is 23:30 on 5 Oct.
    late = datetime(2026, 10, 5, 20, 0, tzinfo=timezone.utc)
    just_before = datetime(2026, 10, 5, 18, 0, tzinfo=timezone.utc)
    result = heat.build_activity(
        now=now, weeks=12, tz_offset_minutes=330,
        practice_answers=[late, just_before],
    )
    days = {d.date: d for d in result.days}
    assert days[date(2026, 10, 5)].practice_answered == 1
    assert days[date(2026, 10, 6)].practice_answered == 1
    assert days[date(2026, 10, 5)].is_today is False


def test_build_activity_drops_rows_outside_the_grid():
    now = datetime(2026, 10, 7, 9, 0, tzinfo=timezone.utc)
    result = heat.build_activity(
        now=now, weeks=12, tz_offset_minutes=0,
        practice_answers=[datetime(2026, 1, 1, 12, 0), datetime(2026, 10, 20, 12, 0)],
    )
    assert sum(d.practice_answered for d in result.days) == 0
    assert len(result.days) == 84


def test_build_activity_clamps_offset_and_weeks():
    now = datetime(2026, 10, 7, 9, 0, tzinfo=timezone.utc)
    result = heat.build_activity(now=now, weeks=99, tz_offset_minutes=5000)
    assert result.weeks == heat.MAX_WEEKS
    assert result.tz_offset_minutes == heat.MAX_TZ_OFFSET_MINUTES
    assert len(result.days) == heat.MAX_WEEKS * 7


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


async def _make_user(label: str = "heat") -> dict:
    """Insert a throwaway learner directly (no signup call, so the auth rate
    limit stays free for the signup tests) and mint a real access token."""
    suffix = uuid.uuid4().hex[:10]
    email = f"qa.{label}.{suffix}@example.com"
    user = User(
        id=uuid.uuid4(),
        email=email,
        username=f"{label[:8]}{suffix}",
        display_name="Heatmap QA",
        password_hash=hash_password("Str0ng!Passw0rd"),
    )
    async with async_session_factory() as db:
        db.add(user)
        await db.commit()
    token = create_access_token(str(user.id), "student")
    return {"id": user.id, "email": email, "headers": {"Authorization": f"Bearer {token}"}}


@pytest.fixture
async def learners(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available for the progress activity check")
    created: list[dict] = []
    exercise_ids: list[uuid.UUID] = []

    async def add(label: str = "heat") -> dict:
        user = await _make_user(label)
        created.append(user)
        return user

    yield add, exercise_ids

    async with async_session_factory() as db:
        for user in created:
            await db.execute(delete(User).where(User.id == user["id"]))
        for exercise_id in exercise_ids:
            await db.execute(delete(Exercise).where(Exercise.id == exercise_id))
        await db.commit()


async def _make_exercise() -> uuid.UUID:
    async with async_session_factory() as db:
        exercise = Exercise(
            id=uuid.uuid4(),
            title="QA heatmap practice item",
            description="Throwaway item for the activity endpoint test.",
            instructions="Enter 1.",
            language="accountancy",
            exercise_type=ExerciseType.NUMERIC_ANSWER,
            difficulty=ExerciseDifficulty.EASY,
            solution_code="1",
            answer_spec={"value": 1, "tolerance": 0},
        )
        db.add(exercise)
        await db.commit()
        return exercise.id


async def _existing_lesson_ids(db, count: int) -> list[uuid.UUID]:
    rows = (await db.execute(select(Lesson.id).limit(count))).scalars().all()
    if len(rows) < count:
        pytest.skip("Seeded lessons are missing")
    return list(rows)


async def _existing_quiz_id(db) -> uuid.UUID:
    row = (await db.execute(select(Quiz.id).limit(1))).scalar_one_or_none()
    if row is None:
        pytest.skip("Seeded quizzes are missing")
    return row


def _entry(payload: dict, day: date) -> dict:
    for item in payload["days"]:
        if item["date"] == day.isoformat():
            return item
    raise AssertionError(f"{day} is not in the grid")


async def test_activity_requires_authentication(client: AsyncClient):
    response = await client.get("/api/v1/progress/activity")
    assert response.status_code == 401


async def test_empty_history_returns_twelve_weeks_of_honest_zeros(client: AsyncClient, learners):
    add, _ = learners
    user = await add("empty")

    response = await client.get("/api/v1/progress/activity", headers=user["headers"])
    assert response.status_code == 200, response.text
    payload = response.json()

    assert payload["weeks"] == 12
    assert payload["tz_offset_minutes"] == 0
    days = payload["days"]
    assert len(days) == 84
    assert date.fromisoformat(payload["start"]).weekday() == 0
    assert date.fromisoformat(payload["end"]).weekday() == 6
    assert date.fromisoformat(days[0]["date"]) == date.fromisoformat(payload["start"])
    assert date.fromisoformat(days[-1]["date"]) == date.fromisoformat(payload["end"])
    # Dates are contiguous, one entry per day.
    parsed = [date.fromisoformat(d["date"]) for d in days]
    assert all(b - a == timedelta(days=1) for a, b in zip(parsed, parsed[1:]))
    assert all(
        d["lessons_completed"] == 0
        and d["practice_answered"] == 0
        and d["quiz_attempts"] == 0
        and d["minutes_studied"] == 0
        and d["level"] == 0
        for d in days
    )
    today = date.fromisoformat(payload["today"])
    assert today in parsed
    assert [d["date"] for d in days if d["is_today"]] == [today.isoformat()]
    assert all(d["is_future"] == (date.fromisoformat(d["date"]) > today) for d in days)
    assert any(d["is_future"] for d in days)  # the grid always reaches the current Sunday


async def test_a_few_days_of_real_rows_are_counted_per_day(client: AsyncClient, learners):
    add, exercise_ids = learners
    user = await add("data")
    exercise_id = await _make_exercise()
    exercise_ids.append(exercise_id)

    today = datetime.now(timezone.utc).date()
    d_lesson = today - timedelta(days=2)   # lesson done + quiz, 35 min
    d_time = today - timedelta(days=4)     # lesson time only (5 min)
    d_practice = today - timedelta(days=7)  # 3 practice answers
    d_in_progress = today - timedelta(days=1)  # only an unfinished quiz

    async with async_session_factory() as db:
        lessons = await _existing_lesson_ids(db, 2)
        quiz_id = await _existing_quiz_id(db)

        def noon(day: date) -> datetime:
            return datetime.combine(day, time(12, 0), tzinfo=timezone.utc)

        db.add(LessonProgress(
            user_id=user["id"], lesson_id=lessons[0], is_completed=True,
            completion_percentage=100, time_spent_seconds=1500,
            completed_at=noon(d_lesson), updated_at=noon(d_lesson), created_at=noon(d_lesson),
        ))
        db.add(LessonProgress(
            user_id=user["id"], lesson_id=lessons[1], is_completed=False,
            completion_percentage=40, time_spent_seconds=300,
            updated_at=noon(d_time), created_at=noon(d_time),
        ))
        for i in range(3):
            db.add(Submission(
                user_id=user["id"], exercise_id=exercise_id, code=f"1 #{i}",
                language="accountancy", status="passed", score=10,
                attempt_number=i + 1, submitted_at=noon(d_practice) + timedelta(minutes=i),
                created_at=noon(d_practice) + timedelta(minutes=i),
            ))
        db.add(QuizAttempt(
            user_id=user["id"], quiz_id=quiz_id, score=66, earned_points=2, total_points=3,
            correct_answers=2, total_questions=3, status="submitted",
            started_at=noon(d_lesson), completed_at=noon(d_lesson) + timedelta(seconds=600),
            duration_seconds=600,
        ))
        db.add(QuizAttempt(
            user_id=user["id"], quiz_id=quiz_id, status="in_progress",
            started_at=noon(d_in_progress),
        ))
        await db.commit()

    response = await client.get("/api/v1/progress/activity", headers=user["headers"])
    assert response.status_code == 200, response.text
    payload = response.json()

    lesson_day = _entry(payload, d_lesson)
    assert lesson_day["lessons_completed"] == 1
    assert lesson_day["quiz_attempts"] == 1
    assert lesson_day["practice_answered"] == 0
    assert lesson_day["minutes_studied"] == 35  # 1500 s lesson + 600 s quiz
    assert lesson_day["level"] == 1  # 2 items

    time_day = _entry(payload, d_time)
    assert time_day["lessons_completed"] == 0
    assert time_day["minutes_studied"] == 5
    assert time_day["level"] == 0

    practice_day = _entry(payload, d_practice)
    assert practice_day["practice_answered"] == 3
    assert practice_day["minutes_studied"] == 0
    assert practice_day["level"] == 2  # 3 items

    progress_day = _entry(payload, d_in_progress)
    assert progress_day["quiz_attempts"] == 0
    assert progress_day["level"] == 0

    # Nothing is counted twice and nothing appears outside those days.
    counted = [
        d for d in payload["days"]
        if d["lessons_completed"] or d["practice_answered"] or d["quiz_attempts"] or d["minutes_studied"]
    ]
    assert {d["date"] for d in counted} == {d.isoformat() for d in (d_lesson, d_time, d_practice)}


async def test_timezone_day_boundary_moves_an_event_to_the_learner_day(client: AsyncClient, learners):
    add, exercise_ids = learners
    user = await add("tz")
    exercise_id = await _make_exercise()
    exercise_ids.append(exercise_id)

    offset = 330  # India, UTC+5:30
    today_local = heat.local_date(datetime.now(timezone.utc), offset)
    target = today_local - timedelta(days=3)          # local day that should own the answer
    previous = target - timedelta(days=1)             # UTC day of the same answer
    # 00:30 local on `target` = 19:00 UTC on `previous`.
    moment_utc = datetime.combine(target, time(0, 30), tzinfo=timezone.utc) - timedelta(minutes=offset)
    assert moment_utc.date() == previous

    async with async_session_factory() as db:
        db.add(Submission(
            user_id=user["id"], exercise_id=exercise_id, code="1",
            language="accountancy", status="passed", score=10, attempt_number=1,
            submitted_at=moment_utc, created_at=moment_utc,
        ))
        await db.commit()

    india = (await client.get(
        "/api/v1/progress/activity?tz_offset_minutes=330", headers=user["headers"]
    )).json()
    assert india["today"] == today_local.isoformat()
    assert _entry(india, target)["practice_answered"] == 1
    assert _entry(india, previous)["practice_answered"] == 0

    utc = (await client.get(
        "/api/v1/progress/activity?tz_offset_minutes=0", headers=user["headers"]
    )).json()
    assert _entry(utc, target)["practice_answered"] == 0
    assert _entry(utc, previous)["practice_answered"] == 1


async def test_activity_is_private_to_the_logged_in_learner(client: AsyncClient, learners):
    add, exercise_ids = learners
    owner = await add("owner")
    other = await add("other")
    exercise_id = await _make_exercise()
    exercise_ids.append(exercise_id)

    now = datetime.now(timezone.utc)
    async with async_session_factory() as db:
        db.add(Submission(
            user_id=owner["id"], exercise_id=exercise_id, code="1",
            language="accountancy", status="passed", score=10, attempt_number=1,
            submitted_at=now, created_at=now,
        ))
        await db.commit()

    mine = (await client.get("/api/v1/progress/activity", headers=owner["headers"])).json()
    theirs = (await client.get("/api/v1/progress/activity", headers=other["headers"])).json()
    assert sum(d["practice_answered"] for d in mine["days"]) == 1
    assert sum(d["practice_answered"] for d in theirs["days"]) == 0


async def test_activity_weeks_and_offset_are_validated(client: AsyncClient, learners):
    add, _ = learners
    user = await add("params")

    for query in ("weeks=0", "weeks=27", "tz_offset_minutes=900", "tz_offset_minutes=-800", "weeks=abc"):
        response = await client.get(f"/api/v1/progress/activity?{query}", headers=user["headers"])
        assert response.status_code == 422, (query, response.status_code)

    thirteen = await client.get("/api/v1/progress/activity?weeks=13", headers=user["headers"])
    assert thirteen.status_code == 200
    assert len(thirteen.json()["days"]) == 91
    assert thirteen.json()["weeks"] == 13
