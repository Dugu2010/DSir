from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta, timezone
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
import uuid as uuid_module

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.planner import StudyPlan, PlanItem, CalendarEvent
from app.models.learner import LearnerProfile
from app.models.curriculum import MasteryRecord, CurriculumNode
from app.models.enums import (
    PlanItemType, PlanItemStatus, CalendarEventType, SubjectCode,
    CurriculumNodeType, ExaminationType,
)
from app.models.question import Question
from app.models.examination import Examination

router = APIRouter()


class PlanItemCreate(BaseModel):
    type: str
    title: str
    description: Optional[str] = None
    subject_code: Optional[str] = None
    chapter_id: Optional[str] = None
    topic_id: Optional[str] = None
    scheduled_date: datetime
    scheduled_start_time: Optional[str] = None
    estimated_minutes: int
    priority: int = 0
    depends_on: list[str] = []


class StudyPlanCreate(BaseModel):
    title: str
    description: Optional[str] = None
    target_examination_id: Optional[str] = None
    start_date: datetime
    end_date: datetime
    items: list[PlanItemCreate] = []


@router.post("/plans", response_model=dict)
async def create_study_plan(
    plan_data: StudyPlanCreate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    plan = StudyPlan(
        learner_id=learner.id,
        title=plan_data.title,
        description=plan_data.description,
        target_examination_id=plan_data.target_examination_id,
        start_date=plan_data.start_date,
        end_date=plan_data.end_date,
        status="ACTIVE",
    )
    db.add(plan)
    await db.flush()

    for item_data in plan_data.items:
        item = PlanItem(
            plan_id=plan.id,
            learner_id=learner.id,
            type=item_data.type,
            title=item_data.title,
            description=item_data.description,
            subject_code=item_data.subject_code,
            chapter_id=item_data.chapter_id,
            topic_id=item_data.topic_id,
            scheduled_date=item_data.scheduled_date,
            scheduled_start_time=item_data.scheduled_start_time,
            estimated_minutes=item_data.estimated_minutes,
            priority=item_data.priority,
            depends_on=item_data.depends_on,
            status="PENDING",
        )
        db.add(item)

    await db.commit()
    await db.refresh(plan)

    return {"success": True, "plan_id": str(plan.id)}


@router.get("/plans")
async def list_study_plans(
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
        select(StudyPlan).where(StudyPlan.learner_id == learner.id).order_by(StudyPlan.created_at.desc())
    )
    plans = result.scalars().all()

    # Load items for each plan
    plan_list = []
    for p in plans:
        items_result = await db.execute(
            select(PlanItem).where(PlanItem.plan_id == p.id).order_by(PlanItem.scheduled_date)
        )
        items = items_result.scalars().all()
        plan_list.append({
            "id": str(p.id),
            "title": p.title,
            "description": p.description,
            "start_date": p.start_date.isoformat(),
            "end_date": p.end_date.isoformat(),
            "status": p.status,
            "items_count": len(items),
            "completed_items": len([i for i in items if i.status == "COMPLETED"]),
        })

    return plan_list


@router.get("/today")
async def get_today_plan(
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
    today_end = today_start + timedelta(days=1)

    result = await db.execute(
        select(PlanItem).where(
            PlanItem.learner_id == learner.id,
            PlanItem.scheduled_date >= today_start,
            PlanItem.scheduled_date < today_end,
            PlanItem.status.in_(["PENDING", "IN_PROGRESS"]),
        ).order_by(PlanItem.priority.desc(), PlanItem.scheduled_start_time)
    )
    items = result.scalars().all()

    return [
        {
            "id": str(i.id),
            "type": i.type,
            "title": i.title,
            "subject_code": i.subject_code.value if i.subject_code else None,
            "chapter_id": str(i.chapter_id) if i.chapter_id else None,
            "topic_id": str(i.topic_id) if i.topic_id else None,
            "estimated_minutes": i.estimated_minutes,
            "priority": i.priority,
            "status": i.status.value,
        }
        for i in items
    ]


@router.patch("/items/{item_id}")
async def update_plan_item(
    item_id: str,
    status: str,
    actual_minutes: Optional[int] = None,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    from app.models.planner import PlanItem, PlanItemStatus

    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    result = await db.execute(
        select(PlanItem).where(PlanItem.id == item_id)
    )
    item = result.scalar_one_or_none()
    if not item or item.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Plan item not found")

    update_data = {"status": PlanItemStatus(status)}
    if status == "COMPLETED":
        item.completed_at = datetime.now(timezone.utc)
        if actual_minutes:
            item.actual_minutes = actual_minutes

    item.status = PlanItemStatus(status)

    await db.commit()
    await db.refresh(item)

    return {"success": True, "item_id": str(item.id)}


# ============================================================================
# Intelligent Preparation Planner
# ============================================================================

class ExamPrepPlanRequest(BaseModel):
    examination_date: datetime
    examination_title: str
    subject_codes: list[str]
    chapters_per_subject: dict[str, list[str]] = {}
    daily_study_hours: float = 3.0
    prefer_weak_topics_first: bool = True
    include_revision_days: bool = True


class PlanGenerationResponse(BaseModel):
    plan_id: str
    total_days: int
    total_sessions: int
    subjects_covered: list[str]


@router.post("/plans/generate", response_model=PlanGenerationResponse)
async def generate_exam_prep_plan(
    plan_request: ExamPrepPlanRequest,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Generate an intelligent exam preparation plan based on:
    - Examination date and remaining days
    - Student's weak areas (from mastery records)
    - Subject-wise chapter distribution
    - Daily study hours available
    """
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    exam_date = plan_request.examination_date
    now = datetime.now(timezone.utc)
    remaining_days = (exam_date.date() - now.date()).days
    if remaining_days <= 0:
        raise HTTPException(status_code=400, detail="Examination date must be in the future")

    daily_minutes = int(plan_request.daily_study_hours * 60)
    session_minutes = 45  # Pomodoro-style sessions
    sessions_per_day = max(1, daily_minutes // session_minutes)

    # Determine subjects to cover
    subjects_to_cover = plan_request.subject_codes or [s.value for s in learner.subjects]

    # Build topic list with weakness scores per subject
    subject_topics: dict[str, list[tuple]] = {}  # subject -> [(node_id, name, score, chapter_id)]
    for subject_code in subjects_to_cover:
        # Get all topics for this subject
        topics_result = await db.execute(
            select(CurriculumNode).where(
                CurriculumNode.subject_code == SubjectCode(subject_code),
                CurriculumNode.type == "TOPIC",
                CurriculumNode.is_active == True,
            ).order_by(CurriculumNode.order)
        )
        topics = topics_result.scalars().all()

        topic_list = []
        for topic in topics:
            # Get mastery score (0 if not attempted)
            mastery_result = await db.execute(
                select(MasteryRecord).where(
                    MasteryRecord.learner_id == learner.id,
                    MasteryRecord.node_id == topic.id,
                    MasteryRecord.node_type == CurriculumNodeType.TOPIC,
                )
            )
            mastery = mastery_result.scalar_one_or_none()
            score = mastery.score if mastery else 0.0
            chapter_id = str(topic.parent_id) if topic.parent_id else None
            topic_list.append((topic.id, topic.name, score, chapter_id))

        # Sort by weakness (lowest score first) if requested
        if plan_request.prefer_weak_topics_first:
            topic_list.sort(key=lambda x: x[2])

        subject_topics[subject_code] = topic_list

    # Create the study plan
    plan = StudyPlan(
        learner_id=learner.id,
        title=plan_request.examination_title,
        description=f"Auto-generated preparation plan for {plan_request.examination_title}",
        start_date=now,
        end_date=exam_date,
        status="ACTIVE",
    )
    db.add(plan)
    await db.flush()

    # Distribute topics across days
    all_topic_assignments: list[tuple] = []  # (subject_code, topic_id, topic_name, chapter_id)
    for subject_code, topics in subject_topics.items():
        for topic_id, topic_name, score, chapter_id in topics:
            all_topic_assignments.append((subject_code, topic_id, topic_name, chapter_id))

    total_topics = len(all_topic_assignments)
    if total_topics == 0:
        raise HTTPException(status_code=400, detail="No topics found for the selected subjects")

    # Calculate topics per day
    revision_days = 0
    if plan_request.include_revision_days and remaining_days > 5:
        revision_days = max(1, remaining_days // 5)
    teaching_days = remaining_days - revision_days
    teaching_days = max(1, teaching_days)

    topics_per_day = max(1, total_topics // teaching_days)

    # Create plan items
    current_date = now.date()
    day_index = 0
    topic_index = 0
    sessions_created = 0

    while topic_index < total_topics and day_index < teaching_days:
        date_str = current_date.isoformat()
        # Skip weekends optionally? No - include all days for exam prep
        topics_today = all_topic_assignments[topic_index:topic_index + topics_per_day]

        for subject_code, topic_id, topic_name, chapter_id in topics_today:
            # Create up to sessions_per_day sessions, but one per topic is fine
            item = PlanItem(
                plan_id=plan.id,
                learner_id=learner.id,
                type=PlanItemType.LEARN.value,
                title=f"Learn: {topic_name}",
                description=f"Study {topic_name} from {subject_code.replace('_', ' ')}",
                subject_code=SubjectCode(subject_code),
                chapter_id=uuid_module.UUID(chapter_id) if chapter_id else None,
                topic_id=uuid_module.UUID(topic_id),
                scheduled_date=datetime.combine(current_date, datetime.min.time()).replace(tzinfo=timezone.utc),
                scheduled_start_time=f"09:{day_index * 30 % 60:02d}",
                estimated_minutes=session_minutes,
                priority=10 - (day_index % 10),
                depends_on=[],
                status="PENDING",
            )
            db.add(item)
            sessions_created += 1

        topic_index += len(topics_today)
        current_date += timedelta(days=1)
        day_index += 1

    # Add revision days at the end
    if plan_request.include_revision_days and revision_days > 0:
        for rev_day in range(revision_days):
            item = PlanItem(
                plan_id=plan.id,
                learner_id=learner.id,
                type=PlanItemType.REVISE.value,
                title=f"Revision Day {rev_day + 1}",
                description="Review weak topics and practice questions",
                scheduled_date=datetime.combine(current_date, datetime.min.time()).replace(tzinfo=timezone.utc),
                scheduled_start_time="10:00",
                estimated_minutes=daily_minutes,
                priority=5,
                depends_on=[],
                status="PENDING",
            )
            db.add(item)
            sessions_created += 1
            current_date += timedelta(days=1)

    await db.commit()
    await db.refresh(plan)

    return PlanGenerationResponse(
        plan_id=str(plan.id),
        total_days=remaining_days,
        total_sessions=sessions_created,
        subjects_covered=subjects_to_cover,
    )


# ============================================================================
# Calendar Events
# ============================================================================

class CalendarEventCreate(BaseModel):
    title: str
    description: Optional[str] = None
    type: str
    start_at: datetime
    end_at: Optional[datetime] = None
    subject_code: Optional[str] = None
    all_day: bool = False
    location: Optional[str] = None
    recurrence: Optional[str] = None


class CalendarEventResponse(BaseModel):
    id: str
    title: str
    description: Optional[str]
    type: str
    start_at: datetime
    end_at: Optional[datetime]
    subject_code: Optional[str]
    all_day: bool
    location: Optional[str]


@router.post("/calendar", response_model=CalendarEventResponse)
async def create_calendar_event(
    event_data: CalendarEventCreate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    event = CalendarEvent(
        learner_id=learner.id,
        title=event_data.title,
        description=event_data.description,
        type=event_data.type,
        start_at=event_data.start_at,
        end_at=event_data.end_at,
        subject_code=SubjectCode(event_data.subject_code) if event_data.subject_code else None,
        all_day=event_data.all_day,
        location=event_data.location,
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)

    return CalendarEventResponse(
        id=str(event.id),
        title=event.title,
        description=event.description,
        type=event.type.value,
        start_at=event.start_at,
        end_at=event.end_at,
        subject_code=event.subject_code.value if event.subject_code else None,
        all_day=event.all_day,
        location=event.location,
    )


@router.get("/calendar", response_model=list[CalendarEventResponse])
async def list_calendar_events(
    start: Optional[str] = Query(None),
    end: Optional[str] = Query(None),
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    conditions = [CalendarEvent.learner_id == learner.id]
    if start:
        conditions.append(CalendarEvent.start_at >= datetime.fromisoformat(start))
    if end:
        conditions.append(CalendarEvent.start_at <= datetime.fromisoformat(end))

    result = await db.execute(
        select(CalendarEvent).where(*conditions).order_by(CalendarEvent.start_at)
    )
    events = result.scalars().all()

    return [
        CalendarEventResponse(
            id=str(e.id),
            title=e.title,
            description=e.description,
            type=e.type.value,
            start_at=e.start_at,
            end_at=e.end_at,
            subject_code=e.subject_code.value if e.subject_code else None,
            all_day=e.all_day,
            location=e.location,
        )
        for e in events
    ]


# ============================================================================
# Exam Countdown
# ============================================================================

class ExamCountdown(BaseModel):
    examination_id: str
    title: str
    exam_date: datetime
    days_remaining: int
    hours_remaining: int
    subject_code: Optional[str]
    type: str


@router.get("/exams/countdown", response_model=list[ExamCountdown])
async def get_exam_countdowns(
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
        select(CalendarEvent).where(
            CalendarEvent.learner_id == learner.id,
            CalendarEvent.type == "EXAMINATION",
            CalendarEvent.start_at >= now,
        ).order_by(CalendarEvent.start_at.asc()).limit(10)
    )
    events = result.scalars().all()

    countdowns = []
    for e in events:
        delta = e.start_at - now
        days = delta.days
        hours = delta.seconds // 3600
        countdowns.append(ExamCountdown(
            examination_id=str(e.id),
            title=e.title,
            exam_date=e.start_at,
            days_remaining=days,
            hours_remaining=hours,
            subject_code=e.subject_code.value if e.subject_code else None,
            type=e.type.value,
        ))

    return countdowns


# ============================================================================
# Weekly Timetable View
# ============================================================================

@router.get("/timetable/week")
async def get_weekly_timetable(
    week_start: Optional[str] = Query(None),
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    if week_start:
        ws = datetime.fromisoformat(week_start).date()
    else:
        now = datetime.now(timezone.utc)
        ws = (now - timedelta(days=now.weekday())).date()

    week_end = ws + timedelta(days=6)

    result = await db.execute(
        select(PlanItem).where(
            PlanItem.learner_id == learner.id,
            PlanItem.scheduled_date >= datetime(ws.year, ws.month, ws.day, tzinfo=timezone.utc),
            PlanItem.scheduled_date <= datetime(week_end.year, week_end.month, week_end.day, 23, 59, 59, tzinfo=timezone.utc),
        ).order_by(PlanItem.scheduled_date, PlanItem.priority.desc())
    )
    items = result.scalars().all()

    # Group by date
    timetable: dict[str, list] = {}
    for i in items:
        date_key = i.scheduled_date.date().isoformat()
        if date_key not in timetable:
            timetable[date_key] = []
        timetable[date_key].append({
            "id": str(i.id),
            "type": i.type.value,
            "title": i.title,
            "subject_code": i.subject_code.value if i.subject_code else None,
            "chapter_id": str(i.chapter_id) if i.chapter_id else None,
            "topic_id": str(i.topic_id) if i.topic_id else None,
            "estimated_minutes": i.estimated_minutes,
            "priority": i.priority,
            "status": i.status.value,
            "scheduled_start_time": i.scheduled_start_time,
        })

    return {
        "week_start": ws.isoformat(),
        "week_end": week_end.isoformat(),
        "timetable": timetable,
    }
