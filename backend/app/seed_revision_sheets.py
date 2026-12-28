"""Seed the Revision area's sheets (one per course module).

Run after the curricula are seeded and migrated::

    python -m app.seed_revision_sheets                  # every live CBSE subject
    python -m app.seed_revision_sheets --course cbse-class-11-accountancy

Content lives in ``app/content/revision`` and is tagged ``revision-sheet``
(plus class, subject and topic tags). Every sheet is upserted by its module
(natural key = course slug + module slug), so a second run reports zero new
rows and never duplicates a sheet. Nothing else is touched: lessons, progress,
flashcards and attempts stay as they are. Sheets whose module no longer exists
are reported and skipped, never created without a module.
"""

from __future__ import annotations

import argparse
import asyncio

from sqlalchemy import select

from app.content.revision import REVISION_SHEETS, SUBJECT_NAMES, iter_sheets, tags_for
from app.database import async_session_factory
from app.models import ContentStatus, Course, Module, RevisionSheet


async def seed_revision_sheets(course_slugs: list[str] | None = None) -> dict:
    slugs = course_slugs or list(REVISION_SHEETS)
    created = updated = unchanged = 0
    skipped: list[str] = []
    total_items = 0

    async with async_session_factory() as db:
        for course_slug in slugs:
            if course_slug not in REVISION_SHEETS:
                skipped.append(f"{course_slug} (no revision content)")
                continue
            course = (
                await db.execute(select(Course).where(Course.slug == course_slug))
            ).scalar_one_or_none()
            if course is None:
                skipped.append(f"{course_slug} (course not seeded)")
                continue
            if course.status != ContentStatus.PUBLISHED or course.deleted_at is not None:
                skipped.append(f"{course_slug} (course is not live)")
                continue

            modules = {
                module.slug: module
                for module in (
                    await db.execute(select(Module).where(Module.course_id == course.id, Module.deleted_at.is_(None)))
                ).scalars().all()
            }
            for sheet in REVISION_SHEETS[course_slug]:
                module = modules.get(sheet["module_slug"])
                if module is None:
                    skipped.append(f"{course_slug}/{sheet['module_slug']} (module missing)")
                    continue
                sections = sheet["sections"]
                tags = tags_for(course_slug, sheet)
                existing = (
                    await db.execute(select(RevisionSheet).where(RevisionSheet.module_id == module.id))
                ).scalar_one_or_none()
                if existing is None:
                    db.add(
                        RevisionSheet(
                            course_id=course.id,
                            module_id=module.id,
                            title=sheet["title"],
                            summary=sheet["summary"],
                            sections=sections,
                            item_count=sheet["item_count"],
                            tags=tags,
                        )
                    )
                    created += 1
                    total_items += sheet["item_count"]
                else:
                    changed = (
                        existing.course_id != course.id
                        or existing.title != sheet["title"]
                        or existing.summary != sheet["summary"]
                        or existing.sections != sections
                        or existing.item_count != sheet["item_count"]
                        or list(existing.tags or []) != tags
                    )
                    if changed:
                        existing.course_id = course.id
                        existing.title = sheet["title"]
                        existing.summary = sheet["summary"]
                        existing.sections = sections
                        existing.item_count = sheet["item_count"]
                        existing.tags = tags
                        updated += 1
                    else:
                        unchanged += 1
                    total_items += sheet["item_count"]
        await db.commit()

    print(
        f"Revision sheets: {created} created, {updated} updated, {unchanged} unchanged, "
        f"{total_items} items across {len(slugs)} subject(s)."
    )
    for note in skipped:
        print(f"  skipped: {note}")
    return {"created": created, "updated": updated, "unchanged": unchanged, "skipped": skipped, "items": total_items}


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed DSir revision sheets idempotently.")
    parser.add_argument(
        "--course",
        action="append",
        dest="courses",
        help="Course slug to seed (repeatable). Default: every live CBSE subject.",
    )
    args = parser.parse_args()
    asyncio.run(seed_revision_sheets(args.courses))
    if args.courses:
        for slug in args.courses:
            print(f"  {slug}: {SUBJECT_NAMES.get(slug, 'unknown subject')}")


if __name__ == "__main__":
    main()
