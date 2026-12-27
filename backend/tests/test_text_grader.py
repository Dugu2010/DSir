"""Unit tests for the keyword grader used by short-answer (English) practice."""

import pytest

from app.services import text_grader

SPEC = {
    "type": "short_answer",
    "label": "Your answer",
    "expected": [
        {"label": "alliteration", "accept": ["alliteration"]},
        {"label": "repetition of consonant sounds", "accept": ["repetition of consonant", "same consonant sound"]},
        {"label": "simile", "accept": ["simile"]},
    ],
    "model_answer": "Alliteration is the repetition of consonant sounds; a simile uses like or as.",
}


def _detail(result):
    return result["details"][0]


def test_exact_answer_passes_with_all_terms_matched():
    result = text_grader.grade("alliteration, repetition of consonant sounds, simile", SPEC)
    assert result["passed"] == 3
    assert result["failed"] == 0
    assert result["total"] == 3
    assert result["verification_mode"] == "short_answer"
    detail = _detail(result)
    assert detail["passed"] is True
    assert detail["matched"] == ["alliteration", "repetition of consonant sounds", "simile"]
    assert detail["missed"] == []


def test_keyword_order_does_not_matter():
    result = text_grader.grade("simile and alliteration, repetition of consonant sounds", SPEC)
    assert result["passed"] == 3
    assert result["failed"] == 0


def test_partial_answer_gets_partial_credit_and_names_missing_terms():
    result = text_grader.grade("It is an alliteration.", SPEC)
    assert result["passed"] == 1
    assert result["failed"] == 2
    assert result["total"] == 3
    detail = _detail(result)
    assert detail["passed"] is False
    assert detail["matched"] == ["alliteration"]
    assert detail["missed"] == ["repetition of consonant sounds", "simile"]
    assert "simile" in detail["feedback"]
    assert result["error"] == detail["feedback"]


def test_extra_text_around_terms_is_accepted():
    answer = (
        "In this poem the poet uses alliteration, that is the repetition of consonant "
        "sounds at the start of nearby words, and also a simile such as sleek as a lizard."
    )
    result = text_grader.grade(answer, SPEC)
    assert result["passed"] == 3
    assert _detail(result)["missed"] == []


def test_case_whitespace_and_punctuation_are_ignored():
    answer = "  ALLITERATION...\n\nRepetition   of Consonant-sounds!   Simile?  "
    result = text_grader.grade(answer, SPEC)
    assert result["passed"] == 3


def test_alternative_wording_is_accepted():
    result = text_grader.grade("alliteration, same consonant sound, simile", SPEC)
    assert result["passed"] == 3


def test_common_suffix_is_accepted_for_long_terms():
    result = text_grader.grade("alliteration, repetition of consonant sounds, similes", SPEC)
    assert result["passed"] == 3


def test_short_words_need_an_exact_match():
    spec = {"expected": [{"label": "art", "accept": ["art"]}], "model_answer": "art"}
    assert text_grader.grade("start of the lesson", spec)["passed"] == 0
    assert text_grader.grade("the art of writing", spec)["passed"] == 1


@pytest.mark.parametrize("answer", ["", "   ", "\n\t"])
def test_empty_answer_fails_cleanly(answer):
    result = text_grader.grade(answer, SPEC)
    assert result["passed"] == 0
    assert result["total"] == 1
    assert "write an answer" in result["error"].lower()


def test_answer_with_no_terms_misses_all_and_still_shows_model_answer():
    result = text_grader.grade("I do not remember this one.", SPEC)
    assert result["passed"] == 0
    assert result["failed"] == 3
    detail = _detail(result)
    assert detail["matched"] == []
    assert detail["missed"] == ["alliteration", "repetition of consonant sounds", "simile"]
    assert detail["model_answer"] == SPEC["model_answer"]


def test_model_answer_is_optional():
    spec = {"expected": ["alliteration"]}
    result = text_grader.grade("alliteration", spec)
    assert result["passed"] == 1
    assert _detail(result)["model_answer"] is None


def test_oversized_answer_is_rejected():
    result = text_grader.grade("a" * (text_grader.MAX_ANSWER_BYTES + 1), SPEC)
    assert result["passed"] == 0
    assert "limit" in result["error"].lower()


def test_missing_or_broken_spec_is_reported_not_raised():
    assert text_grader.grade("answer", None)["passed"] == 0
    assert "specification" in text_grader.grade("answer", None)["error"]
    assert text_grader.grade("answer", {"expected": []})["passed"] == 0
    broken = {"expected": [{"label": "term", "accept": []}]}
    result = text_grader.grade("term", broken)
    assert result["passed"] == 0
    assert "accepted wording" in result["error"]


def test_public_spec_never_leaks_expected_terms_or_model_answer():
    public = text_grader.public_spec(SPEC)
    assert public["type"] == "short_answer"
    assert public["term_count"] == 3
    assert public["label"] == "Your answer"
    payload = repr(public).lower()
    for secret in ("alliteration", "simile", "model_answer", "repetition"):
        assert secret not in payload


def test_validate_spec_accepts_a_good_spec_and_rejects_bad_ones():
    assert text_grader.validate_spec(SPEC) == []
    assert text_grader.validate_spec({"expected": [{"label": "x", "accept": ["x"]}, "y"]}) == []
    assert text_grader.validate_spec(None)
    assert text_grader.validate_spec({})
    assert text_grader.validate_spec({"expected": []})
    assert text_grader.validate_spec({"expected": [""]})
    assert text_grader.validate_spec({"expected": [{"label": "x", "accept": "  "}]})
    assert text_grader.validate_spec({"expected": ["x"], "model_answer": "  "})
    assert text_grader.validate_spec({"expected": ["x"], "min_score": 150})
    assert text_grader.validate_spec({"type": "numeric_answer", "expected": ["x"]})


def test_min_score_controls_the_pass_flag():
    spec = {"expected": ["a term", "another term"], "min_score": 50}
    result = text_grader.grade("a term", spec)
    assert result["passed"] == 1
    assert _detail(result)["passed"] is True
    strict = {"expected": ["a term", "another term"], "min_score": 80}
    assert _detail(text_grader.grade("a term", strict))["passed"] is False
