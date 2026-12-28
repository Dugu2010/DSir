"""Revision-sheet content for the five live CBSE Class 11 subjects.

One short, exam-focused sheet per course module. Every sheet carries the tag
``revision-sheet`` plus the subject and topic tags, so sheets are easy to
identify in the database (``revision_sheets.tags``).
"""

from __future__ import annotations

from . import accountancy, business_studies, compsci, economics, english

SUBJECT_MODULES = (accountancy, business_studies, compsci, economics, english)

# Course slug -> short subject name used in tags and group headings.
SUBJECT_NAMES = {
    accountancy.COURSE_SLUG: "Accountancy",
    business_studies.COURSE_SLUG: "Business Studies",
    compsci.COURSE_SLUG: "Computer Science",
    economics.COURSE_SLUG: "Economics",
    english.COURSE_SLUG: "English Core",
}

# Course slug -> list of sheets (one per module slug).
REVISION_SHEETS: dict[str, list[dict]] = {module.COURSE_SLUG: module.SHEETS for module in SUBJECT_MODULES}

REVISION_TAG = "revision-sheet"
CLASS_TAG = "cbse-class-11"


def tags_for(course_slug: str, sheet: dict) -> list[str]:
    """Full tag list stored with a sheet: source, class, subject and topics."""
    subject = SUBJECT_NAMES[course_slug]
    tags = [REVISION_TAG, CLASS_TAG, subject.lower().replace(" ", "-"), f"module:{sheet['module_slug']}"]
    for tag in sheet["tags"]:
        if tag not in tags:
            tags.append(tag)
    return tags


def iter_sheets():
    """Yield ``(course_slug, sheet)`` pairs for every subject and module."""
    for course_slug, sheets in REVISION_SHEETS.items():
        for sheet in sheets:
            yield course_slug, sheet
