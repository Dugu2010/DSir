"""Short-answer practice for Grammar (module 8)."""

from .exercises import sa

EXERCISES: dict[str, list[dict]] = {
    "tenses-clauses-reordering-transformation": [
        sa(
            "Gap filling: past perfect continuous",
            "Apply the tense rule to a gap-filling item.",
            "Fill in the blank with the correct form of the verb: 'She ____ (study) for three hours when the lights went out.' Explain your choice.",
            [
                ("had been studying", ["had been studying"]),
                ("past perfect continuous", ["past perfect continuous", "past perfect", "continuous"]),
                ("an action continuing for a period before a past event", ["for a period", "before the lights went out", "before another past", "before a past event", "when the lights went out", "had continued", "continuing for three hours"]),
            ],
            "'had been studying' — the action had continued for a period of three hours and was still going on when another past event (the lights going out) happened. That is the past perfect continuous tense.",
            ["grammar", "tenses", "gap-filling"],
            hints=["Look for a duration ('for three hours') and a second past action ('when the lights went out')."],
        ),
        sa(
            "Neither ... nor and the verb",
            "Apply subject-verb agreement to a gap-filling item.",
            "Fill in the blank: 'Neither the teacher nor the students ____ (be) aware of the change.' Give the reason for your answer.",
            [
                ("were", ["were"]),
                ("the verb agrees with the nearer subject", ["nearer subject", "nearest subject", "nearest noun", "nearer noun", "agrees with students", "agrees with the nearer"]),
                ("students is plural, so the verb is plural", ["plural subject", "students", "the students", "plural verb", "plural"]),
            ],
            "'were' — with neither ... nor the verb agrees with the nearer subject. Here the nearer subject is the plural 'students', so the plural verb 'were' is used.",
            ["grammar", "subject-verb-agreement", "gap-filling"],
            hints=["Why 'were' and not 'was'? Look at the subject nearest to the blank."],
        ),
        sa(
            "Transformation: too ... to to so ... that",
            "Transform a sentence and state the rule.",
            "Transform the sentence using 'so ... that': 'The sum was too difficult to solve.' Also state what 'too ... to' means.",
            [
                ("so difficult that", ["so difficult that"]),
                ("it could not be solved", ["could not be solved", "couldn't be solved", "cannot be solved", "could not solve", "it cannot be solved", "no one could solve it"]),
                ("too ... to has a negative sense (so ... that ... not)", ["negative", "so that not", "so that cannot", "so that it cannot", "so that ... not", "negative meaning", "means not able", "not able to"]),
            ],
            "'The sum was so difficult that it could not be solved.' The pattern 'too ... to' has a negative sense and is rewritten as 'so ... that ... cannot / could not'.",
            ["grammar", "transformation"],
            difficulty="medium",
            hints=["'Too weak to walk' means 'so weak that he cannot walk'."],
        ),
        sa(
            "Although and but",
            "Correct a sentence that uses two linkers together.",
            "Correct the sentence 'Although it was raining, but we played.' and state the rule you used.",
            [
                ("Although it was raining, we played.", ["although it was raining we played", "although it was raining, we played", "though it was raining, we played", "though it was raining we played", "it was raining, we played"]),
                ("remove 'but'", ["remove but", "drop but", "omit but", "delete but", "no but", "without but", "remove the but", "drop 'but'", "remove 'but'", "but must be removed", "leave out but", "not followed by but", "never followed by but", "no but after although", "but is not used"]),
                ("use only one linker, never both", ["only one linker", "one linker", "not both", "never both", "cannot use both", "not use both", "do not use both", "do not use two linkers", "two linkers"]),
            ],
            "'Although it was raining, we played.' Rule: use only one linker, never both. Although/though is not followed by but or yet in the same sentence.",
            ["grammar", "clauses", "linkers"],
            hints=["Which word must be deleted: 'Although' or 'but'?"],
        ),
        sa(
            "Reported question word order",
            "Correct a sentence with question order inside a reported clause.",
            "Correct the sentence 'He asked me where was the station.' and give the reason.",
            [
                ("He asked me where the station was.", ["he asked me where the station was", "asked me where the station was", "where the station was"]),
                ("a reported question keeps statement word order", ["statement word order", "statement order", "subject before verb", "subject then verb", "subject comes before the verb", "normal word order", "not question order", "statement word"]),
                ("it is a reported / indirect question in a noun clause", ["reported question", "reported speech", "indirect question", "indirect speech", "noun clause", "reported"]),
            ],
            "'He asked me where the station was.' A reported question keeps statement word order (subject before verb), so we write 'the station was', not 'was the station'.",
            ["grammar", "reported-speech", "re-ordering"],
            hints=["The word 'was' moves after 'the station'."],
        ),
        sa(
            "Degree change to the superlative",
            "Transform a positive-degree sentence into the superlative.",
            "Transform using the superlative degree: 'No other boy in the class is as tall as Amit.'",
            [
                ("Amit is the tallest boy in the class.", ["amit is the tallest boy in the class", "amit is the tallest", "amit is tallest boy in the class", "amit is the tallest in the class"]),
                ("superlative degree of 'tall'", ["superlative", "tallest"]),
                ("the positive-degree pattern 'no other ... as ... as'", ["positive degree", "positive", "no other boy", "as tall as"]),
            ],
            "'Amit is the tallest boy in the class.' The positive-degree pattern 'no other ... as tall as' becomes the superlative 'tallest', and the meaning does not change.",
            ["grammar", "transformation", "degrees-of-comparison"],
            hints=["'No other boy is as tall as Amit' means Amit is taller than every other boy."],
        ),
    ],
}
