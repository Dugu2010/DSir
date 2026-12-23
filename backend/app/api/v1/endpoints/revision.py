from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timezone
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.revision import RevisionCard, ReviewEvent
from app.models.learner import LearnerProfile

router = APIRouter()


class RevisionCardResponse(BaseModel):
    id: str
    topic_id: str
    type: str
    front: str
    front_html: Optional[str] = None
    back: str
    back_html: Optional[str] = None
    difficulty: str
    fsrs_state: dict
    due_date: str


@router.get("/due")
async def get_due_revision(
    limit: int = 20,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    now = datetime.now(timezone.utc)
    result = await db.execute(
        select(RevisionCard).where(
            RevisionCard.learner_id == learner.id,
            RevisionCard.fsrs_state["due"].astext <= now.isoformat(),
        ).order_by(RevisionCard.fsrs_state["due"].astext).limit(limit)
    )
    cards = result.scalars().all()

    return [
        {
            "id": str(c.id),
            "topic_id": str(c.topic_id),
            "type": c.type.value,
            "front": c.front,
            "front_html": c.front_html,
            "back": c.back,
            "back_html": c.back_html,
            "difficulty": c.difficulty.value,
            "fsrs_state": c.fsrs_state,
            "due_date": c.fsrs_state.get("due", now.isoformat()),
        }
        for c in cards
    ]


@router.post("/review")
async def submit_review(
    card_id: str,
    rating: int,
    time_taken_seconds: int,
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
        select(RevisionCard).where(RevisionCard.id == card_id)
    )
    card = result.scalar_one_or_none()
    if not card or card.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Revision card not found")

    previous_state = card.fsrs_state

    # Simple FSRS update (simplified)
    new_state = {
        "due": datetime.now(timezone.utc).isoformat(),
        "stability": previous_state.get("stability", 0),
        "difficulty": previous_state.get("difficulty", 0),
        "elapsed_days": previous_state.get("elapsed_days", 0),
        "scheduled_days": previous_state.get("scheduled_days", 0),
        "reps": previous_state.get("reps", 0) + 1,
        "lapses": previous_state.get("lapses", 0) + (1 if rating < 3 else 0),
        "state": previous_state.get("state", 0),
        "last_review": datetime.now(timezone.utc).isoformat(),
    }

    card.fsrs_state = new_state

    review_event = ReviewEvent(
        card_id=card.id,
        learner_id=learner.id,
        rating=rating,
        time_taken_seconds=time_taken_seconds,
        previous_state=previous_state,
        new_state=new_state,
    )
    db.add(review_event)

    await db.commit()

    return {"success": True, "new_state": new_state}


@router.get("/stats")
async def get_revision_stats(user_id: str = Depends(get_current_user_id), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    due_today_result = await db.execute(
        select(func.count(RevisionCard.id)).where(
            RevisionCard.learner_id == learner.id,
            RevisionCard.fsrs_state["due"].astext <= today_start.isoformat(),
        )
    )
    due_today = due_today_result.scalar() or 0

    overdue_result = await db.execute(
        select(func.count(RevisionCard.id)).where(
            RevisionCard.learner_id == learner.id,
            RevisionCard.fsrs_state["due"].astext < today_start.isoformat(),
        )
    )
    overdue = overdue_result.scalar() or 0

    total_cards_result = await db.execute(
        select(func.count(RevisionCard.id)).where(RevisionCard.learner_id == learner.id)
    )
    total_cards = total_cards_result.scalar() or 0

    return {
        "due_today": due_today,
        "overdue": overdue,
        "total_cards": total_cards,
    }