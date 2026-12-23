from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, Any
from datetime import datetime, timezone
from sqlalchemy import select, func, and_, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.question import Question, Attempt
from app.models.mistake import MistakeRecord
from app.models.learner import LearnerProfile
from app.models.curriculum import MasteryRecord
from app.models.enums import (
    DifficultyLevel, MistakeCategory, AttemptStatus, MasteryLevel,
)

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


def auto_grade_question(question: Question, response: dict) -> tuple[float | None, dict, bool]:
    """Auto-grade an attempt. Returns (score, evaluation, is_correct).
    score=None means the question needs AI-assisted review."""
    correct_answer = question.correct_answer or {}
    correct_value = correct_answer.get("value", "")
    response_value = None

    # Extract response value based on question type
    if isinstance(response, dict):
        response_value = (
            response.get("answer")
            or response.get("value")
            or response.get("selected_option")
            or response.get("code")
        )
    elif isinstance(response, str):
        response_value = response

    evaluation: dict[str, Any] = {"method": "auto", "details": {}}

    # Determine correctness
    is_correct = False
    score: float | None = None

    auto_gradable_types = {"MCQ", "NUMERICAL", "CODE_OUTPUT", "ASSERTION_REASON"}

    if question.type.value == "MCQ":
        correct_id = correct_value
        if isinstance(correct_answer, dict):
            correct_id = correct_answer.get("value", "")
        selected = response_value
        if selected == correct_id:
            is_correct = True
            score = float(question.marks)
            evaluation["details"] = {"reason": "Selected option matches correct answer"}
        else:
            # Find correct option text
            correct_text = ""
            for opt in (question.options or []):
                if opt.get("id") == correct_id:
                    correct_text = opt.get("text", "")
                    break
            evaluation["details"] = {
                "reason": "Selected option does not match correct answer",
                "correct_option_id": correct_id,
                "correct_option_text": correct_text,
            }

    elif question.type.value in ("NUMERICAL", "CODE_OUTPUT"):
        if response_value is not None:
            # Try numeric comparison with tolerance
            try:
                resp_num = float(str(response_value).strip())
                corr_num = float(str(correct_value).strip())
                if abs(resp_num - corr_num) < 0.01:
                    is_correct = True
                    score = float(question.marks)
                    evaluation["details"] = {"reason": "Numerical answer matches"}
                else:
                    evaluation["details"] = {
                        "reason": "Numerical answer does not match",
                        "correct_value": correct_value,
                    }
            except (ValueError, TypeError):
                # Fall back to string match
                if str(response_value).strip().lower() == str(correct_value).strip().lower():
                    is_correct = True
                    score = float(question.marks)
                    evaluation["details"] = {"reason": "String answer matches"}
                else:
                    evaluation["details"] = {
                        "reason": "String answer does not match",
                        "correct_value": correct_value,
                    }

    elif question.type.value == "SHORT_ANSWER":
        evaluation["details"] = {
            "reason": "Short answer requires AI-assisted evaluation",
            "correct_answer_preview": str(correct_value)[:200],
        }
        score = None  # pending review
        is_correct = False

    elif question.type.value in ("LONG_ANSWER", "CASE_BASED", "JOURNAL_ENTRY", "LEDGER_POSTING"):
        evaluation["details"] = {
            "reason": "Descriptive answer requires AI-assisted evaluation",
            "correct_answer_preview": str(correct_value)[:200],
        }
        score = None  # pending review
        is_correct = False

    elif question.type.value == "ASSERTION_REASON":
        correct_id = correct_value
        if isinstance(correct_answer, dict):
            correct_id = correct_answer.get("value", "")
        selected = response_value
        if selected == correct_id:
            is_correct = True
            score = float(question.marks)
            evaluation["details"] = {"reason": "Assertion-reason answer matches"}
        else:
            evaluation["details"] = {
                "reason": "Assertion-reason answer does not match",
                "correct_option_id": correct_id,
            }

    else:
        evaluation["details"] = {"reason": "Question type requires manual review"}
        score = None
        is_correct = False

    return score, evaluation, is_correct


def attempt_status_for(question_type: str, score: float | None, is_correct: bool) -> str:
    """Map grading result to AttemptStatus."""
    if question_type in ("MCQ", "NUMERICAL", "CODE_OUTPUT", "ASSERTION_REASON"):
        return AttemptStatus.SUBMITTED.value
    return AttemptStatus.SUBMITTED.value  # descriptive answers also submitted pending review


def map_mistake_category(question: Question, subject_code: str) -> str:
    """Map a wrong answer to a mistake category based on subject and question type."""
    q_type = question.type.value
    if q_type == "NUMERICAL":
        return MistakeCategory.CALCULATION_ERROR.value
    if q_type in ("MCQ", "ASSERTION_REASON"):
        return MistakeCategory.CONCEPTUAL.value
    if q_type in ("JOURNAL_ENTRY", "LEDGER_POSTING"):
        return MistakeCategory.WRONG_ACCOUNTING_TREATMENT.value
    if subject_code == "ACCOUNTANCY":
        return MistakeCategory.CONCEPTUAL.value
    return MistakeCategory.CARELESS.value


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

    if session_data.include_weak_topics:
        # Fetch weak mastery records (< PROFICIENT)
        weak_result = await db.execute(
            select(MasteryRecord.topic_id).where(
                MasteryRecord.learner_id == learner.id,
                MasteryRecord.mastery_level.in_([
                    MasteryLevel.NOT_STARTED,
                    MasteryLevel.LEARNING,
                    MasteryLevel.DEVELOPING,
                ]),
            ).distinct().limit(session_data.question_count)
        )
        weak_topic_ids = [row[0] for row in weak_result]
        if weak_topic_ids:
            conditions.append(Question.topic_id.in_(weak_topic_ids))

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

    # Auto-grade the attempt
    score, evaluation, is_correct = auto_grade_question(question, attempt_data.response)
    attempt_status = attempt_status_for(question.type.value, score, is_correct)

    attempt = Attempt(
        learner_id=learner.id,
        question_id=attempt_data.question_id,
        question_version=question.version,
        status=attempt_status,
        response=attempt_data.response,
        score=score,
        max_score=question.marks,
        evaluation=evaluation,
        time_spent_seconds=attempt_data.time_spent_seconds,
        hints_used=attempt_data.hints_used,
        attempt_number=previous_attempts + 1,
        submitted_at=datetime.now(timezone.utc),
        evaluated_at=datetime.now(timezone.utc) if score is not None else None,
    )
    db.add(attempt)
    await db.flush()

    # Create mistake record for incorrect answers
    if not is_correct and score is not None:
        # Check if an unresolved mistake already exists for this learner+question
        existing = await db.execute(
            select(MistakeRecord).where(
                MistakeRecord.learner_id == learner.id,
                MistakeRecord.question_id == attempt_data.question_id,
                MistakeRecord.is_resolved == False,
            )
        )
        if not existing.scalar_one_or_none():
            mistake = MistakeRecord(
                learner_id=learner.id,
                question_id=attempt_data.question_id,
                chapter_id=question.chapter_id,
                topic_id=question.topic_id,
                subject_code=question.subject_code,
                category=map_mistake_category(question, question.subject_code.value),
                category_confidence=0.7,
                learner_category=None,
                occurrence_count=1,
                last_occurred_at=datetime.now(timezone.utc),
                first_occurred_at=datetime.now(timezone.utc),
                is_resolved=False,
                next_review_at=datetime.now(timezone.utc),
                notes=f"Incorrect answer in practice session (attempt #{previous_attempts + 1})",
            )
            db.add(mistake)

    # Update or create mastery record (linked to topic node)
    if question.topic_id:
        from app.models.enums import CurriculumNodeType
        mastery_result = await db.execute(
            select(MasteryRecord).where(
                MasteryRecord.learner_id == learner.id,
                MasteryRecord.node_id == question.topic_id,
                MasteryRecord.node_type == CurriculumNodeType.TOPIC,
            )
        )
        mastery = mastery_result.scalar_one_or_none()
        if mastery:
            mastery.evidence_count = (mastery.evidence_count or 0) + 1
            if is_correct:
                # Weighted score update toward accuracy
                mastery.score = round(
                    (mastery.score * (mastery.evidence_count - 1) + (100.0 if is_correct else 0.0))
                    / mastery.evidence_count,
                    2,
                )
            else:
                mastery.score = round(
                    (mastery.score * (mastery.evidence_count - 1) + 0.0)
                    / mastery.evidence_count,
                    2,
                )
            if mastery.score >= 80 and mastery.evidence_count >= 5:
                mastery.level = MasteryLevel.PROFICIENT
            elif mastery.score >= 60 and mastery.evidence_count >= 3:
                mastery.level = MasteryLevel.COMPETENT
            elif mastery.score >= 40:
                mastery.level = MasteryLevel.DEVELOPING
            else:
                mastery.level = MasteryLevel.LEARNING
            mastery.last_assessed_at = datetime.now(timezone.utc)
            mastery.next_review_at = datetime.now(timezone.utc)
        else:
            initial_score = 100.0 if is_correct else 0.0
            mastery = MasteryRecord(
                learner_id=learner.id,
                node_id=question.topic_id,
                node_type=CurriculumNodeType.TOPIC,
                level=MasteryLevel.LEARNING if not is_correct else MasteryLevel.DEVELOPING,
                score=initial_score,
                evidence_count=1,
                last_assessed_at=datetime.now(timezone.utc),
                next_review_at=datetime.now(timezone.utc),
            )
            db.add(mastery)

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
        "evaluated_at": attempt.evaluated_at.isoformat() if attempt.evaluated_at else None,
    }
