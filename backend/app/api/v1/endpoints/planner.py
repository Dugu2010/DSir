from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta, timezone
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.planner import StudyPlan, PlanItem, CalendarEvent
from app.models.learner import LearnerProfile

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