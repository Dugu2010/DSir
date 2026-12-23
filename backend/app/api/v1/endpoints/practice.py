from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timezone
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.question import Question, Attempt
from app.models.mistake import MistakeRecord
from app.models.learner import LearnerProfile

router = APIRouter()


class QuestionResponse(BaseModel):
    id: str
    version: int
    type: str
    subject_code: str
    chapter_id: str
    topic_id: Optional[str] = None
    difficulty: str
    marks: int
    estimated_minutes: int
    stem: str
    stem_html: Optional[str] = None
    options: list[dict] = []
    hints: list[str] = []
    tags: list[str] = []


class PracticeSessionCreate(BaseModel):
    subject_code: Optional[str] = None
    chapter_id: Optional[str] = None
    topic_id: Optional[str] = None
    difficulty: Optional[str] = None
    question_types: list[str] = []
    question_count: int = 10
    include_mistakes: bool = False
    include_weak_topics: bool = False


class AttemptCreate(BaseModel):
    question_id: str
    response: dict
    time_spent_seconds: int
    hints_used: int = 0


class AttemptResponse(BaseModel):
    id: str
    question_id: str
    question_version: int
    status: str
    response: dict
    score: Optional[float] = None
    max_score: int
    evaluation: Optional[dict] = None
    time_spent_seconds: int
    hints_used: int
    attempt_number: int


@router.post("/session", response_model=list[QuestionResponse])
async def create_practice_session(
    session_data: PracticeSessionCreate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    # Build query conditions
    conditions = [Question.is_verified == True]
    if session_data.subject_code:
        conditions.append(Question.subject_code == session_data.subject_code)
    if session_data.chapter_id:
        conditions.append(Question.chapter_id == session_data.chapter_id)
    if session_data.topic_id:
        conditions.append(Question.topic_id == session_data.topic_id)
    if session_data.difficulty:
        conditions.append(Question.difficulty == session_data.difficulty)
    if session_data.question_types:
        conditions.append(Question.type.in_(session_data.question_types))

    if session_data.include_mistakes:
        mistake_result = await db.execute(
            select(MistakeRecord.question_id).where(
                MistakeRecord.learner_id == learner.id,
                MistakeRecord.is_resolved == False,
            ).distinct().limit(session_data.question_count)
        )
        mistake_question_ids = [row[0] for row in mistake_result]
        if mistake_question_ids:
            conditions.append(Question.id.in_(mistake_question_ids))

    result = await db.execute(
        select(Question).where(*conditions).order_by(Question.created_at.desc()).limit(session_data.question_count)
    )
    questions = result.scalars().all()

    return [
        QuestionResponse(
            id=str(q.id),
            version=q.version,
            type=q.type.value,
            subject_code=q.subject_code.value,
            chapter_id=str(q.chapter_id),
            topic_id=str(q.topic_id) if q.topic_id else None,
            difficulty=q.difficulty.value,
            marks=q.marks,
            estimated_minutes=q.estimated_minutes,
            stem=q.stem,
            stem_html=q.stem_html,
            options=q.options,
            hints=q.hints,
            tags=q.tags,
        )
        for q in questions
    ]


@router.post("/attempt", response_model=AttemptResponse)
async def submit_attempt(
    attempt_data: AttemptCreate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    question_result = await db.execute(
        select(Question).where(Question.id == attempt_data.question_id)
    )
    question = question_result.scalar_one_or_none()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    previous_attempts_result = await db.execute(
        select(func.count(Attempt.id)).where(
            Attempt.learner_id == learner.id,
            Attempt.question_id == attempt_data.question_id,
        )
    )
    previous_attempts = previous_attempts_result.scalar() or 0

    attempt = Attempt(
        learner_id=learner.id,
        question_id=attempt_data.question_id,
        question_version=question.version,
        status="SUBMITTED",
        response=attempt_data.response,
        max_score=question.marks,
        time_spent_seconds=attempt_data.time_spent_seconds,
        hints_used=attempt_data.hints_used,
        attempt_number=previous_attempts + 1,
        submitted_at=datetime.now(timezone.utc),
    )
    db.add(attempt)
    await db.commit()
    await db.refresh(attempt)

    return AttemptResponse(
        id=str(attempt.id),
        question_id=str(attempt.question_id),
        question_version=attempt.question_version,
        status=attempt.status,
        response=attempt.response,
        score=attempt.score,
        max_score=attempt.max_score,
        evaluation=attempt.evaluation,
        time_spent_seconds=attempt.time_spent_seconds,
        hints_used=attempt.hints_used,
        attempt_number=attempt.attempt_number,
    )


@router.get("/attempts/{attempt_id}")
async def get_attempt(
    attempt_id: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    attempt_result = await db.execute(
        select(Attempt).where(Attempt.id == attempt_id)
    )
    attempt = attempt_result.scalar_one_or_none()
    if not attempt or attempt.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Attempt not found")

    # Load question
    question_result = await db.execute(
        select(Question).where(Question.id == attempt.question_id)
    )
    question = question_result.scalar_one_or_none()

    return {
        "id": str(attempt.id),
        "question": {
            "id": str(question.id) if question else str(attempt.question_id),
            "type": question.type.value if question else None,
            "stem": question.stem if question else None,
            "stem_html": question.stem_html if question else None,
            "options": question.options if question else [],
            "correct_answer": question.correct_answer if question else None,
            "explanation": question.explanation if question else None,
            "explanation_html": question.explanation_html if question else None,
        },
        "response": attempt.response,
        "score": attempt.score,
        "max_score": attempt.max_score,
        "evaluation": attempt.evaluation,
        "time_spent_seconds": attempt.time_spent_seconds,
        "hints_used": attempt.hints_used,
        "attempt_number": attempt.attempt_number,
        "submitted_at": attempt.submitted_at.isoformat() if attempt.submitted_at else None,
    }