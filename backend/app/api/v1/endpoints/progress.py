from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timedelta, timezone
from sqlalchemy import select, func, desc, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.curriculum import MasteryRecord, CurriculumNode
from app.models.learner import LearnerProfile
from app.models.question import Attempt
from app.models.examination import Examination, ExaminationResult
from app.models.mistake import MistakeRecord
from app.models.enums import (
    DifficultyLevel, MistakeCategory, AttemptStatus, CurriculumNodeType, SubjectCode,
)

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


@router.get("/dashboard")
async def get_dashboard(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Comprehensive student dashboard with real persisted data."""
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    now = datetime.now(timezone.utc)
    week_start = now - timedelta(days=now.weekday())
    month_start = now.replace(day=1)

    # ---- Mastery overview ----
    mastery_result = await db.execute(
        select(MasteryRecord).where(MasteryRecord.learner_id == learner.id)
    )
    mastery_records = mastery_result.scalars().all()
    total_topics = len(mastery_records)
    by_level = {}
    for record in mastery_records:
        level = record.level.value
        by_level[level] = by_level.get(level, 0) + 1
    proficient = by_level.get("PROFICIENT", 0) + by_level.get("MASTERED", 0)
    overall_mastery = round(proficient / max(total_topics, 1) * 100, 1)

    # ---- Subject-wise progress ----
    subjects_result = await db.execute(
        select(CurriculumNode).where(
            CurriculumNode.type == "SUBJECT",
            CurriculumNode.is_active == True,
        ).order_by(CurriculumNode.order)
    )
    subjects = subjects_result.scalars().all()

    subject_progress = []
    for subject in subjects:
        subject_mastery_result = await db.execute(
            select(MasteryRecord).where(
                MasteryRecord.learner_id == learner.id,
                MasteryRecord.node_id == subject.id,
            )
        )
        subject_mastery = subject_mastery_result.scalar_one_or_none()

        # Count topics attempted in this subject
        subject_topics_result = await db.execute(
            select(CurriculumNode).where(
                CurriculumNode.subject_code == SubjectCode(subject.code),
                CurriculumNode.type == "TOPIC",
                CurriculumNode.is_active == True,
            )
        )
        subject_topics = subject_topics_result.scalars().all()
        subject_topic_ids = [t.id for t in subject_topics]

        subject_attempted = 0
        if subject_topic_ids:
            attempted_result = await db.execute(
                select(func.count(MasteryRecord.id)).where(
                    MasteryRecord.learner_id == learner.id,
                    MasteryRecord.node_id.in_(subject_topic_ids),
                )
            )
            subject_attempted = attempted_result.scalar() or 0

        # Recent exam performance for this subject
        recent_exam_result = await db.execute(
            select(ExaminationResult).where(
                ExaminationResult.learner_id == learner.id,
            ).order_by(desc(ExaminationResult.evaluated_at)).limit(1)
        )
        recent_exam = recent_exam_result.scalar_one_or_none()

        subject_progress.append({
            "subject_code": subject.code,
            "subject_name": subject.name,
            "mastery_score": round(subject_mastery.score, 1) if subject_mastery else 0,
            "mastery_level": subject_mastery.level.value if subject_mastery else "NOT_STARTED",
            "topics_attempted": subject_attempted,
            "total_topics": len(subject_topics),
            "recent_percentage": recent_exam.percentage if recent_exam else None,
        })

    # ---- Weak topics (lowest mastery with attempts) ----
    weak_result = await db.execute(
        select(MasteryRecord, CurriculumNode).join(
            CurriculumNode, MasteryRecord.node_id == CurriculumNode.id
        ).where(
            MasteryRecord.learner_id == learner.id,
            MasteryRecord.evidence_count >= 2,
            CurriculumNode.type == "TOPIC",
        ).order_by(MasteryRecord.score.asc()).limit(5)
    )
    weak_topics = []
    for mastery, node in weak_result:
        weak_topics.append({
            "topic_id": str(node.id),
            "topic_name": node.name,
            "chapter_name": "",
            "subject_code": node.subject_code.value,
            "mastery_score": round(mastery.score, 1),
            "level": mastery.level.value,
            "evidence_count": mastery.evidence_count,
            "next_review_at": mastery.next_review_at.isoformat() if mastery.next_review_at else None,
        })

    # ---- Strong topics ----
    strong_result = await db.execute(
        select(MasteryRecord, CurriculumNode).join(
            CurriculumNode, MasteryRecord.node_id == CurriculumNode.id
        ).where(
            MasteryRecord.learner_id == learner.id,
            MasteryRecord.level.in_(["PROFICIENT", "MASTERED"]),
            CurriculumNode.type == "TOPIC",
        ).order_by(MasteryRecord.score.desc()).limit(5)
    )
    strong_topics = []
    for mastery, node in strong_result:
        strong_topics.append({
            "topic_id": str(node.id),
            "topic_name": node.name,
            "mastery_score": round(mastery.score, 1),
            "level": mastery.level.value,
        })

    # ---- Recent examinations ----
    recent_exams_result = await db.execute(
        select(ExaminationResult).where(
            ExaminationResult.learner_id == learner.id,
        ).order_by(desc(ExaminationResult.evaluated_at)).limit(5)
    )
    recent_exams = []
    for er in recent_exams_result.scalars().all():
        recent_exams.append({
            "examination_id": str(er.examination_id),
            "total_score": er.total_score,
            "max_score": er.max_score,
            "percentage": er.percentage,
            "correct_count": er.correct_count,
            "wrong_count": er.wrong_count,
            "total_questions": er.total_questions,
            "evaluated_at": er.evaluated_at.isoformat() if er.evaluated_at else None,
        })

    # ---- Unresolved mistakes (for revision) ----
    mistakes_result = await db.execute(
        select(MistakeRecord).where(
            MistakeRecord.learner_id == learner.id,
            MistakeRecord.is_resolved == False,
        ).order_by(desc(MistakeRecord.last_occurred_at)).limit(10)
    )
    mistakes = []
    for m in mistakes_result.scalars().all():
        mistakes.append({
            "id": str(m.id),
            "question_id": str(m.question_id),
            "subject_code": m.subject_code.value,
            "category": m.category,
            "last_occurred_at": m.last_occurred_at.isoformat() if m.last_occurred_at else None,
            "next_review_at": m.next_review_at.isoformat() if m.next_review_at else None,
            "occurrence_count": m.occurrence_count,
        })

    # ---- Activity heatmap (last 30 days) ----
    start_date = now - timedelta(days=30)
    activity_result = await db.execute(
        select(Attempt.started_at).where(
            Attempt.learner_id == learner.id,
            Attempt.started_at >= start_date,
        )
    )
    attempts = activity_result.scalars().all()
    activity = {}
    for attempt in attempts:
        date_key = attempt.started_at.date().isoformat()
        activity[date_key] = activity.get(date_key, 0) + 1

    # ---- Study streak ----
    streak = 0
    check_date = now.date()
    while True:
        day_key = check_date.isoformat()
        if activity.get(day_key, 0) > 0:
            streak += 1
            check_date -= timedelta(days=1)
        else:
            break

    # ---- Time spent ----
    total_time_result = await db.execute(
        select(func.sum(Attempt.time_spent_seconds)).where(Attempt.learner_id == learner.id)
    )
    total_time_seconds = total_time_result.scalar() or 0

    # ---- Upcoming exams (scheduled) ----
    upcoming_exams_result = await db.execute(
        select(Examination).where(
            Examination.learner_id == learner.id,
            Examination.status == "SCHEDULED",
        ).order_by(Examination.scheduled_at.asc()).limit(5)
    )
    upcoming_exams = []
    for e in upcoming_exams_result.scalars().all():
        upcoming_exams.append({
            "id": str(e.id),
            "title": e.title,
            "type": e.type,
            "scheduled_at": e.scheduled_at.isoformat() if e.scheduled_at else None,
            "duration_minutes": e.duration_minutes,
        })

    return {
        "learner": {
            "id": str(learner.id),
            "name": learner.name,
            "email": learner.email,
            "current_class": learner.current_class,
            "board": learner.board.value,
            "stream": learner.stream,
        },
        "overview": {
            "overall_mastery": overall_mastery,
            "total_topics_attempted": total_topics,
            "proficient_topics": proficient,
            "total_time_hours": round(total_time_seconds / 3600, 1),
            "study_streak_days": streak,
        },
        "subject_progress": subject_progress,
        "weak_topics": weak_topics,
        "strong_topics": strong_topics,
        "recent_examinations": recent_exams,
        "upcoming_examinations": upcoming_exams,
        "unresolved_mistakes": mistakes,
        "activity_heatmap": activity,
        "stats": {
            "total_questions_attempted": len(attempts) + 0,  # approximate
            "unresolved_mistakes_count": len(mistakes),
        },
    }


@router.get("/mistakes")
async def get_mistakes(
    resolved: Optional[bool] = None,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Get mistake notebook - incorrect answers for revision."""
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    conditions = [MistakeRecord.learner_id == learner.id]
    if resolved is not None:
        conditions.append(MistakeRecord.is_resolved == resolved)

    result = await db.execute(
        select(MistakeRecord).where(*conditions).order_by(desc(MistakeRecord.last_occurred_at))
    )
    mistakes = result.scalars().all()

    return [
        {
            "id": str(m.id),
            "question_id": str(m.question_id),
            "subject_code": m.subject_code.value,
            "chapter_id": str(m.chapter_id) if m.chapter_id else None,
            "topic_id": str(m.topic_id) if m.topic_id else None,
            "category": m.category,
            "category_confidence": m.category_confidence,
            "is_resolved": m.is_resolved,
            "occurrence_count": m.occurrence_count,
            "first_occurred_at": m.first_occurred_at.isoformat() if m.first_occurred_at else None,
            "last_occurred_at": m.last_occurred_at.isoformat() if m.last_occurred_at else None,
            "next_review_at": m.next_review_at.isoformat() if m.next_review_at else None,
            "notes": m.notes,
        }
        for m in mistakes
    ]


@router.post("/mistakes/{mistake_id}/resolve")
async def resolve_mistake(
    mistake_id: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Mark a mistake as resolved (revised and understood)."""
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    mistake_result = await db.execute(
        select(MistakeRecord).where(MistakeRecord.id == mistake_id)
    )
    mistake = mistake_result.scalar_one_or_none()
    if not mistake or mistake.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Mistake record not found")

    mistake.is_resolved = True
    mistake.resolved_at = datetime.now(timezone.utc)
    await db.commit()

    return {"success": True, "mistake_id": mistake_id}
