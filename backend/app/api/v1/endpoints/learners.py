from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from datetime import datetime, timedelta, timezone
from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.learner import LearnerProfile
from app.models.curriculum import MasteryRecord, CurriculumNode
from app.models.question import Attempt
from app.models.revision import RevisionCard
from app.models.mistake import MistakeRecord
from app.models.planner import StudyPlan, PlanItem
from app.models.planner import CalendarEvent
from app.models.enums import SubjectCode, CurriculumNodeType

router = APIRouter()


class LearnerProfileResponse(BaseModel):
    id: str
    user_id: str
    name: str
    email: str
    avatar_url: Optional[str] = None
    board: str
    current_class: int
    academic_session: str
    stream: str
    subjects: list[str]
    target_examinations: list[dict]
    preferences: dict
    onboarding_completed: bool
    onboarding_completed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime


class PreferencesUpdate(BaseModel):
    theme: Optional[str] = None
    language: Optional[str] = None
    daily_study_goal_minutes: Optional[int] = None
    preferred_study_hours: Optional[dict] = None
    notifications: Optional[dict] = None
    ai_tutor: Optional[dict] = None
    accessibility: Optional[dict] = None


@router.get("/me", response_model=LearnerProfileResponse)
async def get_learner_profile(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(LearnerProfile).where(LearnerProfile.user_id == user_id))
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")
    
    return LearnerProfileResponse(
        id=str(learner.id),
        user_id=str(learner.user_id),
        name=learner.name,
        email=learner.email,
        avatar_url=learner.avatar_url,
        board=learner.board.value,
        current_class=learner.current_class,
        academic_session=learner.academic_session,
        stream=learner.stream,
        subjects=[s.value for s in learner.subjects],
        target_examinations=learner.target_examinations,
        preferences=learner.preferences,
        onboarding_completed=learner.onboarding_completed,
        onboarding_completed_at=learner.onboarding_completed_at,
        created_at=learner.created_at,
        updated_at=learner.updated_at,
    )


@router.patch("/me/preferences", response_model=LearnerProfileResponse)
async def update_preferences(
    preferences: PreferencesUpdate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(LearnerProfile).where(LearnerProfile.user_id == user_id))
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")
    
    current_prefs = learner.preferences
    update_data = preferences.model_dump(exclude_unset=True)
    
    for key, value in update_data.items():
        snake_key = key.replace("_", "").lower()
        for k in current_prefs.keys():
            if k.lower() == snake_key:
                current_prefs[k] = value
                break
        else:
            current_prefs[key] = value
    
    learner.preferences = current_prefs
    await db.commit()
    await db.refresh(learner)
    
    return LearnerProfileResponse(
        id=str(learner.id),
        user_id=str(learner.user_id),
        name=learner.name,
        email=learner.email,
        avatar_url=learner.avatar_url,
        board=learner.board.value,
        current_class=learner.current_class,
        academic_session=learner.academic_session,
        stream=learner.stream,
        subjects=[s.value for s in learner.subjects],
        target_examinations=learner.target_examinations,
        preferences=learner.preferences,
        onboarding_completed=learner.onboarding_completed,
        onboarding_completed_at=learner.onboarding_completed_at,
        created_at=learner.created_at,
        updated_at=learner.updated_at,
    )


@router.get("/me/dashboard")
async def get_dashboard_data(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(LearnerProfile).where(LearnerProfile.user_id == user_id))
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")
    
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=today_start.weekday())
    
    # Mastery records
    mastery_result = await db.execute(select(MasteryRecord).where(MasteryRecord.learner_id == learner.id))
    mastery_records = mastery_result.scalars().all()
    
    # Attempts today and this week
    attempts_today_result = await db.execute(
        select(func.count(Attempt.id)).where(
            Attempt.learner_id == learner.id,
            Attempt.started_at >= today_start
        )
    )
    attempts_today = attempts_today_result.scalar() or 0
    
    attempts_week_result = await db.execute(
        select(func.count(Attempt.id)).where(
            Attempt.learner_id == learner.id,
            Attempt.started_at >= week_start
        )
    )
    attempts_week = attempts_week_result.scalar() or 0
    
    # Revision cards due/overdue
    revision_cards_result = await db.execute(select(RevisionCard).where(RevisionCard.learner_id == learner.id))
    revision_cards = revision_cards_result.scalars().all()
    due_revision = sum(1 for c in revision_cards if c.fsrs_state and c.fsrs_state.get('due', '') <= now.isoformat())
    overdue_revision = sum(1 for c in revision_cards if c.fsrs_state and c.fsrs_state.get('due', '') < today_start.isoformat())
    
    # Unresolved mistakes
    unresolved_mistakes_result = await db.execute(
        select(func.count(MistakeRecord.id)).where(
            MistakeRecord.learner_id == learner.id,
            MistakeRecord.is_resolved == False
        )
    )
    unresolved_mistakes = unresolved_mistakes_result.scalar() or 0
    
    # Upcoming exams
    upcoming_exams_result = await db.execute(
        select(CalendarEvent).where(
            CalendarEvent.learner_id == learner.id,
            CalendarEvent.type == "EXAMINATION",
            CalendarEvent.start_at >= now,
        ).order_by(CalendarEvent.start_at).limit(5)
    )
    upcoming_exams = upcoming_exams_result.scalars().all()
    
    # Active study plan
    active_plan_result = await db.execute(
        select(StudyPlan).where(
            StudyPlan.learner_id == learner.id,
            StudyPlan.status == "ACTIVE",
        )
    )
    active_plan = active_plan_result.scalar_one_or_none()
    
    # Today's plan items
    today_items = []
    if active_plan:
        items_result = await db.execute(
            select(PlanItem).where(
                PlanItem.plan_id == active_plan.id,
                PlanItem.scheduled_date >= today_start,
                PlanItem.scheduled_date < today_start + timedelta(days=1),
                PlanItem.status.in_(["PENDING", "IN_PROGRESS"]),
            ).order_by(PlanItem.priority.desc())
        )
        today_items = items_result.scalars().all()
    
    # Continue learning
    continue_learning_result = await db.execute(
        select(Attempt).where(
            Attempt.learner_id == learner.id,
            Attempt.status == "IN_PROGRESS",
        ).order_by(Attempt.started_at.desc()).limit(1)
    )
    continue_learning = continue_learning_result.scalar_one_or_none()
    
    # ---- Weak topics ----
    weak_topics_result = await db.execute(
        select(MasteryRecord, CurriculumNode).join(
            CurriculumNode, MasteryRecord.node_id == CurriculumNode.id
        ).where(
            MasteryRecord.learner_id == learner.id,
            MasteryRecord.evidence_count >= 2,
            CurriculumNode.type == "TOPIC",
        ).order_by(MasteryRecord.score.asc()).limit(5)
    )
    weak_topics = []
    for mastery_row, node_row in weak_topics_result.all():
        weak_topics.append({
            "topic_id": str(node_row.id),
            "topic_name": node_row.name,
            "subject_code": node_row.subject_code.value,
            "mastery_level": mastery_row.level.value,
            "mistake_count": 0,
            "last_attempt_at": mastery_row.last_assessed_at.isoformat() if mastery_row.last_assessed_at else None,
        })

    # ---- Study streak ----
    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    week_start = today_start - timedelta(days=today_start.weekday())
    
    # Activity dates (last 30 days)
    activity_result = await db.execute(
        select(Attempt.started_at).where(
            Attempt.learner_id == learner.id,
            Attempt.started_at >= today_start - timedelta(days=30),
        )
    )
    activity_dates = set()
    for a in activity_result.scalars().all():
        activity_dates.add(a.started_at.date())

    streak = 0
    check_date = now.date()
    while check_date in activity_dates:
        streak += 1
        check_date -= timedelta(days=1)

    # ---- Time spent today/week ----
    time_today_result = await db.execute(
        select(func.sum(Attempt.time_spent_seconds)).where(
            Attempt.learner_id == learner.id,
            Attempt.started_at >= today_start,
        )
    )
    time_today = time_today_result.scalar() or 0

    time_week_result = await db.execute(
        select(func.sum(Attempt.time_spent_seconds)).where(
            Attempt.learner_id == learner.id,
            Attempt.started_at >= week_start,
        )
    )
    time_week = time_week_result.scalar() or 0

    return {
        "learner": {
            "name": learner.name,
            "board": learner.board.value,
            "current_class": learner.current_class,
            "stream": learner.stream,
            "subjects": [s.value for s in learner.subjects],
        },
        "quick_stats": {
            "mastery_progress": len([m for m in mastery_records if m.level in ["PROFICIENT", "MASTERED"]]) / max(len(mastery_records), 1) * 100,
            "questions_solved_today": attempts_today,
            "questions_solved_week": attempts_week,
            "due_revision_count": due_revision,
            "overdue_revision_count": overdue_revision,
            "unresolved_mistakes": unresolved_mistakes,
            "study_streak_days": streak,
            "total_study_minutes_today": round(time_today / 60, 1),
            "total_study_minutes_week": round(time_week / 60, 1),
        },
        "weak_topics": weak_topics,
        "upcoming_exams": [
            {
                "id": str(e.id),
                "title": e.title,
                "type": e.type.value,
                "subject_code": e.subject_code.value if e.subject_code else None,
                "start_at": e.start_at.isoformat(),
                "all_day": e.all_day,
            }
            for e in upcoming_exams
        ],
        "today_plan": [
            {
                "id": str(item.id),
                "type": item.type.value,
                "title": item.title,
                "subject_code": item.subject_code.value if item.subject_code else None,
                "chapter_id": str(item.chapter_id) if item.chapter_id else None,
                "estimated_minutes": item.estimated_minutes,
                "priority": item.priority,
            }
            for item in today_items
        ],
        "continue_learning": (
            {
                "type": "PRACTICE",
                "id": str(continue_learning.id),
                "title": f"Continue Practice",
                "progress_percentage": 50,
            }
            if continue_learning
            else None
        ),
    }