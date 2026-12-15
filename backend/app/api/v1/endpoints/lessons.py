from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.lesson import Lesson, LessonBlock, LessonProgress
from app.models.learner import LearnerProfile

router = APIRouter()


class LessonBlockResponse(BaseModel):
    id: str
    type: str
    title: Optional[str] = None
    content: str
    content_html: Optional[str] = None
    order: int
    metadata: dict = {}


class LessonResponse(BaseModel):
    id: str
    chapter_id: str
    topic_id: Optional[str] = None
    title: str
    description: Optional[str] = None
    learning_objectives: list[str] = []
    prerequisites: list[str] = []
    blocks: list[LessonBlockResponse] = []
    estimated_minutes: int
    difficulty: str
    is_published: bool
    version: int
    created_at: datetime
    updated_at: datetime


class LessonProgressCreate(BaseModel):
    lesson_id: str
    current_block_index: int = 0
    completed_blocks: list[str] = []
    time_spent_seconds: int = 0
    is_completed: bool = False
    completed_at: Optional[datetime] = None


class LessonProgressResponse(BaseModel):
    id: str
    learner_id: str
    lesson_id: str
    current_block_index: int
    completed_blocks: list[str]
    time_spent_seconds: int
    is_completed: bool
    completed_at: Optional[datetime] = None
    updated_at: datetime


@router.get("/chapter/{chapter_id}")
async def get_lessons_for_chapter(
    chapter_id: str,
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
        select(Lesson).where(
            Lesson.chapter_id == chapter_id,
            Lesson.is_published == True,
        ).order_by(Lesson.order)
    )
    lessons = result.scalars().all()

    return [
        {
            "id": str(l.id),
            "chapter_id": str(l.chapter_id),
            "topic_id": str(l.topic_id) if l.topic_id else None,
            "title": l.title,
            "description": l.description,
            "learning_objectives": l.learning_objectives,
            "prerequisites": l.prerequisites,
            "estimated_minutes": l.estimated_minutes,
            "difficulty": l.difficulty.value,
            "order": l.order,
            "is_published": l.is_published,
        }
        for l in lessons
    ]


@router.get("/{lesson_id}", response_model=LessonResponse)
async def get_lesson(
    lesson_id: str,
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
        select(Lesson).where(Lesson.id == lesson_id)
    )
    lesson = result.scalar_one_or_none()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    # Load blocks
    blocks_result = await db.execute(
        select(LessonBlock).where(
            LessonBlock.lesson_id == lesson.id
        ).order_by(LessonBlock.order)
    )
    blocks = blocks_result.scalars().all()

    return LessonResponse(
        id=str(lesson.id),
        chapter_id=str(lesson.chapter_id),
        topic_id=str(lesson.topic_id) if lesson.topic_id else None,
        title=lesson.title,
        description=lesson.description,
        learning_objectives=lesson.learning_objectives,
        prerequisites=lesson.prerequisites,
        blocks=[
            LessonBlockResponse(
                id=str(b.id),
                type=b.type.value,
                title=b.title,
                content=b.content,
                content_html=b.content_html,
                order=b.order,
                metadata=b.block_metadata,
            )
            for b in blocks
        ],
        estimated_minutes=lesson.estimated_minutes,
        difficulty=lesson.difficulty.value,
        is_published=lesson.is_published,
        version=lesson.version,
        created_at=lesson.created_at,
        updated_at=lesson.updated_at,
    )


@router.post("/{lesson_id}/progress", response_model=LessonProgressResponse)
async def update_lesson_progress(
    lesson_id: str,
    progress_data: LessonProgressCreate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    # Verify lesson exists
    lesson_result = await db.execute(select(Lesson).where(Lesson.id == lesson_id))
    lesson = lesson_result.scalar_one_or_none()
    if not lesson:
        raise HTTPException(status_code=404, detail="Lesson not found")

    # Upsert progress
    progress_result = await db.execute(
        select(LessonProgress).where(
            LessonProgress.learner_id == learner.id,
            LessonProgress.lesson_id == lesson_id,
        )
    )
    progress = progress_result.scalar_one_or_none()

    if progress:
        progress.current_block_index = progress_data.current_block_index
        progress.completed_blocks = progress_data.completed_blocks
        progress.time_spent_seconds = progress_data.time_spent_seconds
        progress.is_completed = progress_data.is_completed
        progress.completed_at = progress_data.completed_at
    else:
        progress = LessonProgress(
            learner_id=learner.id,
            lesson_id=lesson_id,
            current_block_index=progress_data.current_block_index,
            completed_blocks=progress_data.completed_blocks,
            time_spent_seconds=progress_data.time_spent_seconds,
            is_completed=progress_data.is_completed,
            completed_at=progress_data.completed_at,
        )
        db.add(progress)

    await db.commit()
    await db.refresh(progress)

    return LessonProgressResponse(
        id=str(progress.id),
        learner_id=str(progress.learner_id),
        lesson_id=str(progress.lesson_id),
        current_block_index=progress.current_block_index,
        completed_blocks=progress.completed_blocks,
        time_spent_seconds=progress.time_spent_seconds,
        is_completed=progress.is_completed,
        completed_at=progress.completed_at,
        updated_at=progress.updated_at,
    )