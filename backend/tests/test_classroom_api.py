"""Regression tests for the classroom/school-life layer and mock exams.

These exercise the workflows that were previously missing entirely: class
announcements, conversations, deadlines with grading, the shared library,
absence reports, and the mock-paper listing that reuses the quiz engine.
"""

import uuid
from datetime import datetime, timedelta, timezone

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, select

from app.database import async_session_factory
from app.main import app
from app.models import (
    ContentStatus,
    Course,
    Enrollment,
    Question,
    Quiz,
    User,
    UserRole,
)
from app.utils.security import create_access_token, hash_password

PASSWORD = "Str0ng!Passw0rd"

# Fixture rows created during the current test, removed again on teardown.
_CREATED_USER_IDS: list[uuid.UUID] = []
_CREATED_COURSE_IDS: list[uuid.UUID] = []


@pytest.fixture
async def client():
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as api:
        yield api


@pytest.fixture(autouse=True)
async def cleanup_classroom_fixtures():
    """Delete the accounts and courses each test minted.

    Without this the dev database accumulates a throwaway class and two or
    three accounts per test per run. Courses cascade to their assignments,
    submissions, feed posts, events, resources and enrolments; user rows
    cascade to messages, notifications and quiz attempts.
    """
    yield
    if not _CREATED_USER_IDS and not _CREATED_COURSE_IDS:
        return
    async with async_session_factory() as db:
        if _CREATED_USER_IDS:
            await db.execute(delete(User).where(User.id.in_(_CREATED_USER_IDS)))
        if _CREATED_COURSE_IDS:
            await db.execute(delete(Course).where(Course.id.in_(_CREATED_COURSE_IDS)))
        await db.commit()
    _CREATED_USER_IDS.clear()
    _CREATED_COURSE_IDS.clear()


async def _database_available() -> bool:
    try:
        async with async_session_factory() as db:
            await db.execute(select(1))
        return True
    except Exception:
        return False


async def _make_user(label: str, role: UserRole = UserRole.STUDENT) -> tuple[str, str]:
    """Create an account directly: the endpoints under test, not signup.

    Signup is rate-limited per IP, and these flows need several accounts; the
    auth surface has its own tests. Minting a real token still exercises the
    same dependency chain every request uses.
    """
    suffix = uuid.uuid4().hex[:10]
    async with async_session_factory() as db:
        user = User(
            email=f"{label}-{suffix}@example.com",
            username=f"{label}{suffix}",
            display_name=f"{label.title()} {suffix[:4]}",
            password_hash=hash_password(PASSWORD),
            role=role,
            email_verified=True,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        user_id = str(user.id)
        _CREATED_USER_IDS.append(user.id)
    return create_access_token(user_id, role.value), user_id


async def _fixture_course(db, label: str) -> Course:
    """A throwaway class per test.

    These flows write announcements, deadlines and events. Writing them into
    the real CBSE course would leak test fixtures into the seeded curriculum
    and pile up across runs, so each test owns its own course.
    """
    suffix = uuid.uuid4().hex[:10]
    course = Course(
        title=f"{label} {suffix}",
        slug=f"classroom-{label}-{suffix}",
        description="Classroom API test fixture",
        status=ContentStatus.PUBLISHED,
    )
    db.add(course)
    await db.flush()
    _CREATED_COURSE_IDS.append(course.id)
    return course


def _auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.asyncio
async def test_announcement_feed_comment_and_reaction(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available")

    student_token, student_id = await _make_user("feedstudent")
    teacher_token, teacher_id = await _make_user("feedteacher", UserRole.TEACHER)

    async with async_session_factory() as db:
        course = await _fixture_course(db, "class")
        assert course is not None
        db.add(Enrollment(user_id=uuid.UUID(student_id), course_id=course.id))
        await db.commit()
        course_id = str(course.id)

    created = await client.post(
        "/api/v1/classroom/feed",
        headers=_auth(teacher_token),
        json={
            "title": "Chapter 3 quiz moved",
            "body": "The journal quiz moves to Monday. Bring your practice books.",
            "course_id": course_id,
            "scope": "course",
            "is_pinned": True,
        },
    )
    assert created.status_code == 201, created.text
    post = created.json()
    assert post["author_name"].startswith("Feedteacher")
    assert post["course_title"]
    post_id = post["id"]

    # A learner may not broadcast to the class.
    forbidden = await client.post(
        "/api/v1/classroom/feed",
        headers=_auth(student_token),
        json={"body": "Fake announcement", "course_id": course_id},
    )
    assert forbidden.status_code == 403, forbidden.text

    feed = await client.get(
        f"/api/v1/classroom/feed?course_id={course_id}", headers=_auth(student_token)
    )
    assert feed.status_code == 200, feed.text
    assert any(item["id"] == post_id for item in feed.json()["items"])

    comment = await client.post(
        f"/api/v1/classroom/feed/{post_id}/comments",
        headers=_auth(student_token),
        json={"body": "Will the quiz include narration marks?"},
    )
    assert comment.status_code == 201, comment.text
    assert comment.json()["author_name"].startswith("Feedstudent")

    reaction = await client.post(
        f"/api/v1/classroom/feed/{post_id}/reactions",
        headers=_auth(student_token),
        json={"reaction": "support"},
    )
    assert reaction.status_code == 200, reaction.text
    assert reaction.json() == {"reacted": True, "reaction_count": 1}

    unreact = await client.post(
        f"/api/v1/classroom/feed/{post_id}/reactions",
        headers=_auth(student_token),
        json={"reaction": "support"},
    )
    assert unreact.json() == {"reacted": False, "reaction_count": 0}

    detail = await client.get(f"/api/v1/classroom/feed/{post_id}", headers=_auth(student_token))
    assert detail.status_code == 200
    assert len(detail.json()["comments"]) == 1


@pytest.mark.asyncio
async def test_assignment_submission_grading_and_rules(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available")

    student_token, student_id = await _make_user("assignstudent")
    other_token, other_id = await _make_user("assignother")
    teacher_token, teacher_id = await _make_user("assignteacher", UserRole.TEACHER)

    async with async_session_factory() as db:
        course = await _fixture_course(db, "class")
        assert course is not None
        db.add_all(
            [
                Enrollment(user_id=uuid.UUID(student_id), course_id=course.id),
                Enrollment(user_id=uuid.UUID(other_id), course_id=course.id),
            ]
        )
        await db.commit()
        course_id = str(course.id)

    due = (datetime.now(timezone.utc) + timedelta(days=2)).isoformat()
    created = await client.post(
        "/api/v1/classroom/assignments",
        headers=_auth(teacher_token),
        json={
            "course_id": course_id,
            "title": "Journal entry practice",
            "instructions": "Record all ten transactions with narration.",
            "due_at": due,
            "max_points": 20,
        },
    )
    assert created.status_code == 201, created.text
    assignment_id = created.json()["id"]

    listed = await client.get(
        "/api/v1/classroom/assignments?status=upcoming", headers=_auth(student_token)
    )
    assert listed.status_code == 200, listed.text
    mine = next(a for a in listed.json()["items"] if a["id"] == assignment_id)
    assert mine["my_submission"] is None

    empty = await client.post(
        f"/api/v1/classroom/assignments/{assignment_id}/submit",
        headers=_auth(student_token),
        json={},
    )
    assert empty.status_code == 422, empty.text

    submitted = await client.post(
        f"/api/v1/classroom/assignments/{assignment_id}/submit",
        headers=_auth(student_token),
        json={"content": "Cash A/c Dr 5,00,000; To Capital A/c 5,00,000"},
    )
    assert submitted.status_code == 201, submitted.text
    submission_id = submitted.json()["id"]
    assert submitted.json()["status"] == "submitted"

    # Resubmission updates the same row until it is graded.
    again = await client.post(
        f"/api/v1/classroom/assignments/{assignment_id}/submit",
        headers=_auth(student_token),
        json={"content": "Corrected narration attached."},
    )
    assert again.status_code == 201
    assert again.json()["id"] == submission_id

    teacher_view = await client.get(
        f"/api/v1/classroom/assignments/{assignment_id}", headers=_auth(teacher_token)
    )
    assert teacher_view.status_code == 200
    assert len(teacher_view.json()["submissions"]) == 1

    over = await client.put(
        f"/api/v1/classroom/assignments/submissions/{submission_id}/grade",
        headers=_auth(teacher_token),
        json={"score": 21, "feedback": "Over the maximum"},
    )
    assert over.status_code == 422, over.text

    graded = await client.put(
        f"/api/v1/classroom/assignments/submissions/{submission_id}/grade",
        headers=_auth(teacher_token),
        json={"score": 18, "feedback": "Narration is correct; watch the discount entry."},
    )
    assert graded.status_code == 200, graded.text
    assert graded.json()["status"] == "graded"
    assert graded.json()["score"] == 18

    learner_view = await client.get(
        f"/api/v1/classroom/assignments/{assignment_id}", headers=_auth(student_token)
    )
    assert learner_view.json()["my_submission"]["feedback"].startswith("Narration")

    blocked = await client.post(
        f"/api/v1/classroom/assignments/{assignment_id}/submit",
        headers=_auth(student_token),
        json={"content": "One more try"},
    )
    assert blocked.status_code == 409, blocked.text

    # A learner cannot grade anything.
    forbidden = await client.put(
        f"/api/v1/classroom/assignments/submissions/{submission_id}/grade",
        headers=_auth(student_token),
        json={"score": 20},
    )
    assert forbidden.status_code == 403

    graded_list = await client.get(
        "/api/v1/classroom/assignments?status=graded", headers=_auth(student_token)
    )
    assert any(a["id"] == assignment_id for a in graded_list.json()["items"])

    # A learner may not reopen their own graded hand-in.
    forbidden_reopen = await client.post(
        f"/api/v1/classroom/assignments/submissions/{submission_id}/resubmission",
        headers=_auth(student_token),
    )
    assert forbidden_reopen.status_code == 403, forbidden_reopen.text

    reopened = await client.post(
        f"/api/v1/classroom/assignments/submissions/{submission_id}/resubmission",
        headers=_auth(teacher_token),
        json={"note": "Revise the discount entry and resubmit."},
    )
    assert reopened.status_code == 200, reopened.text
    assert reopened.json()["status"] == "returned"
    # The graded attempt stays visible while it is open.
    assert reopened.json()["score"] == 18

    # Granting again is idempotent rather than an error or a second notice.
    twice = await client.post(
        f"/api/v1/classroom/assignments/submissions/{submission_id}/resubmission",
        headers=_auth(teacher_token),
    )
    assert twice.status_code == 200
    assert twice.json()["status"] == "returned"

    # An open resubmission leaves the graded queue for both the teacher and
    # the learner, and shows under "submitted" while it awaits a new attempt.
    for token in (teacher_token, student_token):
        graded_after = await client.get(
            "/api/v1/classroom/assignments?status=graded", headers=_auth(token)
        )
        submitted_after = await client.get(
            "/api/v1/classroom/assignments?status=submitted", headers=_auth(token)
        )
        assert assignment_id not in {a["id"] for a in graded_after.json()["items"]}
        assert assignment_id in {a["id"] for a in submitted_after.json()["items"]}

    open_view = await client.get(
        f"/api/v1/classroom/assignments/{assignment_id}", headers=_auth(student_token)
    )
    assert open_view.json()["my_submission"]["status"] == "returned"
    assert open_view.json()["my_submission"]["feedback"].startswith("Narration")

    # The reopened hand-in accepts a new attempt, which replaces the grade.
    revised = await client.post(
        f"/api/v1/classroom/assignments/{assignment_id}/submit",
        headers=_auth(student_token),
        json={"content": "Discount entry corrected; narration unchanged."},
    )
    assert revised.status_code == 201, revised.text
    assert revised.json()["id"] == submission_id
    assert revised.json()["status"] == "submitted"
    assert revised.json()["score"] is None
    assert revised.json()["feedback"] is None

    # Nothing to reopen until the new attempt is graded.
    nothing_to_reopen = await client.post(
        f"/api/v1/classroom/assignments/submissions/{submission_id}/resubmission",
        headers=_auth(teacher_token),
    )
    assert nothing_to_reopen.status_code == 409, nothing_to_reopen.text

    regraded = await client.put(
        f"/api/v1/classroom/assignments/submissions/{submission_id}/grade",
        headers=_auth(teacher_token),
        json={"score": 19, "feedback": "Discount entry fixed."},
    )
    assert regraded.status_code == 200, regraded.text
    assert regraded.json()["status"] == "graded"
    assert regraded.json()["score"] == 19


@pytest.mark.asyncio
async def test_direct_messages_reuse_read_marker_and_notify(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available")

    student_token, student_id = await _make_user("msgstudent")
    teacher_token, teacher_id = await _make_user("msgteacher", UserRole.TEACHER)

    created = await client.post(
        "/api/v1/classroom/threads",
        headers=_auth(teacher_token),
        json={"participant_ids": [student_id]},
    )
    assert created.status_code == 201, created.text
    thread_id = created.json()["id"]
    assert created.json()["title"].startswith("Msgstudent")

    duplicate = await client.post(
        "/api/v1/classroom/threads",
        headers=_auth(teacher_token),
        json={"participant_ids": [student_id]},
    )
    assert duplicate.status_code == 201
    assert duplicate.json()["id"] == thread_id

    sent = await client.post(
        f"/api/v1/classroom/threads/{thread_id}/messages",
        headers=_auth(teacher_token),
        json={"body": "Please bring the ledger file tomorrow."},
    )
    assert sent.status_code == 201, sent.text

    threads = await client.get("/api/v1/classroom/threads", headers=_auth(student_token))
    assert threads.status_code == 200, threads.text
    item = next(t for t in threads.json()["items"] if t["id"] == thread_id)
    assert item["unread_count"] == 1
    assert item["last_message"].startswith("Please bring")

    unread = await client.get(
        "/api/v1/classroom/threads/unread-count", headers=_auth(student_token)
    )
    assert unread.json()["unread_count"] >= 1

    messages = await client.get(
        f"/api/v1/classroom/threads/{thread_id}/messages", headers=_auth(student_token)
    )
    assert messages.status_code == 200
    assert messages.json()[0]["body"].startswith("Please bring")

    after = await client.get(
        "/api/v1/classroom/threads/unread-count", headers=_auth(student_token)
    )
    assert after.json()["unread_count"] == 0

    outsider_token, _ = await _make_user("msgoutsider")
    blocked = await client.get(
        f"/api/v1/classroom/threads/{thread_id}/messages", headers=_auth(outsider_token)
    )
    assert blocked.status_code == 403


@pytest.mark.asyncio
async def test_calendar_validation_and_teacher_authoring(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available")

    student_token, student_id = await _make_user("calstudent")
    teacher_token, teacher_id = await _make_user("calteacher", UserRole.TEACHER)

    async with async_session_factory() as db:
        course = await _fixture_course(db, "class")
        assert course is not None
        db.add(Enrollment(user_id=uuid.UUID(student_id), course_id=course.id))
        await db.commit()
        course_id = str(course.id)

    forbidden = await client.post(
        "/api/v1/classroom/calendar",
        headers=_auth(student_token),
        json={"title": "Fake class", "starts_at": datetime.now(timezone.utc).isoformat()},
    )
    assert forbidden.status_code == 403

    start = datetime.now(timezone.utc) + timedelta(days=1)
    created = await client.post(
        "/api/v1/classroom/calendar",
        headers=_auth(teacher_token),
        json={
            "title": "Ledger clinic",
            "course_id": course_id,
            "event_type": "class",
            "starts_at": start.isoformat(),
            "ends_at": (start + timedelta(hours=1)).isoformat(),
            "location": "Room 11-A",
        },
    )
    assert created.status_code == 201, created.text

    listed = await client.get(
        "/api/v1/classroom/calendar", headers=_auth(student_token)
    )
    assert listed.status_code == 200
    assert any(event["title"] == "Ledger clinic" for event in listed.json())

    bad_window = await client.get(
        f"/api/v1/classroom/calendar?start={(start + timedelta(days=400)).isoformat()}&end={start.isoformat()}",
        headers=_auth(student_token),
    )
    assert bad_window.status_code == 422


@pytest.mark.asyncio
async def test_absence_report_review(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available")

    student_token, _ = await _make_user("absencestudent")
    teacher_token, teacher_id = await _make_user("absenceteacher", UserRole.TEACHER)

    today = datetime.now(timezone.utc).date()
    created = await client.post(
        "/api/v1/classroom/absences",
        headers=_auth(student_token),
        json={
            "date_from": today.isoformat(),
            "date_to": (today + timedelta(days=1)).isoformat(),
            "reason": "Fever, doctor advised rest.",
        },
    )
    assert created.status_code == 201, created.text
    report_id = created.json()["id"]

    review_list = await client.get(
        "/api/v1/classroom/absences?scope=review", headers=_auth(teacher_token)
    )
    assert review_list.status_code == 200
    assert any(r["id"] == report_id for r in review_list.json())

    reviewed = await client.put(
        f"/api/v1/classroom/absences/{report_id}/review",
        headers=_auth(teacher_token),
        json={"status": "approved", "note": "Get well soon."},
    )
    assert reviewed.status_code == 200, reviewed.text
    assert reviewed.json()["status"] == "approved"

    mine = await client.get("/api/v1/classroom/absences", headers=_auth(student_token))
    assert mine.json()[0]["status"] == "approved"

    forbidden = await client.put(
        f"/api/v1/classroom/absences/{report_id}/review",
        headers=_auth(student_token),
        json={"status": "approved"},
    )
    assert forbidden.status_code == 403


@pytest.mark.asyncio
async def test_resource_library_is_searchable(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available")

    student_token, student_id = await _make_user("libstudent")
    teacher_token, teacher_id = await _make_user("libteacher", UserRole.TEACHER)

    async with async_session_factory() as db:
        course = await _fixture_course(db, "class")
        assert course is not None
        db.add(Enrollment(user_id=uuid.UUID(student_id), course_id=course.id))
        await db.commit()
        course_id = str(course.id)

    created = await client.post(
        "/api/v1/classroom/resources",
        headers=_auth(teacher_token),
        json={
            "title": f"Depreciation worked example {uuid.uuid4().hex[:6]}",
            "description": "A solved straight-line schedule.",
            "resource_type": "note",
            "course_id": course_id,
            "content": "Cost 8,00,000; rate 15%; first charge pro-rated for 6 months.",
            "tags": ["depreciation", "solved"],
        },
    )
    assert created.status_code == 201, created.text
    resource_id = created.json()["id"]

    found = await client.get(
        "/api/v1/classroom/resources?q=Depreciation+worked", headers=_auth(student_token)
    )
    assert found.status_code == 200
    assert any(r["id"] == resource_id for r in found.json()["items"])

    forbidden = await client.post(
        "/api/v1/classroom/resources",
        headers=_auth(student_token),
        json={"title": "Student upload", "resource_type": "note", "content": "x"},
    )
    assert forbidden.status_code == 403


@pytest.mark.asyncio
async def test_mock_exams_are_separate_timed_papers(client: AsyncClient):
    if not await _database_available():
        pytest.skip("PostgreSQL is not available")

    token, _ = await _make_user("mockstudent")

    async with async_session_factory() as db:
        papers = (
            await db.execute(select(Quiz).where(Quiz.kind == "mock_exam"))
        ).scalars().all()
        if not papers:
            pytest.skip("Mock papers are not seeded; run python -m app.seed_classroom")
        paper = papers[0]
        paper_id = str(paper.id)
        question_count = (
            await db.execute(select(Question).where(Question.quiz_id == paper.id))
        ).scalars().all()

    listed = await client.get("/api/v1/quizzes/?kind=mock_exam", headers=_auth(token))
    assert listed.status_code == 200, listed.text
    items = listed.json()["items"]
    assert items and all(item["kind"] == "mock_exam" for item in items)

    regular = await client.get("/api/v1/quizzes/?kind=quiz", headers=_auth(token))
    assert all(item["kind"] == "quiz" for item in regular.json()["items"])
    assert paper_id not in {item["id"] for item in regular.json()["items"]}

    detail = await client.get(f"/api/v1/quizzes/{paper_id}", headers=_auth(token))
    assert detail.status_code == 200, detail.text
    body = detail.json()
    assert body["kind"] == "mock_exam"
    assert body["instructions"]
    assert body["blueprint"]["sections"]
    assert len(body["questions"]) == len(question_count) > 0
    assert body["time_limit_minutes"]

    started = await client.post(f"/api/v1/quizzes/{paper_id}/attempts", headers=_auth(token))
    assert started.status_code == 200, started.text
    assert started.json()["time_limit_seconds"] > 0


@pytest.mark.asyncio
async def test_mock_exam_list_shows_each_learners_own_progress(client: AsyncClient):
    """The exam list carries attempts left and best score for the signed-in student only."""
    if not await _database_available():
        pytest.skip("PostgreSQL is not available")

    from app.models import QuizAttempt

    token_a, user_a = await _make_user("mocklista")
    token_b, user_b = await _make_user("mocklistb")
    async with async_session_factory() as db:
        paper = (await db.execute(select(Quiz).where(Quiz.kind == "mock_exam").order_by(Quiz.created_at))).scalars().first()
        if paper is None:
            pytest.skip("Mock papers are not seeded")
        paper_id, max_attempts = paper.id, paper.max_attempts or 0
        assert max_attempts >= 2, "seeded mock papers have a fixed number of attempts"

    def _row(items, quiz_id):
        return next(item for item in items if item["id"] == str(quiz_id))

    try:
        # Fresh learner: nothing used, every attempt left, playable.
        listed = await client.get("/api/v1/quizzes/?kind=mock_exam", headers=_auth(token_a))
        assert listed.status_code == 200, listed.text
        fresh = _row(listed.json()["items"], paper_id)
        assert fresh["attempts_used"] == 0 and fresh["best_score"] == 0
        assert fresh["attempts_remaining"] == max_attempts and fresh["can_attempt"] is True
        assert fresh["passed"] is False

        # One spent, failed attempt at 42%: counted, not passed, one fewer left.
        async with async_session_factory() as db:
            db.add(QuizAttempt(
                user_id=uuid.UUID(user_a), quiz_id=paper_id, score=42.0, earned_points=0,
                total_points=1, correct_answers=0, total_questions=1, passed=False, status="submitted",
            ))
            # An attempt still in progress is resumable and must not spend an attempt.
            db.add(QuizAttempt(
                user_id=uuid.UUID(user_a), quiz_id=paper_id, score=0, earned_points=0,
                total_points=1, correct_answers=0, total_questions=1, passed=False, status="in_progress",
            ))
            await db.commit()

        listed = await client.get("/api/v1/quizzes/?kind=mock_exam", headers=_auth(token_a))
        tried = _row(listed.json()["items"], paper_id)
        assert tried["attempts_used"] == 1
        assert tried["best_score"] == pytest.approx(42.0)
        assert tried["passed"] is False and tried["can_attempt"] is True
        assert tried["attempts_remaining"] == max_attempts - 1

        # Another learner's list is untouched by the first learner's attempt.
        other = _row(
            (await client.get("/api/v1/quizzes/?kind=mock_exam", headers=_auth(token_b))).json()["items"],
            paper_id,
        )
        assert other["attempts_used"] == 0 and other["best_score"] == 0

        # A passing attempt is reported as passed with the best score kept.
        async with async_session_factory() as db:
            db.add(QuizAttempt(
                user_id=uuid.UUID(user_a), quiz_id=paper_id, score=78.5, earned_points=0,
                total_points=1, correct_answers=1, total_questions=1, passed=True, status="submitted",
            ))
            await db.commit()
        listed = await client.get("/api/v1/quizzes/?kind=mock_exam", headers=_auth(token_a))
        passed = _row(listed.json()["items"], paper_id)
        assert passed["attempts_used"] == 2 and passed["best_score"] == pytest.approx(78.5)
        assert passed["passed"] is True and passed["attempts_remaining"] == max_attempts - 2
    finally:
        async with async_session_factory() as db:
            await db.execute(delete(QuizAttempt).where(QuizAttempt.user_id.in_([uuid.UUID(user_a), uuid.UUID(user_b)])))
            await db.execute(delete(User).where(User.id.in_([uuid.UUID(user_a), uuid.UUID(user_b)])))
            await db.commit()


@pytest.mark.asyncio
async def test_mock_exam_detail_reports_an_attempt_in_progress(client: AsyncClient):
    """The before-you-start screen must know when a paper is already running:
    the detail endpoint reports the open attempt and its deadline, keeps the
    same clock when the paper is reopened, and forgets it once the attempt is
    submitted or its timer has run out."""
    if not await _database_available():
        pytest.skip("PostgreSQL is not available")

    from datetime import datetime, timedelta, timezone

    from app.models import QuizAttempt

    token, user_id = await _make_user("examinprog")
    try:
        papers = (await client.get("/api/v1/quizzes/?kind=mock_exam&size=100", headers=_auth(token))).json()["items"]
        paper = next(p for p in papers if p["time_limit_minutes"])
        pid = paper["id"]

        # Fresh paper: nothing running, and the overview has subject + chapters.
        detail = (await client.get(f"/api/v1/quizzes/{pid}", headers=_auth(token))).json()
        assert detail["active_attempt_id"] is None and detail["active_attempt_expires_at"] is None
        assert detail["course_title"] and detail["course_slug"]
        assert detail["blueprint"]["syllabus"], "the before-you-start screen lists the chapters covered"

        started = await client.post(f"/api/v1/quizzes/{pid}/attempts", headers=_auth(token))
        assert started.status_code in (200, 201), started.text
        attempt = started.json()
        assert attempt["expires_at"]

        detail = (await client.get(f"/api/v1/quizzes/{pid}", headers=_auth(token))).json()
        assert detail["active_attempt_id"] == attempt["attempt_id"]
        assert detail["active_attempt_expires_at"]
        assert detail["attempts_used"] == 0, "an open attempt is not spent yet"
        assert detail["can_attempt"] is True

        # Reopening the paper resumes the same attempt with the same deadline.
        again = await client.post(f"/api/v1/quizzes/{pid}/attempts", headers=_auth(token))
        assert again.status_code in (200, 201), again.text
        assert again.json()["attempt_id"] == attempt["attempt_id"]
        assert again.json()["expires_at"] == attempt["expires_at"]

        # Submitting clears the running state and spends the attempt.
        submitted = await client.post(
            f"/api/v1/quizzes/{pid}/submit",
            headers=_auth(token),
            json={"answers": {}, "attempt_id": attempt["attempt_id"]},
        )
        assert submitted.status_code == 200, submitted.text
        detail = (await client.get(f"/api/v1/quizzes/{pid}", headers=_auth(token))).json()
        assert detail["active_attempt_id"] is None and detail["active_attempt_expires_at"] is None
        assert detail["attempts_used"] == 1

        # An open attempt whose time limit has already passed is not running.
        async with async_session_factory() as db:
            db.add(QuizAttempt(
                user_id=uuid.UUID(user_id), quiz_id=uuid.UUID(pid), score=0, earned_points=0,
                total_points=1, correct_answers=0, total_questions=1, passed=False, status="in_progress",
                started_at=datetime.now(timezone.utc) - timedelta(minutes=int(paper["time_limit_minutes"]) + 5),
            ))
            await db.commit()
        detail = (await client.get(f"/api/v1/quizzes/{pid}", headers=_auth(token))).json()
        assert detail["active_attempt_id"] is None and detail["active_attempt_expires_at"] is None
    finally:
        async with async_session_factory() as db:
            await db.execute(delete(QuizAttempt).where(QuizAttempt.user_id == uuid.UUID(user_id)))
            await db.execute(delete(User).where(User.id == uuid.UUID(user_id)))
            await db.commit()
