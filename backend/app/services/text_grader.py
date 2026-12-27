"""Deterministic keyword grader for short-answer practice (English and languages).

Language subjects cannot be graded by executing code and should not depend on a
large language model, so their exercises carry an ``answer_spec`` JSON document
listing the key terms a good answer must contain::

    {
        "label": "Your answer",
        "expected": [
            {"label": "alliteration", "accept": ["alliteration"]},
            {"label": "repetition of consonant sounds",
             "accept": ["repetition of consonant", "same consonant sound"]},
        ],
        "model_answer": "Alliteration is the repetition of consonant sounds ...",
        "min_score": 80,
    }

Grading is forgiving and transparent:

* case, punctuation and repeated whitespace are ignored;
* terms may appear in any order, with any extra text around them;
* each expected item lists accepted spellings, and a term matches when any of
  them appears; the last word of a phrase also matches its common suffixes
  (``simile`` matches ``similes``);
* partial credit is awarded: the score is the share of key terms matched;
* the result always lists which terms were matched and which were missed, and
  repeats the model answer for review.

It is pure standard library and never evaluates the learner's submission.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Any

MAX_ANSWER_BYTES = 16 * 1024
DEFAULT_MIN_SCORE = 80
# The last word of a term matches any word that starts with it once it has this
# many letters ("simile" -> "similes", "metaphor" -> "metaphorical").
MIN_PREFIX_LEN = 4

_QUOTES = str.maketrans({
    "\u2019": "'", "\u2018": "'", "\u201c": '"', "\u201d": '"',
    "\u2013": "-", "\u2014": "-", "\u00a0": " ",
})
_NON_WORD = re.compile(r"[^a-z0-9]+")


class InvalidAnswer(ValueError):
    """The submission cannot be graded against the answer specification."""


def normalise(text: str) -> str:
    """Lower-case, unify punctuation and collapse everything to single spaces."""
    text = unicodedata.normalize("NFKC", str(text)).translate(_QUOTES).lower()
    return " ".join(_NON_WORD.sub(" ", text).split())


def _parse_terms(spec: Any) -> list[dict]:
    """Return ``[{label, accept}]`` or raise :class:`InvalidAnswer`."""
    if not isinstance(spec, dict):
        raise InvalidAnswer("This exercise is missing its answer specification.")
    raw = spec.get("expected")
    if not isinstance(raw, list) or not raw:
        raise InvalidAnswer("This exercise is missing its expected key terms.")
    terms: list[dict] = []
    for item in raw:
        if isinstance(item, str):
            label, accept = item.strip(), [item]
        elif isinstance(item, dict):
            accept = item.get("accept") or item.get("keywords") or []
            if isinstance(accept, str):
                accept = [accept]
            label = (item.get("label") or (accept[0] if accept else "") or "").strip()
            if not label:
                raise InvalidAnswer("An expected term has no label.")
        else:
            raise InvalidAnswer("Expected terms must be strings or objects.")
        phrases = [p for p in (normalise(a) for a in accept if isinstance(a, str) and a.strip()) if p]
        if not phrases:
            raise InvalidAnswer(f"The expected term {label!r} has no accepted wording.")
        terms.append({"label": label, "accept": phrases})
    return terms


def validate_spec(spec: Any) -> list[str]:
    """Return a list of human-readable problems; an empty list means valid.

    The seeder calls this so an exercise without expected terms (or with an
    unusable spec) can never be written to the database.
    """
    problems: list[str] = []
    if not isinstance(spec, dict):
        return ["answer_spec must be an object"]
    if spec.get("type") not in (None, "short_answer"):
        problems.append("answer_spec.type must be 'short_answer'")
    try:
        _parse_terms(spec)
    except InvalidAnswer as exc:
        problems.append(str(exc))
    model = spec.get("model_answer")
    if model is not None and (not isinstance(model, str) or not model.strip()):
        problems.append("model_answer must be a non-empty string when present")
    min_score = spec.get("min_score")
    if min_score is not None:
        if not isinstance(min_score, (int, float)) or not 1 <= float(min_score) <= 100:
            problems.append("min_score must be a number between 1 and 100")
    return problems


def _contains(tokens: list[str], phrase_tokens: list[str]) -> bool:
    """True when ``phrase_tokens`` occur in order inside ``tokens``."""
    n = len(phrase_tokens)
    if n == 0 or n > len(tokens):
        return False
    for start in range(len(tokens) - n + 1):
        matched = True
        for offset, wanted in enumerate(phrase_tokens):
            word = tokens[start + offset]
            if offset == n - 1 and len(wanted) >= MIN_PREFIX_LEN:
                if not word.startswith(wanted):
                    matched = False
                    break
            elif word != wanted:
                matched = False
                break
        if matched:
            return True
    return False


def _failure(message: str) -> dict[str, Any]:
    return {
        "passed": 0,
        "failed": 1,
        "total": 1,
        "details": [{"test": 1, "passed": False, "label": "Answer", "matched": [], "missed": [], "error": message}],
        "error": message,
        "verification_mode": "short_answer",
    }


def grade(answer: str, spec: Any) -> dict[str, Any]:
    """Grade one short answer and report matched / missed key terms.

    The return shape matches :func:`app.services.code_runner.run_tests` and
    :func:`app.services.numeric_grader.grade`, so the practice API stores one
    consistent ``test_results`` document.
    """
    if not isinstance(answer, str) or not answer.strip():
        return _failure("Write an answer before submitting.")
    if len(answer.encode("utf-8")) > MAX_ANSWER_BYTES:
        return _failure("Answer exceeds the 16 KB limit.")

    try:
        terms = _parse_terms(spec)
    except InvalidAnswer as exc:
        return _failure(str(exc))

    model_answer = spec.get("model_answer") if isinstance(spec.get("model_answer"), str) else None
    min_score = float(spec.get("min_score", DEFAULT_MIN_SCORE))
    tokens = normalise(answer).split()

    matched: list[str] = []
    missed: list[str] = []
    for term in terms:
        if any(_contains(tokens, phrase.split()) for phrase in term["accept"]):
            matched.append(term["label"])
        else:
            missed.append(term["label"])

    total = len(terms)
    passed = len(matched)
    score = round(passed / total * 100, 1)
    ok = score >= min_score

    if ok:
        feedback = f"Matched all {total} key terms." if not missed else f"Matched {passed} of {total} key terms."
    else:
        feedback = f"Matched {passed} of {total} key terms. Missing: {', '.join(missed)}."

    detail = {
        "test": 1,
        "passed": ok,
        "label": spec.get("label") or "Your answer",
        "matched": matched,
        "missed": missed,
        "feedback": feedback,
        "model_answer": model_answer,
    }
    return {
        "passed": passed,
        "failed": len(missed),
        "total": total,
        "details": [detail],
        "error": None if ok else feedback,
        "verification_mode": "short_answer",
    }


def public_spec(spec: Any) -> dict | None:
    """Learner-facing metadata only: never the expected terms or model answer."""
    if not isinstance(spec, dict):
        return None
    try:
        count = len(_parse_terms(spec))
    except InvalidAnswer:
        count = 0
    return {
        "type": "short_answer",
        "label": spec.get("label") or "Your answer",
        "term_count": count,
        "min_score": spec.get("min_score", DEFAULT_MIN_SCORE),
    }
