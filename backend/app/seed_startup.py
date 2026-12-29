"""One safe, idempotent seed sync for deployed databases.

Run at API startup and from the deploy command::

    python -m app.seed_startup

It only adds content that is missing and never deletes, edits or duplicates
existing rows:

* revision sheets (upserted by module through ``seed_revision_sheets``),
* one full mock examination per CBSE subject (``seed_mock_exams``),
* any authored exercise missing from a seeded lesson, matched by
  lesson + exercise title.

Each step runs in its own transaction and reports what it did. A failure in
one step is logged but does not stop the API from starting.
"""

from __future__ import annotations

import asyncio
import logging

from sqlalchemy import select, text

from app.content.curricula import CURRICULA
from app.database import async_session_factory
from app.models import Course, Exercise, Lesson, Module
from app.seed_curriculum import _exercise_difficulty, _exercise_type
from app.seed_mock_exams import seed_mock_exams
from app.seed_revision_sheets import seed_revision_sheets

logger = logging.getLogger(__name__)

# The live Class 11 CBSE subjects. The legacy Python course is not re-seeded.
CBSE_CURRICULUM_KEYS = (
    "accountancy",
    "business-studies",
    "computer-science",
    "economics",
    "english-core",
)


async def ensure_missing_exercises() -> dict:
    """Insert authored exercises that are absent from a seeded lesson.

    Matching is by (lesson, exercise title). Existing exercises are never
    updated, archived or duplicated, so admin edits and learner progress stay
    intact.
    """
    created: list[str] = []
    async with async_session_factory() as db:
        await db.execute(text("SELECT pg_advisory_xact_lock(731244003)"))
        for key in CBSE_CURRICULUM_KEYS:
            curriculum = CURRICULA.get(key)
            if curriculum is None:
                continue
            course = (
                await db.execute(select(Course).where(Course.slug == curriculum.course_slug))
            ).scalar_one_or_none()
            if course is None or course.deleted_at is not None:
                continue
            modules = {
                module.slug: module
                for module in (
                    await db.execute(
                        select(Module).where(
                            Module.course_id == course.id, Module.deleted_at.is_(None)
                        )
                    )
                ).scalars().all()
            }
            for module_payload in curriculum.modules:
                module = modules.get(module_payload["slug"])
                if module is None:
                    continue
                lessons = {
                    lesson.slug: lesson
                    for lesson in (
                        await db.execute(
                            select(Lesson).where(
                                Lesson.module_id == module.id, Lesson.deleted_at.is_(None)
                            )
                        )
                    ).scalars().all()
                }
                for lesson_payload in module_payload["lessons"]:
                    lesson = lessons.get(lesson_payload["slug"])
                    if lesson is None:
                        continue
                    payloads = lesson_payload.get("exercises") or []
                    if not payloads:
                        continue
                    existing_titles = set(
                        (
                            await db.execute(
                                select(Exercise.title).where(Exercise.lesson_id == lesson.id)
                            )
                        ).scalars().all()
                    )
                    existing_count = len(existing_titles)
                    for order, payload in enumerate(payloads):
                        if payload["title"] in existing_titles:
                            continue
                        db.add(
                            Exercise(
                                title=payload["title"],
                                course_id=course.id,
                                lesson_id=lesson.id,
                                description=payload["description"],
                                instructions=payload["instructions"],
                                language=payload.get("language") or curriculum.language,
                                exercise_type=_exercise_type(payload["type"]),
                                difficulty=_exercise_difficulty(payload["difficulty"]),
                                starter_code=payload.get("starter", ""),
                                solution_code=payload["solution"],
                                test_code=payload.get("tests", ""),
                                answer_spec=payload.get("answer_spec"),
                                hints=list(payload.get("hints") or []),
                                skill_tags=list(payload.get("tags") or []),
                                estimated_duration_minutes=payload.get("minutes"),
                                points=payload.get("points", 10),
                                display_order=existing_count + order,
                                deleted_at=None,
                            )
                        )
                        existing_titles.add(payload["title"])
                        created.append(f"{curriculum.course_slug}/{lesson.slug}: {payload['title']}")
        await db.commit()
    return {"created": created}


async def ensure_seeded_content() -> dict:
    """Run every safe seed step and return a compact summary."""
    summary: dict = {}
    try:
        summary["revision_sheets"] = await seed_revision_sheets()
    except Exception as exc:  # noqa: BLE001
        logger.warning("Startup revision sheet seed failed", error=str(exc)[:300])
        summary["revision_sheets_error"] = str(exc)[:300]
    try:
        summary["mock_exams"] = await seed_mock_exams()
    except Exception as exc:  # noqa: BLE001
        logger.warning("Startup mock exam seed failed", error=str(exc)[:300])
        summary["mock_exams_error"] = str(exc)[:300]
    try:
        missing = await ensure_missing_exercises()
        summary["exercises"] = {"created": len(missing["created"])}
    except Exception as exc:  # noqa: BLE001
        logger.warning("Startup exercise seed failed", error=str(exc)[:300])
        summary["exercises_error"] = str(exc)[:300]
    return summary


def main() -> None:
    summary = asyncio.run(ensure_seeded_content())
    print("Startup seed sync:", summary)


if __name__ == "__main__":
    main()
