from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timezone
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.mistake import MistakeRecord
from app.models.learner import LearnerProfile

router = APIRouter()


class MistakeRecordResponse(BaseModel):
    id: str
    attempt_id: str
    question_id: str
    category: str
    category_confidence: float
    topic_id: str
    subtopic_id: Optional[str] = None
    repeated_count: int
    next_review_at: datetime
    is_resolved: bool
    created_at: datetime


@router.get("")
async def list_mistakes(
    resolved: Optional[bool] = None,
    category: Optional[str] = None,
    limit: int = 50,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    conditions = [MistakeRecord.learner_id == learner.id]
    if resolved is not None:
        conditions.append(MistakeRecord.is_resolved == resolved)
    if category:
        conditions.append(MistakeRecord.category == category)

    result = await db.execute(
        select(MistakeRecord).where(*conditions).order_by(MistakeRecord.created_at.desc()).limit(limit)
    )
    mistakes = result.scalars().all()

    return [
        {
            "id": str(m.id),
            "attempt_id": str(m.attempt_id),
            "question_id": str(m.question_id),
            "category": m.category.value,
            "category_confidence": m.category_confidence,
            "topic_id": str(m.topic_id),
            "subtopic_id": str(m.subtopic_id) if m.subtopic_id else None,
            "repeated_count": m.repeated_count,
            "next_review_at": m.next_review_at.isoformat(),
            "is_resolved": m.is_resolved,
            "created_at": m.created_at.isoformat(),
        }
        for m in mistakes
    ]


@router.get("/{mistake_id}")
async def get_mistake(
    mistake_id: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    result = await db.execute(
        select(MistakeRecord).where(MistakeRecord.id == mistake_id)
    )
    mistake = result.scalar_one_or_none()
    if not mistake or mistake.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Mistake record not found")

    # Load attempt with question
    from app.models.question import Attempt, Question
    from sqlalchemy.orm import selectinload

    attempt_result = await db.execute(
        select(Attempt).where(Attempt.id == mistake.attempt_id).options(selectinload(Attempt.question))
    )
    attempt = attempt_result.scalar_one_or_none()

    return {
        "id": str(mistake.id),
        "category": mistake.category.value,
        "category_confidence": mistake.category_confidence,
        "category_source": mistake.category_source,
        "learner_category": mistake.learner_category.value if mistake.learner_category else None,
        "original_question": mistake.original_question,
        "learner_response": mistake.learner_response,
        "correct_response": mistake.correct_response,
        "explanation": mistake.explanation,
        "explanation_html": mistake.explanation_html,
        "topic_id": str(mistake.topic_id),
        "subtopic_id": str(mistake.subtopic_id) if mistake.subtopic_id else None,
        "repeated_count": mistake.repeated_count,
        "previous_attempt_ids": mistake.previous_attempt_ids,
        "next_review_at": mistake.next_review_at.isoformat(),
        "is_resolved": mistake.is_resolved,
        "resolved_at": mistake.resolved_at.isoformat() if mistake.resolved_at else None,
        "resolution_note": mistake.resolution_note,
        "created_at": mistake.created_at.isoformat(),
    }


@router.patch("/{mistake_id}/resolve")
async def resolve_mistake(
    mistake_id: str,
    resolution_note: Optional[str] = None,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    result = await db.execute(
        select(MistakeRecord).where(MistakeRecord.id == mistake_id)
    )
    mistake = result.scalar_one_or_none()
    if not mistake or mistake.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Mistake record not found")

    mistake.is_resolved = True
    mistake.resolved_at = datetime.now(timezone.utc)
    mistake.resolution_note = resolution_note

    await db.commit()

    return {"success": True, "mistake_id": str(mistake.id)}


@router.get("/stats/summary")
async def get_mistake_stats(user_id: str = Depends(get_current_user_id), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    total_result = await db.execute(
        select(func.count(MistakeRecord.id)).where(MistakeRecord.learner_id == learner.id)
    )
    total = total_result.scalar() or 0

    unresolved_result = await db.execute(
        select(func.count(MistakeRecord.id)).where(
            MistakeRecord.learner_id == learner.id,
            MistakeRecord.is_resolved == False,
        )
    )
    unresolved = unresolved_result.scalar() or 0

    by_category_result = await db.execute(
        select(MistakeRecord.category, func.count(MistakeRecord.id)).where(
            MistakeRecord.learner_id == learner.id,
            MistakeRecord.is_resolved == False,
        ).group_by(MistakeRecord.category)
    )
    by_category = [
        {"category": row[0].value, "count": row[1]}
        for row in by_category_result
    ]

    return {
        "total_mistakes": total,
        "unresolved": unresolved,
        "resolved": total - unresolved,
        "by_category": by_category,
    }