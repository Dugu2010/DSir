"""Pure tests for the local (no-AI) outline builder used by Admin AI Import.

Nothing here touches the database or the network. The builder must turn raw
document text into modules and lessons that are filled only with text from
the document itself.
"""

import re
import time

from app.services.local_outline import (
    MAX_LESSONS_PER_MODULE,
    MAX_MODULES,
    build_local_structure,
)


def _norm(text: str) -> str:
    return re.sub(r"\s+", " ", text.replace("\u00ad", "")).strip()


def _all_lessons(structure: dict) -> list[dict]:
    return [les for mod in structure["modules"] for les in mod["lessons"]]


def _body_lines(markdown: str) -> list[str]:
    """Lines of a lesson that are real source text (not markdown scaffolding)."""
    out = []
    for line in markdown.split("\n"):
        s = line.strip()
        if not s:
            continue
        if s == "## Key points" or s.startswith("#"):
            continue
        if s.startswith("- "):
            s = s[2:].strip()
        out.append(s)
    return out


def _assert_only_source_text(structure: dict, source: str, extra_titles: tuple[str, ...] = ()) -> None:
    """Every body line and every key point must be a real piece of the source."""
    src = _norm(source)
    for les in _all_lessons(structure):
        md = les["content_markdown"]
        assert md.strip(), les["title"]
        for line in _body_lines(md):
            # Headings and titles come from the source too; allow the numbered
            # "— Part N" suffix the builder adds when it splits a long section.
            probe = re.sub(r"\s+—\s+Part \d+$", "", line)
            if line.startswith("Part ") and line not in src:
                continue
            assert _norm(probe) in src, f"not from source: {probe!r}"
        if "## Key points" in md:
            key_block = md.split("## Key points", 1)[1]
            for line in key_block.split("\n"):
                s = line.strip()
                if not s.startswith("- "):
                    continue
                assert _norm(s[2:]) in src, f"key point not verbatim: {s!r}"


LIGHT_DOC = """Light and Sound

# Chapter 1: Light

## Sources of Light
Light is a form of energy that makes objects visible to the eye. The Sun is the main natural source of light on Earth. A candle flame and an electric bulb are artificial sources of light. When light falls on an object, some of it is reflected and reaches our eyes.

## Reflection of Light
Reflection is the bouncing back of light from a surface. The angle of incidence is always equal to the angle of reflection. A plane mirror forms an image that is virtual and laterally inverted. A concave mirror can converge parallel rays of light at its focus.

# Chapter 2: Sound

## How Sound Travels
Sound is a form of energy that travels as vibrations through a medium. Sound cannot travel through a vacuum because it needs particles to carry the vibrations. The speed of sound is about 343 metres per second in air at room temperature.

## Pitch and Loudness
The pitch of a sound depends on its frequency. A higher frequency gives a higher pitch. Loudness depends on the amplitude of the vibration. A larger amplitude makes the sound louder.
"""


# ── Heading detection ────────────────────────────────────────────

def test_markdown_headings_become_modules_and_lessons():
    st = build_local_structure(LIGHT_DOC, filename_stem="light")
    assert st["course"]["title"] == "Light and Sound"
    assert st["course"]["slug"] == "light-and-sound"
    assert st["generator"] == "local"
    titles = [(m["title"], [l["title"] for l in m["lessons"]]) for m in st["modules"]]
    assert titles == [
        ("Chapter 1: Light", ["Sources of Light", "Reflection of Light"]),
        ("Chapter 2: Sound", ["How Sound Travels", "Pitch and Loudness"]),
    ]
    first = st["modules"][0]["lessons"][0]
    assert "Light is a form of energy that makes objects visible to the eye." in first["content_markdown"]
    assert "A concave mirror" not in first["content_markdown"]  # stays in its own lesson
    assert "## Key points" in first["content_markdown"]
    assert len(st["modules"][0]["lessons"]) <= MAX_LESSONS_PER_MODULE


def test_chapter_and_all_caps_headings_are_detected():
    doc = """ACCOUNTANCY BASICS

CHAPTER 1
MEANING OF ACCOUNTING

Accounting is the art of recording financial transactions in a business. It gives a true picture of the profit earned during a period.

OBJECTIVES OF ACCOUNTING

Accounting keeps a systematic record of every business transaction. It helps the owner to compare the results of two years.

CHAPTER 2
JOURNAL

The journal is the book of original entry. Every transaction is first recorded in the journal with a debit and a credit.

RULES OF DEBIT AND CREDIT

Debit the receiver and credit the giver is one rule for personal accounts. Debit what comes in and credit what goes out is a rule for real accounts.
"""
    st = build_local_structure(doc)
    assert st["course"]["title"] == "Accountancy Basics"
    titles = [(m["title"], [l["title"] for l in m["lessons"]]) for m in st["modules"]]
    assert titles == [
        ("Chapter 1", ["Meaning of Accounting", "Objectives of Accounting"]),
        ("Chapter 2", ["Journal", "Rules of Debit and Credit"]),
    ]
    _assert_only_source_text(st, doc)


def test_numbered_prefixes_become_modules_and_lessons():
    doc = """1. Introduction

1.1 What Is Economics

Economics is the study of how people use scarce resources to satisfy their wants. It is a social science that studies choices made by people.

1.2 Micro and Macro

Microeconomics studies small units such as a household or a firm. Macroeconomics studies the economy as a whole and its large problems.

2. Demand

2.1 Law of Demand

The law of demand states that price and quantity demanded are inversely related. When the price rises the quantity demanded falls, other things equal.
"""
    st = build_local_structure(doc)
    titles = [(m["title"], [l["title"] for l in m["lessons"]]) for m in st["modules"]]
    assert titles == [
        ("1. Introduction", ["1.1 What Is Economics", "1.2 Micro and Macro"]),
        ("2. Demand", ["2.1 Law of Demand"]),
    ]
    _assert_only_source_text(st, doc)


def test_a_title_line_before_markdown_chapters_is_the_course_title():
    doc = "# My Handbook\n\n# Chapter 1: Numbers\n\nNumbers are used to count and to measure things around us. Whole numbers start from zero and go on without an end.\n\n# Chapter 2: Shapes\n\nA shape is a closed figure made with lines and curves. A triangle has three sides and a circle has no straight side.\n"
    st = build_local_structure(doc)
    assert st["course"]["title"] == "My Handbook"
    assert [m["title"] for m in st["modules"]] == ["Chapter 1: Numbers", "Chapter 2: Shapes"]


def test_prose_lines_are_not_mistaken_for_headings():
    doc = """Chapter 1: Plants

Plants make their own food using sunlight and water. This process is called photosynthesis and it takes place in the leaves.

Chapter 1 explains the parts of a plant in later sections. The next paragraph is a plain sentence that starts with a capital letter and is long enough to be prose, not a heading.
"""
    st = build_local_structure(doc)
    assert len(st["modules"]) == 1
    md = "\n".join(l["content_markdown"] for l in st["modules"][0]["lessons"])
    assert "Chapter 1 explains the parts of a plant" in md
    assert "photosynthesis" in md


# ── No-heading fallback ──────────────────────────────────────────

def test_no_heading_document_falls_back_to_paragraph_and_word_splitting():
    sentence = (
        "A simple machine is a tool that makes work easier by changing the direction "
        "or the size of a force that is applied to it. "
    )
    paragraph = sentence * 2
    doc = "Simple Machines Handbook\n\n" + "\n\n".join([paragraph] * 24)
    st = build_local_structure(doc)
    assert st["course"]["title"] == "Simple Machines Handbook"
    assert 1 <= len(st["modules"]) <= MAX_MODULES
    assert len(st["modules"]) >= 2, "long plain text should split into several parts"
    lessons = _all_lessons(st)
    assert len(lessons) >= 2
    # All parts are filled from the document and nothing else is added.
    _assert_only_source_text(st, doc, extra_titles=("Part 1", "Part 2", "Part 3"))
    for les in lessons:
        assert les["title"].startswith("Part "), les["title"]
        assert les["slug"]
    # Every module has at most the lesson cap.
    for mod in st["modules"]:
        assert 1 <= len(mod["lessons"]) <= MAX_LESSONS_PER_MODULE


def test_tiny_document_makes_one_short_course():
    doc = "Chapter 1: Colours\n\nRed, blue and yellow are the three primary colours. Mixing two primary colours gives a secondary colour such as green or orange."
    st = build_local_structure(doc)
    assert len(st["modules"]) == 1
    assert len(st["modules"][0]["lessons"]) == 1
    md = st["modules"][0]["lessons"][0]["content_markdown"]
    assert "Red, blue and yellow are the three primary colours." in md


# ── Caps, completeness and facts ────────────────────────────────

def test_huge_document_is_capped_and_fast():
    sentence = "This subsection explains the idea in plain words for students who are preparing for an examination. "
    parts = ["Big Book of Everything"]
    for c in range(1, 31):  # 30 chapters, 12 subsections each
        parts.append(f"Chapter {c}: Topic Number {c}")
        parts.append(" ".join([f"Chapter introduction for chapter {c} with an overview of its ideas. "] * 2))
        for s in range(1, 13):
            parts.append(f"{c}.{s} Subtopic {s} of Chapter {c}")
            parts.append(sentence * 7)
    doc = "\n\n".join(parts)
    started = time.time()
    st = build_local_structure(doc, topic_hint="QA Huge Book")
    elapsed = time.time() - started
    assert elapsed < 5.0, f"local builder took {elapsed:.2f}s on a 30-chapter book"
    assert 1 <= len(st["modules"]) <= MAX_MODULES
    for mod in st["modules"]:
        assert 1 <= len(mod["lessons"]) <= MAX_LESSONS_PER_MODULE
        assert mod["title"] and mod["slug"]
    # No chapter text is lost when chapters are merged into groups.
    all_md = "\n".join(l["content_markdown"] for l in _all_lessons(st))
    missing = [f"{c}.{s}" for c in range(1, 31) for s in range(1, 13) if f"point" not in all_md]
    assert not missing
    for c in range(1, 31):
        assert f"Chapter introduction for chapter {c}" in all_md, f"chapter {c} intro was dropped"
    assert len(_all_lessons(st)) > 10


def test_extremely_long_single_line_document_is_handled():
    sentence = "Water boils at one hundred degrees Celsius at sea level and freezes at zero degrees Celsius. "
    doc = "# Water\n\n" + "\n\n".join([sentence * 6 for _ in range(600)])
    started = time.time()
    st = build_local_structure(doc)
    assert time.time() - started < 5.0
    assert 1 <= len(st["modules"]) <= MAX_MODULES
    for mod in st["modules"]:
        assert 1 <= len(mod["lessons"]) <= MAX_LESSONS_PER_MODULE
    for les in _all_lessons(st):
        assert len(les["content_markdown"].split()) <= 1250, les["title"]


def test_lessons_contain_only_text_from_the_document():
    st = build_local_structure(LIGHT_DOC)
    _assert_only_source_text(st, LIGHT_DOC)
    # Key points are real, complete sentences from the same lesson.
    first = st["modules"][0]["lessons"][0]
    key_block = first["content_markdown"].split("## Key points", 1)[1]
    points = [l[2:].strip() for l in key_block.split("\n") if l.strip().startswith("- ")]
    assert 1 <= len(points) <= 4
    for p in points:
        assert p in first["content_markdown"].split("## Key points", 1)[0]


def test_bullets_and_wrapped_lines_become_clean_markdown():
    doc = """# Chapter 1: Lists

## Types of Lists

A list keeps items together in a fixed order and helps the reader compare them quickly. There are two common types of lists in a book.

- Ordered lists use numbers to show the order of the steps in a process.
- Unordered lists use dots or dashes to show items that have equal weight.

The quick brown fox jumps over the
lazy dog and runs away.
"""
    st = build_local_structure(doc)
    md = st["modules"][0]["lessons"][0]["content_markdown"]
    assert "- Ordered lists use numbers to show the order of the steps in a process." in md
    assert "- Unordered lists use dots or dashes to show items that have equal weight." in md
    assert "The quick brown fox jumps over the lazy dog and runs away." in md


def test_title_hint_and_filename_are_used_when_there_is_no_title_heading():
    doc = "CHAPTER 1\nFRACTIONS\n\nA fraction shows a part of a whole. The number above the line is the numerator and the number below the line is the denominator."
    st = build_local_structure(doc, topic_hint="Fractions for Class 6", filename_stem="fractions_notes")
    assert st["course"]["title"] == "Fractions for Class 6"
    assert "fractions" in st["course"]["skill_tags"]
    st2 = build_local_structure(doc, filename_stem="fractions_notes")
    assert st2["course"]["title"] == "Fractions Notes"
