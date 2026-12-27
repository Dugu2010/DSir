"""CBSE Class 11 English Core — complete authored course.

The literature units follow the CBSE Senior Secondary English Core (Code 301)
2026-27 prescribed books, Hornbill and Snapshots, together with the reading,
writing and grammar skills in the syllabus. Chapter notes, themes, character
sketches, devices, question practice and writing models are original DSir
material.
"""

from . import (
    m01_hornbill_prose_i,
    m02_hornbill_prose_ii,
    m03_hornbill_poems,
    m04_snapshots_i,
    m05_snapshots_ii,
    m06_reading_note_making,
    m07_writing_skills,
    m08_grammar,
)

ENGLISH_MODULES = [
    m01_hornbill_prose_i.MODULE,
    m02_hornbill_prose_ii.MODULE,
    m03_hornbill_poems.MODULE,
    m04_snapshots_i.MODULE,
    m05_snapshots_ii.MODULE,
    m06_reading_note_making.MODULE,
    m07_writing_skills.MODULE,
    m08_grammar.MODULE,
]

# Attach the auto-graded short-answer exercises (six per module) to their
# lessons. The bank lives in exercises*.py so content edits stay in one place.
from .exercises import ENGLISH_EXERCISES  # noqa: E402

for _module in ENGLISH_MODULES:
    for _lesson in _module["lessons"]:
        _lesson["exercises"] = [dict(item) for item in ENGLISH_EXERCISES.get(_lesson["slug"], [])]

ENGLISH_PROJECTS = [
    project for module in ENGLISH_MODULES for project in module.get("projects", [])
]

ENGLISH_COURSE_META = {
    "slug": "cbse-class-11-english-core",
    "title": "CBSE Class 11 English Core — Full Course",
    "description": (
        "The complete CBSE Class 11 English Core (Code 301) course: chapter and "
        "poem notes for Hornbill and Snapshots, themes, character analysis, "
        "literary devices, note-making and reading skills, writing formats and "
        "grammar practice."
    ),
    "long_description": (
        "This course follows the CBSE Senior Secondary English Core syllabus and "
        "covers every prescribed text in Hornbill and Snapshots, most of the 2026-27 "
        "paper: reading comprehension and note-making, writing skills such as the "
        "classified advertisement, poster, speech and debate, and grammar for gap "
        "filling, re-ordering and transformation. Each chapter lesson gives a "
        "detailed summary, themes, character analysis, literary devices, vocabulary "
        "and exam-style questions with model answers. Every module ends with "
        "multiple-choice practice with explanations and six auto-graded "
        "short-answer exercises that check your key terms and show a model answer."
    ),
    "difficulty": "beginner",
    "estimated_duration_minutes": 4200,
    "learning_objectives": [
        "Summarise and analyse every prescribed Hornbill and Snapshots text",
        "Identify themes, characters and literary devices with textual evidence",
        "Answer short and long literature questions in exam format",
        "Make notes and write summaries from unseen passages",
        "Write classified advertisements, posters, speeches and debates in the prescribed format",
        "Apply grammar for gap filling, re-ordering and sentence transformation",
    ],
    "prerequisites": [
        "Class 10 English",
        "A notebook for writing answers and vocabulary",
    ],
    "skill_tags": [
        "English Core", "Literature", "Hornbill", "Snapshots", "Writing Skills",
        "Grammar", "CBSE Class 11",
    ],
    "sources": (
        "Original DSir material aligned to the CBSE Senior Secondary English Core "
        "(Code 301) 2026-27 syllabus "
        "(https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/English_core_SecP2_2026-27.pdf) "
        "and the NCERT Class XI English textbooks Hornbill and Snapshots "
        "(https://ncert.nic.in/textbook.php). All chapter summaries and analyses "
        "are written in our own words. NCERT and CBSE do not endorse DSir; the "
        "textbooks remain the property of their authors."
    ),
    "language": "english",
}
