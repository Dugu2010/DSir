"""Content integrity checks for the four newer CBSE Class 11 subjects.

Covers Business Studies (054), Economics (030), English Core (301) and Computer
Science (083). These tests need no database. They check structure, substance,
single-answer quizzes, declared numerical answers, and projects.
"""

from __future__ import annotations

import re

import pytest

from app.content.business import BUSINESS_COURSE_META, BUSINESS_MODULES, BUSINESS_PROJECTS
from app.content.compsci import COMPSCI_COURSE_META, COMPSCI_MODULES, COMPSCI_PROJECTS
from app.content.economics import ECONOMICS_COURSE_META, ECONOMICS_MODULES, ECONOMICS_PROJECTS
from app.content.english import ENGLISH_COURSE_META, ENGLISH_MODULES, ENGLISH_PROJECTS
from app.content.curricula import CURRICULA

SUBJECTS = {
    "business-studies": {
        "meta": BUSINESS_COURSE_META,
        "modules": BUSINESS_MODULES,
        "projects": BUSINESS_PROJECTS,
        "min_modules": 10,
    },
    "economics": {
        "meta": ECONOMICS_COURSE_META,
        "modules": ECONOMICS_MODULES,
        "projects": ECONOMICS_PROJECTS,
        "min_modules": 8,
    },
    "english-core": {
        "meta": ENGLISH_COURSE_META,
        "modules": ENGLISH_MODULES,
        "projects": ENGLISH_PROJECTS,
        "min_modules": 8,
    },
    "computer-science": {
        "meta": COMPSCI_COURSE_META,
        "modules": COMPSCI_MODULES,
        "projects": COMPSCI_PROJECTS,
        "min_modules": 8,
    },
}


def _digits(text: str) -> str:
    return re.sub(r"[^0-9.]", "", text)


def test_every_subject_is_registered():
    slugs = {c.course_slug for c in CURRICULA.values()}
    for key, subject in SUBJECTS.items():
        assert key in CURRICULA, key
        assert subject["meta"]["slug"] == CURRICULA[key].course_slug
        assert subject["meta"]["slug"] in slugs


@pytest.mark.parametrize("key", sorted(SUBJECTS))
def test_course_meta_is_complete(key):
    meta = SUBJECTS[key]["meta"]
    assert meta["title"].strip()
    assert meta["description"].strip()
    assert meta["long_description"].strip()
    assert meta["estimated_duration_minutes"] > 0
    assert len(meta["learning_objectives"]) >= 5
    assert len(meta["prerequisites"]) >= 1
    assert "https://" in meta["sources"]
    assert meta["language"] == "english"


@pytest.mark.parametrize("key", sorted(SUBJECTS))
def test_module_and_lesson_structure(key):
    subject = SUBJECTS[key]
    modules = subject["modules"]
    assert len(modules) >= subject["min_modules"], key
    slugs = [module["slug"] for module in modules]
    assert len(slugs) == len(set(slugs)), f"{key}: duplicate module slugs"

    seen_lessons = set()
    for module in modules:
        where = f"{key}/{module['slug']}"
        assert module["title"].strip(), where
        assert module["description"].strip(), where
        assert module["objectives"], where
        assert module["estimated_duration_minutes"] > 0, where
        assert module["lessons"], f"{where} has no lessons"

        for lesson in module["lessons"]:
            lesson_key = (module["slug"], lesson["slug"])
            assert lesson_key not in seen_lessons, f"{key}: duplicate lesson {lesson_key}"
            seen_lessons.add(lesson_key)
            assert lesson["title"].strip(), where
            assert lesson["description"].strip(), where
            assert lesson["objectives"], f"{where}/{lesson['slug']}"
            assert lesson["resources"], f"{where}/{lesson['slug']} needs further reading"
            assert len(lesson["content"]) >= 1500, f"{where}/{lesson['slug']} is too short"
            assert "##" in lesson["content"], f"{where}/{lesson['slug']} needs sections"
            assert lesson.get("quiz") is None
            for resource in lesson["resources"]:
                assert resource["title"].strip()
                assert resource["url"].startswith("https://")


@pytest.mark.parametrize("key", sorted(SUBJECTS))
def test_module_quizzes_are_sound(key):
    questions = 0
    for module in SUBJECTS[key]["modules"]:
        quiz = module["quiz"]
        assert quiz["title"].strip(), module["slug"]
        assert quiz["description"].strip(), module["slug"]
        assert len(quiz["questions"]) >= 6, module["slug"]
        for question in quiz["questions"]:
            questions += 1
            where = f"{key}/{module['slug']}: {question['content'][:60]}"
            assert question["content"].strip(), where
            assert question["explanation"].strip(), where
            labels = [label for label, _ in question["options"]]
            assert len(labels) >= 4, where
            assert len(labels) == len(set(labels)), f"{where}: repeated option"
            correct = [label for label, ok in question["options"] if ok]
            assert len(correct) == 1, f"{where}: expected one correct option, got {len(correct)}"
    assert questions >= len(SUBJECTS[key]["modules"]) * 6


@pytest.mark.parametrize("key", sorted(SUBJECTS))
def test_exercises_are_gradeable(key):
    for module in SUBJECTS[key]["modules"]:
        for lesson in module["lessons"]:
            for exercise in lesson["exercises"]:
                where = f"{key}/{module['slug']}/{exercise['title']}"
                assert exercise["description"].strip(), where
                assert exercise["instructions"].strip(), where
                assert exercise["solution"].strip(), where
                assert exercise["hints"], where
                assert exercise["points"] > 0, where
                assert exercise["language"] != "python", where
                if key == "english-core":
                    # English uses keyword-graded short answers (checked in detail below).
                    assert exercise["type"] == "short_answer", where
                    continue
                # These subjects use instant, self-checked numerical answers.
                assert exercise["type"] == "numeric_answer", where
                assert exercise["starter"].strip(), where
                spec = exercise["answer_spec"]
                assert isinstance(spec["value"], (int, float)), where
                assert spec["label"].strip(), where
                value = spec["value"]
                shown = _digits(exercise["solution"])
                needle = str(int(value)) if float(value).is_integer() else f"{value:g}"
                if "." in needle:
                    assert needle in shown, f"{where}: solution does not show {needle}"
                else:
                    assert needle in shown, f"{where}: solution does not show {needle}"


def test_english_every_module_has_six_short_answer_exercises():
    from app.services import text_grader

    total = 0
    for module in ENGLISH_MODULES:
        count = sum(len(lesson["exercises"]) for lesson in module["lessons"])
        assert count >= 6, f"english-core/{module['slug']} has only {count} exercises"
        total += count
        for lesson in module["lessons"]:
            for exercise in lesson["exercises"]:
                where = f"english-core/{module['slug']}/{exercise['title']}"
                assert exercise["type"] == "short_answer", where
                assert exercise["language"] == "english", where
                assert exercise["description"].strip(), where
                assert exercise["instructions"].strip(), where
                assert exercise["points"] > 0, where
                assert exercise["hints"], where
                spec = exercise["answer_spec"]
                # The seeder uses the same validator and refuses bad specs.
                assert text_grader.validate_spec(spec) == [], where
                expected = spec["expected"]
                assert len(expected) >= 2, f"{where}: needs at least two key terms"
                for term in expected:
                    assert term["label"].strip(), where
                    assert term["accept"], f"{where}: term {term['label']!r} has no accepted wording"
                    assert all(isinstance(a, str) and a.strip() for a in term["accept"]), where
                model = spec["model_answer"]
                assert isinstance(model, str) and len(model.strip()) >= 40, f"{where}: model answer missing"
                assert exercise["solution"] == model, f"{where}: solution must equal the model answer"
    assert total >= 48, f"expected about 48 English exercises, found {total}"


def test_english_short_answers_are_gradeable_by_the_text_grader():
    from app.services import text_grader

    for module in ENGLISH_MODULES:
        for lesson in module["lessons"]:
            for exercise in lesson["exercises"]:
                spec = exercise["answer_spec"]
                # The model answer itself must pass its own key terms, otherwise
                # the terms and the model answer disagree.
                result = text_grader.grade(spec["model_answer"], spec)
                assert result["passed"] == result["total"], (
                    f"{exercise['title']}: model answer misses {result['details'][0]['missed']}"
                )
                # A keyword-stuffed answer that names every label passes too.
                joined = ". ".join(term["label"] for term in spec["expected"])
                stuffed = text_grader.grade(joined, spec)
                assert stuffed["passed"] == result["total"], (
                    f"{exercise['title']}: labels do not match their own accept lists"
                )


@pytest.mark.parametrize("key", sorted(SUBJECTS))
def test_projects_are_documented(key):
    projects = SUBJECTS[key]["projects"]
    assert len(projects) >= 1, key
    capstones = 0
    for project in projects:
        assert project["title"].strip(), key
        assert project["description"].strip(), key
        assert project["requirements"].strip(), key
        assert project["rubric"], project["title"]
        assert sum(item["points"] for item in project["rubric"]) == 100, project["title"]
        if project.get("is_capstone"):
            capstones += 1
    assert capstones == 1, f"{key}: expected exactly one capstone project"

# -- Content quality guards ------------------------------------------------

_BANNED_SCRIBBLES = ("Wait —", "Wait:", "? —", "def? ", "Hmm")


@pytest.mark.parametrize("key", sorted(SUBJECTS))
def test_no_unfinished_authoring_notes_in_lessons(key):
    for module in SUBJECTS[key]["modules"]:
        for lesson in module["lessons"]:
            content = lesson["content"]
            for marker in _BANNED_SCRIBBLES:
                assert marker not in content, (
                    f"{key}/{module['slug']}/{lesson['slug']} contains authoring note {marker!r}"
                )


@pytest.mark.parametrize("key", sorted(SUBJECTS))
def test_modules_have_a_non_empty_lesson_graph(key):
    for module in SUBJECTS[key]["modules"]:
        assert all(lesson["slug"].strip() for lesson in module["lessons"])
