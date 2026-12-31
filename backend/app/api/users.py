from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload
from app.database import get_db
from app.models import (
    User, Course, Module, Lesson, Enrollment, Category,
    TechnologyStack, CourseTechnology, ContentStatus, DifficultyLevel,
    UserStats, UserAchievement, Achievement, LessonProgress, Bookmark,
    UserNote, RecentlyViewed, Submission, DailyGoal, Notification,
    Flashcard, Certificate, AIConversation, KnowledgeTopic, UserKnowledge,
    NotificationType, Exercise,
)
from app.schemas import (
    UserResponse, UserProfileUpdate, UserPreferences, UserStatsResponse,
    EnrollmentResponse, BookmarkCreate, BookmarkResponse,
    UserNoteCreate, UserNoteResponse, PaginatedResponse,
    NotificationResponse, AchievementResponse, CertificateResponse,
    FlashcardResponse, DashboardResponse, CourseListItem,
    DailyGoalUpdate, KnowledgeItemResponse,
    ExamPaceResponse, PaceChapter, PaceNextLesson, SubjectPace,
)
from app.utils.deps import get_current_active_user, require_admin
from app.utils.security import hash_password, verify_password
from app.utils.redis import get_cache, set_cache, delete_cache
from app.services import gamification, mastery
from app.content.curricula import CURRICULA
import json
import math
from datetime import datetime, date, timezone, timedelta
from typing import Optional
from uuid import UUID, uuid4

router = APIRouter(prefix="/users", tags=["Users"])


# -- Profile --

@router.get("/me", response_model=UserResponse)
async def get_profile(current_user: User = Depends(get_current_active_user)):
    # Try to get cached profile
    cache_key = f"user:profile:{current_user.id}"
    cached_profile = await get_cache(cache_key)
    if cached_profile is not None:
        return cached_profile
    
    # Return current user (which is already fetched from DB via dependency)
    response = current_user
    
    # Cache user profile for 5 minutes
    await set_cache(cache_key, response, expire=300)
    
    return response


@router.patch("/me", response_model=UserResponse)
async def update_profile(
    data: UserProfileUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    if data.display_name is not None:
        current_user.display_name = data.display_name
    if data.bio is not None:
        current_user.bio = data.bio
    if data.username is not None:
        existing = await db.execute(select(User).where(User.username == data.username, User.id != current_user.id))
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Username already taken")
        current_user.username = data.username
    # "exam_date" in model_fields_set lets the learner clear the date with null
    # and go back to the default.
    if "exam_date" in data.model_fields_set:
        if data.exam_date is not None and not (MIN_EXAM_DATE <= data.exam_date <= MAX_EXAM_DATE):
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Exam date must be between 30 December 2026 and 31 December 2029.",
            )
        current_user.exam_date = data.exam_date

    current_user.updated_at = datetime.now(timezone.utc)
    await db.flush()
    await db.commit()
    
    # Invalidate user profile cache
    await delete_cache(f"user:profile:{current_user.id}")
    
    return current_user


@router.put("/me/preferences")
async def update_preferences(
    data: UserPreferences,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    current_user.preferences = data.model_dump()
    current_user.updated_at = datetime.now(timezone.utc)
    return {"detail": "Preferences updated", "preferences": current_user.preferences}


@router.get("/me/stats", response_model=UserStatsResponse)
async def get_stats(current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    # Try to get cached stats
    cache_key = f"user:stats:{current_user.id}"
    cached_stats = await get_cache(cache_key)
    if cached_stats is not None:
        return cached_stats
    
    result = await db.execute(select(UserStats).where(UserStats.user_id == current_user.id))
    stats = result.scalar_one_or_none()
    if not stats:
        stats = UserStats(user_id=current_user.id)
        db.add(stats)
        await db.flush()
    
    # Cache user stats for 5 minutes
    await set_cache(cache_key, stats, expire=300)
    
    return stats


# -- Daily Goal --

@router.put("/me/daily-goal")
async def update_daily_goal(
    data: DailyGoalUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    today = date.today()
    result = await db.execute(
        select(DailyGoal).where(DailyGoal.user_id == current_user.id, DailyGoal.goal_date == today)
    )
    goal = result.scalar_one_or_none()
    if not goal:
        goal = DailyGoal(user_id=current_user.id, goal_date=today)
        db.add(goal)
        await db.flush()
    was_completed = goal.is_completed
    goal.target_minutes = data.target_minutes
    goal.target_lessons = data.target_lessons
    goal.target_exercises = data.target_exercises
    goal.is_completed = (
        goal.actual_minutes >= goal.target_minutes
        and goal.actual_lessons >= goal.target_lessons
        and goal.actual_exercises >= goal.target_exercises
    )
    if goal.is_completed and not was_completed:
        await gamification.notify(
            db, current_user.id, NotificationType.STREAK,
            "Daily goal completed! 🎯",
            "You hit your daily learning goal. Great work!",
        )

    # Persist the minutes preference so tomorrow's goal defaults to it too.
    prefs = dict(current_user.preferences or {})
    prefs["daily_goal_minutes"] = data.target_minutes
    current_user.preferences = prefs

    await delete_cache(f"user:dashboard:{current_user.id}")
    return {
        "detail": "Daily goal updated",
        "daily_goal": {
            "target_minutes": goal.target_minutes,
            "target_lessons": goal.target_lessons,
            "target_exercises": goal.target_exercises,
            "actual_minutes": goal.actual_minutes,
            "actual_lessons": goal.actual_lessons,
            "actual_exercises": goal.actual_exercises,
            "is_completed": goal.is_completed,
        },
    }


# -- Achievements Catalog --

@router.get("/me/achievements", response_model=list[AchievementResponse])
async def get_achievements(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Return the full achievement catalog with unlocked status for this user."""
    all_result = await db.execute(select(Achievement).order_by(Achievement.created_at))
    all_achs = all_result.scalars().all()

    unlocked_result = await db.execute(
        select(UserAchievement.achievement_id, UserAchievement.unlocked_at)
        .where(UserAchievement.user_id == current_user.id)
    )
    unlocked = {str(ua[0]): ua[1] for ua in unlocked_result.all()}

    return [
        AchievementResponse(
            id=a.id,
            name=a.name,
            description=a.description,
            icon=a.icon,
            category=a.category.value if hasattr(a.category, "value") else str(a.category),
            xp_reward=a.xp_reward,
            unlocked_at=unlocked.get(str(a.id)),
        )
        for a in all_achs
    ]


# -- Knowledge / Mastery --

@router.get("/me/knowledge", response_model=list[KnowledgeItemResponse])
async def get_knowledge(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(KnowledgeTopic, UserKnowledge)
        .join(UserKnowledge, UserKnowledge.topic_id == KnowledgeTopic.id)
        .where(UserKnowledge.user_id == current_user.id)
        .order_by(UserKnowledge.mastery_level.desc())
    )
    now = datetime.now(timezone.utc)
    items: list[KnowledgeItemResponse] = []
    for topic, uk in result.all():
        alpha, beta = uk.alpha, uk.beta
        if alpha is None or beta is None:
            alpha, beta = mastery.from_legacy(
                float(uk.mastery_level or 0), float(uk.confidence or 0), uk.assessment_count or 0
            )
        # The estimate is read decayed, so a topic the learner has not touched
        # in months reports lower mastery than the day it was last practised.
        elapsed = 0.0
        if uk.last_practiced_at is not None:
            elapsed = max(0.0, (now - uk.last_practiced_at).total_seconds()) / 86_400.0
        alpha, beta = mastery.decay(alpha, beta, elapsed)
        state = mastery.estimate(alpha, beta)
        items.append(
            KnowledgeItemResponse(
                topic=topic.name,
                slug=topic.slug,
                mastery_level=mastery.percentage(state.mastery),
                confidence=mastery.percentage(state.confidence),
                assessment_count=uk.assessment_count,
                level=state.level,
                is_stale=elapsed >= mastery.HALF_LIFE_DAYS,
            )
        )
    return items


# -- Dashboard --

@router.get("/me/dashboard", response_model=DashboardResponse)
async def get_dashboard(current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    # Try to get cached dashboard
    cache_key = f"user:dashboard:{current_user.id}"
    cached_dashboard = await get_cache(cache_key)
    if cached_dashboard is not None:
        return cached_dashboard
    
    # Stats
    stats_result = await db.execute(select(UserStats).where(UserStats.user_id == current_user.id))
    stats = stats_result.scalar_one_or_none()
    if not stats:
        stats = UserStats(user_id=current_user.id)
        db.add(stats)
        await db.flush()

    # Continue learning - enrollments sorted by last accessed (eager load course)
    enrollments_result = await db.execute(
        select(Enrollment)
        .options(selectinload(Enrollment.course))
        .where(Enrollment.user_id == current_user.id, Enrollment.is_completed == False)
        .order_by(Enrollment.last_accessed_at.desc())
        .limit(5)
    )
    enrollments = enrollments_result.scalars().all()

    # Recent activity - submissions, completed lessons
    recent = []

    recent_lessons = await db.execute(
        select(LessonProgress).where(
            LessonProgress.user_id == current_user.id,
            LessonProgress.is_completed == True,
        ).order_by(LessonProgress.completed_at.desc()).limit(10)
    )
    for lp in recent_lessons.scalars().all():
        lesson_result = await db.execute(select(Lesson).where(Lesson.id == lp.lesson_id))
        lesson = lesson_result.scalar_one_or_none()
        if lesson:
            recent.append({
                "type": "lesson_completed",
                "title": lesson.title,
                "lesson_id": str(lp.lesson_id),
                "at": lp.completed_at.isoformat() if lp.completed_at else None,
            })

    # Daily goal
    today = date.today()
    goal_result = await db.execute(
        select(DailyGoal).where(DailyGoal.user_id == current_user.id, DailyGoal.goal_date == today)
    )
    daily_goal = goal_result.scalar_one_or_none()
    goal_dict = None
    if daily_goal:
        goal_dict = {
            "target_minutes": daily_goal.target_minutes,
            "target_lessons": daily_goal.target_lessons,
            "target_exercises": daily_goal.target_exercises,
            "actual_minutes": daily_goal.actual_minutes,
            "actual_lessons": daily_goal.actual_lessons,
            "actual_exercises": daily_goal.actual_exercises,
            "is_completed": daily_goal.is_completed,
        }

    # Achievements
    achievements_result = await db.execute(
        select(Achievement, UserAchievement.unlocked_at)
        .join(UserAchievement, UserAchievement.achievement_id == Achievement.id)
        .where(UserAchievement.user_id == current_user.id)
        .order_by(UserAchievement.unlocked_at.desc())
        .limit(10)
    )
    achievements = []
    for ach, unlocked_at in achievements_result.all():
        ach_dict = AchievementResponse.model_validate(ach).model_dump()
        ach_dict["unlocked_at"] = unlocked_at
        achievements.append(AchievementResponse(**ach_dict))

    # Recommended courses
    recommended_result = await db.execute(
        select(Course)
        .where(Course.status == ContentStatus.PUBLISHED, Course.deleted_at.is_(None))
        .order_by(Course.enrollment_count.desc())
        .limit(6)
    )
    recommended = recommended_result.scalars().all()

    response = DashboardResponse(
        user=UserResponse.model_validate(current_user),
        stats=UserStatsResponse.model_validate(stats),
        continue_learning=[EnrollmentResponse.model_validate(e) for e in enrollments],
        recent_activity=recent,
        daily_goal=goal_dict,
        achievements=achievements,
        recommended_courses=[CourseListItem.model_validate(c) for c in recommended],
    )
    
    # Cache dashboard for 2 minutes
    await set_cache(cache_key, response, expire=120)
    
    return response


# -- Exam pace --

# CBSE Class 11 board exams for the 2026-27 session start on this date.
EXAM_START_DATE = date(2027, 2, 14)
# Inside this many days of the first paper, Today stops pushing new chapters
# and switches to revision (flashcards, mistakes, mock papers).
REVISION_WINDOW_DAYS = 21
# Accepted range for a saved exam date (the default is EXAM_START_DATE).
MIN_EXAM_DATE = date(2026, 12, 30)
MAX_EXAM_DATE = date(2029, 12, 31)
# CBSE exam dates are India Standard Time; count the day in IST so the number
# changes at midnight in India, not at midnight UTC.
IST = timezone(timedelta(hours=5, minutes=30))
# The five subjects DSir covers, in the same order as the content registry.
CORE_COURSE_SLUGS = [
    curriculum.course_slug
    for key, curriculum in CURRICULA.items()
    if key != "python"
]


@router.get("/me/exam-pace", response_model=ExamPaceResponse)
async def get_exam_pace(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Days to the first paper and a weekly pace that covers every chapter."""
    today = datetime.now(IST).date()
    exam_date = current_user.exam_date or EXAM_START_DATE
    days_left = max(0, (exam_date - today).days)
    weeks_left = max(1, math.ceil(days_left / 7)) if days_left > 0 else 1
    phase = "revise" if days_left <= REVISION_WINDOW_DAYS else "learn"

    courses_result = await db.execute(
        select(Course).where(
            Course.slug.in_(CORE_COURSE_SLUGS),
            Course.status == ContentStatus.PUBLISHED,
            Course.deleted_at.is_(None),
        )
    )
    by_slug = {course.slug: course for course in courses_result.scalars().all()}
    courses = [by_slug[slug] for slug in CORE_COURSE_SLUGS if slug in by_slug]
    course_ids = [course.id for course in courses]

    modules = []
    lessons = []
    if course_ids:
        modules_result = await db.execute(
            select(Module)
            .where(Module.course_id.in_(course_ids), Module.deleted_at.is_(None))
            .order_by(Module.display_order.asc())
        )
        modules = list(modules_result.scalars().all())
    module_ids = [module.id for module in modules]
    if module_ids:
        lessons_result = await db.execute(
            select(Lesson)
            .where(
                Lesson.module_id.in_(module_ids),
                Lesson.status == ContentStatus.PUBLISHED,
                Lesson.deleted_at.is_(None),
            )
            .order_by(Lesson.display_order.asc())
        )
        lessons = list(lessons_result.scalars().all())

    completed_ids: set = set()
    if lessons:
        progress_result = await db.execute(
            select(LessonProgress.lesson_id).where(
                LessonProgress.user_id == current_user.id,
                LessonProgress.is_completed == True,
                LessonProgress.lesson_id.in_([lesson.id for lesson in lessons]),
            )
        )
        completed_ids = set(progress_result.scalars().all())

    lessons_by_module: dict = {}
    for lesson in lessons:
        lessons_by_module.setdefault(lesson.module_id, []).append(lesson)
    modules_by_course: dict = {}
    for module in modules:
        modules_by_course.setdefault(module.course_id, []).append(module)

    total_chapters = 0
    chapters_done = 0
    total_lessons = 0
    lessons_done = 0
    subjects: list[SubjectPace] = []
    remaining_modules: list[tuple[Course, Module, list]] = []

    for course in courses:
        course_modules = modules_by_course.get(course.id, [])
        s_chapters = len(course_modules)
        s_chapters_done = 0
        s_lessons = 0
        s_done = 0
        for module in course_modules:
            module_lessons = lessons_by_module.get(module.id, [])
            remaining = [lesson for lesson in module_lessons if lesson.id not in completed_ids]
            s_lessons += len(module_lessons)
            s_done += len(module_lessons) - len(remaining)
            if module_lessons and not remaining:
                s_chapters_done += 1
            elif module_lessons:
                remaining_modules.append((course, module, remaining))
        total_chapters += s_chapters
        chapters_done += s_chapters_done
        total_lessons += s_lessons
        lessons_done += s_done
        subjects.append(
            SubjectPace(
                course_title=course.title,
                course_slug=course.slug,
                chapter_count=s_chapters,
                chapters_done=s_chapters_done,
                lesson_count=s_lessons,
                lessons_done=s_done,
            )
        )

    remaining_lessons = max(0, total_lessons - lessons_done)
    if phase == "revise":
        # Exams are close: no weekly chapter plan is pushed, Today leads with
        # revision. next_lesson is still reported as the optional next chapter.
        lessons_per_week = 0
        lessons_per_day = 0
    else:
        lessons_per_week = math.ceil(remaining_lessons / weeks_left) if remaining_lessons else 0
        lessons_per_day = math.ceil(remaining_lessons / days_left) if remaining_lessons and days_left else 0

    this_week_chapters: list[PaceChapter] = []
    budget = lessons_per_week if phase == "learn" else 0
    for course, module, remaining in remaining_modules:
        if budget <= 0:
            break
        take = min(len(remaining), budget)
        this_week_chapters.append(
            PaceChapter(
                course_title=course.title,
                course_slug=course.slug,
                module_title=module.title,
                lesson_slug=remaining[0].slug,
                lessons_this_week=take,
                remaining_lessons=len(remaining),
            )
        )
        budget -= take

    next_lesson: Optional[PaceNextLesson] = None
    if remaining_modules:
        next_course, next_module, next_remaining = remaining_modules[0]
        first = next_remaining[0]
        chapter_lessons = lessons_by_module.get(next_module.id, [])
        next_lesson = PaceNextLesson(
            course_title=next_course.title,
            course_slug=next_course.slug,
            module_title=next_module.title,
            lesson_title=first.title,
            lesson_slug=first.slug,
            description=first.description,
            objectives=[str(obj) for obj in (first.learning_objectives or [])][:3],
            lesson_number=len(chapter_lessons) - len(next_remaining) + 1,
            lessons_in_chapter=len(chapter_lessons),
        )

    return ExamPaceResponse(
        exam_date=exam_date,
        days_left=days_left,
        weeks_left=weeks_left,
        phase=phase,
        total_chapters=total_chapters,
        chapters_done=chapters_done,
        total_lessons=total_lessons,
        lessons_done=lessons_done,
        lessons_per_week=lessons_per_week,
        lessons_per_day=lessons_per_day,
        this_week_lessons=sum(chapter.lessons_this_week for chapter in this_week_chapters),
        this_week_chapters=this_week_chapters,
        next_lesson=next_lesson,
        subjects=subjects,
    )


# -- Enrollments --

@router.get("/me/enrollments", response_model=list[EnrollmentResponse])
async def get_enrollments(current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Enrollment)
        .options(selectinload(Enrollment.course))
        .where(Enrollment.user_id == current_user.id)
        .order_by(Enrollment.last_accessed_at.desc())
    )
    return result.scalars().all()


@router.post("/me/enrollments/{course_id}", status_code=status.HTTP_201_CREATED)
async def enroll_course(
    course_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    # Only published courses accept new learners. Archived courses keep their
    # rows and existing enrollment history but are closed to new enrollments.
    course_result = await db.execute(
        select(Course).where(Course.id == course_id, Course.deleted_at.is_(None))
    )
    course = course_result.scalar_one_or_none()
    if not course:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Course not found")
    if course.status != ContentStatus.PUBLISHED:
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="This course has been archived and is no longer open for enrollment.",
        )

    existing = await db.execute(
        select(Enrollment).where(Enrollment.user_id == current_user.id, Enrollment.course_id == course_id)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Already enrolled")

    enrollment = Enrollment(user_id=current_user.id, course_id=course_id)
    db.add(enrollment)
    course.enrollment_count = (course.enrollment_count or 0) + 1
    await gamification.notify(
        db, current_user.id, NotificationType.COURSE,
        f"Enrolled in {course.title} 🎉",
        "Start your first lesson to begin learning.",
        {"course_slug": course.slug},
    )
    # Commit before answering: the course page refetches the enrollment list the
    # moment it gets this 201, and without an explicit commit that refetch raced
    # the dependency-teardown commit and sometimes came back still empty.
    await db.commit()
    return {"detail": "Enrolled successfully"}


# -- Certificates --

@router.get("/me/certificates", response_model=list[CertificateResponse])
async def get_certificates(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    # Idempotently issue a certificate for every completed enrollment that
    # doesn't have one yet (keeps existing completions retroactively valid).
    completed = await db.execute(
        select(Enrollment).where(
            Enrollment.user_id == current_user.id,
            Enrollment.is_completed == True,
        )
    )
    for enrollment in completed.scalars().all():
        existing = await db.execute(
            select(Certificate).where(
                Certificate.user_id == current_user.id,
                Certificate.course_id == enrollment.course_id,
            )
        )
        if existing.scalar_one_or_none() is None:
            db.add(Certificate(
                user_id=current_user.id,
                course_id=enrollment.course_id,
                certificate_number=f"DSIR-{uuid4().hex[:12].upper()}",
                issued_at=enrollment.completed_at or datetime.now(timezone.utc),
            ))
    await db.flush()

    result = await db.execute(
        select(Certificate, Course.title, Course.slug)
        .join(Course, Course.id == Certificate.course_id)
        .where(Certificate.user_id == current_user.id)
        .order_by(Certificate.issued_at.desc())
    )
    return [
        CertificateResponse(
            id=cert.id,
            course_id=cert.course_id,
            certificate_number=cert.certificate_number,
            issued_at=cert.issued_at,
            course_title=title,
            course_slug=slug,
        )
        for cert, title, slug in result.all()
    ]


# -- Bookmarks --

@router.get("/me/bookmarks", response_model=list[BookmarkResponse])
async def get_bookmarks(current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Bookmark).where(Bookmark.user_id == current_user.id).order_by(Bookmark.created_at.desc())
    )
    bookmarks = result.scalars().all()
    items: list[BookmarkResponse] = []
    for b in bookmarks:
        title = None
        href = None
        if b.lesson_id:
            row = (await db.execute(
                select(Lesson.title, Lesson.slug, Module.slug, Course.slug)
                .join(Module, Lesson.module_id == Module.id)
                .join(Course, Module.course_id == Course.id)
                .where(Lesson.id == b.lesson_id)
            )).first()
            if row:
                title = row[0]
                href = f"/courses/{row[3]}/learn/{row[2]}/{row[1]}"
        elif b.exercise_id:
            ex = (await db.execute(
                select(Exercise.title, Exercise.lesson_id).where(Exercise.id == b.exercise_id)
            )).first()
            if ex:
                title = ex[0]
                href = f"/practice/{b.exercise_id}"
        items.append(BookmarkResponse(
            id=b.id, lesson_id=b.lesson_id, exercise_id=b.exercise_id, note=b.note,
            created_at=b.created_at, title=title, href=href,
        ))
    return items


@router.post("/me/bookmarks", response_model=BookmarkResponse, status_code=status.HTTP_201_CREATED)
async def create_bookmark(
    data: BookmarkCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    bookmark = Bookmark(
        user_id=current_user.id,
        lesson_id=data.lesson_id,
        exercise_id=data.exercise_id,
        note=data.note,
    )
    db.add(bookmark)
    await db.flush()
    return bookmark


@router.delete("/me/bookmarks/{bookmark_id}")
async def delete_bookmark(
    bookmark_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Bookmark).where(Bookmark.id == bookmark_id, Bookmark.user_id == current_user.id)
    )
    bookmark = result.scalar_one_or_none()
    if not bookmark:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bookmark not found")
    await db.delete(bookmark)
    return {"detail": "Bookmark removed"}


# -- Notes --

@router.get("/me/notes", response_model=list[UserNoteResponse])
async def get_notes(
    lesson_id: UUID = Query(None),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(UserNote).where(UserNote.user_id == current_user.id)
    if lesson_id:
        query = query.where(UserNote.lesson_id == lesson_id)
    query = query.order_by(UserNote.updated_at.desc())
    result = await db.execute(query)
    return result.scalars().all()


@router.post("/me/notes", response_model=UserNoteResponse, status_code=status.HTTP_201_CREATED)
async def create_note(
    data: UserNoteCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    note = UserNote(
        user_id=current_user.id,
        lesson_id=data.lesson_id,
        content=data.content,
        is_private=data.is_private,
    )
    db.add(note)
    await db.flush()
    return note


@router.delete("/me/notes/{note_id}")
async def delete_note(
    note_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(UserNote).where(UserNote.id == note_id, UserNote.user_id == current_user.id)
    )
    note = result.scalar_one_or_none()
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Note not found")
    await db.delete(note)
    return {"detail": "Note deleted"}


# -- Notifications --

@router.get("/me/notifications", response_model=PaginatedResponse)
async def get_notifications(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    unread_only: bool = Query(default=False),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(Notification).where(Notification.user_id == current_user.id)
    if unread_only:
        query = query.where(Notification.is_read == False)

    count_query = select(func.count(Notification.id)).where(Notification.user_id == current_user.id)
    if unread_only:
        count_query = count_query.where(Notification.is_read == False)

    total = (await db.execute(count_query)).scalar()
    result = await db.execute(
        query.order_by(Notification.created_at.desc())
        .offset((page - 1) * size)
        .limit(size)
    )

    return PaginatedResponse(
        items=[NotificationResponse.model_validate(n) for n in result.scalars().all()],
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size,
    )


@router.post("/me/notifications/{notification_id}/read")
async def mark_notification_read(
    notification_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Notification).where(Notification.id == notification_id, Notification.user_id == current_user.id)
    )
    notif = result.scalar_one_or_none()
    if not notif:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Notification not found")
    notif.is_read = True
    notif.read_at = datetime.now(timezone.utc)
    return {"detail": "Marked as read"}


@router.post("/me/notifications/read-all")
async def mark_all_read(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Notification).where(Notification.user_id == current_user.id, Notification.is_read == False)
    )
    now = datetime.now(timezone.utc)
    for notif in result.scalars().all():
        notif.is_read = True
        notif.read_at = now
    return {"detail": "All notifications marked as read"}


# -- Admin Users --

@router.get("", response_model=PaginatedResponse, include_in_schema=False)
@router.get("/", response_model=PaginatedResponse)
async def list_users(
    page: int = Query(default=1, ge=1),
    size: int = Query(default=20, ge=1, le=100),
    search: str = Query(default=""),
    role: str = Query(default=None),
    admin_user: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    query = select(User).where(User.deleted_at.is_(None))
    if search:
        query = query.where(
            or_(
                User.email.ilike(f"%{search}%"),
                User.username.ilike(f"%{search}%"),
                User.display_name.ilike(f"%{search}%"),
            )
        )
    if role:
        query = query.where(User.role == role)

    count_query = select(func.count(User.id)).where(User.deleted_at.is_(None))
    if search:
        count_query = count_query.where(
            or_(
                User.email.ilike(f"%{search}%"),
                User.username.ilike(f"%{search}%"),
                User.display_name.ilike(f"%{search}%"),
            )
        )
    if role:
        count_query = count_query.where(User.role == role)

    total = (await db.execute(count_query)).scalar()
    result = await db.execute(
        query.order_by(User.created_at.desc())
        .offset((page - 1) * size)
        .limit(size)
    )

    return PaginatedResponse(
        items=[UserResponse.model_validate(u) for u in result.scalars().all()],
        total=total,
        page=page,
        size=size,
        pages=(total + size - 1) // size,
    )
