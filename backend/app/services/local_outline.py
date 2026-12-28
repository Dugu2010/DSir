"""Local, rules-based course outline builder for Admin AI Import.

Used when no AI provider key is set. It reads the extracted document text,
finds the outline from headings (markdown ``#``, "Chapter N" / "Unit N",
numbered "1." / "1.1" prefixes, short Title Case or ALL CAPS lines), groups
it into modules and lessons, and fills each lesson from the matching part of
the source text. It never calls an external service and never adds facts,
examples or numbers that are not in the document.

The builder is pure (no database, no network) so it can be unit tested.
"""
from __future__ import annotations

import math
import re
import time
from collections import Counter

MAX_MODULES = 14
MAX_LESSONS_PER_MODULE = 8
MAX_LESSON_WORDS = 1200
MAX_ANALYSIS_CHARS = 300_000
MAX_KEY_POINTS = 4
LESSON_WORDS_TARGET = 350
LESSON_SOFT_SPLIT_WORDS = 520

# ── Small helpers ────────────────────────────────────────────────

_SMALL_WORDS = {
    "a", "an", "and", "as", "at", "but", "by", "for", "from", "in", "into", "nor",
    "of", "on", "onto", "or", "over", "per", "the", "to", "up", "via", "vs", "with",
    "within", "without",
}

_ACRONYMS = {"cbse", "icse", "ncert", "sql", "api", "url", "usb", "led", "ram", "rom", "cpu", "gst", "atm", "ph"}

_STOPWORDS = {
    "the", "and", "for", "are", "but", "not", "you", "all", "any", "can", "had", "her",
    "was", "one", "our", "out", "own", "she", "him", "his", "they", "them", "their",
    "what", "when", "where", "which", "who", "whom", "why", "how", "this", "that",
    "these", "those", "with", "without", "from", "into", "onto", "about", "above",
    "below", "over", "under", "again", "then", "than", "too", "very", "just", "only",
    "each", "both", "few", "more", "most", "other", "some", "such", "also", "will",
    "would", "should", "could", "might", "must", "shall", "may", "been", "being",
    "have", "has", "had", "does", "did", "doing", "there", "here", "its", "it's",
    "used", "using", "use", "called", "known", "made", "make", "like", "many", "much",
    "chapter", "unit", "part", "section", "lesson", "figure", "table", "example",
    "shown", "given", "following", "first", "second", "third", "another", "between",
}

_BULLET_RE = re.compile(r"^([-*•▪◦●·‣–—])\s+(.*)$")
_NUM_RE = re.compile(r"^(\d{1,2}(?:\.\d{1,2}){0,3})\.?\s+(\S.*)$")
_CHAPTER_RE = re.compile(r"^(chapter|unit|part|module|book)\s+([0-9]+|[ivxlcdm]+)\b(.*)$", re.I)
_LESSON_RE = re.compile(r"^(lesson|section|topic)\s+([0-9]+|[ivxlcdm]+)\b(.*)$", re.I)
_MD_HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*$")
_PAGE_NUMBER_RE = re.compile(r"^\d{1,4}$")


def _clean_inline(s: str) -> str:
    s = (s or "").replace("\u00ad", "").replace("\u00a0", " ").replace("\u200b", "")
    s = "".join(ch for ch in s if ch == "\t" or ord(ch) >= 32)
    return re.sub(r"\s+", " ", s).strip()


def _words(s: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9][A-Za-z0-9'’-]*", s or "")


def _word_count(s: str) -> int:
    return len(_words(s))


def _normalize_title(s: str) -> str:
    """Tidy a heading: strip trailing punctuation, title-case ALL CAPS."""
    s = _clean_inline(s).strip(" \t-–—:;,")
    if not s:
        return s
    letters = [c for c in s if c.isalpha()]
    if letters and all(c.isupper() for c in letters) and len(letters) >= 4:
        words = s.split()
        out = []
        for i, w in enumerate(words):
            core = w.strip(".,:;!?()\"'")
            low = core.lower()
            if not core:
                out.append(w)
            elif low in _ACRONYMS:
                out.append(core.upper() + w[len(core):])
            elif i > 0 and low in _SMALL_WORDS:
                out.append(w.lower())
            elif len(core) <= 5 and core.isupper() and low not in _ACRONYMS and not any(c in "AEIOUY" for c in core.upper()):
                # Vowel-less short tokens are acronyms (PDF, HTML, DNA): keep them.
                out.append(w)
            else:
                out.append(w[0].upper() + w[1:].lower() if w.isalpha() else w)
        s = " ".join(out)
    # "Chapter 5 : Depreciation" / "Unit 3:Data" tidy-up.
    s = re.sub(r"\s+([:;,.])", r"\1", s)
    s = re.sub(r":(?=\S)", ": ", s)
    return s.strip()


def _slugify(s: str, fallback: str) -> str:
    s = (s or "").lower()
    s = (s.replace("&", " and ").replace("’", "").replace("'", ""))
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    s = re.sub(r"-{2,}", "-", s)[:60].strip("-")
    return s or fallback


def _ends_sentence(line: str) -> bool:
    t = (line or "").rstrip()
    if not t:
        return False
    t = t.rstrip("\"'”’)]")
    return t.endswith((".", "!", "?", ":", ";"))


def _is_title_case(s: str) -> bool:
    words = s.split()
    if not words:
        return False
    significant = [w for w in words if w.strip(".,:;!?()\"'“”’").lower() not in _SMALL_WORDS]
    if not significant:
        return False
    capped = 0
    for w in significant:
        if w[0].isupper() or w[0].isdigit():
            capped += 1
    return capped / len(significant) >= 0.75 and capped >= 1


def _short_case_heading(s: str) -> str | None:
    """Return a tidied title when the line looks like a Title Case / ALL CAPS heading."""
    raw = s.strip()
    if not raw or len(raw) > 74:
        return None
    if raw[0] in "-*•▪◦●·‣–—>#<|([" or raw[0].isdigit():
        return None
    if "|" in raw or "\t" in raw or "  " in raw:
        return None
    # Allow a trailing question mark ("What Is Light?") for Title Case headings.
    probe = raw[:-1].strip() if raw.endswith("?") else raw
    if probe.endswith((".", ",", ";", ":", "!")):
        return None
    words = probe.split()
    if not (1 <= len(words) <= 9):
        return None
    letters = [c for c in probe if c.isalpha()]
    if len(letters) < 3:
        return None
    if not raw[0].isupper():
        return None
    last = words[-1].strip(".,:;!?()\"'").lower()
    if last in _SMALL_WORDS:
        return None
    if all(c.isupper() for c in letters):  # ALL CAPS
        title = _normalize_title(probe)
        return title or None
    if _is_title_case(probe):
        return _normalize_title(probe)
    return None


def _detect_heading(line: str) -> tuple[int | None, str, str] | None:
    """Detect a heading from the line alone.

    Returns ``(level, title)``. ``level`` is an int for explicit headings
    (markdown, "Chapter N"/"Unit N", numbered prefixes) and ``None`` for
    ambiguous Title Case / ALL CAPS lines whose level is decided later from
    the surrounding outline.
    """
    s = line.strip()
    if not s or len(s) > 120:
        return None
    if "|" in s or "\t" in s:
        return None

    m = _MD_HEADING_RE.match(s)
    if m:
        title = _clean_inline(m.group(2))
        if title and len(title) <= 110 and not title.endswith((".", ";", ",")):
            return len(m.group(1)), _normalize_title(title), "md"
        return None

    for regex, base in ((_CHAPTER_RE, 1), (_LESSON_RE, 2)):
        m = regex.match(s)
        if not m:
            continue
        label, num, rest = m.group(1), m.group(2), m.group(3) or ""
        if len(s) > 96:
            return None
        if rest and not rest[0].isspace() and rest[0] not in ":.-–—":
            continue
        tail = rest.strip(" :.-–—")
        if tail:
            first = tail.split()[0]
            if first and first[0].islower():
                return None  # "Chapter 1 explains ..." is prose, not a heading
        if tail and tail.endswith((".", ",", ";", "?")):
            return None
        if len(tail.split()) > 12:
            return None
        base_title = f"{label.capitalize()} {num}"
        title = f"{base_title}: {tail}" if tail else base_title
        return base, _normalize_title(title), "chapter"

    m = _NUM_RE.match(s)
    if m:
        num, rest = m.group(1), m.group(2).strip()
        if len(s) <= 82 and not rest.endswith((".", ",", ";", ":", "?", "!")):
            wc = len(rest.split())
            if 1 <= wc <= 11:
                # Avoid "1. add the two numbers together": require a heading-like start.
                if _is_title_case(rest) or wc <= 5:
                    title = f"{num}. {rest}" if "." not in num else f"{num} {rest}"
                    return num.count(".") + 1, _normalize_title(title), "numbered"
        return None

    if _BULLET_RE.match(s):
        return None

    title = _short_case_heading(s)
    if title:
        return None, title, "case"
    return None


# ── Text → lines with headings ───────────────────────────────────

def _scan_lines(text: str) -> tuple[list[str], list[dict]]:
    """Split text into lines and return heading records in order."""
    lines = text.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    headings: list[dict] = []
    for i, raw in enumerate(lines):
        s = raw.strip()
        if not s:
            continue
        found = _detect_heading(s)
        if not found:
            continue
        level, title, kind = found
        if level is None:
            # Ambiguous headings need context: start of a block, or after a
            # line that ends a sentence / is another heading / is blank.
            j = i - 1
            prev = lines[j].strip() if j >= 0 else ""
            prev_is_heading = bool(headings) and headings[-1]["idx"] == j
            if prev and not prev_is_heading and not _ends_sentence(prev):
                continue
            # Need some content after (not just trailing blanks at doc end).
            if not any(l.strip() for l in lines[i + 1:i + 4]) and not any(
                l.strip() for l in lines[i + 1:]
            ):
                continue
        headings.append({"idx": i, "level": level, "title": title, "kind": kind})
    return lines, headings


def _resolve_headings(headings: list[dict], lines: list[str]) -> tuple[str | None, list[dict]]:
    """Pick the course title heading and resolve every heading's level.

    Returns ``(doc_title, resolved_headings)`` where each heading has an int
    ``resolved`` level and ``title``.
    """
    if not headings:
        return None, []
    first = headings[0]
    second = headings[1] if len(headings) > 1 else None
    body_before = any(l.strip() for l in lines[: first["idx"]])
    doc_title = None
    rest = headings
    if not body_before and first.get("kind") in ("md", "case"):
        if second is None:
            # A single title-like heading: the rest of the document has no outline.
            doc_title = first["title"]
            rest = []
        elif first["level"] is None and second["level"] is not None:
            doc_title = first["title"]
            rest = headings[1:]
        elif (
            first["level"] is not None
            and second["level"] is not None
            and second["level"] > first["level"]
        ):
            doc_title = first["title"]
            rest = headings[1:]
        if doc_title is not None:
            lines[first["idx"]] = ""  # the title line is not part of any lesson body

    explicit = [h["level"] for h in rest if h["level"] is not None]
    module_level = min(explicit) if explicit else None
    resolved = []
    for h in rest:
        level = h["level"]
        if level is None:
            level = (module_level + 1) if module_level is not None else 0
        elif module_level is not None and level == module_level:
            level = module_level
        resolved.append({"idx": h["idx"], "level": level, "title": h["title"], "kind": h.get("kind", "")})
    return doc_title, resolved


# ── Paragraph / markdown helpers ────────────────────────────────

def _split_sentences(text: str) -> list[str]:
    text = _clean_inline(text)
    if not text:
        return []
    parts = re.split(r"(?<=[.!?])\s+(?=[A-Z0-9\"'“”(₹])", text)
    return [p.strip() for p in parts if p.strip()]


def _is_noise_line(s: str) -> bool:
    if _PAGE_NUMBER_RE.match(s):
        return True
    if re.fullmatch(r"[\W_]+", s):
        return True
    return False


def _md_section(
    lines: list[str],
    lo: int,
    hi: int,
    sub_headings: dict[int, str],
    skip: set[int] | None = None,
) -> tuple[str, str]:
    """Build markdown for lines[lo:hi] and return (markdown, plain_text).

    ``sub_headings`` maps a line index to a deeper heading title inside the
    section; these become ``###`` headings in the markdown. Lines whose index
    is in ``skip`` (the lesson's own heading) are left out of the body.
    """
    blocks: list[str] = []
    plain_parts: list[str] = []
    para: list[str] = []
    bullet: list[str] | None = None

    def flush_para() -> None:
        nonlocal para
        if not para:
            return
        text = _clean_inline(_join_wrapped(para))
        para = []
        if not text:
            return
        plain_parts.append(text)
        if _word_count(text) > 70:
            # Break very long paragraphs at sentence boundaries for readability.
            chunks: list[str] = []
            cur: list[str] = []
            cur_words = 0
            for sent in _split_sentences(text):
                w = _word_count(sent)
                if cur and cur_words + w > 60:
                    chunks.append(" ".join(cur))
                    cur, cur_words = [], 0
                cur.append(sent)
                cur_words += w
            if cur:
                chunks.append(" ".join(cur))
            blocks.extend(chunks)
        else:
            blocks.append(text)

    def flush_bullet() -> None:
        nonlocal bullet
        if bullet is not None:
            text = _clean_inline(_join_wrapped(bullet))
            if text:
                blocks.append(f"- {text}")
                plain_parts.append(text)
            bullet = None

    for idx in range(lo, hi):
        raw = lines[idx]
        s = raw.strip()
        if skip and idx in skip:
            continue
        if idx in sub_headings:
            flush_para()
            flush_bullet()
            blocks.append(f"### {sub_headings[idx]}")
            continue
        if not s:
            flush_para()
            flush_bullet()
            continue
        if _is_noise_line(s):
            flush_para()
            flush_bullet()
            continue
        bm = _BULLET_RE.match(s)
        if bm:
            flush_para()
            flush_bullet()
            bullet = [bm.group(2)]
            continue
        if bullet is not None:
            # A wrapped continuation of the bullet, or a new paragraph after it?
            prev_b = bullet[-1].rstrip()
            if _ends_sentence(prev_b) or s[:1].isupper() or len(bullet) >= 2:
                flush_bullet()
                para.append(s)
            else:
                bullet.append(s)
            continue
        para.append(s)
    flush_para()
    flush_bullet()
    markdown = "\n\n".join(blocks).strip()
    return markdown, "\n".join(plain_parts)


def _join_wrapped(lines: list[str]) -> str:
    """Join hard-wrapped lines; repair words hyphenated across a line break."""
    out = ""
    for raw in lines:
        s = raw.strip()
        if not s:
            continue
        if not out:
            out = s
            continue
        if out.endswith("-") and not out.endswith(" -") and s[:1].islower():
            out = out[:-1] + s
        else:
            out = out + " " + s
    return out


# ── Chunking ─────────────────────────────────────────────────────

def _paragraph_groups(lines: list[str], lo: int, hi: int, sub_headings: dict[int, str]) -> list[tuple[int, int]]:
    """Split a line range into groups at blank lines and sub-headings."""
    groups: list[tuple[int, int]] = []
    start = lo
    for idx in range(lo, hi):
        if idx in sub_headings or not lines[idx].strip():
            if idx > start and any(lines[k].strip() for k in range(start, idx)):
                groups.append((start, idx))
            start = idx + 1 if not lines[idx].strip() else idx
    if hi > start and any(lines[k].strip() for k in range(start, hi)):
        groups.append((start, hi))
    # Drop empty slices.
    return [(a, b) for a, b in groups if any(lines[k].strip() for k in range(a, b))]


def _slice_words(lines: list[str], lo: int, hi: int) -> int:
    return sum(_word_count(lines[k]) for k in range(lo, hi))


def _chunk_range(
    lines: list[str],
    lo: int,
    hi: int,
    sub_headings: dict[int, str],
    target_words: int,
    max_parts: int,
) -> list[tuple[int, int]]:
    """Split lines[lo:hi] into at most ``max_parts`` ranges of ~target_words."""
    groups = _paragraph_groups(lines, lo, hi, sub_headings)
    if not groups:
        return [(lo, hi)]
    total = _slice_words(lines, lo, hi)
    n_parts = max(1, min(max_parts, math.ceil(total / max(1, target_words))))
    if n_parts == 1:
        return [(lo, hi)]
    per = total / n_parts
    parts: list[tuple[int, int]] = []
    cur_start: int | None = None
    cur_words = 0
    for (a, b) in groups:
        w = _slice_words(lines, a, b)
        if cur_start is None:
            cur_start, cur_words = a, 0
        if cur_words > 0 and (cur_words + w > per * 1.25) and len(parts) < n_parts - 1:
            parts.append((cur_start, a))
            cur_start, cur_words = a, 0
        cur_words += w
    if cur_start is not None:
        parts.append((cur_start, hi))
    # Make sure parts cover the full range and are ordered.
    fixed: list[tuple[int, int]] = []
    prev_end = lo
    for (a, b) in parts:
        a = min(a, prev_end)
        if a > prev_end and any(lines[k].strip() for k in range(prev_end, a)):
            fixed.append((prev_end, a))
        if b > a:
            fixed.append((a, b))
        prev_end = max(prev_end, b)
    if prev_end < hi and any(lines[k].strip() for k in range(prev_end, hi)):
        fixed.append((prev_end, hi))
    return fixed or [(lo, hi)]


# ── Key points ──────────────────────────────────────────────────

def _keywords_for(text: str, limit: int = 12) -> set[str]:
    words = re.findall(r"[a-z]{4,}", (text or "").lower())
    counts = Counter(w for w in words if w not in _STOPWORDS)
    return {w for w, _ in counts.most_common(limit)}


def _key_points(plain_text: str, lesson_words: set[str]) -> list[str]:
    """Pick up to four real sentences from the section, most relevant first.

    Sentences are split per paragraph / bullet, so a bullet that has no full
    stop at the end never runs into the next bullet.
    """
    sentences: list[str] = []
    for chunk in (plain_text or "").split("\n"):
        sentences.extend(_split_sentences(chunk))
    seen: set[str] = set()
    scored: list[tuple[int, int, str]] = []
    for pos, sent in enumerate(sentences):
        s = _clean_inline(sent)
        if s in seen:
            continue
        n = len(s)
        if n < 45 or n > 230:
            continue
        wc = _word_count(s)
        if wc < 7 or wc > 36:
            continue
        if not re.search(r"[A-Za-z]{3,}", s):
            continue
        if s.endswith("?"):
            continue
        if re.match(r"(?i)^(figure|fig\.|table|source|note:|see )\b", s):
            continue
        seen.add(s)
        words = set(re.findall(r"[a-z]{4,}", s.lower()))
        score = sum(2 for w in words if w in lesson_words)
        if re.search(r"\d", s):
            score += 1  # Definitions with a quantity are usually worth remembering.
        if score <= 0:
            score = 1
        scored.append((score, pos, s))
    top = sorted(scored, key=lambda x: (-x[0], x[1]))[:MAX_KEY_POINTS]
    top.sort(key=lambda x: x[1])
    return [s for _, _, s in top]


def _truncate_words(text: str, max_words: int) -> str:
    words = text.split()
    if len(words) <= max_words:
        return text
    return " ".join(words[:max_words]).rstrip(",;:") + " …"


# ── Plan building ───────────────────────────────────────────────

def _first_sentence(plain: str, max_len: int = 180) -> str:
    for sent in _split_sentences(plain):
        s = sent.strip()
        if len(s) < 20:
            continue
        if len(s) > max_len:
            s = s[: max_len - 1].rsplit(" ", 1)[0] + "…"
        return s
    return ""


def _short_title(title: str) -> str:
    """Drop a leading 'Chapter 5:' / 'Unit 3 -' / '5.1' marker from a module title."""
    t = re.sub(r"(?i)^(chapter|unit|part|module|book)\s+([0-9]+|[ivxlcdm]+)\s*[:.\-–—]?\s*", "", title).strip()
    t = re.sub(r"^\d+(?:\.\d+)*\.?\s+", "", t).strip()
    return t or title


def _assemble_section(
    lines: list[str],
    lo: int,
    hi: int,
    sub_headings: dict[int, str],
    title: str,
    slug: str,
    skill_tags: list[str],
    difficulty: str,
    skip: set[int] | None = None,
) -> dict:
    md, plain = _md_section(lines, lo, hi, sub_headings, skip)
    md = _truncate_words(md, MAX_LESSON_WORDS)
    kw = _keywords_for(plain)
    points = _key_points(plain, kw)
    if points:
        md = md + "\n\n## Key points\n\n" + "\n".join(f"- {p}" for p in points)
    return {
        "title": title,
        "slug": slug,
        "description": _first_sentence(plain, 140),
        "difficulty": difficulty,
        "estimated_duration_minutes": 30,
        "skill_tags": skill_tags,
        "content_markdown": md.strip(),
        "_words": _word_count(plain),
    }


def _unique_slug(base: str, used: set[str]) -> str:
    slug = base
    n = 2
    while slug in used:
        slug = f"{base}-{n}"
        n += 1
    used.add(slug)
    return slug


def _plan_lessons(
    lines: list[str],
    lo: int,
    hi: int,
    heading_map: dict[int, dict],
    module_title: str,
    skill_tags: list[str],
    difficulty: str,
) -> list[dict]:
    """Build 1..MAX_LESSONS_PER_MODULE lessons from lines[lo:hi]."""
    all_heads = sorted(i for i in heading_map if lo <= i < hi)
    lesson_starts = [i for i in all_heads if heading_map[i].get("lesson")]
    short = _short_title(module_title)
    part_no = 0

    # Pieces: (title, start, end, sub_headings)
    pieces: list[tuple[str, int, int, dict[int, str]]] = []
    if lesson_starts:
        for n, start in enumerate(lesson_starts):
            end = lesson_starts[n + 1] if n + 1 < len(lesson_starts) else hi
            seg_start = lo if n == 0 else start + 1
            # Text before the first lesson heading stays with the first lesson;
            # deeper (non-lesson) headings become ### sub-headings in the body.
            subs = {i: heading_map[i]["title"] for i in all_heads if seg_start <= i < end and not heading_map[i].get("lesson")}
            pieces.append((heading_map[start]["title"], seg_start, end, subs, start))
    else:
        subs = {i: heading_map[i]["title"] for i in all_heads}
        total = _slice_words(lines, lo, hi)
        n_parts = max(1, min(MAX_LESSONS_PER_MODULE, math.ceil(total / LESSON_WORDS_TARGET)))
        if n_parts == 1:
            pieces.append((short, lo, hi, subs, None))
        else:
            for (x, y) in _chunk_range(lines, lo, hi, subs, LESSON_WORDS_TARGET, n_parts):
                part_no += 1
                local_subs = {i: subs[i] for i in subs if x <= i < y}
                pieces.append((f"{short} — Part {part_no}", x, y, local_subs, None))

    # Split oversized pieces when the module has room for more lessons.
    expanded: list[tuple[str, int, int, dict[int, str], int | None]] = []
    for pi, (title, a, b, subs, skip) in enumerate(pieces):
        words = _slice_words(lines, a, b)
        # Slots left for extra parts of this piece, after keeping one slot for
        # every piece that has not been handled yet.
        budget_left = MAX_LESSONS_PER_MODULE - len(expanded) - len(pieces) + pi
        if words > LESSON_SOFT_SPLIT_WORDS and budget_left > 0:
            n_parts = min(1 + budget_left, math.ceil(words / LESSON_WORDS_TARGET))
            if n_parts > 1:
                for k, (x, y) in enumerate(_chunk_range(lines, a, b, subs, LESSON_WORDS_TARGET, n_parts)):
                    local_subs = {i: subs[i] for i in subs if x <= i < y}
                    part_no += 1
                    expanded.append((f"{title} — Part {part_no}" if k else title, x, y, local_subs, skip))
                continue
        expanded.append((title, a, b, subs, skip))

    lessons = [
        _assemble_section(lines, a, b, subs, title, "", skill_tags, difficulty, {skip} if skip is not None else None)
        for (title, a, b, subs, skip) in expanded
    ]

    # Still too many lessons: merge neighbours into at most 8 groups of similar size.
    if len(lessons) > MAX_LESSONS_PER_MODULE:
        total = sum(max(1, c["_words"]) for c in lessons)
        target = total / MAX_LESSONS_PER_MODULE
        buckets: list[list[dict]] = []
        cur: list[dict] = []
        acc = 0
        for c in lessons:
            w = max(1, c["_words"])
            if cur and acc + w > target * 1.25 and len(buckets) < MAX_LESSONS_PER_MODULE - 1:
                buckets.append(cur)
                cur, acc = [], 0
            cur.append(c)
            acc += w
        if cur:
            buckets.append(cur)
        merged: list[dict] = []
        for b in buckets:
            first = dict(b[0])
            body = first["content_markdown"]
            for other in b[1:]:
                body += f"\n\n### {other['title']}\n\n{other['content_markdown']}"
            first["content_markdown"] = _truncate_words(body, MAX_LESSON_WORDS)
            first["_words"] = sum(c["_words"] for c in b)
            merged.append(first)
        lessons = merged

    used_slugs: set[str] = set()
    out: list[dict] = []
    for c in lessons:
        c = dict(c)
        c.pop("_words", None)
        c["slug"] = _unique_slug(_slugify(c["title"], "lesson"), used_slugs)
        out.append(c)
    return out


def _fallback_plan(text: str) -> tuple[str | None, list[dict]]:
    """No headings found: split by paragraphs and word count."""
    lines = text.split("\n")
    title = None
    # A short first line that is not a sentence works well as the title.
    for i, raw in enumerate(lines):
        s = raw.strip()
        if not s:
            continue
        if len(s) <= 70 and _word_count(s) <= 10 and not s.endswith((".", ",", ";", ":", "?", "!")):
            title = _normalize_title(s)
            lines = lines[i + 1:]
        break
    total_words = sum(_word_count(l) for l in lines)
    return title, lines if title else text.split("\n")


# ── Public API ──────────────────────────────────────────────────

def _top_keywords(text: str, limit: int = 3, min_len: int = 5) -> list[str]:
    counts = Counter(w for w in re.findall(r"[a-z][a-z-]{%d,}" % (min_len - 1), (text or "").lower()) if w not in _STOPWORDS)
    return [w for w, _ in counts.most_common(limit)]


def build_local_structure(raw_text: str, topic_hint: str = "", filename_stem: str = "") -> dict:
    """Build a course outline and lesson bodies from a document, with no AI.

    The result matches the shape of the AI ``generate_structure_preview``
    output, so the same import code can store it, with one addition: every
    lesson carries ``content_markdown`` filled from the source document.
    """
    text = (raw_text or "").replace("\r\n", "\n").replace("\r", "\n")
    if len(text) > MAX_ANALYSIS_CHARS:
        text = text[:MAX_ANALYSIS_CHARS]
        cut = text.rfind("\n")
        if cut > MAX_ANALYSIS_CHARS // 2:
            text = text[:cut]
    lines, raw_headings = _scan_lines(text)
    doc_title, headings = _resolve_headings(raw_headings, lines)
    topic_hint = _clean_inline(topic_hint)[:160]

    modules: list[dict] = []
    title_from_headings = doc_title
    difficulty = "beginner"
    tags_source = ""

    explicit_levels = [h["level"] for h in raw_headings if h["level"] is not None]
    has_explicit = bool(explicit_levels)
    heading_map: dict[int, dict] = {}

    if headings:
        module_level = min(h["level"] for h in headings)
        module_heads = [h for h in headings if h["level"] == module_level]
    else:
        module_level = 0
        module_heads = []

    if not module_heads:
        # No headings at all: paragraph / word-count split.
        doc_title2, body_lines = _fallback_plan(text)
        title_from_headings = doc_title or doc_title2
        body_text = "\n".join(body_lines)
        total_words = sum(_word_count(l) for l in body_lines)
        non_empty = [l for l in body_lines if l.strip()]
        if total_words < 180:
            n_modules = 1
        else:
            n_modules = max(1, min(8, math.ceil(total_words / 650)))
        # Character ranges so every module keeps contiguous paragraphs.
        n_chars = len(body_text)
        per_chars = max(1, math.ceil(n_chars / n_modules))
        module_texts: list[str] = []
        pos = 0
        for _ in range(n_modules):
            end = min(n_chars, pos + per_chars)
            if end < n_chars:
                cut = body_text.rfind("\n\n", pos, end)
                if cut > pos:
                    end = cut
            chunk = body_text[pos:end].strip("\n")
            if chunk.strip():
                module_texts.append(chunk)
            pos = end
        if not module_texts:
            module_texts = [body_text]
        used_mod_slugs: set[str] = set()
        for mi, mtext in enumerate(module_texts):
            mtitle = f"Part {mi + 1}"
            mlines = mtext.split("\n")
            mlo, mhi = 0, len(mlines)
            lessons = _plan_lessons(mlines, mlo, mhi, {}, mtitle, [], difficulty)
            for li, les in enumerate(lessons):
                les["title"] = f"Part {mi + 1}.{li + 1}" if len(lessons) > 1 else mtitle
                les["slug"] = _slugify(les["title"], f"lesson-{li + 1}")
            plain_all = "\n".join(re.sub(r"^###? .*$|^- .*$", "", l["content_markdown"], flags=re.M) for l in lessons)
            modules.append({
                "title": mtitle,
                "slug": _unique_slug(_slugify(mtitle, f"part-{mi + 1}"), used_mod_slugs),
                "description": _first_sentence(plain_all, 160) or f"Part {mi + 1} of the document.",
                "display_order": mi + 1,
                "lessons": lessons,
                "_plain": plain_all,
            })
    else:
        # Build one segment per module-level heading.
        segments: list[dict] = []
        for n, h in enumerate(module_heads):
            end = module_heads[n + 1]["idx"] if n + 1 < len(module_heads) else len(lines)
            segments.append({"title": h["title"], "start": h["idx"] + 1, "end": end})
        # Text before the first module heading: keep it with the first module.
        preface_end = module_heads[0]["idx"]
        if any(l.strip() for l in lines[:preface_end]):
            segments[0]["start"] = 0

        def _under(seg: dict) -> list[dict]:
            return [h for h in headings if seg["start"] <= h["idx"] < seg["end"] and h["level"] > module_level]

        # Cap the module count by merging neighbouring chapters into groups.
        # The later chapter headings become lesson headings inside the group.
        if len(segments) > MAX_MODULES:
            group_size = math.ceil(len(segments) / MAX_MODULES)
            groups: list[list[dict]] = [
                segments[i:i + group_size] for i in range(0, len(segments), group_size)
            ]
            # Rebalance so we never exceed MAX_MODULES.
            while len(groups) > MAX_MODULES:
                groups[-2].extend(groups[-1])
                groups.pop()
            merged_segments: list[dict] = []
            for group in groups:
                first = {"title": group[0]["title"], "start": group[0]["start"], "end": group[-1]["end"]}
                merged_segments.append({"title": first["title"], "start": first["start"], "end": first["end"], "group": group})
            segments = merged_segments

        used_mod_slugs = set()
        for mi, seg in enumerate(segments):
            heading_map = {}
            if "group" in seg:
                # The first chapter's sub-headings stay lessons; every later
                # chapter heading (and its own sub-headings) are folded in.
                group = seg["group"]
                for gi, g in enumerate(group):
                    for h in headings:
                        if h["idx"] >= seg["end"]:
                            continue
                        if gi == 0:
                            if g["start"] <= h["idx"] < g["end"] and h["level"] > module_level:
                                heading_map[h["idx"]] = {"title": h["title"], "lesson": h["level"] == module_level + 1}
                        elif h["idx"] == g["start"] - 1:
                            # A folded chapter title becomes its own lesson so
                            # none of its text is clipped by the lesson size cap.
                            heading_map[h["idx"]] = {"title": h["title"], "lesson": True}
                        elif g["start"] <= h["idx"] < g["end"]:
                            heading_map[h["idx"]] = {"title": h["title"], "lesson": True}
            else:
                for h in _under(seg):
                    heading_map[h["idx"]] = {"title": h["title"], "lesson": h["level"] == module_level + 1}
            # If the module only has deeper headings and no direct lessons,
            # treat the shallowest of its headings as lessons.
            if heading_map and not any(v["lesson"] for v in heading_map.values()):
                deepest = min(h["level"] for h in headings if h["idx"] in heading_map)
                for k, v in heading_map.items():
                    lvl = next(h["level"] for h in headings if h["idx"] == k)
                    v["lesson"] = lvl == deepest
            lessons = [l for l in _plan_lessons(lines, seg["start"], seg["end"], heading_map, seg["title"], [], difficulty) if l["content_markdown"].strip()]
            plain_all = "\n".join(re.sub(r"^###? .*$|^- .*$", "", l["content_markdown"], flags=re.M) for l in lessons)
            modules.append({
                "title": seg["title"],
                "slug": _unique_slug(_slugify(seg["title"], f"module-{mi + 1}"), used_mod_slugs),
                "description": _first_sentence(plain_all, 160) or f"From the heading “{seg['title']}”.",
                "display_order": mi + 1,
                "lessons": lessons,
                "_plain": plain_all,
            })

    # Drop any module that ended up without lessons (e.g. a heading with no body).
    # If that was the very first heading, it is most likely the book title.
    empty_first_title = None
    if modules and not modules[0]["lessons"]:
        if not any(m["lessons"] for m in modules[:1]):
            empty_first_title = modules[0]["title"]
    modules = [m for m in modules if m["lessons"]]
    if len(modules) > MAX_MODULES:
        modules = modules[:MAX_MODULES]
    for i, m in enumerate(modules):
        m["display_order"] = i + 1

    total_lessons = sum(len(m["lessons"]) for m in modules)
    all_plain = "\n".join(m.get("_plain", "") for m in modules)
    first_plain = modules[0].get("_plain", "") if modules else ""
    if title_from_headings:
        title = title_from_headings
    elif empty_first_title:
        title = empty_first_title
    elif topic_hint:
        title = topic_hint
    elif filename_stem:
        title = _normalize_title(re.sub(r"[_-]+", " ", filename_stem).strip().title()) or "Imported course"
    else:
        title = modules[0]["title"] if modules else "Imported course"
    title = _clean_inline(title)[:120] or "Imported course"

    description = _first_sentence(first_plain, 200) or f"Course built from the uploaded document: {title}."
    long_parts = []
    for m in modules[:6]:
        s = m.get("description", "")
        if s and s not in long_parts:
            long_parts.append(s)
    long_description = " ".join(long_parts)[:600] or description

    if topic_hint:
        raw_tags = re.findall(r"[A-Za-z0-9+#-]{2,}", topic_hint.lower())
        skill_tags = []
        for t in raw_tags:
            t = t.strip("-")
            if t and t not in _STOPWORDS and t not in skill_tags and not t.isdigit():
                skill_tags.append(t)
        skill_tags = skill_tags[:3]
    else:
        skill_tags = _top_keywords(title + "\n" + all_plain, 3)
    if not skill_tags:
        skill_tags = _top_keywords(all_plain, 3)

    for m in modules:
        m.pop("_plain", None)
        for les in m["lessons"]:
            les["skill_tags"] = skill_tags
            if not les.get("description"):
                les["description"] = f"From “{m['title']}”."

    return {
        "course": {
            "title": title,
            "slug": _slugify(title, "imported-course"),
            "description": description,
            "long_description": long_description,
            "difficulty": difficulty,
            "estimated_duration_minutes": max(30, 30 * total_lessons),
            "skill_tags": skill_tags,
            "learning_objectives": [],
        },
        "modules": modules,
        "generator": "local",
    }


# ── In-process staging for the previewed source text ────────────

_LOCAL_SOURCES: dict[str, tuple[float, str]] = {}
_LOCAL_SOURCE_TTL = 7200
_LOCAL_SOURCE_MAX_CHARS = 2_000_000
_LOCAL_SOURCES_MAX_ENTRIES = 20


def stage_source(source_id: str, text: str) -> None:
    """Keep the previewed document text in memory for the import step."""
    now = time.time()
    for key in [k for k, (exp, _) in _LOCAL_SOURCES.items() if exp < now]:
        _LOCAL_SOURCES.pop(key, None)
    while len(_LOCAL_SOURCES) >= _LOCAL_SOURCES_MAX_ENTRIES:
        oldest = min(_LOCAL_SOURCES, key=lambda k: _LOCAL_SOURCES[k][0])
        _LOCAL_SOURCES.pop(oldest, None)
    _LOCAL_SOURCES[source_id] = (now + _LOCAL_SOURCE_TTL, text[:_LOCAL_SOURCE_MAX_CHARS])


def get_staged_source(source_id: str) -> str:
    entry = _LOCAL_SOURCES.get(source_id or "")
    if not entry:
        return ""
    expires, text = entry
    if expires < time.time():
        _LOCAL_SOURCES.pop(source_id, None)
        return ""
    return text
