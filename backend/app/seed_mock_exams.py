"""Seed the mock examination ladder for every CBSE Class 11 subject.

Idempotent by design:

* A course without any ``mock_exam`` paper gets one full-syllabus paper built
  from the seeded module questions, balanced across every chapter.
* Every course gets the two extra rungs of the exam ladder, keyed by paper
  title: a Half-Yearly paper (first half of the chapters, 30 questions, 60
  minutes) and a Pre-Board paper (full syllabus, 40 questions, 120 minutes,
  higher pass mark). Accountancy already receives the same two papers from
  ``seed_classroom``; their titles already exist there, so they are untouched.
* Existing papers and attempts are never changed or deleted.
* Mock questions get their origin ``module_id`` / ``lesson_id`` set so the
  result screen can link a wrong answer back to its chapter.
* A PostgreSQL transaction advisory lock makes a two-worker deploy safe: the
  second worker waits and then sees the paper created by the first.

Run with::

    python -m app.seed_mock_exams
"""

from __future__ import annotations

import argparse
import asyncio

from sqlalchemy import select, text

from app.database import async_session_factory
from app.models import Course, Module, Question, QuestionOption, Quiz

CBSE_SLUGS = [
    "cbse-class-11-accountancy",
    "cbse-class-11-business-studies",
    "cbse-class-11-computer-science",
    "cbse-class-11-economics",
    "cbse-class-11-english-core",
]

SUBJECT_TITLES = {
    "cbse-class-11-accountancy": "Accountancy",
    "cbse-class-11-business-studies": "Business Studies",
    "cbse-class-11-computer-science": "Computer Science",
    "cbse-class-11-economics": "Economics",
    "cbse-class-11-english-core": "English Core",
}

TARGET_QUESTIONS = 48
TIME_LIMIT_MINUTES = 90

INSTRUCTIONS = (
    "This is a full-syllabus mock examination with {count} questions and {minutes} minutes. "
    "Every question is auto-graded. The clock starts when you begin and the paper submits "
    "automatically when time runs out. After submitting, review each wrong answer, read the "
    "explanation and open the chapter link to revise it."
)

# ── Exam ladder shared by every subject ────────────────────────────────────
# Each subject sits three papers: Half-Yearly (first half of the chapters,
# 2 minutes a question), Full-Syllabus (90 minutes) and Pre-Board (full
# syllabus with 3 minutes a question, higher pass mark, one more attempt).
LADDER_PAPERS = [
    {
        "title": "Half-Yearly Mock Examination",
        "minutes": 60,
        "max_attempts": 2,
        "passing_score": 33,
        "question_target": 30,
        "scope": "first_half",
        "display_order": 101,
    },
    {
        "title": "Pre-Board Mock Examination",
        "minutes": 120,
        "max_attempts": 3,
        "passing_score": 40,
        "question_target": 40,
        "scope": "full",
        "display_order": 102,
    },
]

LADDER_INSTRUCTIONS = (
    "This is a timed mock examination with {count} questions and {minutes} minutes. "
    "Every question is auto-graded. The clock starts when you begin and the paper submits "
    "automatically when time runs out. After submitting, review each wrong answer, read the "
    "explanation and open the chapter link to revise it."
)


async def _chapter_source_map(db, course_id) -> dict[str, tuple]:
    """Map question content to its origin (module_id, lesson_id) in this course."""
    rows = (
        await db.execute(
            select(Question.content, Quiz.module_id, Quiz.lesson_id)
            .join(Quiz, Quiz.id == Question.quiz_id)
            .where(Quiz.course_id == course_id, Quiz.kind == "quiz")
            .order_by(Quiz.display_order, Question.display_order)
        )
    ).all()
    mapping: dict[str, tuple] = {}
    for content, module_id, lesson_id in rows:
        if content not in mapping and (module_id is not None or lesson_id is not None):
            mapping[content] = (module_id, lesson_id)
    return mapping


async def _backfill_chapter_links(db, course_id) -> int:
    """Fill missing module/lesson links on existing mock questions. Never overwrites."""
    mapping = await _chapter_source_map(db, course_id)
    mock_questions = (
        await db.execute(
            select(Question)
            .join(Quiz, Quiz.id == Question.quiz_id)
            .where(Quiz.course_id == course_id, Quiz.kind == "mock_exam")
        )
    ).scalars().all()
    updated = 0
    for question in mock_questions:
        if question.module_id is not None and question.lesson_id is not None:
            continue
        source = mapping.get(question.content)
        if source is None:
            continue
        module_id, lesson_id = source
        changed = False
        if question.module_id is None and module_id is not None:
            question.module_id = module_id
            changed = True
        if question.lesson_id is None and lesson_id is not None:
            question.lesson_id = lesson_id
            changed = True
        if changed:
            updated += 1
    return updated


def _group_by_quiz(rows) -> tuple[dict, list]:
    groups: dict = {}
    order: list = []
    for question, quiz in rows:
        if quiz.id not in groups:
            groups[quiz.id] = []
            order.append(quiz.id)
        groups[quiz.id].append((question, quiz))
    return groups, order


def _cycle_pick(groups: dict, order: list, target: int) -> list:
    """Take one question per chapter per round so every chapter appears."""
    total = sum(len(groups[quiz_id]) for quiz_id in order)
    target = min(target, total)
    selected: list = []
    index = 0
    while len(selected) < target:
        added = False
        for quiz_id in order:
            bucket = groups[quiz_id]
            if index < len(bucket):
                selected.append(bucket[index])
                added = True
                if len(selected) >= target:
                    break
        if not added:
            break
        index += 1
    return selected


async def _quiz_bank(db, course_id) -> list:
    """Every question of the course's module quizzes, in chapter order."""
    return (
        await db.execute(
            select(Question, Quiz)
            .join(Quiz, Quiz.id == Question.quiz_id)
            .where(Quiz.course_id == course_id, Quiz.kind == "quiz")
            .order_by(Quiz.display_order, Question.display_order, Question.id)
        )
    ).all()


async def _selected_question_rows(db, course_id) -> list[tuple[Question, Quiz]]:
    """Pick a full-syllabus set, cycling through chapters so every chapter appears."""
    rows = await _quiz_bank(db, course_id)
    if not rows:
        return []
    groups, order = _group_by_quiz(rows)
    return _cycle_pick(groups, order, TARGET_QUESTIONS)


async def _first_half_module_ids(db, course_id) -> list:
    """Module ids of the first half of the course, in teaching order."""
    module_ids = list(
        (
            await db.execute(
                select(Module.id)
                .where(Module.course_id == course_id, Module.deleted_at.is_(None))
                .order_by(Module.display_order, Module.id)
            )
        ).scalars().all()
    )
    return module_ids[: max(1, (len(module_ids) + 1) // 2)]


def _ladder_selection(rows: list, scope: str, first_half_ids: list, target: int) -> list:
    groups, order = _group_by_quiz(rows)
    if scope == "first_half":
        allowed = set(first_half_ids)
        order = [
            quiz_id
            for quiz_id in order
            if any(quiz.module_id in allowed for _question, quiz in groups[quiz_id])
        ]
    return _cycle_pick(groups, order, target)


async def _chapter_titles(db, selected: list) -> list[str]:
    module_ids = {quiz.module_id for _question, quiz in selected if quiz.module_id is not None}
    if not module_ids:
        return []
    modules = (
        await db.execute(
            select(Module)
            .where(Module.id.in_(module_ids), Module.deleted_at.is_(None))
            .order_by(Module.display_order, Module.id)
        )
    ).scalars().all()
    return [module.title for module in modules]


async def _add_paper(
    db,
    course: Course,
    *,
    title: str,
    description: str,
    instructions: str,
    minutes: int,
    passing_score: int,
    max_attempts: int,
    display_order: int,
    selected: list,
    chapter_titles: list[str],
    blueprint_extra: dict | None = None,
) -> Quiz:
    """Create a mock paper as copies of the given bank questions (with options)."""
    count = len(selected)
    quiz = Quiz(
        course_id=course.id,
        title=title,
        description=description,
        passing_score=passing_score,
        time_limit_minutes=minutes,
        max_attempts=max_attempts,
        question_count=count,
        display_order=display_order,
        kind="mock_exam",
        instructions=instructions,
        blueprint={
            "sections": [{"name": "Section A · Objective", "marks": count, "questions": count}],
            "syllabus": chapter_titles,
            "question_count": count,
            "time_limit_minutes": minutes,
            **(blueprint_extra or {}),
        },
    )
    db.add(quiz)
    await db.flush()

    for order, (question, source_quiz) in enumerate(selected):
        copy = Question(
            quiz_id=quiz.id,
            module_id=source_quiz.module_id,
            lesson_id=source_quiz.lesson_id,
            question_type=question.question_type,
            content=question.content,
            explanation=question.explanation,
            points=question.points,
            display_order=order,
        )
        db.add(copy)
        await db.flush()
        options = (
            await db.execute(
                select(QuestionOption)
                .where(QuestionOption.question_id == question.id)
                .order_by(QuestionOption.display_order)
            )
        ).scalars().all()
        for option in options:
            db.add(
                QuestionOption(
                    question_id=copy.id,
                    content=option.content,
                    is_correct=option.is_correct,
                    display_order=option.display_order,
                )
            )
    return quiz


async def _create_paper(db, course: Course) -> dict | None:
    selected = await _selected_question_rows(db, course.id)
    if not selected:
        return None
    chapter_titles = await _chapter_titles(db, selected)
    count = len(selected)
    subject = SUBJECT_TITLES.get(course.slug, course.title)
    title = f"{subject} Full-Syllabus Mock Examination"
    await _add_paper(
        db,
        course,
        title=title,
        description=(
            f"Full-syllabus paper covering all {len(chapter_titles) or 'course'} chapters, "
            f"built from the seeded question bank ({count} questions, {TIME_LIMIT_MINUTES} minutes)."
        ),
        instructions=INSTRUCTIONS.format(count=count, minutes=TIME_LIMIT_MINUTES),
        minutes=TIME_LIMIT_MINUTES,
        passing_score=33,
        max_attempts=2,
        display_order=100,
        selected=selected,
        chapter_titles=chapter_titles,
    )
    return {"course": course.slug, "title": title, "questions": count, "minutes": TIME_LIMIT_MINUTES}


async def _create_ladder_papers(db, course: Course) -> list[dict]:
    """Add the Half-Yearly and Pre-Board rungs this course does not have yet."""
    existing_titles = set(
        (
            await db.execute(
                select(Quiz.title).where(Quiz.course_id == course.id, Quiz.kind == "mock_exam")
            )
        ).scalars().all()
    )
    specs = [spec for spec in LADDER_PAPERS if spec["title"] not in existing_titles]
    if not specs:
        return []
    rows = await _quiz_bank(db, course.id)
    if not rows:
        return []
    first_half_ids = await _first_half_module_ids(db, course.id)
    created: list[dict] = []
    for spec in specs:
        selected = _ladder_selection(rows, spec["scope"], first_half_ids, spec["question_target"])
        if not selected:
            continue
        chapter_titles = await _chapter_titles(db, selected)
        count, minutes = len(selected), spec["minutes"]
        if spec["scope"] == "first_half":
            description = (
                f"Half-yearly paper covering the first {len(chapter_titles)} chapters, "
                f"built from the seeded question bank ({count} questions, {minutes} minutes)."
            )
        else:
            description = (
                f"Full-syllabus pre-board paper over all {len(chapter_titles)} chapters, "
                f"built from the seeded question bank ({count} questions, {minutes} minutes)."
            )
        await _add_paper(
            db,
            course,
            title=spec["title"],
            description=description,
            instructions=LADDER_INSTRUCTIONS.format(count=count, minutes=minutes),
            minutes=minutes,
            passing_score=spec["passing_score"],
            max_attempts=spec["max_attempts"],
            display_order=spec["display_order"],
            selected=selected,
            chapter_titles=chapter_titles,
            blueprint_extra={"scope": spec["scope"]},
        )
        created.append({"course": course.slug, "title": spec["title"], "questions": count, "minutes": minutes})
    return created


async def seed_mock_exams(course_slugs: list[str] | None = None) -> dict:
    slugs = course_slugs or CBSE_SLUGS
    created: list[dict] = []
    skipped: list[str] = []
    backfilled = 0

    async with async_session_factory() as db:
        # Serialise concurrent workers during deploy (transaction-scoped lock).
        await db.execute(text("SELECT pg_advisory_xact_lock(731244002)"))
        for slug in slugs:
            course = (
                await db.execute(select(Course).where(Course.slug == slug))
            ).scalar_one_or_none()
            if course is None:
                skipped.append(f"{slug} (course not seeded)")
                continue
            existing = (
                await db.execute(
                    select(Quiz).where(Quiz.course_id == course.id, Quiz.kind == "mock_exam")
                )
            ).scalars().all()
            if existing:
                backfilled += await _backfill_chapter_links(db, course.id)
                created.extend(await _create_ladder_papers(db, course))
                continue
            paper = await _create_paper(db, course)
            if paper is None:
                skipped.append(f"{slug} (no seeded quiz questions)")
                continue
            created.append(paper)
            created.extend(await _create_ladder_papers(db, course))
            backfilled += await _backfill_chapter_links(db, course.id)
        await db.commit()

    if created or backfilled or skipped:
        print(
            f"Mock exams: {len(created)} created, {backfilled} question chapter links filled"
            + (f", {len(skipped)} skipped" if skipped else "")
        )
    for paper in created:
        print(
            f"  {paper['course']}: {paper['title']} — "
            f"{paper['questions']} questions, {paper['minutes']} minutes"
        )
    for note in skipped:
        print(f"  skipped: {note}")
    return {"created": created, "backfilled": backfilled, "skipped": skipped}


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed one full mock paper per CBSE subject.")
    parser.add_argument(
        "--course",
        action="append",
        dest="courses",
        help="Course slug to seed (repeatable). Default: every live CBSE subject.",
    )
    args = parser.parse_args()
    asyncio.run(seed_mock_exams(args.courses))


if __name__ == "__main__":
    main()
