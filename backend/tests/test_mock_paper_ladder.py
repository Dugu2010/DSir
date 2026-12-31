"""Tests for the mock examination ladder (Half-Yearly / Full-Syllabus / Pre-Board).

The pure tests cover the chapter-balanced question picker. The database test
builds a throwaway course with six chapters and five questions each, runs the
real ``seed_mock_exams`` seeder for it and deletes everything afterwards.
"""

import uuid

import pytest
from sqlalchemy import delete, func, select

from app.database import async_session_factory
from app.models import Course, Module, Question, QuestionOption, Quiz
from app.seed_mock_exams import (
    LADDER_PAPERS,
    TARGET_QUESTIONS,
    _cycle_pick,
    _group_by_quiz,
    _ladder_selection,
    seed_mock_exams,
)


# ── Pure helpers ────────────────────────────────────────────────

class _Q:
    def __init__(self, qid: str):
        self.id = qid


class _QuizRef:
    def __init__(self, quiz_id: str, module_id: str | None = None):
        self.id = quiz_id
        self.module_id = module_id


def _rows(per_chapter: int, chapters: list[tuple[str, str | None]]):
    """Question rows for one quiz per chapter: (chapter_name, module_id)."""
    rows = []
    for name, module_id in chapters:
        for i in range(per_chapter):
            rows.append((_Q(f"{name}-{i}"), _QuizRef(f"quiz-{name}", module_id)))
    return rows


def test_cycle_pick_takes_one_question_per_chapter_per_round():
    groups, order = _group_by_quiz(_rows(5, [("a", "m1"), ("b", "m2"), ("c", "m3")]))
    picked = _cycle_pick(groups, order, 7)
    assert [q.id for q, _quiz in picked] == [
        "a-0", "b-0", "c-0", "a-1", "b-1", "c-1", "a-2",
    ]


def test_cycle_pick_returns_whole_bank_when_target_is_larger():
    groups, order = _group_by_quiz(_rows(2, [("a", "m1"), ("b", "m2")]))
    picked = _cycle_pick(groups, order, 99)
    assert len(picked) == 4


def test_half_yearly_scope_only_draws_from_first_half_chapters():
    rows = _rows(3, [("c1", "m1"), ("c2", "m2"), ("c3", "m3"), ("c4", "m4")])
    half = _ladder_selection(rows, "first_half", ["m1", "m2"], 30)
    assert len(half) == 6
    assert {quiz.module_id for _q, quiz in half} == {"m1", "m2"}
    full = _ladder_selection(rows, "full", ["m1", "m2"], 30)
    assert len(full) == 12
    assert {quiz.module_id for _q, quiz in full} == {"m1", "m2", "m3", "m4"}


def test_ladder_spec_has_sensible_time_limits():
    by_title = {spec["title"]: spec for spec in LADDER_PAPERS}
    half = by_title["Half-Yearly Mock Examination"]
    pre = by_title["Pre-Board Mock Examination"]
    assert half["scope"] == "first_half" and pre["scope"] == "full"
    # At least two minutes per objective question in both papers.
    assert half["minutes"] >= 2 * half["question_target"]
    assert pre["minutes"] >= 2 * pre["question_target"]
    assert pre["passing_score"] > half["passing_score"]
    assert pre["minutes"] > half["minutes"]


# ── Database: the seeder builds the full ladder for a subject ────

async def _database_available() -> bool:
    try:
        async with async_session_factory() as db:
            await db.execute(select(1))
        return True
    except Exception:
        return False


@pytest.fixture
async def ladder_course():
    if not await _database_available():
        pytest.skip("PostgreSQL is not available for the mock paper ladder check")
    suffix = uuid.uuid4().hex[:8]
    course = Course(
        id=uuid.uuid4(),
        title="QA Ladder Commerce",
        slug=f"qa-ladder-{suffix}",
        description="Throwaway course for the mock paper ladder test.",
    )
    modules = [
        Module(id=uuid.uuid4(), course_id=course.id, title=f"Chapter {n}", slug=f"chapter-{n}", display_order=n)
        for n in range(1, 7)
    ]
    async with async_session_factory() as db:
        db.add(course)
        db.add_all(modules)
        await db.flush()
        for n, module in enumerate(modules, start=1):
            quiz = Quiz(
                id=uuid.uuid4(),
                course_id=course.id,
                module_id=module.id,
                title=f"Chapter {n} Quiz",
                kind="quiz",
                display_order=n,
            )
            db.add(quiz)
            await db.flush()
            for i in range(5):
                question = Question(
                    id=uuid.uuid4(),
                    quiz_id=quiz.id,
                    content=f"Chapter {n} question {i}: pick the correct option.",
                    explanation=f"Explanation for chapter {n} question {i}.",
                    display_order=i,
                )
                db.add(question)
                await db.flush()
                for opt in range(4):
                    db.add(
                        QuestionOption(
                            question_id=question.id,
                            content=f"Option {opt}",
                            is_correct=(opt == (n + i) % 4),
                            display_order=opt,
                        )
                    )
        await db.commit()

    try:
        yield {"course": course, "module_ids": [m.id for m in modules]}
    finally:
        async with async_session_factory() as db:
            quiz_ids = (
                await db.execute(select(Quiz.id).where(Quiz.course_id == course.id))
            ).scalars().all()
            if quiz_ids:
                await db.execute(delete(QuestionOption).where(
                    QuestionOption.question_id.in_(
                        select(Question.id).where(Question.quiz_id.in_(quiz_ids))
                    )
                ))
                await db.execute(delete(Question).where(Question.quiz_id.in_(quiz_ids)))
                await db.execute(delete(Quiz).where(Quiz.id.in_(quiz_ids)))
            await db.execute(delete(Module).where(Module.course_id == course.id))
            await db.execute(delete(Course).where(Course.id == course.id))
            await db.commit()


async def _papers(course_id) -> dict[str, Quiz]:
    async with async_session_factory() as db:
        rows = (
            await db.execute(select(Quiz).where(Quiz.course_id == course_id, Quiz.kind == "mock_exam"))
        ).scalars().all()
        return {quiz.title: quiz for quiz in rows}


async def test_seeder_builds_three_paper_ladder(ladder_course):
    course = ladder_course["course"]
    module_ids = ladder_course["module_ids"]

    result = await seed_mock_exams([course.slug])
    assert len(result["created"]) == 3, result

    papers = await _papers(course.id)
    assert set(papers) == {
        "QA Ladder Commerce Full-Syllabus Mock Examination",
        "Half-Yearly Mock Examination",
        "Pre-Board Mock Examination",
    }

    full = papers["QA Ladder Commerce Full-Syllabus Mock Examination"]
    half = papers["Half-Yearly Mock Examination"]
    pre = papers["Pre-Board Mock Examination"]
    assert full.question_count == min(TARGET_QUESTIONS, 30) and full.time_limit_minutes == 90
    assert half.question_count == 15 and half.time_limit_minutes == 60 and half.passing_score == 33
    assert pre.question_count == 30 and pre.time_limit_minutes == 120 and pre.passing_score == 40
    assert half.max_attempts == 2 and pre.max_attempts == 3

    async with async_session_factory() as db:
        for quiz, expected_modules in (
            (half, set(module_ids[:3])),      # first half of the six chapters
            (pre, set(module_ids)),
            (full, set(module_ids)),
        ):
            questions = (
                await db.execute(select(Question).where(Question.quiz_id == quiz.id))
            ).scalars().all()
            assert len(questions) == quiz.question_count
            # Every question keeps its origin chapter so the result screen can link back.
            assert {q.module_id for q in questions} <= expected_modules
            assert None not in {q.module_id for q in questions}
            assert all(q.explanation for q in questions)
        # Each copy keeps its four options with exactly one correct answer.
        bad = (
            await db.execute(
                select(Question.id)
                .join(QuestionOption, QuestionOption.question_id == Question.id)
                .where(Question.quiz_id.in_([half.id, pre.id]))
                .group_by(Question.id)
                .having(func.count(QuestionOption.id) != 4)
                .having(func.count(QuestionOption.id).filter(QuestionOption.is_correct.is_(True)) < 1)
            )
        ).all()
        assert bad == []
    assert half.blueprint["scope"] == "first_half" and pre.blueprint["scope"] == "full"
    assert len(half.blueprint["syllabus"]) == 3 and len(pre.blueprint["syllabus"]) == 6
    assert half.description and "15 questions" in half.description


async def test_seeder_is_idempotent_for_the_ladder(ladder_course):
    course = ladder_course["course"]
    await seed_mock_exams([course.slug])
    again = await seed_mock_exams([course.slug])
    assert again["created"] == []
    assert len(await _papers(course.id)) == 3


async def test_ladder_skips_papers_that_already_exist(ladder_course):
    """A course seeded like Accountancy (own Half-Yearly/Pre-Board) gets no duplicates."""
    course = ladder_course["course"]
    async with async_session_factory() as db:
        db.add(Quiz(course_id=course.id, title="Half-Yearly Mock Examination", kind="mock_exam", question_count=0))
        await db.commit()
    await seed_mock_exams([course.slug])
    papers = await _papers(course.id)
    titles = list(papers)
    # Half-Yearly already existed: it is left alone (not recreated), the missing
    # Pre-Board rung is added, and no second full-syllabus paper is started
    # because the course already has a mock paper.
    assert titles.count("Half-Yearly Mock Examination") == 1
    assert set(titles) == {"Half-Yearly Mock Examination", "Pre-Board Mock Examination"}
    assert papers["Half-Yearly Mock Examination"].question_count == 0
    assert papers["Pre-Board Mock Examination"].question_count == 30
