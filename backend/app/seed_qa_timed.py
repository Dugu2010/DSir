"""QA-ONLY seed: one short timed quiz used to verify the exam countdown,
the red <=60 s timer state and auto-submit in a real browser.

Run explicitly (never imported by app startup or by the other seeders)::

    python -m app.seed_qa_timed

Safety:
- Only the row titled ``QA_TIMED_QUIZ_TITLE`` is created or replaced.
- It has no course, module or lesson, so it never appears in the Quizzes or
  Mock exams lists and never touches seeded courses or seeded quizzes.
- Re-running deletes that QA quiz (and its attempts) and recreates it, so it
  is safe to reseed at any time.
"""

import asyncio

from sqlalchemy import delete, select
from sqlalchemy.orm import selectinload

from app.database import async_session_factory
from app.models import Question, QuestionOption, Quiz, QuizAttempt

QA_TIMED_QUIZ_TITLE = "QA TEST — 1-minute timed quiz (do not use)"
QA_TIME_LIMIT_MINUTES = 1
QA_MAX_ATTEMPTS = 5
QA_QUESTION_COUNT = 3
# Seeded source bank to copy the three questions from (read-only).
SOURCE_QUIZ_TITLE = "Module 1 Assessment — Nature and Purpose of Business"


async def seed_qa_timed_quiz() -> None:
    async with async_session_factory() as db:
        source = (
            await db.execute(select(Quiz).where(Quiz.title == SOURCE_QUIZ_TITLE))
        ).scalar_one_or_none()
        if source is None:
            raise SystemExit(
                f"Source quiz not found: {SOURCE_QUIZ_TITLE!r}. Seed the curriculum first."
            )
        source_questions = (
            await db.execute(
                select(Question)
                .where(Question.quiz_id == source.id)
                .options(selectinload(Question.options))
                .order_by(Question.display_order)
            )
        ).scalars().all()
        picked = [q for q in source_questions if q.options][:QA_QUESTION_COUNT]
        if len(picked) < QA_QUESTION_COUNT:
            raise SystemExit("Source quiz has too few multiple-choice questions.")

        existing = (
            await db.execute(
                select(Quiz)
                .where(Quiz.title == QA_TIMED_QUIZ_TITLE)
                .options(selectinload(Quiz.questions))
            )
        ).scalars().all()
        for old in existing:
            await db.execute(delete(QuizAttempt).where(QuizAttempt.quiz_id == old.id))
            await db.delete(old)
        await db.flush()

        quiz = Quiz(
            course_id=None,
            module_id=None,
            lesson_id=None,
            title=QA_TIMED_QUIZ_TITLE,
            description=(
                "QA only. A one-minute timed quiz that checks the countdown, the "
                "red timer state, flag / palette / Previous / Next and auto-submit."
            ),
            passing_score=50,
            time_limit_minutes=QA_TIME_LIMIT_MINUTES,
            max_attempts=QA_MAX_ATTEMPTS,
            question_count=len(picked),
            display_order=0,
            kind="quiz",
            instructions="QA only. The quiz submits by itself when the timer reaches 00:00.",
            blueprint=None,
        )
        db.add(quiz)
        await db.flush()

        for order, question in enumerate(picked):
            copy = Question(
                quiz_id=quiz.id,
                question_type=question.question_type,
                content=question.content,
                explanation=question.explanation,
                points=question.points,
                display_order=order,
            )
            db.add(copy)
            await db.flush()
            for opt_order, option in enumerate(question.options):
                db.add(
                    QuestionOption(
                        question_id=copy.id,
                        content=option.content,
                        is_correct=option.is_correct,
                        display_order=opt_order,
                    )
                )

        await db.commit()
        print(f"QA timed quiz ready: {quiz.id}  ({QA_TIME_LIMIT_MINUTES} min, {len(picked)} questions)")


def main() -> None:
    asyncio.run(seed_qa_timed_quiz())


if __name__ == "__main__":
    main()
