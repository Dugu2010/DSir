"""Module 8 — Grammar."""

MODULE = {
    "slug": "grammar",
    "title": "Grammar",
    "description": (
        "Tenses, clauses, re-ordering and sentence transformation for the "
        "7-mark grammar section, with practice items and explained answers."
    ),
    "objectives": [
        "Choose the correct tense and verb form for gap filling",
        "Identify and use clauses and linkers correctly",
        "Re-order jumbled words into meaningful sentences",
        "Transform sentences by changing form without changing meaning",
    ],
    "estimated_duration_minutes": 140,
    "lessons": [
        {
            "slug": "tenses-clauses-reordering-transformation",
            "title": "Tenses, Clauses, Re-ordering and Transformation",
            "description": (
                "The grammar skills tested in Section B, with worked exercise "
                "items and the reasoning behind each answer."
            ),
            "difficulty": "intermediate",
            "minutes": 50,
            "tags": ["grammar", "tenses", "clauses", "transformation"],
            "objectives": [
                "Apply tense rules in gap filling",
                "Use clauses and linkers to combine ideas",
                "Re-order jumbled words into correct sentences",
                "Transform sentences correctly",
            ],
            "content": r'''# Tenses, Clauses, Re-ordering and Transformation

The grammar section (7 marks) tests **gap filling** (tenses and clauses), **re-ordering** of words or sentences and **transformation** of sentences. Marks here are certain if the rules are clear.

## Tenses in gap filling

Look for time words and the relationship between actions.

| Situation | Correct form | Example |
|---|---|---|
| Habit or fact | Simple present | The sun **rises** in the east. |
| Action happening now | Present continuous | She **is writing** a letter now. |
| Action finished before another past action | Past perfect | The train **had left** before we reached. |
| Two past actions one after another | Simple past | We **finished** the work and **went** home. |
| Plan or prediction | Future | They **will visit** Jaipur next week. |

**Subject-verb agreement:** a singular subject takes a singular verb. "The list of items **is** on the table." But "Each of the students **has** a book." Modals (can, must, should) are followed by the base form: "She must **go** now."

## Clauses and linkers

A clause contains a subject and a verb. Use the right linker:

- **Although / though + clause:** "Although it was raining, we played." (Do not add "but" in the same sentence.)
- **So ... that:** "He was so tired that he fell asleep at once."
- **Such ... that:** "It was such a cold day that the tap froze."
- **Too ... to:** "The box was too heavy to lift." (means: so heavy that it could not be lifted)
- **Neither ... nor:** "Neither Ravi nor his brothers were present."
- **Unless:** "Unless you hurry, you will miss the bus." (not "unless you do not hurry")
- **Relative clauses:** "The book **which** I bought yesterday is useful." Use **who** for people, **which/that** for things, **whose** for possession.

## Re-ordering words

Find the subject and verb first, identify a phrase or clause as the unit, then build the sentence around the natural order: subject + verb + object + place + time.

Example items: "a film / last night / we / watched / interesting"
-> We watched an interesting film last night.

"is / the library / where / the school / new"? -> Use clear ones: "where / told me / he / was / the office"
-> He told me where the office was. (The clause "where the office was" keeps statement word order, not question order.)

Watch for question words that introduce noun clauses: "I asked him **where he lived**", not "where did he live".

## Transformation of sentences

Transformation changes the form while keeping the meaning.

- **Positive to comparative/superlative:** "Very few cities in India are as large as Mumbai." -> "Mumbai is larger than most other cities in India." -> "Mumbai is one of the largest cities in India."
- **Degree change:** "No other boy in the class is as tall as Amit." -> "Amit is the tallest boy in the class."
- **Simple to complex:** "He confessed his guilt." -> "He confessed that he was guilty."
- **Simple to compound:** "Seeing the police, the thief ran away." -> "The thief saw the police and ran away."
- **Interchange of parts of speech:** "He answered honestly." -> "He gave an honest answer."
- **Remove 'too':** "He is too weak to walk." -> "He is so weak that he cannot walk."
- **Affirmative to negative:** "Only a fool would believe that." -> "None but a fool would believe that."

## Worked exercise with answers

Fill in the blanks:

1. She ____ (study) for three hours when the lights went out. -> **had been studying** (an action continuing for a period before a past event).
2. Neither the teacher nor the students ____ (be) aware of the change. -> **were** (the verb agrees with the nearer subject, "students").
3. If it ____ (rain) tomorrow, the match will be cancelled. -> **rains** (first conditional: if + simple present, will + base verb).
4. He is so loyal to his friends ____ he would never betray them. -> **that** (so ... that).

Re-order:

5. "not only / she / sings / but also / dances / she" -> **She not only sings but also dances.**
6. "asked me / where / he / the station / was" -> **He asked me where the station was.**

Transform:

7. "As soon as he saw the bus, he ran towards it." (Begin: No sooner...) -> **No sooner did he see the bus than he ran towards it.**
8. "The sum was too difficult to solve." (Use 'so ... that') -> **The sum was so difficult that it could not be solved.**

## Common mistakes

- Using "although ... but" together. Use one of them.
- Writing double comparatives: "more taller", "most fastest".
- Using question order inside a reported clause ("He asked where was the station" is wrong).
- Changing the meaning during transformation by changing the degree or the time.

## Quick revision

Tenses: match time words; past perfect for the earlier past action. Agreement: verb with nearer subject in neither/nor. Linkers: although without but; so/such ... that; too ... to = so ... that ... not. Re-order: subject-verb-object, statement order in noun clauses. Transformation: degree, simple/compound/complex, remove 'too', affirmative/negative; meaning must not change.
''',
            "resources": [
                {
                    "title": "CBSE Senior Secondary English Core (301) 2026-27 syllabus",
                    "url": "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/English_core_SecP2_2026-27.pdf",
                    "resource_type": "reference",
                },
                {
                    "title": "NCERT — Hornbill, Class XI",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
            ],
            "exercises": [],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 8 Assessment — Grammar",
        "description": "Tenses, clauses, re-ordering and transformation.",
        "passing_score": 70,
        "questions": [
            {
                "content": "The train ____ before we reached the station.",
                "options": [
                    ("had left", True),
                    ("has left", False),
                    ("leaves", False),
                    ("is leaving", False),
                ],
                "explanation": "The earlier of two past actions takes the past perfect: the train left before we reached.",
            },
            {
                "content": "Which sentence is correct?",
                "options": [
                    ("Although it was raining, we played.", True),
                    ("Although it was raining, but we played.", False),
                    ("Although it was raining, so we played.", False),
                    ("Although it was raining, and we played.", False),
                ],
                "explanation": "Although is not followed by another linker such as but or so in the same sentence.",
            },
            {
                "content": "Neither the teacher nor the students ____ aware of the change.",
                "options": [
                    ("were", True),
                    ("was", False),
                    ("is", False),
                    ("has been", False),
                ],
                "explanation": "With neither...nor, the verb agrees with the nearer subject, which is plural 'students'.",
            },
            {
                "content": "Choose the correct re-ordering of: 'asked me / where / he / the station / was'",
                "options": [
                    ("He asked me where the station was.", True),
                    ("He asked me where was the station.", False),
                    ("Where the station was he asked me.", False),
                    ("He where asked me the station was.", False),
                ],
                "explanation": "A reported question keeps statement word order: subject + verb, not question order.",
            },
            {
                "content": "The possessive relative pronoun 'whose' is used for:",
                "options": [
                    ("Showing possession, as in 'the boy whose bag was lost'", True),
                    ("Referring only to things", False),
                    ("Asking a question only", False),
                    ("Joining two verbs", False),
                ],
                "explanation": "Whose shows possession and can refer to people or things.",
            },
            {
                "content": "'He is too weak to walk.' Change using 'so ... that':",
                "options": [
                    ("He is so weak that he cannot walk.", True),
                    ("He is so weak that he can walk.", False),
                    ("He is so weak to walk.", False),
                    ("He is weak so that he cannot walk.", False),
                ],
                "explanation": "Too ... to means so ... that ... not: too weak to walk = so weak that he cannot walk.",
            },
        ],
    },
    "projects": [
        {
            "title": "Project — English Language Portfolio (ASL Support)",
            "description": (
                "Build the CBSE English project file and evidence for internal "
                "assessment: a reading log, a writing portfolio, an original "
                "speech and a book or film review in your own words."
            ),
            "requirements": (
                "1. Reading log: record at least four texts (one poem, one prose "
                "chapter, one newspaper article and one book of your choice) with "
                "date, summary in 3-4 lines and two new words with meanings.\n"
                "2. Writing portfolio: one classified advertisement, one poster and "
                "one speech written by you on real school topics.\n"
                "3. Book or film review of about 200 words: title, plot in brief, "
                "what you liked, and one thing you would change.\n"
                "4. Oral component: prepare a 2-minute talk from your review notes "
                "and note the questions you handled in the viva.\n"
                "5. Keep every piece in your own handwriting or typed file, with a "
                "cover page, contents and a short self-assessment."
            ),
            "difficulty": "medium",
            "is_capstone": True,
            "estimated_duration_hours": 15,
            "skill_tags": ["english", "portfolio", "writing", "speaking", "project"],
            "starter_files": {
                "README.md": (
                    "CBSE project workbook for English Core internal assessment. "
                    "Keep drafts and final versions together."
                ),
                "reading_log.csv": "date,title,type,summary,new_word_1,new_word_2\n",
            },
            "rubric": [
                {"criterion": "Reading log with four varied texts and vocabulary", "points": 25},
                {"criterion": "Writing portfolio in correct formats", "points": 25},
                {"criterion": "Review: clear judgement supported by reasons", "points": 20},
                {"criterion": "Oral talk prepared and delivered with confidence", "points": 20},
                {"criterion": "Presentation: neatness, cover, contents, self-assessment", "points": 10},
            ],
        }
    ],
}
