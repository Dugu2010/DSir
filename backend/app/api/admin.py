from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Body, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from app.database import get_db
from app.models import User, Course, Module, Lesson, Exercise, Enrollment, LessonProgress, Submission, ContentStatus, UserStats, FeatureFlag, AuditLog, ExerciseType, ExerciseDifficulty, DifficultyLevel
from app.schemas import AdminDashboardStats, PaginatedResponse, CourseResponse, UserResponse, AICourseImportResponse
from app.utils.deps import require_admin, require_superadmin
from app.models import User as UserModel
from uuid import UUID, uuid4
from datetime import datetime, timezone, timedelta
import structlog, asyncio
from app.config import get_settings

settings = get_settings()
logger = structlog.get_logger()
router = APIRouter(prefix="/admin", tags=["Admin"])


@router.get("/dashboard", response_model=AdminDashboardStats)
async def admin_dashboard(admin_user: UserModel = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    now = datetime.now(timezone.utc); week_ago = now - timedelta(days=7)
    total_users = (await db.execute(select(func.count(UserModel.id)).where(UserModel.deleted_at.is_(None)))).scalar() or 0
    total_courses = (await db.execute(select(func.count(Course.id)).where(Course.deleted_at.is_(None), Course.status == ContentStatus.PUBLISHED))).scalar() or 0
    total_enrollments = (await db.execute(select(func.count(Enrollment.id)))).scalar() or 0
    total_completions = (await db.execute(select(func.count(Enrollment.id)).where(Enrollment.is_completed == True))).scalar() or 0
    active_today = (await db.execute(select(func.count(UserModel.id)).where(UserModel.last_active_at >= now - timedelta(hours=24), UserModel.deleted_at.is_(None)))).scalar() or 0
    new_users_week = (await db.execute(select(func.count(UserModel.id)).where(UserModel.created_at >= week_ago, UserModel.deleted_at.is_(None)))).scalar() or 0
    return AdminDashboardStats(total_users=total_users, total_courses=total_courses, total_enrollments=total_enrollments, total_completions=total_completions, active_today=active_today, new_users_week=new_users_week)


@router.get("/users", response_model=PaginatedResponse)
async def admin_list_users(page: int = Query(default=1, ge=1), size: int = Query(default=20, ge=1, le=100), search: str = Query(default=""), admin_user: UserModel = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    query = select(UserModel).where(UserModel.deleted_at.is_(None))
    if search: query = query.where(UserModel.email.ilike(f"%{search}%") | UserModel.username.ilike(f"%{search}%") | UserModel.display_name.ilike(f"%{search}%"))
    total = (await db.execute(select(func.count(UserModel.id)).where(UserModel.deleted_at.is_(None)))).scalar()
    result = await db.execute(query.order_by(UserModel.created_at.desc()).offset((page - 1) * size).limit(size))
    return PaginatedResponse(items=[UserResponse.model_validate(u) for u in result.scalars().all()], total=total, page=page, size=size, pages=(total + size - 1) // size)


@router.patch("/users/{user_id}/role")
async def update_user_role(user_id: UUID, role: str = Query(...), admin_user: UserModel = Depends(require_superadmin), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(UserModel).where(UserModel.id == user_id)); user = result.scalar_one_or_none()
    if not user: raise HTTPException(status_code=404, detail="User not found")
    from app.models import UserRole
    try: user.role = UserRole(role)
    except ValueError: raise HTTPException(status_code=400, detail="Invalid role")
    return {"detail": f"User role updated to {role}"}


@router.delete("/users/{user_id}")
async def admin_delete_user(user_id: UUID, admin_user: UserModel = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(UserModel).where(UserModel.id == user_id)); user = result.scalar_one_or_none()
    if not user: raise HTTPException(status_code=404, detail="User not found")
    user.deleted_at = datetime.now(timezone.utc); return {"detail": "User deleted"}


@router.get("/courses", response_model=PaginatedResponse)
async def admin_list_courses(page: int = Query(default=1, ge=1), size: int = Query(default=20, ge=1, le=100), status: str = Query(default=None), admin_user: UserModel = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    query = select(Course).where(Course.deleted_at.is_(None))
    if status:
        try: query = query.where(Course.status == ContentStatus(status))
        except ValueError: pass
    total = (await db.execute(select(func.count(Course.id)).where(Course.deleted_at.is_(None)))).scalar()
    result = await db.execute(query.order_by(Course.updated_at.desc()).offset((page - 1) * size).limit(size))
    return PaginatedResponse(items=[CourseResponse.model_validate(c) for c in result.scalars().all()], total=total, page=page, size=size, pages=(total + size - 1) // size)


@router.delete("/courses/{course_id}")
async def admin_delete_course(course_id: UUID, admin_user: UserModel = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Course).where(Course.id == course_id, Course.deleted_at.is_(None))); course = result.scalar_one_or_none()
    if not course: raise HTTPException(status_code=404, detail="Course not found")
    now = datetime.now(timezone.utc); course.deleted_at = now
    for mod in (await db.execute(select(Module).where(Module.course_id == course_id))).scalars().all():
        mod.deleted_at = now
        for les in (await db.execute(select(Lesson).where(Lesson.module_id == mod.id))).scalars().all():
            les.deleted_at = now
            for ex in (await db.execute(select(Exercise).where(Exercise.lesson_id == les.id))).scalars().all():
                ex.deleted_at = now
    await db.commit()
    # A soft delete must drop the public caches too, otherwise the course keeps
    # being served from Redis for up to 5 minutes after it was removed.
    from app.utils.redis import delete_cache, clear_cache_pattern
    await clear_cache_pattern("courses:list:*")
    await delete_cache("courses:featured")
    await delete_cache(f"course:detail:{course.slug}")
    await clear_cache_pattern(f"course:modules:{course.id}:*")
    return {"detail": f"Course '{course.title}' deleted"}


@router.get("/feature-flags")
async def list_feature_flags(admin_user: UserModel = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(FeatureFlag))
    return [{"name": f.name, "is_enabled": f.is_enabled, "description": f.description} for f in result.scalars().all()]


@router.patch("/feature-flags/{flag_name}")
async def toggle_feature_flag(flag_name: str, is_enabled: bool = Query(...), admin_user: UserModel = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(FeatureFlag).where(FeatureFlag.name == flag_name)); flag = result.scalar_one_or_none()
    if not flag: raise HTTPException(status_code=404, detail="Feature flag not found")
    flag.is_enabled = is_enabled; return {"name": flag.name, "is_enabled": flag.is_enabled}


@router.get("/analytics/overview")
async def analytics_overview(admin_user: UserModel = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    now = datetime.now(timezone.utc); signups = []
    for i in range(30):
        day = now - timedelta(days=i); day_start = day.replace(hour=0, minute=0, second=0, microsecond=0); day_end = day_start + timedelta(days=1)
        count = (await db.execute(select(func.count(UserModel.id)).where(UserModel.created_at >= day_start, UserModel.created_at < day_end))).scalar() or 0
        signups.append({"date": day_start.date().isoformat(), "count": count})
    course_stats = await db.execute(select(Course.title, Course.enrollment_count).where(Course.status == ContentStatus.PUBLISHED, Course.deleted_at.is_(None)).order_by(Course.enrollment_count.desc()).limit(10))
    popular_courses = [{"title": row[0], "enrollments": row[1]} for row in course_stats.all()]
    return {"daily_signups": list(reversed(signups)), "popular_courses": popular_courses}


# AI CONTENT GENERATION (ASYNC)
#
# When an AI provider key is set, AI writes the outline and lesson text.
# When no key is set, Admin AI Import runs in local mode: a rules-based
# builder makes the outline from the document's own headings, fills every
# lesson from the matching part of the source, and fabricates nothing.

AI_PLACEHOLDER = "Generating content..."


@router.get("/ai/config")
async def ai_config(admin_user: UserModel = Depends(require_admin)):
    """Tell the admin page which mode Admin AI Import will use."""
    from app.services.ai_content import ai_mode
    mode, reason = ai_mode()
    return {"mode": mode, "mode_reason": reason}


@router.post("/ai/preview")
async def ai_preview(file: UploadFile = File(...), topic: str = Query(default=""), admin_user: UserModel = Depends(require_admin)):
    import os
    from app.services.ai_content import extract_text, generate_structure_preview, ai_mode
    from app.services.local_outline import build_local_structure, stage_source
    from app.utils.redis import set_cache

    mode, mode_reason = ai_mode()
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="This file is empty. Choose a file with text in it and try again.")
    filename = file.filename or ""
    logger.info("ai.preview.start", file=filename, size=len(data), mode=mode)
    try:
        raw_text = extract_text(data, filename)
    except Exception as e:
        logger.info("ai.preview.unreadable", file=filename, error=str(e)[:200])
        raise HTTPException(status_code=400, detail=f"Could not read this file. {str(e)[:240]}")
    if not raw_text or len(raw_text.strip()) < 50:
        raise HTTPException(status_code=400, detail="Could not find enough text in this file. Check that the file is not empty or image-only, then upload it again.")
    logger.info("ai.preview.extracted", text_len=len(raw_text), mode=mode)

    source_id = uuid4().hex
    if mode == "local":
        stem = os.path.splitext(os.path.basename(filename))[0]
        try:
            structure = await asyncio.to_thread(build_local_structure, raw_text, topic, stem)
        except Exception as e:
            logger.error("ai.preview.local_failed", error=str(e)[:200])
            raise HTTPException(status_code=500, detail="Could not build the outline from this document. Try another file.")
        if not structure.get("modules"):
            raise HTTPException(status_code=400, detail="No readable sections were found in this file. Check that the file is not empty or image-only, then upload it again.")
        structure["generator"] = "local"
        stage_source(source_id, raw_text)
        staged = True
    else:
        # Stage the full source text so the import step can ground every lesson
        # and quiz in the actual book content (not just the sampled preview).
        staged = await set_cache(f"ai_source:{source_id}", raw_text, expire=7200)
        try:
            structure = await asyncio.to_thread(generate_structure_preview, raw_text, topic)
        except Exception as e:
            logger.error("ai.preview.failed", error=str(e)[:200])
            raise HTTPException(status_code=502, detail=f"AI generation failed: {str(e)[:200]}")
        structure["generator"] = "ai"

    mod_count = len(structure.get("modules", []))
    les_count = sum(len(m.get("lessons", [])) for m in structure.get("modules", []))
    return {
        "success": True,
        "mode": mode,
        "mode_reason": mode_reason,
        "source_id": source_id if staged else "",
        "text_length": len(raw_text),
        "text_preview": raw_text[:1500],
        "structure": structure,
        "summary": {
            "title": structure.get("course", {}).get("title", ""),
            "modules": mod_count,
            "lessons": les_count,
            "difficulty": structure.get("course", {}).get("difficulty", ""),
            "description": structure.get("course", {}).get("description", ""),
            "skill_tags": structure.get("course", {}).get("skill_tags", []),
        },
        "modules_preview": [
            {"title": m.get("title", ""), "lessons": [l.get("title", "") for l in m.get("lessons", [])]}
            for m in structure.get("modules", [])
        ],
    }


@router.post("/ai/import", response_model=AICourseImportResponse)
async def ai_import_course(background_tasks: BackgroundTasks, structure: dict = Body(...), admin_user: UserModel = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    from app.services.ai_content import ai_mode
    from app.services.local_outline import get_staged_source

    mode, mode_reason = ai_mode()
    c = structure.get("course", {}); modules_data = structure.get("modules", [])
    if not c or not modules_data:
        raise HTTPException(status_code=400, detail="Missing course or modules")

    # Local mode is used when no key is set, or when this structure was built
    # by the local builder (so a key added later does not change the plan).
    generator = structure.pop("generator", "") or ""
    use_local = generator == "local" or mode == "local"

    source_id = structure.pop("source_id", "") or ""
    source_text = ""
    if use_local:
        # Check every lesson before anything is written, so a bad payload
        # never leaves a half-filled course behind.
        for mod in modules_data:
            if not mod.get("lessons"):
                raise HTTPException(status_code=400, detail="Every module needs at least one lesson.")
            for les in mod.get("lessons", []):
                md = (les.get("content_markdown") or "").strip()
                if not md or md == AI_PLACEHOLDER:
                    raise HTTPException(status_code=400, detail="The previewed lesson text is missing. Run the preview again, then import.")
        if source_id:
            source_text = get_staged_source(source_id)
        if not source_text and source_id:
            from app.utils.redis import get_cache, delete_cache
            cached = await get_cache(f"ai_source:{source_id}")
            if isinstance(cached, bytes):
                cached = cached.decode("utf-8", errors="replace")
            source_text = cached if isinstance(cached, str) else ""
            if source_text:
                await delete_cache(f"ai_source:{source_id}")
        if not source_text:
            # Another worker may have handled the preview: the lesson bodies
            # still hold the document text, so rebuild the course source from them.
            source_text = "\n\n".join((les.get("content_markdown") or "").strip() for mod in modules_data for les in mod.get("lessons", []))
    else:
        # Retrieve the full source text staged during preview so lessons and
        # quizzes are grounded in the actual document (not just the sampled preview).
        if source_id:
            from app.utils.redis import get_cache, delete_cache
            cached = await get_cache(f"ai_source:{source_id}")
            source_text = cached if isinstance(cached, str) else ""
            if source_text:
                await delete_cache(f"ai_source:{source_id}")

    slug = c.get("slug", "ai-course"); existing = await db.execute(select(Course).where(Course.slug == slug))
    if existing.scalar_one_or_none(): slug = f"{slug}-{uuid4().hex[:6]}"
    now = datetime.now(timezone.utc)
    try:
        difficulty = DifficultyLevel(c.get("difficulty", "beginner"))
    except ValueError:
        difficulty = DifficultyLevel.BEGINNER
    course = Course(id=uuid4(), title=c.get("title", "Course"), slug=slug, description=c.get("description", ""), long_description=c.get("long_description", ""), difficulty=difficulty, estimated_duration_minutes=c.get("estimated_duration_minutes", 600), learning_objectives=c.get("learning_objectives", []), skill_tags=c.get("skill_tags", []), status=ContentStatus.PUBLISHED, published_at=now, is_featured=False, is_free=True, author_id=admin_user.id, enrollment_count=0, rating_average=0.0, rating_count=0, module_count=len(modules_data), lesson_count=sum(len(m.get("lessons", [])) for m in modules_data), source_text=source_text or None)
    db.add(course); await db.flush()
    total_lessons = 0; course_title = c.get("title", "Course")
    lesson_ids = []
    module_quiz_jobs = []
    for mi, mod in enumerate(modules_data):
        module = Module(id=uuid4(), course_id=course.id, title=mod.get("title", f"Module {mi+1}"), slug=mod.get("slug", f"module-{mi+1}"), description=mod.get("description", ""), display_order=mi+1, lesson_count=len(mod.get("lessons", [])))
        db.add(module); await db.flush()
        lesson_titles = []
        for li, les in enumerate(mod.get("lessons", [])):
            if use_local:
                body = (les.get("content_markdown") or "").strip()
            else:
                body = AI_PLACEHOLDER
            lesson = Lesson(id=uuid4(), module_id=module.id, title=les.get("title", f"L{li+1}"), slug=les.get("slug", f"lesson-{li+1}"), description=les.get("description", ""), content=body, content_markdown=body, learning_objectives=les.get("learning_objectives", []), difficulty=DifficultyLevel(les.get("difficulty", "beginner")), estimated_duration_minutes=les.get("estimated_duration_minutes", 30), display_order=li+1, skill_tags=les.get("skill_tags", []), status=ContentStatus.PUBLISHED)
            lesson_ids.append((str(lesson.id), mod.get("title", f"Module {mi+1}"), les.get("title", f"L{li+1}")))
            lesson_titles.append(les.get("title", f"L{li+1}"))
            db.add(lesson); total_lessons += 1
        module_quiz_jobs.append((str(module.id), mod.get("title", f"Module {mi+1}"), lesson_titles))
    await db.commit()

    if use_local:
        # Local mode: lesson bodies are already stored from the document.
        # No background generation and no quizzes/exercises are fabricated.
        local_reason = mode_reason if mode == "local" else (
            "This outline was built locally from the document, so the lessons were imported from the document and no exercises were generated."
        )
        logger.info("ai.import.local", slug=slug, lessons=total_lessons, has_source=bool(source_text))
        return AICourseImportResponse(course_id=course.id, course_slug=slug, module_count=len(modules_data), lesson_count=total_lessons, exercise_count=0, mode="local", mode_reason=local_reason)

    # AI mode: generate lesson content + per-module quizzes in-process (no
    # separate Celery worker required). Each task opens its own DB session so
    # it can run after this request returns without holding the request's
    # session open.
    from app.tasks.ai_tasks import generate_lesson_content_inline, generate_module_quiz_inline
    for lesson_id, module_title, lesson_title in lesson_ids:
        background_tasks.add_task(generate_lesson_content_inline, lesson_id, course_title, module_title, lesson_title)
    for module_id, module_title, lesson_titles in module_quiz_jobs:
        background_tasks.add_task(generate_module_quiz_inline, module_id, course_title, module_title, lesson_titles)

    logger.info("ai.import.queued", slug=slug, lessons=total_lessons, quizzes=len(module_quiz_jobs), grounded=bool(source_text), queue_mode="background-tasks")
    return AICourseImportResponse(course_id=course.id, course_slug=slug, module_count=len(modules_data), lesson_count=total_lessons, exercise_count=0, mode="ai", mode_reason=mode_reason)


@router.get("/ai/import/{course_slug}/status")
async def ai_import_status(course_slug: str, admin_user: UserModel = Depends(require_admin), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Course).where(Course.slug == course_slug, Course.deleted_at.is_(None))); course = result.scalar_one_or_none()
    if not course: raise HTTPException(status_code=404, detail="Course not found")
    total = (await db.execute(select(func.count(Lesson.id)).join(Module).where(Module.course_id == course.id))).scalar() or 0
    P = AI_PLACEHOLDER
    generated = (await db.execute(select(func.count(Lesson.id)).join(Module).where(Module.course_id == course.id, Lesson.content_markdown != P))).scalar() or 0
    ls = []
    for mod in (await db.execute(select(Module).where(Module.course_id == course.id).order_by(Module.display_order))).scalars().all():
        for les in (await db.execute(select(Lesson).where(Lesson.module_id == mod.id).order_by(Lesson.display_order))).scalars().all():
            ls.append({"id": str(les.id), "title": les.title, "slug": les.slug, "module_title": mod.title, "generated": les.content_markdown != P})
    return {"generated": generated, "total": total, "done": generated >= total, "lessons": ls}


@router.get("/chaos/experiments")
async def list_chaos_experiments(admin_user: UserModel = Depends(require_admin)):
    """List active chaos experiments."""
    from app.chaos import chaos_engine
    return {
        "active_experiments": chaos_engine.list_active_experiments(),
        "chaos_enabled": settings.CHAOS_ENABLED,
    }


@router.post("/chaos/experiments/{experiment_type}")
async def create_chaos_experiment(
    experiment_type: str,
    admin_user: UserModel = Depends(require_admin),
    duration_ms: int = 1000,
    error_rate: float = 0.1,
    status_code: int = 500,
):
    """Create a chaos experiment."""
    from app.chaos import chaos_engine, ChaosExperiment
    
    if not settings.CHAOS_ENABLED:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Chaos engineering is disabled"
        )
    
    try:
        experiment_enum = ChaosExperiment(experiment_type)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid experiment type. Valid types: {[e.value for e in ChaosExperiment]}"
        )
    
    if experiment_enum == ChaosExperiment.LATENCY_INJECTION:
        experiment_id = chaos_engine.inject_latency(duration_ms)
    elif experiment_enum == ChaosExperiment.ERROR_INJECTION:
        experiment_id = chaos_engine.inject_error(error_rate, status_code)
    else:
        # For other experiment types, just log for now
        experiment_id = f"{experiment_type}_manual"
        chaos_engine.active_experiments.add(experiment_id)
        logger.info(
            "chaos.experiment.manual",
            experiment_type=experiment_type,
            experiment_id=experiment_id,
        )
    
    return {
        "experiment_id": experiment_id,
        "experiment_type": experiment_type,
        "status": "started",
    }


@router.delete("/chaos/experiments/{experiment_id}")
async def stop_chaos_experiment(
    experiment_id: str,
    admin_user: UserModel = Depends(require_admin),
):
    """Stop a chaos experiment."""
    from app.chaos import chaos_engine
    
    if not settings.CHAOS_ENABLED:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Chaos engineering is disabled"
        )
    
    stopped = chaos_engine.stop_experiment(experiment_id)
    if not stopped:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Experiment {experiment_id} not found or not active"
        )
    
    return {"status": "stopped", "experiment_id": experiment_id}


@router.post("/chaos/experiments/clear-all")
async def clear_all_chaos_experiments(admin_user: UserModel = Depends(require_admin)):
    """Stop all active chaos experiments."""
    from app.chaos import chaos_engine
    
    if not settings.CHAOS_ENABLED:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Chaos engineering is disabled"
        )
    
    chaos_engine.clear_all_experiments()
    return {"status": "all_experiments_stopped"}
