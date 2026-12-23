from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timezone
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
import uuid

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.revision import RevisionCard, ReviewEvent
from app.models.learner import LearnerProfile
from app.models.curriculum import MasteryRecord, CurriculumNode
from app.models.mistake import MistakeRecord
from app.models.enums import (
    RevisionCardType, CurriculumNodeType, SubjectCode, DifficultyLevel,
)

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


# ============================================================================
# Revision Dashboard
# ============================================================================

class RevisionDashboardResponse(BaseModel):
    due_today: int
    overdue: int
    total_cards: int
    cards_by_type: dict[str, int]
    cards_by_subject: dict[str, int]
    upcoming_due: list[dict]
    weak_topic_recommendations: list[dict]
    recent_reviews: list[dict]


@router.get("/dashboard", response_model=RevisionDashboardResponse)
async def get_revision_dashboard(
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
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)

    # Due today / overdue / total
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

    # Cards by type
    cards_result = await db.execute(
        select(RevisionCard).where(RevisionCard.learner_id == learner.id)
    )
    cards = cards_result.scalars().all()
    cards_by_type: dict[str, int] = {}
    cards_by_subject: dict[str, int] = {}
    for c in cards:
        t = c.type.value
        cards_by_type[t] = cards_by_type.get(t, 0) + 1
        # Get subject from topic node
        if c.topic_id:
            topic_result = await db.execute(
                select(CurriculumNode).where(CurriculumNode.id == c.topic_id)
            )
            topic = topic_result.scalar_one_or_none()
            if topic:
                subj = topic.subject_code.value
                cards_by_subject[subj] = cards_by_subject.get(subj, 0) + 1

    # Upcoming due (next 7 days)
    week_end = now + timedelta(days=7)
    upcoming_result = await db.execute(
        select(RevisionCard).where(
            RevisionCard.learner_id == learner.id,
            RevisionCard.fsrs_state["due"].astext > today_start.isoformat(),
            RevisionCard.fsrs_state["due"].astext <= week_end.isoformat(),
        ).order_by(RevisionCard.fsrs_state["due"].astext).limit(10)
    )
    upcoming = []
    for c in upcoming_result.scalars().all():
        upcoming.append({
            "id": str(c.id),
            "front": c.front[:60] + ("..." if len(c.front) > 60 else ""),
            "due_date": c.fsrs_state.get("due", ""),
            "type": c.type.value,
        })

    # Weak topic recommendations (from mastery records with low scores)
    weak_result = await db.execute(
        select(MasteryRecord, CurriculumNode).join(
            CurriculumNode, MasteryRecord.node_id == CurriculumNode.id
        ).where(
            MasteryRecord.learner_id == learner.id,
            MasteryRecord.evidence_count >= 2,
            MasteryRecord.level.in_(["LEARNING", "DEVELOPING"]),
            CurriculumNode.type == "TOPIC",
        ).order_by(MasteryRecord.score.asc()).limit(5)
    )
    recommendations = []
    for mastery, node in weak_result.all():
        recommendations.append({
            "topic_id": str(node.id),
            "topic_name": node.name,
            "subject_code": node.subject_code.value,
            "mastery_score": round(mastery.score, 1),
            "suggestion": "Review this topic - mastery below 60%",
            "priority": "high" if mastery.score < 40 else "medium",
        })

    # Recent reviews
    recent_result = await db.execute(
        select(ReviewEvent).where(
            ReviewEvent.learner_id == learner.id,
        ).order_by(desc(ReviewEvent.created_at)).limit(10)
    )
    recent_reviews = []
    for re in recent_result.scalars().all():
        recent_reviews.append({
            "card_id": str(re.card_id),
            "rating": re.rating,
            "time_taken_seconds": re.time_taken_seconds,
            "created_at": re.created_at.isoformat() if re.created_at else None,
        })

    return RevisionDashboardResponse(
        due_today=due_today,
        overdue=overdue,
        total_cards=total_cards,
        cards_by_type=cards_by_type,
        cards_by_subject=cards_by_subject,
        upcoming_due=upcoming,
        weak_topic_recommendations=recommendations,
        recent_reviews=recent_reviews,
    )


# ============================================================================
# Flashcard Creation from Mistakes
# ============================================================================

class FlashcardCreate(BaseModel):
    front: str
    back: str
    type: str = "FLASHCARD"
    topic_id: Optional[str] = None
    difficulty: str = "INTERMEDIATE"
    source_mistake_id: Optional[str] = None


@router.post("/cards", response_model=dict)
async def create_revision_card(
    card_data: FlashcardCreate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    card = RevisionCard(
        learner_id=learner.id,
        topic_id=uuid.UUID(card_data.topic_id) if card_data.topic_id else None,
        type=RevisionCardType(card_data.type),
        front=card_data.front,
        back=card_data.back,
        difficulty=DifficultyLevel(card_data.difficulty),
        fsrs_state={
            "due": now_iso(),
            "stability": 0.0,
            "difficulty": 0.0,
            "elapsed_days": 0,
            "scheduled_days": 0,
            "reps": 0,
            "lapses": 0,
            "state": 0,
            "last_review": None,
        },
    )
    db.add(card)
    await db.commit()
    await db.refresh(card)

    return {"success": True, "card_id": str(card.id)}


# Helper
def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()
