"""Progress endpoints: daily study activity for the 12-week heatmap."""

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models import LessonProgress, QuizAttempt, Submission, User
from app.schemas import ActivityResponse
from app.services import activity as activity_service
from app.utils.deps import get_current_active_user

router = APIRouter(prefix="/progress", tags=["Progress"])


@router.get("/activity", response_model=ActivityResponse)
async def get_activity(
    weeks: int = Query(activity_service.DEFAULT_WEEKS, ge=1, le=activity_service.MAX_WEEKS),
    tz_offset_minutes: int = Query(
        0,
        ge=activity_service.MIN_TZ_OFFSET_MINUTES,
        le=activity_service.MAX_TZ_OFFSET_MINUTES,
        description="Learner's offset from UTC in minutes, east positive (India = 330).",
    ),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """One entry per day for the last ``weeks`` weeks, in the learner's local days.

    Every number is counted from this learner's own rows: completed lessons,
    practice submissions, finished quiz attempts and recorded study seconds.
    Days without rows are returned with zeros so the grid never invents data.
    """
    now = datetime.now(timezone.utc)
    today_local = activity_service.local_date(now, tz_offset_minutes)
    start_day, end_day = activity_service.window_for(today_local, weeks)
    utc_start, utc_end = activity_service.utc_window(start_day, end_day, tz_offset_minutes)

    completions = (
        await db.execute(
            select(LessonProgress.completed_at).where(
                LessonProgress.user_id == current_user.id,
                LessonProgress.is_completed.is_(True),
                LessonProgress.completed_at.is_not(None),
                LessonProgress.completed_at >= utc_start,
                LessonProgress.completed_at < utc_end,
            )
        )
    ).scalars().all()

    lesson_time = (
        await db.execute(
            select(LessonProgress.updated_at, LessonProgress.time_spent_seconds).where(
                LessonProgress.user_id == current_user.id,
                LessonProgress.updated_at >= utc_start,
                LessonProgress.updated_at < utc_end,
                LessonProgress.time_spent_seconds > 0,
            )
        )
    ).all()

    practice = (
        await db.execute(
            select(Submission.submitted_at).where(
                Submission.user_id == current_user.id,
                Submission.submitted_at >= utc_start,
                Submission.submitted_at < utc_end,
            )
        )
    ).scalars().all()

    quizzes = (
        await db.execute(
            select(QuizAttempt.completed_at, QuizAttempt.duration_seconds).where(
                QuizAttempt.user_id == current_user.id,
                QuizAttempt.status != "in_progress",
                QuizAttempt.completed_at.is_not(None),
                QuizAttempt.completed_at >= utc_start,
                QuizAttempt.completed_at < utc_end,
            )
        )
    ).all()

    result = activity_service.build_activity(
        now=now,
        weeks=weeks,
        tz_offset_minutes=tz_offset_minutes,
        lesson_completions=completions,
        lesson_time=[(row[0], row[1]) for row in lesson_time],
        practice_answers=practice,
        quiz_attempts=[(row[0], row[1]) for row in quizzes],
    )
    return ActivityResponse(
        weeks=result.weeks,
        start=result.start,
        end=result.end,
        today=result.today,
        tz_offset_minutes=result.tz_offset_minutes,
        days=[
            {
                "date": day.date,
                "lessons_completed": day.lessons_completed,
                "practice_answered": day.practice_answered,
                "quiz_attempts": day.quiz_attempts,
                "minutes_studied": day.minutes_studied,
                "level": day.level,
                "is_today": day.is_today,
                "is_future": day.is_future,
            }
            for day in result.days
        ],
    )
