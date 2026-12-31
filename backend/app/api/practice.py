import asyncio

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models import (
    Exercise, ExerciseHint, Submission, SubmissionStatus, ExerciseType,
    ExerciseDifficulty, Project, ProjectSubmission, UserStats, User,
    SavedSnippet, Course, ContentStatus, Lesson, Module,
)
from app.schemas import (
    ExerciseResponse, ExerciseDetailResponse, SubmissionResponse,
    PaginatedResponse, ProjectDetailResponse, ProjectSubmitRequest,
    ProjectSubmissionResponse, SavedSnippetCreate, SavedSnippetUpdate,
    SavedSnippetResponse, MistakeResponse, WeakestChapterResponse,
)
from app.utils.deps import get_current_active_user
from app.services import gamification
from app.services import code_runner
from app.services import numeric_grader
from app.services import text_grader
from app.services import mistakes, mastery
from uuid import UUID
from datetime import date, datetime, timezone
from typing import Optional

router = APIRouter(prefix="/practice", tags=["Practice"])
# Keep concurrent child-process graders bounded on small Render instances.
_GRADING_SLOTS = asyncio.Semaphore(2)

@router.get("/exercises", response_model=PaginatedResponse)
async def list_exercises(page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100), difficulty: str = None, exercise_type: str = None, skill: str = None, course: str = None, current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    # Soft-deleted and empty legacy exercises must never appear in the catalog,
    # and exercises of archived courses leave the hub with their course.
    filters = [Exercise.deleted_at.is_(None)]
    published_course_ids = select(Course.id).where(
        Course.status == ContentStatus.PUBLISHED, Course.deleted_at.is_(None)
    )
    filters.append(Exercise.course_id.in_(published_course_ids))
    if difficulty:
        try: filters.append(Exercise.difficulty == ExerciseDifficulty(difficulty))
        except ValueError: pass
    if exercise_type:
        try: filters.append(Exercise.exercise_type == ExerciseType(exercise_type))
        except ValueError: pass
    if skill:
        filters.append(Exercise.skill_tags.any(skill))
    if course:
        # Course slug filter, used by the "Practise this chapter" links.
        filters.append(Exercise.course_id.in_(select(Course.id).where(Course.slug == course)))
    query = select(Exercise).where(*filters)
    total = (await db.execute(select(func.count(Exercise.id)).where(*filters))).scalar() or 0
    result = await db.execute(query.order_by(Exercise.display_order, Exercise.title).offset((page - 1) * size).limit(size))
    exercises = result.scalars().all()

    # Subject (course) of each listed question, so the hub can label the cards
    # and filter by subject without a request per card.
    course_ids = {ex.course_id for ex in exercises if ex.course_id}
    courses: dict = {}
    if course_ids:
        course_rows = (
            await db.execute(select(Course.id, Course.slug, Course.title).where(Course.id.in_(course_ids)))
        ).all()
        courses = {row[0]: (row[1], row[2]) for row in course_rows}

    items = []
    for ex in exercises:
        item = ExerciseResponse.model_validate(ex)
        item.hints_count = len(ex.hints) if ex.hints else 0
        course_slug, course_title = courses.get(ex.course_id, (None, None))
        item.course_slug = course_slug
        item.course_title = course_title
        items.append(item)
    return PaginatedResponse(items=items, total=total, page=page, size=size, pages=(total + size - 1) // size)


@router.get("/subjects")
async def list_practice_subjects(current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    """Published subjects that have practice questions, with how many each has.

    Same visibility rule as the exercise list: soft-deleted exercises and
    archived courses never count.
    """
    published_course_ids = select(Course.id).where(
        Course.status == ContentStatus.PUBLISHED, Course.deleted_at.is_(None)
    )
    rows = (
        await db.execute(
            select(Course.slug, Course.title, func.count(Exercise.id))
            .join(Exercise, Exercise.course_id == Course.id)
            .where(
                Exercise.deleted_at.is_(None),
                Exercise.course_id.in_(published_course_ids),
            )
            .group_by(Course.id, Course.slug, Course.title, Course.display_order)
            .order_by(Course.display_order, Course.title)
        )
    ).all()
    return [{"slug": slug, "title": title, "exercise_count": int(count)} for slug, title, count in rows]

@router.get("/exercises/{exercise_id}")
async def get_exercise(exercise_id: UUID, current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Exercise).where(Exercise.id == exercise_id, Exercise.deleted_at.is_(None)))
    exercise = result.scalar_one_or_none()
    if not exercise: raise HTTPException(status_code=404, detail="Exercise not found")
    hints_result = await db.execute(select(ExerciseHint).where(ExerciseHint.exercise_id == exercise_id).order_by(ExerciseHint.hint_level))
    hints = [{"level": h.hint_level, "content": h.content, "cost_percentage": h.cost_percentage} for h in hints_result.scalars().all()]
    payload = ExerciseDetailResponse(**ExerciseResponse.model_validate(exercise).model_dump(), hints=hints, test_count=len(exercise.test_code.splitlines()) if exercise.test_code else 0).model_dump()
    payload["test_code"] = exercise.test_code or ""
    # Presentation metadata only; the expected value/terms stay server-side.
    if exercise.exercise_type == ExerciseType.SHORT_ANSWER:
        payload["answer_format"] = text_grader.public_spec(exercise.answer_spec)
    else:
        payload["answer_format"] = numeric_grader.public_spec(exercise.answer_spec)
    return payload

@router.post("/exercises/{exercise_id}/submit", response_model=SubmissionResponse)
async def submit_solution(exercise_id: UUID, data: dict, current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    """Authoritative server-side grading.

    Submitted code is executed only inside the hardened child-process sandbox.
    The FastAPI request process never evaluates learner code. Client-reported
    browser results are ignored for the score.
    """
    result = await db.execute(select(Exercise).where(Exercise.id == exercise_id, Exercise.deleted_at.is_(None)))
    exercise = result.scalar_one_or_none()
    if not exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")

    code = data.get("code") if isinstance(data, dict) else None
    raw_answer = data.get("answer") if isinstance(data, dict) else None
    language = data.get("language", "python") if isinstance(data, dict) else "python"
    exercise_language = str(exercise.language or "python").lower()
    is_short_answer = exercise.exercise_type == ExerciseType.SHORT_ANSWER
    is_numeric = not is_short_answer and exercise_language != "python"

    if is_short_answer:
        # English/language practice: the learner types a short answer graded
        # against expected key terms. Deterministic, instant, no LLM, no code.
        submitted = raw_answer if isinstance(raw_answer, str) else code
        if not isinstance(submitted, str) or not submitted.strip() or len(submitted.encode("utf-8")) > 16 * 1024:
            raise HTTPException(status_code=422, detail="Write an answer (maximum 16 KB) before submitting")
        grading = text_grader.grade(submitted, exercise.answer_spec)
    elif is_numeric:
        # Accountancy-style practice: the learner types a final figure. No code
        # is executed, so grading is instant and cannot run anything.
        submitted = raw_answer if isinstance(raw_answer, str) else code
        if not isinstance(submitted, str) or not submitted.strip() or len(submitted.encode("utf-8")) > 8 * 1024:
            raise HTTPException(status_code=422, detail="Write an answer (maximum 8 KB) before submitting")
        grading = numeric_grader.grade(submitted, exercise.answer_spec)
    else:
        if not isinstance(code, str) or not code.strip() or len(code.encode("utf-8")) > 64 * 1024:
            raise HTTPException(status_code=422, detail="Invalid code or code exceeds the 64 KB limit")
        if str(language).lower() != "python":
            raise HTTPException(status_code=422, detail="Python exercises only")
        submitted = code
        async with _GRADING_SLOTS:
            grading = await asyncio.to_thread(code_runner.run_tests, code, exercise.test_code or "")

    total = int(grading.get("total", 0) or 0)
    passed = int(grading.get("passed", 0) or 0)
    failed = int(grading.get("failed", max(total - passed, 0)) or 0)
    score = round(passed / total * 100, 1) if total else 0.0

    attempts = (await db.execute(select(func.count(Submission.id)).where(Submission.user_id == current_user.id, Submission.exercise_id == exercise_id))).scalar() or 0
    prior_passes = (await db.execute(select(func.count(Submission.id)).where(
        Submission.user_id == current_user.id,
        Submission.exercise_id == exercise_id,
        Submission.status == SubmissionStatus.PASSED,
    ))).scalar() or 0
    submission = Submission(user_id=current_user.id, exercise_id=exercise_id, code=submitted, language=exercise_language, attempt_number=attempts + 1)
    submission.status = SubmissionStatus.PASSED if score >= 80 else SubmissionStatus.FAILED
    submission.score = score
    submission.test_results = {
        "verification_mode": grading.get("verification_mode", "server_sandbox"),
        "passed": passed,
        "failed": failed,
        "total": total,
        "details": grading.get("details", [])[:100],
    }
    submission.error_message = str(grading.get("error"))[:2000] if grading.get("error") else None
    db.add(submission)
    await db.flush()

    # One graded attempt feeds both learning engines: a miss opens (or advances)
    # the mistake notebook, and every attempt moves the topic's mastery posterior.
    now = datetime.now(timezone.utc)
    await mistakes.record_outcome(
        db,
        user_id=current_user.id,
        exercise_id=exercise_id,
        submission=submission,
        passed=submission.status == SubmissionStatus.PASSED,
        now=now,
    )
    await gamification.record_mastery(
        db,
        current_user,
        exercise.skill_tags,
        credit=score / 100.0,
        weight=mastery.attempt_weight(
            "practice",
            hints_used=int(data.get("hints_used") or 0),
            seconds=data.get("time_spent_seconds"),
            expected_seconds=(exercise.estimated_duration_minutes or 5) * 60,
        ),
        now=now,
    )

    if submission.status == SubmissionStatus.PASSED:
        # XP and the completion counter are earned once per exercise; repeated
        # passes are still recorded but cannot farm XP.
        if prior_passes == 0:
            await gamification.add_xp(db, current_user, exercise.points)
            stats = await gamification.record_activity(db, current_user, exercises=1, minutes=exercise.estimated_duration_minutes or 5)
            stats.exercises_completed += 1
        else:
            await gamification.record_activity(db, current_user)
    else:
        await gamification.record_activity(db, current_user)
    await db.commit()
    return submission

@router.get("/mistakes", response_model=list[MistakeResponse])
async def list_mistakes(
    due_only: bool = Query(default=True, description="Only the mistakes due now"),
    limit: int = Query(default=50, ge=1, le=200),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """The mistake notebook, read straight off real submissions.

    A wrong answer resurfaces 1, 3, 7, 16 then 35 days later; answering the
    exercise correctly clears it automatically in the submit endpoint.
    """
    now = datetime.now(timezone.utc)
    rows = await mistakes.active_mistakes(
        db, user_id=current_user.id, now=now, due_only=due_only, limit=limit
    )
    return [
        MistakeResponse(
            submission_id=submission.id,
            exercise_id=submission.exercise_id,
            exercise_title=exercise.title,
            lesson_id=exercise.lesson_id,
            score=float(submission.score) if submission.score is not None else None,
            attempt_number=submission.attempt_number,
            failed_at=submission.submitted_at,
            review_stage=submission.review_stage,
            interval_days=mistakes.interval_for_stage(submission.review_stage),
            resurface_at=submission.resurface_at,
            days_overdue=max(0, (now - submission.resurface_at).days),
        )
        for submission, exercise in rows
    ]

@router.get("/weakest-chapter", response_model=Optional[WeakestChapterResponse])
async def weakest_chapter(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """The chapter where this learner's own graded practice results are weakest.

    Built only from real submissions linked to a lesson: the best score on each
    attempted exercise counts, and a chapter's accuracy is the mean of those
    best scores. Chapters with at least one exercise not yet passed are the
    candidates; the lowest accuracy wins (ties: more attempts, then the most
    recently attempted). The returned exercise is one the learner has not
    passed yet (the latest failed one, else the lowest scoring) so one tap
    opens practice for that chapter. Returns null when nothing is unpassed.
    """
    rows = (
        await db.execute(
            select(Submission, Exercise)
            .join(Exercise, Exercise.id == Submission.exercise_id)
            .where(
                Submission.user_id == current_user.id,
                Submission.score.is_not(None),
                Exercise.lesson_id.is_not(None),
                Exercise.deleted_at.is_(None),
            )
            .order_by(Submission.submitted_at.desc())
        )
    ).all()
    if not rows:
        return None

    # lesson_id -> {"exercises": {exercise_id: {...}}, "attempts": int, "last": datetime}
    chapters: dict[UUID, dict] = {}
    for submission, exercise in rows:
        chapter = chapters.setdefault(exercise.lesson_id, {"exercises": {}, "attempts": 0, "last": None})
        chapter["attempts"] += 1
        if chapter["last"] is None:
            chapter["last"] = submission.submitted_at
        score = float(submission.score or 0)
        passed = submission.status == SubmissionStatus.PASSED or score >= 80
        entry = chapter["exercises"].setdefault(
            exercise.id, {"title": exercise.title, "best": score, "passed": passed, "last_failed": None}
        )
        if score > entry["best"]:
            entry["best"] = score
        if passed:
            entry["passed"] = True
            entry["last_failed"] = None
        elif entry["last_failed"] is None:
            # Rows are newest first, so the first unpassed one is the latest.
            entry["last_failed"] = submission.submitted_at

    best_choice = None
    for lesson_id, chapter in chapters.items():
        exercises = chapter["exercises"]
        if all(item["passed"] for item in exercises.values()):
            continue  # nothing left to fix here
        accuracy = round(sum(item["best"] for item in exercises.values()) / len(exercises), 1)
        # Latest failed exercise in the chapter, else the lowest best score.
        failed = [item for item in exercises.values() if not item["passed"]]
        target = max(failed, key=lambda item: item["last_failed"] or datetime.min.replace(tzinfo=timezone.utc))
        target_id = next(eid for eid, item in exercises.items() if item is target)
        key = (accuracy, -chapter["attempts"], -(chapter["last"].timestamp() if chapter["last"] else 0))
        if best_choice is None or key < best_choice[0]:
            best_choice = (
                key,
                lesson_id,
                chapter,
                accuracy,
                target_id,
                target["title"],
            )

    if best_choice is None:
        return None
    _, lesson_id, chapter, accuracy, target_id, target_title = best_choice
    lesson = (await db.execute(select(Lesson).where(Lesson.id == lesson_id))).scalar_one_or_none()
    if lesson is None:
        return None
    module = (await db.execute(select(Module).where(Module.id == lesson.module_id))).scalar_one_or_none() if lesson.module_id else None
    course = None
    if module is not None and module.course_id:
        course = (await db.execute(select(Course).where(Course.id == module.course_id))).scalar_one_or_none()
    if course is None:
        course_id = next(
            (e.course_id for s, e in rows if e.lesson_id == lesson_id and e.course_id),
            None,
        )
        if course_id:
            course = (await db.execute(select(Course).where(Course.id == course_id))).scalar_one_or_none()
    if course is None:
        return None
    exercises = chapter["exercises"]
    return WeakestChapterResponse(
        course_title=course.title,
        course_slug=course.slug,
        lesson_title=lesson.title,
        lesson_slug=lesson.slug,
        module_title=module.title if module else None,
        chapter_title=module.title if module else lesson.title,
        link=f"/courses/{course.slug}/learn?lesson={lesson.slug}",
        exercise_id=target_id,
        exercise_title=target_title,
        practice_href=f"/practice/{target_id}",
        attempted_exercises=len(exercises),
        passed_exercises=sum(1 for item in exercises.values() if item["passed"]),
        attempts=chapter["attempts"],
        accuracy=accuracy,
    )


@router.get("/exercises/{exercise_id}/solution")
async def reveal_solution(
    exercise_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    """Reveal a reference solution only after the learner has attempted it.

    Solutions stay hidden until at least one submission exists, so the
    independent practice flow still asks for genuine effort first.
    """
    exercise = (await db.execute(
        select(Exercise).where(Exercise.id == exercise_id, Exercise.deleted_at.is_(None))
    )).scalar_one_or_none()
    if not exercise:
        raise HTTPException(status_code=404, detail="Exercise not found")

    attempts = (await db.execute(
        select(func.count(Submission.id)).where(
            Submission.user_id == current_user.id,
            Submission.exercise_id == exercise_id,
        )
    )).scalar() or 0
    if attempts == 0:
        raise HTTPException(
            status_code=403,
            detail="Submit an attempt before revealing the reference solution.",
        )

    return {
        "exercise_id": str(exercise.id),
        "solution_code": exercise.solution_code,
        "explanation": "Compare this with your attempt. There is often more than one valid solution.",
        "attempts": attempts,
    }


@router.get("/submissions", response_model=PaginatedResponse)
async def get_submissions(page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100), exercise_id: UUID = None, current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    query = select(Submission).where(Submission.user_id == current_user.id); count_query = select(func.count(Submission.id)).where(Submission.user_id == current_user.id)
    if exercise_id: query = query.where(Submission.exercise_id == exercise_id); count_query = count_query.where(Submission.exercise_id == exercise_id)
    total = (await db.execute(count_query)).scalar() or 0; result = await db.execute(query.order_by(Submission.submitted_at.desc()).offset((page - 1) * size).limit(size))
    return PaginatedResponse(items=[SubmissionResponse.model_validate(s) for s in result.scalars().all()], total=total, page=page, size=size, pages=(total + size - 1) // size)

@router.get("/projects", response_model=PaginatedResponse)
async def list_projects(page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100), course_id: UUID = None, difficulty: str = None, is_capstone: bool = None, current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    filters = []
    if course_id: filters.append(Project.course_id == course_id)
    if difficulty:
        try: filters.append(Project.difficulty == ExerciseDifficulty(difficulty))
        except ValueError: pass
    if is_capstone is not None: filters.append(Project.is_capstone == is_capstone)
    total = (await db.execute(select(func.count(Project.id)).where(*filters))).scalar() or 0
    result = await db.execute(select(Project).where(*filters).order_by(Project.created_at.desc()).offset((page - 1) * size).limit(size))
    items = [{"id": str(p.id), "title": p.title, "description": p.description, "difficulty": p.difficulty.value if p.difficulty else "medium", "is_capstone": p.is_capstone, "estimated_duration_hours": p.estimated_duration_hours, "skill_tags": p.skill_tags} for p in result.scalars().all()]
    return PaginatedResponse(items=items, total=total, page=page, size=size, pages=(total + size - 1) // size)


# Keep this route above /projects/{project_id}; otherwise "submissions" is
# parsed as a UUID and the endpoint returns a validation error.
@router.get("/projects/submissions", response_model=PaginatedResponse)
async def get_project_submissions(page: int = Query(1, ge=1), size: int = Query(20, ge=1, le=100), current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    count_query = select(func.count(ProjectSubmission.id)).where(ProjectSubmission.user_id == current_user.id); total = (await db.execute(count_query)).scalar() or 0
    result = await db.execute(select(ProjectSubmission).where(ProjectSubmission.user_id == current_user.id).order_by(ProjectSubmission.submitted_at.desc()).offset((page - 1) * size).limit(size))
    return PaginatedResponse(items=[ProjectSubmissionResponse.model_validate(s) for s in result.scalars().all()], total=total, page=page, size=size, pages=(total + size - 1) // size if total else 0)


@router.get("/projects/{project_id}", response_model=ProjectDetailResponse)
async def get_project(project_id: UUID, current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Project).where(Project.id == project_id)); project = result.scalar_one_or_none()
    if not project: raise HTTPException(status_code=404, detail="Project not found")
    return project

@router.post("/projects/{project_id}/submit", response_model=ProjectSubmissionResponse, status_code=201)
async def submit_project(project_id: UUID, data: ProjectSubmitRequest, current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Project).where(Project.id == project_id)); project = result.scalar_one_or_none()
    if not project: raise HTTPException(status_code=404, detail="Project not found")
    submission = ProjectSubmission(user_id=current_user.id, project_id=project_id, code_files=data.code_files, review_status="pending"); db.add(submission)
    stats_result = await db.execute(select(UserStats).where(UserStats.user_id == current_user.id)); stats = stats_result.scalar_one_or_none()
    if stats: stats.projects_completed += 1; stats.last_activity_date = date.today()
    await db.flush(); await db.commit(); return submission


# ── Saved snippets (independent workspace) ──────────────────────

@router.get("/snippets", response_model=list[SavedSnippetResponse])
async def list_snippets(current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    rows = await db.execute(
        select(SavedSnippet)
        .where(SavedSnippet.user_id == current_user.id)
        .order_by(SavedSnippet.updated_at.desc())
    )
    return rows.scalars().all()


@router.post("/snippets", response_model=SavedSnippetResponse, status_code=201)
async def create_snippet(data: SavedSnippetCreate, current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    snippet = SavedSnippet(
        user_id=current_user.id,
        title=data.title.strip(),
        language="python",
        code=data.code,
        stdin=data.stdin,
    )
    db.add(snippet)
    await db.flush()
    await db.commit()
    await db.refresh(snippet)
    return snippet


@router.put("/snippets/{snippet_id}", response_model=SavedSnippetResponse)
async def update_snippet(snippet_id: UUID, data: SavedSnippetUpdate, current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    snippet = (await db.execute(
        select(SavedSnippet).where(SavedSnippet.id == snippet_id, SavedSnippet.user_id == current_user.id)
    )).scalar_one_or_none()
    if not snippet:
        raise HTTPException(status_code=404, detail="Snippet not found")
    if data.title is not None:
        snippet.title = data.title.strip()
    if data.code is not None:
        snippet.code = data.code
    if data.stdin is not None:
        snippet.stdin = data.stdin
    await db.flush()
    await db.commit()
    await db.refresh(snippet)
    return snippet


@router.delete("/snippets/{snippet_id}", status_code=204)
async def delete_snippet(snippet_id: UUID, current_user: User = Depends(get_current_active_user), db: AsyncSession = Depends(get_db)):
    snippet = (await db.execute(
        select(SavedSnippet).where(SavedSnippet.id == snippet_id, SavedSnippet.user_id == current_user.id)
    )).scalar_one_or_none()
    if not snippet:
        raise HTTPException(status_code=404, detail="Snippet not found")
    await db.delete(snippet)
    await db.flush()
    await db.commit()
