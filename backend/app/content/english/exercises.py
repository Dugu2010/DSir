"""Auto-graded short-answer exercises for CBSE Class 11 English Core.

Every exercise is a ``short_answer`` item: the learner types an answer and
``app.services.text_grader`` checks it against three expected key terms
(forgiving about case, punctuation, word order and extra wording), reports
which terms were matched and missed, and shows the model answer.

Exercises are stored per lesson slug and attached to the lesson dicts by
``app.content.english.__init__``. The seeder refuses any short-answer exercise
that lacks expected terms or a model answer.
"""

from __future__ import annotations


def sa(title, description, question, terms, model_answer, tags, *, difficulty="easy", minutes=4, points=10, hints=()):
    """Build one short-answer exercise payload."""
    return {
        "title": title,
        "description": description,
        "instructions": question,
        "type": "short_answer",
        "difficulty": difficulty,
        "language": "english",
        "starter": "",
        "solution": model_answer,
        "tests": "",
        "answer_spec": {
            "type": "short_answer",
            "label": "Your answer",
            "expected": [{"label": label, "accept": list(accept)} for label, accept in terms],
            "model_answer": model_answer,
            "min_score": 80,
        },
        "hints": list(hints),
        "points": points,
        "minutes": minutes,
        "tags": list(tags),
    }


from .exercises_lit_i import EXERCISES as _LIT_I  # noqa: E402
from .exercises_lit_ii import EXERCISES as _LIT_II  # noqa: E402
from .exercises_snap import EXERCISES as _SNAP  # noqa: E402
from .exercises_skills import EXERCISES as _SKILLS  # noqa: E402
from .exercises_grammar import EXERCISES as _GRAMMAR  # noqa: E402

ENGLISH_EXERCISES: dict[str, list[dict]] = {}
for _part in (_LIT_I, _LIT_II, _SNAP, _SKILLS, _GRAMMAR):
    for _lesson_slug, _items in _part.items():
        ENGLISH_EXERCISES.setdefault(_lesson_slug, []).extend(_items)
