"""End-to-end check of short-answer (English) practice through the real API.

Creates one throwaway learner and one ``short_answer`` exercise in the
configured PostgreSQL database, drives the practice flow over HTTP and removes
both afterwards. Skips when the database is not available.
"""

import uuid

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy import delete, select

from app.database import async_session_factory
from app.main import app
from app.models import Exercise, ExerciseDifficulty, ExerciseType, KnowledgeTopic, User, UserRole
from app.utils.security import create_access_token, hash_password

PASSWORD = "Str0ng!Passw0rd"
MODEL_ANSWER = (
    "Alliteration is the repetition of consonant sounds at the start of nearby words; "
    "a simile compares two things using like or as."
)
SPEC = {
    "type": "short_answer",
    "label": "Your answer",
    "expected": [
        {"label": "alliteration", "accept": ["alliteration"]},
        {"label": "repetition of consonant sounds", "accept": ["repetition of consonant", "same consonant sound"]},
        {"label": "simile", "accept": ["simile"]},
    ],
    "model_answer": MODEL_ANSWER,
    "min_score": 80,
}
RIGHT = "Alliteration is the repetition of consonant sounds; a simile uses like or as."
PARTIAL = "It uses alliteration."


@pytest.fixture
async def learner():
    try:
        async with async_session_factory() as db:
            await db.execute(select(1))
    except Exception:
        pytest.skip("PostgreSQL is not available for the short-answer API check")

    suffix = uuid.uuid4().hex[:10]
    email = f"shortanswer-{suffix}@example.com"
    async with async_session_factory() as db:
        # Create the learner directly (no signup call, so auth rate limits are
        # untouched) and a throwaway short-answer exercise.
        user = User(
            email=email,
            username=f"short{suffix}",
            display_name="Short Answer Test",
            password_hash=hash_password(PASSWORD),
            role=UserRole.STUDENT,
            is_active=True,
            email_verified=True,
        )
        db.add(user)
        await db.flush()
        headers = {"Authorization": f"Bearer {create_access_token(str(user.id), user.role.value)}"}
        exercise = Exercise(
            id=uuid.uuid4(),
            title="Short-answer grader API test",
            description="Name the two figures of speech used in the line.",
            instructions="Explain the two figures of speech asked for, with an example of each.",
            language="english",
            exercise_type=ExerciseType.SHORT_ANSWER,
            difficulty=ExerciseDifficulty.EASY,
            starter_code="",
            solution_code=MODEL_ANSWER,
            answer_spec=SPEC,
            skill_tags=["short-answer-api-test"],
            hints=[],
            estimated_duration_minutes=4,
            points=10,
        )
        db.add(exercise)
        await db.commit()
        user_id, exercise_id = user.id, exercise.id

    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield {"client": client, "headers": headers, "user_id": user_id, "exercise_id": exercise_id}

    async with async_session_factory() as db:
        await db.execute(delete(User).where(User.id == user_id))
        await db.execute(delete(KnowledgeTopic).where(KnowledgeTopic.slug == "short-answer-api-test"))
        await db.execute(delete(Exercise).where(Exercise.id == exercise_id))
        await db.commit()


@pytest.mark.asyncio
async def test_exercise_payload_shows_format_but_not_expected_terms(learner):
    response = await learner["client"].get(
        f"/api/v1/practice/exercises/{learner['exercise_id']}", headers=learner["headers"]
    )
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["exercise_type"] == "short_answer"
    assert body["answer_format"]["type"] == "short_answer"
    assert body["answer_format"]["term_count"] == 3
    assert "expected" not in body["answer_format"]
    assert "model_answer" not in body["answer_format"]
    text = response.text.lower()
    assert "repetition of consonant" not in text
    assert "model_answer" not in text
    assert "simile" not in body["instructions"].lower()


@pytest.mark.asyncio
async def test_partial_answer_gets_feedback_then_correct_answer_passes(learner):
    client = learner["client"]
    headers = learner["headers"]
    submit_url = f"/api/v1/practice/exercises/{learner['exercise_id']}/submit"

    # The reference answer is hidden until an attempt exists.
    early = await client.get(f"/api/v1/practice/exercises/{learner['exercise_id']}/solution", headers=headers)
    assert early.status_code == 403

    # An empty answer is refused before grading.
    empty = await client.post(submit_url, json={"answer": "   "}, headers=headers)
    assert empty.status_code == 422

    partial = await client.post(submit_url, json={"answer": PARTIAL}, headers=headers)
    assert partial.status_code == 200, partial.text
    body = partial.json()
    assert body["status"] == "failed"
    assert body["score"] == pytest.approx(33.3)
    assert body["test_results"]["verification_mode"] == "short_answer"
    detail = body["test_results"]["details"][0]
    assert detail["matched"] == ["alliteration"]
    assert detail["missed"] == ["repetition of consonant sounds", "simile"]
    assert detail["model_answer"] == MODEL_ANSWER
    assert "simile" in body["error_message"]

    # Retry with all the key terms: passes and pays XP once.
    correct = await client.post(submit_url, json={"answer": RIGHT}, headers=headers)
    assert correct.status_code == 200, correct.text
    passed = correct.json()
    assert passed["status"] == "passed"
    assert passed["score"] == pytest.approx(100.0)
    assert passed["attempt_number"] == 2
    detail = passed["test_results"]["details"][0]
    assert detail["matched"] == ["alliteration", "repetition of consonant sounds", "simile"]
    assert detail["missed"] == []

    again = await client.post(submit_url, json={"answer": RIGHT}, headers=headers)
    assert again.status_code == 200
    assert again.json()["attempt_number"] == 3

    revealed = await client.get(f"/api/v1/practice/exercises/{learner['exercise_id']}/solution", headers=headers)
    assert revealed.status_code == 200
    assert revealed.json()["solution_code"] == MODEL_ANSWER


@pytest.mark.asyncio
async def test_short_answer_exercise_is_filterable_in_the_hub(learner):
    response = await learner["client"].get(
        "/api/v1/practice/exercises?exercise_type=short_answer&size=100", headers=learner["headers"]
    )
    assert response.status_code == 200, response.text
    items = response.json()["items"]
    assert all(item["exercise_type"] == "short_answer" for item in items)
