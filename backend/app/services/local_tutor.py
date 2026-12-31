"""Local AI Tutor: rules-and-search answers built from the course notes.

No network call is made. The tutor finds the closest lesson (or revision
sheet) in the seeded content, then formats a short grounded answer: a
definition from the text, key points, one example or formula when the
chapter has one, and links to the lesson and its exercises. When nothing in
the notes is close, it says so and points to the closest chapter instead of
inventing content.

The functions here are pure: callers pass plain dictionaries (lessons and
revision sheets) so the logic can be tested without a database.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Optional

STOPWORDS = {
    "a", "an", "and", "are", "as", "at", "be", "between", "by", "can", "could",
    "define", "definition", "describe", "did", "difference", "differences", "do",
    "does", "example", "examples", "explain", "for", "from", "give", "how", "i",
    "in", "is", "it", "its", "me", "mean", "meaning", "means", "meant", "my", "of", "on",
    "or", "please", "short", "should", "simple", "tell", "that", "the", "their",
    "them", "then", "there", "these", "they", "this", "to", "vs", "versus", "was",
    "we", "were", "what", "when", "where", "which", "who", "why", "will", "with",
    "would", "write", "you", "your",
}

GREETINGS = {"hi", "hello", "hey", "namaste", "hola", "yo", "thanks", "thank"}

# Words that set a "compare" intent: show one definition for each side.
COMPARE_WORDS = {"difference", "differences", "vs", "versus", "compare", "distinguish"}

EMPTY_MATCH_INTRO = "I could not find this in your course notes, so I will not guess."


@dataclass
class Block:
    kind: str  # paragraph | bullets | code | table
    text: str
    heading: str
    order: int


@dataclass
class LocalAnswer:
    text: str
    matched: bool
    source: str = "none"  # lesson | revision | none
    title: str = ""
    course_slug: str = ""
    lesson_slug: str = ""
    score: float = 0.0
    extra: dict = field(default_factory=dict)


# ── Text helpers ────────────────────────────────────────────────

def _stem(word: str) -> str:
    w = word.lower()
    if len(w) > 4 and w.endswith("ies"):
        return w[:-3] + "y"
    if len(w) > 4 and (w.endswith("ches") or w.endswith("shes") or w.endswith("xes") or w.endswith("ses")):
        return w[:-2]
    if len(w) > 4 and w.endswith("ed"):
        return w[:-2]
    if len(w) > 5 and w.endswith("ing"):
        return w[:-3]
    if len(w) > 6 and w.endswith("ship"):
        # proprietorship -> proprietor, partnership -> partner
        return w[:-4]
    if len(w) > 3 and w.endswith("s") and not w.endswith("ss"):
        return w[:-1]
    return w


_COMPOUND = re.compile(r"[a-z0-9]+(?:[-/][a-z0-9]+)+")


def _stems(text: str) -> list[str]:
    """Stem the words in ``text``.

    Hyphenated compounds such as "e-business" or "book-keeping" also yield a
    joined stem ("ebusiness", "bookkeep"). Without it a question about
    "e-business" lost the "e-" and matched every lesson that mentions
    "business".
    """
    lowered = text.lower()
    stems = [_stem(t) for t in re.findall(r"[a-z0-9]+", lowered)]
    for compound in _COMPOUND.findall(lowered):
        joined = _stem(compound.replace("-", "").replace("/", ""))
        if joined not in stems:
            stems.append(joined)
    return stems


def question_terms(question: str) -> list[str]:
    terms: list[str] = []
    lowered = (question or "").lower()
    tokens = re.findall(r"[a-z0-9]+", lowered)
    # Keep hyphenated compounds whole as well ("e-business" -> "ebusiness")
    # so their first letter is not dropped as a one-letter stopword.
    for compound in _COMPOUND.findall(lowered):
        token = compound.replace("-", "").replace("/", "")
        if token not in STOPWORDS:
            stem = _stem(token)
            if len(stem) >= 2 and stem not in terms:
                terms.append(stem)
    for token in tokens:
        if token in STOPWORDS or len(token) < 2:
            continue
        stem = _stem(token)
        if stem in STOPWORDS or len(stem) < 2:
            continue
        if stem not in terms:
            terms.append(stem)
    return terms


def _compact(text: str) -> str:
    """Letters and digits only, so "book keeping", "book-keeping" and
    "bookkeeping" all compare equal for phrase matching."""
    return re.sub(r"[^a-z0-9]", "", (text or "").lower())


def _phrase_hits(terms: list[str], compact_text: str) -> int:
    """Count adjacent question term pairs that appear together as a phrase."""
    hits = 0
    for first, second in zip(terms, terms[1:]):
        if first + second in compact_text:
            hits += 1
    return hits


def _clean(text: str) -> str:
    """Tidy inline markdown for an answer without losing bold terms."""
    text = text.replace("`", "")
    text = re.sub(r"[ \t]+", " ", text)
    return text.strip()


def _trim_code(text: str, max_lines: int, max_chars: int) -> str:
    """Keep whole lines of a code/format block within the limits."""
    lines = text.split("\n")
    kept: list[str] = []
    total = 0
    for line in lines:
        if len(kept) >= max_lines:
            break
        add = len(line) + (1 if kept else 0)
        if kept and total + add > max_chars:
            break
        kept.append(line[:max_chars])
        total += add
    trimmed = "\n".join(kept).rstrip()
    if len(kept) < len(lines):
        trimmed += "\n…"
    return trimmed


def _trim(text: str, limit: int) -> str:
    text = text.strip()
    if len(text) <= limit:
        return text
    cut = text[:limit]
    # Prefer a sentence end, then a word end.
    for mark in (". ", "; ", ", "):
        idx = cut.rfind(mark)
        if idx >= limit * 0.55:
            return cut[: idx + 1].rstrip() + (" …" if mark != ". " else " …")
    idx = cut.rfind(" ")
    return (cut[:idx] if idx > 0 else cut).rstrip() + " …"


# ── Markdown parsing ────────────────────────────────────────────

_HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
_BULLET = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+(.*)$")


def parse_blocks(markdown: str) -> list[Block]:
    """Split lesson markdown into paragraphs, bullet lists, code and tables.

    Every block remembers its nearest heading so paragraphs can be scored
    and prefixed with the topic they belong to.
    """
    lines = (markdown or "").replace("\r\n", "\n").split("\n")
    blocks: list[Block] = []
    heading = ""
    i = 0
    n = len(lines)

    def new_block(kind: str, text: str) -> None:
        blocks.append(Block(kind=kind, text=text, heading=heading, order=len(blocks)))

    while i < n:
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue
        m = _HEADING.match(stripped)
        if m:
            level = len(m.group(1))
            if level >= 2:
                heading = m.group(2).strip()
            i += 1
            continue
        if stripped.startswith("```"):
            code_lines: list[str] = []
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i].rstrip())
                i += 1
            i += 1  # closing fence
            new_block("code", "\n".join(code_lines).strip("\n"))
            continue
        if stripped.startswith("|"):
            table_lines: list[str] = []
            while i < n and lines[i].strip().startswith("|"):
                table_lines.append(lines[i].strip())
                i += 1
            new_block("table", "\n".join(table_lines))
            continue
        if _BULLET.match(line):
            items: list[str] = []
            while i < n and _BULLET.match(lines[i]):
                items.append(_clean(_BULLET.match(lines[i]).group(1)))
                i += 1
            new_block("bullets", "\n".join(f"- {item}" for item in items))
            continue
        para: list[str] = []
        while i < n:
            cur = lines[i]
            cur_s = cur.strip()
            if not cur_s or cur_s.startswith("```") or cur_s.startswith("|") or _HEADING.match(cur_s) or _BULLET.match(cur):
                break
            para.append(cur_s)
            i += 1
        new_block("paragraph", _clean(" ".join(para)))

    return blocks


# ── Scoring ─────────────────────────────────────────────────────

def _score_text(terms: list[str], *, title: str, heading: str, body: str) -> tuple[float, float, set[str]]:
    """Return (score, coverage, matched_terms) for a lesson."""
    t_tokens = set(_stems(title))
    h_tokens = set(_stems(heading))
    b_tokens = _stems(body)
    b_counts: dict[str, int] = {}
    for tok in b_tokens:
        b_counts[tok] = b_counts.get(tok, 0) + 1

    score = 0.0
    matched: set[str] = set()
    for term in terms:
        hit = False
        if term in t_tokens:
            score += 8
            hit = True
        if term in h_tokens:
            score += 3
            hit = True
        count = b_counts.get(term, 0)
        if count:
            score += min(count, 4) * 1.5
            hit = True
        if hit:
            matched.add(term)
    coverage = len(matched) / len(terms) if terms else 0.0
    score += coverage * 6
    # Phrase bonus: the whole question phrase appears in the title or text.
    phrase = " ".join(terms)
    if len(terms) >= 2:
        title_l = title.lower()
        body_l = body.lower()
        if phrase in title_l:
            score += 12
        elif phrase in body_l:
            score += 3
        # Two-word phrases must stay together ("book keeping", "money
        # market"): a lesson that only shares one common word should not win.
        title_compact = _compact(title)
        body_compact = _compact(body)
        for first, second in zip(terms, terms[1:]):
            needle = first + second
            if needle in title_compact:
                score += 14
            elif needle in body_compact:
                score += 7
    return score, coverage, matched


def _sheet_text(sheet: dict) -> tuple[str, str]:
    """Return (index_text, body_text) for a revision sheet."""
    sections = sheet.get("sections") or []
    parts: list[str] = []
    for section in sections:
        parts.append(str(section.get("heading", "")))
        for item in section.get("items", []):
            parts.append(str(item.get("text", "")))
    body = "\n".join(parts)
    index = " ".join(
        [
            str(sheet.get("title", "")),
            str(sheet.get("summary", "")),
            " ".join(str(t) for t in (sheet.get("tags") or [])),
            str(sheet.get("module_title", "")),
        ]
    )
    return index, body


def _score_sheet(terms: list[str], sheet: dict) -> tuple[float, float, set[str]]:
    index_text, body = _sheet_text(sheet)
    s_tokens = set(_stems(index_text))
    b_tokens = _stems(body)
    b_counts: dict[str, int] = {}
    for tok in b_tokens:
        b_counts[tok] = b_counts.get(tok, 0) + 1

    score = 0.0
    matched: set[str] = set()
    for term in terms:
        hit = False
        if term in s_tokens:
            score += 6
            hit = True
        count = b_counts.get(term, 0)
        if count:
            score += min(count, 5) * 1.2
            hit = True
        if hit:
            matched.add(term)
    coverage = len(matched) / len(terms) if terms else 0.0
    score += coverage * 6
    phrase = " ".join(terms)
    if len(terms) >= 2 and phrase in body.lower():
        score += 6
    if len(terms) >= 2:
        index_compact = _compact(index_text)
        body_compact = _compact(body)
        for first, second in zip(terms, terms[1:]):
            needle = first + second
            if needle in index_compact:
                score += 10
            elif needle in body_compact:
                score += 5
    # A format block that names every part of the question (for example
    # "FORMAL LETTER (business / letter to the editor)") is a strong signal.
    if len(terms) >= 2:
        for section in sheet.get("sections") or []:
            for item in section.get("items", []):
                raw = str(item.get("text", ""))
                kind = str(item.get("kind", "point"))
                is_format = kind == "formula" or "\n" in raw
                if not is_format:
                    continue
                item_tokens = set(_stems(raw))
                if all(term in item_tokens for term in terms):
                    score += 12
                    break
    return score, coverage, matched


# ── Answer pieces for lessons ───────────────────────────────────

def _definition_blocks(
    blocks: list[Block], terms: list[str], title: str, max_defs: int = 2
) -> list[Block]:
    """Pick one or two introducing paragraphs from the sections about the terms.

    Sections are ranked by how many question terms their heading names, then by
    document order, and the first real paragraph of the section is used. A
    second section is added only when it explains question terms the first did
    not cover (for example capital AND revenue expenditure).
    """
    term_set = set(terms)
    skip_start = ("output", "dry run", "step ", "table", "s.no", "example:")

    # Group candidate paragraphs by their nearest heading (the title for intro).
    groups: dict[str, dict] = {}
    for block in blocks:
        if block.kind != "paragraph":
            continue
        text = block.text
        if len(text) < 28 or len(text) > 700:
            continue
        if text.lower().startswith(skip_start):
            continue
        heading = block.heading or title
        info = groups.setdefault(
            heading,
            {"order": block.order, "heading_terms": set(), "paragraphs": [], "is_section": bool(block.heading)},
        )
        info["paragraphs"].append(block)
    for heading, info in groups.items():
        info["heading_terms"] = {t for t in term_set if t in set(_stems(heading))}

    def pick(info: dict) -> Block | None:
        for block in info["paragraphs"]:
            p_terms = {t for t in term_set if t in set(_stems(block.text))}
            if p_terms or info["heading_terms"]:
                return block
        return None

    ranked = [
        info for info in groups.values() if info["heading_terms"] and info["paragraphs"]
    ]
    # A real section heading beats the lesson intro when both name the term.
    ranked.sort(key=lambda info: (-len(info["heading_terms"]), not info["is_section"], info["order"]))

    chosen: list[tuple[Block, set[str], set[str]]] = []
    covered: set[str] = set()
    for info in ranked:
        if len(chosen) >= max_defs:
            break
        if chosen:
            new_terms = info["heading_terms"] - covered
            if not new_terms:
                continue
        block = pick(info)
        if block is None:
            continue
        p_terms = {t for t in term_set if t in set(_stems(block.text))}
        if not p_terms and not info["heading_terms"]:
            continue
        chosen.append((block, p_terms, set(info["heading_terms"])))
        covered |= p_terms | info["heading_terms"]

    if not chosen:
        # Fallback: the best paragraph that names a question term.
        scored: list[tuple[int, float, Block]] = []
        for block in blocks:
            if block.kind != "paragraph" or len(block.text) < 28 or len(block.text) > 520:
                continue
            p_terms = {t for t in term_set if t in set(_stems(block.text))}
            if not p_terms:
                continue
            score = len(p_terms) + (0.5 if len(block.text) <= 320 else 0.0)
            scored.append((len(p_terms), score, block))
        if not scored:
            return []
        scored.sort(key=lambda s: (-s[0], -s[1], s[2].order))
        block = scored[0][2]
        p_terms = {t for t in term_set if t in set(_stems(block.text))}
        chosen = [(block, p_terms, set())]

    chosen.sort(key=lambda c: c[0].order)
    result: list[Block] = []
    for block, p_terms, h_terms in chosen:
        text = block.text
        heading = block.heading or title
        if h_terms and not p_terms:
            text = f"**{heading}:** {text}"
        elif len(chosen) > 1 and block.heading and heading != title:
            # A comparison lists each compared form under its own label unless
            # the paragraph already opens with that label in bold.
            stripped = text.lstrip()
            first_bold = re.match(r"^\*\*(.+?)\*\*", stripped)
            already_labelled = stripped.lower().startswith(heading.lower()) or bool(
                first_bold and heading.lower().startswith(first_bold.group(1).lower().rstrip(":"))
            )
            if not already_labelled:
                text = f"**{heading}:** {text}"
        result.append(Block(kind="paragraph", text=text, heading=heading, order=block.order))
    return result


def _section_text(blocks: list[Block], pattern: re.Pattern) -> tuple[str, str]:
    """Return the first matching section's (heading, text), or ('', '')."""
    for idx, block in enumerate(blocks):
        if pattern.search(block.heading):
            chunk = [block]
            j = idx + 1
            while j < len(blocks) and blocks[j].heading == block.heading:
                chunk.append(blocks[j])
                j += 1
            text = "\n".join(b.text for b in chunk if b.text).strip()
            return block.heading, text
    return "", ""


def _key_points(blocks: list[Block], lesson: dict) -> str:
    _heading, text = _section_text(
        blocks, re.compile(r"quick revision|summary|key points|revision notes|in short|remember", re.I)
    )
    if text:
        if text.count("\n- ") >= 2:
            lines = [line for line in text.split("\n") if line.strip()]
            return "\n".join(lines[:5])
        return _trim(text, 420)
    objectives = [str(o).strip() for o in (lesson.get("learning_objectives") or []) if str(o).strip()]
    if objectives:
        return "\n".join(f"- {_trim(obj, 140)}" for obj in objectives[:4])
    return ""


def _example(blocks: list[Block], terms: list[str]) -> tuple[str, str]:
    """Return (label, text) for one relevant worked example or formula."""
    term_set = set(terms)
    best: Optional[tuple[float, int, Block]] = None
    for block in blocks:
        if block.kind != "code" or not block.text.strip():
            continue
        f_terms = {t for t in term_set if t in set(_stems(block.text))}
        h_terms = {t for t in term_set if t in set(_stems(block.heading))}
        generic = bool(re.search(r"format|formula|worked|example", block.heading, re.I))
        if not f_terms and not h_terms and not generic:
            continue
        score = 2.0 * len(h_terms) + 1.0 * len(f_terms)
        if re.search(r"format|formula|worked|example|equation|ratio|method", block.heading, re.I):
            score += 2.0
        if best is None or score > best[0]:
            best = (score, block.order, block)
    if best is None:
        return "", ""
    block = best[2]
    text = _trim_code(block.text, max_lines=10, max_chars=560)
    heading = block.heading.lower()
    if re.search(r"format", heading):
        label = "Format"
    elif re.search(r"formula|equation|ratio|method|elasticity", heading) or (
        "=" in text and "print(" not in text and "\n    " not in text
    ):
        label = "Formula"
    else:
        label = "Example"
    return label, text


def _answer_for_lesson(lesson: dict, terms: list[str]) -> LocalAnswer:
    blocks = parse_blocks(lesson.get("content_markdown") or lesson.get("content") or "")
    title = str(lesson.get("title") or "Lesson")
    definitions = _definition_blocks(blocks, terms, title, max_defs=3 if len(terms) >= 3 else 2)
    key_points = _key_points(blocks, lesson)
    example_label, example_text = _example(blocks, terms)

    course_title = str(lesson.get("course_title") or "")
    module_title = str(lesson.get("module_title") or "")
    course_slug = str(lesson.get("course_slug") or "")
    lesson_slug = str(lesson.get("lesson_slug") or lesson.get("slug") or "")

    lines: list[str] = [f"**{title}**"]
    context = " · ".join(part for part in (course_title, module_title) if part)
    if context:
        lines.append(context)

    if len(definitions) > 2:
        definition_text = " ".join(_trim(d.text, 300) for d in definitions).strip()
    else:
        definition_text = " ".join(d.text for d in definitions).strip()
    if definition_text:
        lines += ["", "**Definition**", _trim(definition_text, 520 if len(definitions) <= 2 else 950)]
    if key_points:
        lines += ["", "**Key points**", key_points]
    if example_text:
        lines += ["", f"**{example_label}**", example_text]

    links: list[str] = []
    link_slug = lesson.get("link_lesson_slug") or lesson_slug
    link_title = lesson.get("link_lesson_title") or title
    if course_slug and link_slug:
        links.append(f"[Lesson: {link_title}](/courses/{course_slug}/learn?lesson={link_slug})")
    for extra in lesson.get("extra_lessons") or []:
        extra_slug = extra.get("slug")
        extra_course = extra.get("course_slug") or course_slug
        if extra_slug and extra_course:
            links.append(f"[Lesson: {extra.get('title')}](/courses/{extra_course}/learn?lesson={extra_slug})")
    exercises = lesson.get("exercises") or lesson.get("module_exercises") or []
    shown_exercises = list(exercises[:2])
    for exercise in (lesson.get("extra_exercises") or []):
        if len(shown_exercises) >= 3:
            break
        if exercise not in shown_exercises:
            shown_exercises.append(exercise)
    for exercise in shown_exercises:
        ex_id = exercise.get("id")
        ex_title = str(exercise.get("title") or "Practice exercise")
        if ex_id:
            links.append(f"[Practice: {ex_title}](/practice/{ex_id})")
    if not exercises and course_slug:
        links.append(f"[Practice questions for {course_title}](/practice?course={course_slug})")
    if links:
        lines += ["", "**Read and practise**"] + links

    return LocalAnswer(
        text="\n".join(lines).strip(),
        matched=True,
        source="lesson",
        title=title,
        course_slug=course_slug,
        lesson_slug=lesson_slug,
    )


# ── Answer pieces for revision sheets ───────────────────────────

def _answer_for_sheet(sheet: dict, terms: list[str]) -> LocalAnswer:
    term_set = set(terms)
    title = str(sheet.get("title") or "Revision sheet")
    course_title = str(sheet.get("course_title") or "")
    module_title = str(sheet.get("module_title") or "")
    course_slug = str(sheet.get("course_slug") or "")

    # One block that shows the format or formula for the question.
    format_text = ""
    best_item_score = -1.0
    key_items: list[str] = []
    fill_items: list[str] = []
    fallback_points: list[str] = []
    used_sections: set[str] = set()
    for section in sheet.get("sections") or []:
        heading = str(section.get("heading", ""))
        for item in section.get("items", []):
            raw = str(item.get("text", "")).strip()
            if not raw:
                continue
            kind = str(item.get("kind", "point"))
            hits = sum(1 for t in term_set if t in set(_stems(raw)) or t in set(_stems(heading)))
            is_format = kind == "formula" or bool(re.match(r"^[A-Z][A-Z /()]{3,}\n", raw + "\n")) or "\n" in raw
            if not is_format:
                fallback_points.append(raw)
            if hits and is_format:
                score = hits * 2.0 + (1.0 if kind == "formula" else 0.0) + (1.0 if re.search(r"format", heading, re.I) else 0.0)
                if score > best_item_score:
                    best_item_score = score
                    format_text = raw
                    used_sections.add(heading)
            elif hits and not is_format and len(key_items) < 4:
                key_items.append(raw)
                used_sections.add(heading)
    # Add marking or common-error points from the same sections, not more formats.
    for section in sheet.get("sections") or []:
        heading = str(section.get("heading", ""))
        if heading not in used_sections:
            continue
        for item in section.get("items", []):
            raw = str(item.get("text", "")).strip()
            kind = str(item.get("kind", "point"))
            if not raw or kind == "formula" or "\n" in raw or raw in key_items:
                continue
            if re.match(r"^(Marking|Common errors|Letter|Format)\b", raw):
                fill_items.append(raw)
    key_items = (key_items + fill_items)[:4]
    if not key_items:
        key_items = [p for p in fallback_points if "\n" not in p][:4]

    lines: list[str] = [f"**{title}**"]
    context = " · ".join(part for part in (course_title, module_title) if part)
    if context:
        lines.append(context)
    if format_text:
        lines += ["", "**Format**", _trim_code(format_text, max_lines=10, max_chars=380)]
    if key_items:
        lines += ["", "**Key points**"]
        lines += [f"- {_trim(_clean(item), 240)}" for item in key_items[:4]]
    links: list[str] = []
    module_lessons = sheet.get("module_lessons") or []
    if course_slug and module_lessons:
        first = module_lessons[0]
        links.append(f"[Chapter: {first.get('title')}](/courses/{course_slug}/learn?lesson={first.get('slug')})")
    module_exercises = sheet.get("module_exercises") or []
    for exercise in module_exercises[:2]:
        links.append(f"[Practice: {exercise.get('title')}](/practice/{exercise.get('id')})")
    if not module_exercises and course_slug:
        links.append(f"[Practice questions for {course_title}](/practice?course={course_slug})")
    links.append("[Revision sheets](/revision)")
    lines += ["", "**Read and practise**"] + links

    return LocalAnswer(
        text="\n".join(lines).strip(),
        matched=True,
        source="revision",
        title=title,
        course_slug=course_slug,
    )


# ── Public API ──────────────────────────────────────────────────

def closest_lesson(lessons: list[dict], terms: list[str]) -> Optional[dict]:
    """Return the lesson with the highest partial match, if any term matches."""
    best_lesson: Optional[dict] = None
    best_hits = 0
    best_score = -1.0
    term_set = set(terms)
    for lesson in lessons:
        body = " ".join(
            [
                str(lesson.get("description") or ""),
                " ".join(str(o) for o in (lesson.get("learning_objectives") or [])),
                str(lesson.get("content_markdown") or lesson.get("content") or ""),
            ]
        )
        tokens = set(_stems(body)) | set(_stems(str(lesson.get("title") or ""))) | set(
            _stems(str(lesson.get("module_title") or ""))
        )
        hits = len(term_set & tokens)
        if hits == 0:
            continue
        score, _coverage, _matched = _score_text(
            terms,
            title=str(lesson.get("title") or ""),
            heading=str(lesson.get("module_title") or ""),
            body=body,
        )
        if hits > best_hits or (hits == best_hits and score > best_score):
            best_hits = hits
            best_score = score
            best_lesson = lesson
    return best_lesson


def _topic_eligible(lesson: dict, terms: list[str]) -> bool:
    """A curated topic guide only applies when all its required word groups appear."""
    groups = lesson.get("requires") or []
    if not groups:
        return True
    term_set = set(terms)
    return all(any(required in term_set for required in group) for group in groups)


def answer_from_notes(question: str, lessons: list[dict], sheets: list[dict] | None = None) -> LocalAnswer:
    """Answer a student question from the course notes, without a network call."""
    sheets = sheets or []
    raw_lower = (question or "").strip().lower()
    raw_words = re.findall(r"[a-z]+", raw_lower)
    terms = question_terms(question)

    is_greeting = bool(raw_words) and len(raw_words) <= 3 and raw_words[0] in GREETINGS
    if not terms or is_greeting:
        if is_greeting or not raw_words:
            return LocalAnswer(
                text=(
                    "Hello! I am the DSir tutor. No AI key is set, so I answer from your course notes.\n\n"
                    "Ask about a topic from your chapters, for example:\n"
                    "- What is a trial balance?\n"
                    "- Explain the accounting equation\n"
                    "- What is price elasticity of demand?\n"
                    "- What is a loop in Python?"
                ),
                matched=False,
            )
        return LocalAnswer(text=EMPTY_MATCH_INTRO, matched=False)

    best_lesson: Optional[dict] = None
    best_lesson_score = -1.0
    best_lesson_cov = 0.0
    for lesson in lessons:
        if not _topic_eligible(lesson, terms):
            continue
        body = " ".join(
            [
                str(lesson.get("description") or ""),
                " ".join(str(o) for o in (lesson.get("learning_objectives") or [])),
                " ".join(str(t) for t in (lesson.get("tags") or [])),
                str(lesson.get("content_markdown") or lesson.get("content") or ""),
            ]
        )
        score, coverage, _matched = _score_text(
            terms,
            title=str(lesson.get("title") or ""),
            heading=str(lesson.get("module_title") or ""),
            body=body,
        )
        # A question that names the whole chapter (for example "bank
        # reconciliation statement") belongs to that chapter's first lesson.
        module_title = str(lesson.get("module_title") or "")
        if (
            module_title
            and terms
            and set(terms) <= set(_stems(module_title))
            and lesson.get("lesson_order") in (0, 1)
        ):
            score += 10.0
        if score > best_lesson_score:
            best_lesson_score = score
            best_lesson_cov = coverage
            best_lesson = lesson

    best_sheet: Optional[dict] = None
    best_sheet_score = -1.0
    best_sheet_cov = 0.0
    for sheet in sheets:
        score, coverage, _matched = _score_sheet(terms, sheet)
        if score > best_sheet_score:
            best_sheet_score = score
            best_sheet_cov = coverage
            best_sheet = sheet

    # A one-word question only needs one real match. A multi-word question
    # must match most of its words, otherwise a single shared word ("market"
    # in "money market") would produce a confident but wrong chapter.
    min_coverage = 0.5 if len(terms) <= 1 else 0.6
    lesson_ok = best_lesson is not None and best_lesson_score >= 8.0 and best_lesson_cov >= min_coverage
    sheet_ok = best_sheet is not None and best_sheet_score >= 8.0 and best_sheet_cov >= min_coverage

    # A lesson answer with a strong title or phrase match is preferred (it has
    # a definition, key points and exercises). A revision sheet wins when no
    # lesson matches strongly and the sheet has a matching format block.
    lesson_strong = lesson_ok and best_lesson_score >= 32.0
    compare_intent = any(word in COMPARE_WORDS for word in raw_words) or " vs " in raw_lower
    if (
        compare_intent
        and lesson_ok
        and best_lesson is not None
        and best_sheet is not None
        and best_lesson_cov >= 0.75
        and best_lesson_score >= best_sheet_score * 0.60
    ):
        answer = _answer_for_lesson(best_lesson, terms)
        answer.score = best_lesson_score
        return answer
    if sheet_ok and not lesson_strong and (not lesson_ok or best_sheet_score >= best_lesson_score * 1.05):
        answer = _answer_for_sheet(best_sheet, terms)  # type: ignore[arg-type]
        answer.score = best_sheet_score
        return answer
    if lesson_ok and best_lesson is not None:
        answer = _answer_for_lesson(best_lesson, terms)
        answer.score = best_lesson_score
        return answer

    # Nothing close: point to the closest chapter instead of inventing content.
    # Name a chapter only when the question shares enough real terms with it.
    close = closest_lesson(lessons, terms)
    close_hits = 0
    if close:
        close_text = " ".join(
            [
                str(close.get("title") or ""),
                str(close.get("module_title") or ""),
                str(close.get("content_markdown") or close.get("content") or ""),
            ]
        )
        close_hits = len(set(terms) & set(_stems(close_text)))
    enough = (
        close_hits >= min(2, len(terms))
        and close_hits / len(terms) >= (0.5 if len(terms) <= 1 else 0.6)
        and (len(terms) > 1 or len(terms[0]) >= 6)
    )
    lines = [EMPTY_MATCH_INTRO]
    if close and enough and close.get("course_slug") and (close.get("lesson_slug") or close.get("slug")):
        slug = close.get("lesson_slug") or close.get("slug")
        lines += [
            "",
            f"The closest chapter is **{close.get('title')}** ({close.get('course_title') or 'your course'}).",
            f"[Open the chapter](/courses/{close.get('course_slug')}/learn?lesson={slug})",
        ]
    else:
        lines += [
            "",
            "Ask about a chapter from your courses, for example: \"What is a trial balance?\"",
            "[Browse your courses](/courses)",
        ]
    return LocalAnswer(
        text="\n".join(lines),
        matched=False,
        title=str(close.get("title")) if close else "",
        course_slug=str(close.get("course_slug") or "") if close else "",
        lesson_slug=str(close.get("lesson_slug") or close.get("slug") or "") if close else "",
    )
