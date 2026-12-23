from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta, timezone
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.curriculum import MasteryRecord, CurriculumNode
from app.models.learner import LearnerProfile
from app.models.question import Attempt
from app.models.examination import Examination
from app.models.mistake import MistakeRecord

router = APIRouter()


@router.get("/mastery")
async def get_mastery_overview(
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
        select(MasteryRecord).where(MasteryRecord.learner_id == learner.id)
    )
    mastery_records = result.scalars().all()

    by_level = {}
    for record in mastery_records:
        level = record.level.value
        by_level[level] = by_level.get(level, 0) + 1

    total = len(mastery_records)
    proficient = by_level.get("PROFICIENT", 0) + by_level.get("MASTERED", 0)

    return {
        "total_nodes": total,
        "by_level": by_level,
        "mastery_percentage": round(proficient / max(total, 1) * 100, 1),
    }


@router.get("/mastery/{subject_code}")
async def get_subject_mastery(
    subject_code: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    subject_result = await db.execute(
        select(CurriculumNode).where(
            CurriculumNode.code == subject_code,
            CurriculumNode.type == "SUBJECT",
            CurriculumNode.is_active == True,
        )
    )
    subject = subject_result.scalar_one_or_none()
    if not subject:
        raise HTTPException(status_code=404, detail="Subject not found")

    units_result = await db.execute(
        select(CurriculumNode).where(
            CurriculumNode.parent_id == subject.id,
            CurriculumNode.type == "UNIT",
            CurriculumNode.is_active == True,
        ).order_by(CurriculumNode.order)
    )
    units = units_result.scalars().all()

    result = []
    for unit in units:
        chapters_result = await db.execute(
            select(CurriculumNode).where(
                CurriculumNode.parent_id == unit.id,
                CurriculumNode.type == "CHAPTER",
                CurriculumNode.is_active == True,
            ).order_by(CurriculumNode.order)
        )
        chapters = chapters_result.scalars().all()

        unit_mastery_result = await db.execute(
            select(MasteryRecord).where(
                MasteryRecord.learner_id == learner.id,
                MasteryRecord.node_id == unit.id,
            )
        )
        unit_mastery = unit_mastery_result.scalar_one_or_none()

        chapter_data = []
        for chapter in chapters:
            chapter_mastery_result = await db.execute(
                select(MasteryRecord).where(
                    MasteryRecord.learner_id == learner.id,
                    MasteryRecord.node_id == chapter.id,
                )
            )
            chapter_mastery = chapter_mastery_result.scalar_one_or_none()
            chapter_data.append({
                "id": str(chapter.id),
                "code": chapter.code,
                "name": chapter.name,
                "mastery_level": chapter_mastery.level.value if chapter_mastery else "NOT_STARTED",
                "mastery_score": chapter_mastery.score if chapter_mastery else 0,
            })

        result.append({
            "id": str(unit.id),
            "code": unit.code,
            "name": unit.name,
            "mastery_level": unit_mastery.level.value if unit_mastery else "NOT_STARTED",
            "mastery_score": unit_mastery.score if unit_mastery else 0,
            "chapters": chapter_data,
        })

    subject_mastery_result = await db.execute(
        select(MasteryRecord).where(
            MasteryRecord.learner_id == learner.id,
            MasteryRecord.node_id == subject.id,
        )
    )
    subject_mastery = subject_mastery_result.scalar_one_or_none()

    return {
        "subject_code": subject_code,
        "units": result,
        "subject_mastery": subject_mastery.score if subject_mastery else 0,
    }


@router.get("/activity")
async def get_activity_heatmap(
    days: int = 90,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    start_date = datetime.now(timezone.utc) - timedelta(days=days)

    attempts_result = await db.execute(
        select(Attempt.started_at).where(
            Attempt.learner_id == learner.id,
            Attempt.started_at >= start_date,
        )
    )
    attempts = attempts_result.scalars().all()

    activity = {}
    for attempt in attempts:
        date_key = attempt.started_at.date().isoformat()
        activity[date_key] = activity.get(date_key, 0) + 1

    return {"activity": activity, "days": days}


@router.get("/stats")
async def get_progress_stats(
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
    week_start = now - timedelta(days=now.weekday())
    month_start = now.replace(day=1)

    total_attempts_result = await db.execute(
        select(func.count(Attempt.id)).where(Attempt.learner_id == learner.id)
    )
    total_attempts = total_attempts_result.scalar() or 0

    week_attempts_result = await db.execute(
        select(func.count(Attempt.id)).where(
            Attempt.learner_id == learner.id,
            Attempt.started_at >= week_start,
        )
    )
    week_attempts = week_attempts_result.scalar() or 0

    month_attempts_result = await db.execute(
        select(func.count(Attempt.id)).where(
            Attempt.learner_id == learner.id,
            Attempt.started_at >= month_start,
        )
    )
    month_attempts = month_attempts_result.scalar() or 0

    total_exams_result = await db.execute(
        select(func.count(Examination.id)).where(Examination.learner_id == learner.id)
    )
    total_exams = total_exams_result.scalar() or 0

    completed_exams_result = await db.execute(
        select(func.count(Examination.id)).where(
            Examination.learner_id == learner.id,
            Examination.status == "COMPLETED",
        )
    )
    completed_exams = completed_exams_result.scalar() or 0

    total_mistakes_result = await db.execute(
        select(func.count(MistakeRecord.id)).where(MistakeRecord.learner_id == learner.id)
    )
    total_mistakes = total_mistakes_result.scalar() or 0

    unresolved_mistakes_result = await db.execute(
        select(func.count(MistakeRecord.id)).where(
            MistakeRecord.learner_id == learner.id,
            MistakeRecord.is_resolved == False,
        )
    )
    unresolved_mistakes = unresolved_mistakes_result.scalar() or 0

    return {
        "total_questions_attempted": total_attempts,
        "questions_this_week": week_attempts,
        "questions_this_month": month_attempts,
        "total_examinations": total_exams,
        "completed_examinations": completed_exams,
        "total_mistakes": total_mistakes,
        "unresolved_mistakes": unresolved_mistakes,
    }