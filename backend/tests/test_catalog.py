"""The public catalog is a five-subject CBSE Class 11 platform.

The legacy coding-bootcamp tracks (and the Python track) are archived, not
deleted: they must stay out of the catalog, search, featured list and practice
hub, and a direct request for one must give a clean, friendly answer.

Runs against the configured PostgreSQL database and skips when it is absent.
"""

import uuid

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, func, select

from app.database import async_session_factory
from app.main import app
from app.models import ContentStatus, Course, Exercise, Module, User, UserRole
from app.utils.security import create_access_token, hash_password

CBSE_SLUGS = {
    "cbse-class-11-accountancy",
    "cbse-class-11-business-studies",
    "cbse-class-11-economics",
    "cbse-class-11-english-core",
    "cbse-class-11-computer-science",
}
RETIRED_SLUGS = ("html-css-fundamentals", "javascript-complete-guide", "python-programming")
PASSWORD = "Str0ng!Passw0rd"


def _message(response) -> str:
    body = response.json()
    return body.get("message") or body.get("detail") or ""


async def _make_learner() -> tuple[uuid.UUID, dict, str]:
    """Create a throwaway learner directly in the database (no signup calls)."""
    suffix = uuid.uuid4().hex[:10]
    email = f"catalog-{suffix}@example.com"
    async with async_session_factory() as db:
        user = User(
            email=email,
            username=f"cat{suffix}",
            display_name="Catalog Test",
            password_hash=hash_password(PASSWORD),
            role=UserRole.STUDENT,
            is_active=True,
            email_verified=True,
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
    headers = {"Authorization": f"Bearer {create_access_token(str(user.id), user.role.value)}"}
    return user.id, headers, email


@pytest.fixture
async def client():
    async with AsyncClient(
        transport=ASGITransport(app=app), base_url="http://test"
    ) as api:
        yield api


@pytest.fixture(autouse=True)
async def _need_database():
    try:
        async with async_session_factory() as db:
            await db.execute(select(1))
    except Exception:
        pytest.skip("PostgreSQL is not available for the catalog checks")


@pytest.mark.asyncio
async def test_catalog_exposes_exactly_the_five_cbse_subjects(client: AsyncClient):
    response = await client.get("/api/v1/courses/?size=100")
    assert response.status_code == 200, response.text
    body = response.json()
    assert {item["slug"] for item in body["items"]} == CBSE_SLUGS
    assert body["total"] == len(CBSE_SLUGS)


@pytest.mark.asyncio
@pytest.mark.parametrize("term", ["python", "html", "javascript", "css", "coding"])
async def test_search_never_returns_retired_tracks(client: AsyncClient, term: str):
    response = await client.get("/api/v1/courses/", params={"search": term, "size": 100})
    assert response.status_code == 200
    slugs = {item["slug"] for item in response.json()["items"]}
    assert slugs <= CBSE_SLUGS
    assert not slugs & set(RETIRED_SLUGS)


@pytest.mark.asyncio
async def test_featured_list_is_cbse_only(client: AsyncClient):
    response = await client.get("/api/v1/courses/featured")
    assert response.status_code == 200
    assert {item["slug"] for item in response.json()} <= CBSE_SLUGS


@pytest.mark.asyncio
@pytest.mark.parametrize("slug", RETIRED_SLUGS)
async def test_direct_request_for_archived_course_is_friendly(client: AsyncClient, slug: str):
    detail = await client.get(f"/api/v1/courses/{slug}")
    assert detail.status_code == 410, detail.text
    message = _message(detail)
    assert "archived" in message.lower()
    assert "no longer available" in message.lower()

    modules = await client.get(f"/api/v1/courses/{slug}/modules")
    assert modules.status_code == 410
    assert "archived" in _message(modules).lower()

    reviews = await client.get(f"/api/v1/courses/{slug}/reviews")
    assert reviews.status_code == 410


@pytest.mark.asyncio
async def test_unknown_course_slug_is_still_a_plain_404(client: AsyncClient):
    response = await client.get("/api/v1/courses/does-not-exist")
    assert response.status_code == 404
    assert _message(response) == "Course not found"


@pytest.mark.asyncio
async def test_retired_courses_keep_their_rows_and_progress_tables():
    async with async_session_factory() as db:
        rows = (
            await db.execute(select(Course).where(Course.slug.in_(RETIRED_SLUGS)))
        ).scalars().all()
        assert {course.slug for course in rows} == set(RETIRED_SLUGS)
        assert all(course.status == ContentStatus.ARCHIVED for course in rows)
        assert all(course.deleted_at is None for course in rows)
        # The Python course content is still there for existing learners.
        python = next(c for c in rows if c.slug == "python-programming")
        modules = (
            await db.execute(
                select(func.count(Module.id)).where(
                    Module.course_id == python.id, Module.deleted_at.is_(None)
                )
            )
        ).scalar()
        exercises = (
            await db.execute(
                select(func.count(Exercise.id)).where(
                    Exercise.course_id == python.id, Exercise.deleted_at.is_(None)
                )
            )
        ).scalar()
        assert modules >= 1
        assert exercises >= 1


@pytest.mark.asyncio
async def test_archived_course_cannot_be_enrolled(client: AsyncClient):
    user_id, headers, _ = await _make_learner()
    async with async_session_factory() as db:
        course = (await db.execute(select(Course).where(Course.slug == RETIRED_SLUGS[0]))).scalar_one()
        course_id = course.id

    try:
        response = await client.post(f"/api/v1/users/me/enrollments/{course_id}", headers=headers)
        assert response.status_code == 410, response.text
        assert "archived" in _message(response).lower()
    finally:
        async with async_session_factory() as db:
            await db.execute(delete(User).where(User.id == user_id))
            await db.commit()


@pytest.mark.asyncio
async def test_enroll_is_committed_before_the_response_is_sent():
    """A refetch right after the 201 must already see the new enrollment.

    Regression for the Journeys QA flake "enroll in Business Studies -> continue
    button missing": the endpoint only flushed, the real commit happened in the
    get_db teardown after the response was sent, so the course page's immediate
    enrollment refetch sometimes returned an empty list and the CTA stayed on
    "Enroll Now".
    """
    from app.api.users import enroll_course
    from app.models import Enrollment

    user_id, _headers, _email = await _make_learner()
    async with async_session_factory() as db:
        course = (await db.execute(select(Course).where(Course.slug == "cbse-class-11-business-studies"))).scalar_one()
        course_id, before_count = course.id, course.enrollment_count or 0

    try:
        # Call the endpoint directly with a plain session so no dependency
        # teardown can commit on its behalf, exactly like the request race.
        async with async_session_factory() as db:
            user = (await db.execute(select(User).where(User.id == user_id))).scalar_one()
            result = await enroll_course(course_id, current_user=user, db=db)
            assert result["detail"] == "Enrolled successfully"

        async with async_session_factory() as fresh:
            row = (
                await fresh.execute(
                    select(Enrollment).where(Enrollment.user_id == user_id, Enrollment.course_id == course_id)
                )
            ).scalar_one_or_none()
            assert row is not None, "enrollment not visible to the next request: response sent before commit"
            fresh_count = (
                await fresh.execute(select(Course.enrollment_count).where(Course.id == course_id))
            ).scalar_one()
            assert fresh_count == before_count + 1
    finally:
        async with async_session_factory() as db:
            await db.execute(delete(Enrollment).where(Enrollment.user_id == user_id))
            await db.execute(delete(User).where(User.id == user_id))
            course = (await db.execute(select(Course).where(Course.id == course_id))).scalar_one_or_none()
            if course is not None:
                course.enrollment_count = before_count
            await db.commit()


@pytest.mark.asyncio
async def test_practice_hub_lists_exercises_of_published_courses_only(client: AsyncClient):
    user_id, headers, _ = await _make_learner()
    try:
        response = await client.get("/api/v1/practice/exercises?size=100", headers=headers)
        assert response.status_code == 200, response.text
        items = response.json()["items"]
        assert items, "the seeded catalogue must have practice exercises"
        assert {item["exercise_type"] for item in items} <= {"numeric_answer", "short_answer"}
        # Every listed exercise belongs to one of the five CBSE courses.
        async with async_session_factory() as db:
            published_ids = set(
                (
                    await db.execute(
                        select(Exercise.id)
                        .join(Course, Course.id == Exercise.course_id)
                        .where(
                            Exercise.deleted_at.is_(None),
                            Course.status == ContentStatus.PUBLISHED,
                            Exercise.exercise_type.in_(["numeric_answer", "short_answer"]),
                        )
                    )
                ).scalars().all()
            )
        listed_ids = {uuid.UUID(item["id"]) for item in items}
        assert listed_ids <= published_ids
    finally:
        async with async_session_factory() as db:
            await db.execute(delete(User).where(User.id == user_id))
            await db.commit()


@pytest.mark.asyncio
async def test_practice_hub_lets_a_student_pick_a_subject(client: AsyncClient):
    """The practice hub labels each question with its subject and offers a
    subject filter that matches the catalogue counts."""
    user_id, headers, _ = await _make_learner()
    try:
        subjects_resp = await client.get("/api/v1/practice/subjects", headers=headers)
        assert subjects_resp.status_code == 200, subjects_resp.text
        subjects = subjects_resp.json()
        assert {s["slug"] for s in subjects} == {
            "cbse-class-11-accountancy",
            "cbse-class-11-business-studies",
            "cbse-class-11-economics",
            "cbse-class-11-english-core",
            "cbse-class-11-computer-science",
        }, "only the five published CBSE subjects have questions"
        assert "python-programming" not in {s["slug"] for s in subjects}
        assert all(s["exercise_count"] > 0 and s["title"] for s in subjects)

        listed = (await client.get("/api/v1/practice/exercises?size=100", headers=headers)).json()
        assert listed["total"] == sum(s["exercise_count"] for s in subjects)
        # Every card carries the subject it belongs to.
        assert all(item["course_slug"] and item["course_title"] for item in listed["items"])

        # Choosing a subject narrows the list to exactly that subject's questions.
        for subject in subjects:
            filtered = await client.get(
                f"/api/v1/practice/exercises?size=100&course={subject['slug']}", headers=headers
            )
            assert filtered.status_code == 200, filtered.text
            body = filtered.json()
            assert body["total"] == subject["exercise_count"] == len(body["items"])
            assert {item["course_slug"] for item in body["items"]} == {subject["slug"]}
            assert {item["course_title"] for item in body["items"]} == {subject["title"]}

        # An unknown subject is empty, not an error and not the whole catalogue.
        unknown = await client.get("/api/v1/practice/exercises?course=not-a-subject", headers=headers)
        assert unknown.status_code == 200
        assert unknown.json()["total"] == 0 and unknown.json()["items"] == []
    finally:
        async with async_session_factory() as db:
            await db.execute(delete(User).where(User.id == user_id))
            await db.commit()
