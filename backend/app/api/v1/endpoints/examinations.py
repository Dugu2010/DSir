from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime, timezone
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.examination import Examination, ExaminationQuestion, ExaminationResult
from app.models.question import Question
from app.models.learner import LearnerProfile

router = APIRouter()


class ExaminationCreate(BaseModel):
    type: str
    title: str
    description: Optional[str] = None
    subject_codes: list[str]
    chapter_ids: list[str] = []
    topic_ids: list[str] = []
    duration_minutes: int
    max_marks: int
    question_distribution: list[dict] = []
    difficulty_distribution: list[dict] = []
    settings: dict = {}


class ExaminationResponse(BaseModel):
    id: str
    type: str
    title: str
    description: Optional[str] = None
    subject_codes: list[str]
    chapter_ids: list[str]
    topic_ids: list[str]
    duration_minutes: int
    max_marks: int
    status: str
    scheduled_at: Optional[datetime] = None
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
    time_remaining_seconds: Optional[int] = None
    current_question_index: int
    questions: list[dict]
    settings: dict


@router.post("", response_model=ExaminationResponse)
async def create_examination(
    exam_data: ExaminationCreate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    exam = Examination(
        learner_id=learner.id,
        type=exam_data.type,
        title=exam_data.title,
        description=exam_data.description,
        subject_codes=exam_data.subject_codes,
        chapter_ids=exam_data.chapter_ids,
        topic_ids=exam_data.topic_ids,
        duration_minutes=exam_data.duration_minutes,
        max_marks=exam_data.max_marks,
        question_distribution=exam_data.question_distribution,
        difficulty_distribution=exam_data.difficulty_distribution,
        settings=exam_data.settings,
        status="DRAFT",
    )
    db.add(exam)
    await db.commit()
    await db.refresh(exam)

    return ExaminationResponse(
        id=str(exam.id),
        type=exam.type,
        title=exam.title,
        description=exam.description,
        subject_codes=exam.subject_codes,
        chapter_ids=exam.chapter_ids,
        topic_ids=exam.topic_ids,
        duration_minutes=exam.duration_minutes,
        max_marks=exam.max_marks,
        status=exam.status,
        scheduled_at=exam.scheduled_at,
        started_at=exam.started_at,
        completed_at=exam.completed_at,
        time_remaining_seconds=exam.time_remaining_seconds,
        current_question_index=exam.current_question_index,
        questions=exam.questions,
        settings=exam.settings,
    )


@router.get("")
async def list_examinations(
    status: Optional[str] = None,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    conditions = [Examination.learner_id == learner.id]
    if status:
        conditions.append(Examination.status == status)

    result = await db.execute(
        select(Examination).where(*conditions).order_by(Examination.created_at.desc())
    )
    exams = result.scalars().all()

    return [
        {
            "id": str(e.id),
            "type": e.type,
            "title": e.title,
            "status": e.status,
            "duration_minutes": e.duration_minutes,
            "max_marks": e.max_marks,
            "scheduled_at": e.scheduled_at.isoformat() if e.scheduled_at else None,
            "started_at": e.started_at.isoformat() if e.started_at else None,
            "completed_at": e.completed_at.isoformat() if e.completed_at else None,
        }
        for e in exams
    ]


@router.get("/{exam_id}", response_model=ExaminationResponse)
async def get_examination(
    exam_id: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    exam_result = await db.execute(
        select(Examination).where(Examination.id == exam_id)
    )
    exam = exam_result.scalar_one_or_none()
    if not exam or exam.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Examination not found")

    return ExaminationResponse(
        id=str(exam.id),
        type=exam.type,
        title=exam.title,
        description=exam.description,
        subject_codes=exam.subject_codes,
        chapter_ids=exam.chapter_ids,
        topic_ids=exam.topic_ids,
        duration_minutes=exam.duration_minutes,
        max_marks=exam.max_marks,
        status=exam.status,
        scheduled_at=exam.scheduled_at,
        started_at=exam.started_at,
        completed_at=exam.completed_at,
        time_remaining_seconds=exam.time_remaining_seconds,
        current_question_index=exam.current_question_index,
        questions=exam.questions,
        settings=exam.settings,
    )


@router.post("/{exam_id}/start")
async def start_examination(
    exam_id: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    exam_result = await db.execute(
        select(Examination).where(Examination.id == exam_id)
    )
    exam = exam_result.scalar_one_or_none()
    if not exam or exam.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Examination not found")

    if exam.status not in ["DRAFT", "SCHEDULED"]:
        raise HTTPException(status_code=400, detail="Examination already started or completed")

    now = datetime.now(timezone.utc)
    exam.status = "IN_PROGRESS"
    exam.started_at = now
    exam.time_remaining_seconds = exam.duration_minutes * 60
    await db.commit()
    await db.refresh(exam)

    return {"success": True, "examination_id": str(exam.id), "started_at": now.isoformat()}


@router.post("/{exam_id}/submit")
async def submit_examination(
    exam_id: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    exam_result = await db.execute(
        select(Examination).where(Examination.id == exam_id)
    )
    exam = exam_result.scalar_one_or_none()
    if not exam or exam.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Examination not found")

    if exam.status != "IN_PROGRESS":
        raise HTTPException(status_code=400, detail="Examination not in progress")

    exam.status = "COMPLETED"
    exam.completed_at = datetime.now(timezone.utc)
    exam.time_remaining_seconds = 0
    await db.commit()
    await db.refresh(exam)

    return {"success": True, "examination_id": str(exam.id)}