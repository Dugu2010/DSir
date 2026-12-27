"""Short-answer practice for Hornbill Poems and Snapshots I (modules 3 and 4)."""

from .exercises import sa

EXERCISES: dict[str, list[dict]] = {
    "a-photograph-laburnum-top-voice-of-the-rain": [
        sa(
            "A Photograph: the three stages of time",
            "Trace the mother's life through the photograph.",
            "In Shirley Toulson's A Photograph, the mother appears at three stages. Describe them.",
            [
                ("the mother as a young girl on the beach", ["young girl", "girl on the beach", "girlhood", "paddling", "twelve years old", "as a girl", "girl in the photograph"]),
                ("the mother laughing at the photograph", ["laughing at the photograph", "laughed at the photograph", "laughing at the photo", "laughed at the photo", "looking at the photograph", "laughed at it", "laughed", "laughs at that photograph", "laughing at that photograph", "laughs at the photograph", "laughed at that photograph", "laughs at it"]),
                ("the mother is dead", ["dead", "died", "death", "mother is dead", "mother's death", "passed away", "no more"]),
            ],
            "The photograph shows her mother as a young girl on a beach holiday with her cousins; later the mother laughs at that photograph of her youth; and now the mother is dead, leaving only the photograph and its silence.",
            ["hornbill", "a-photograph", "theme"],
            hints=["The poem moves from the girl in the photo, to the mother laughing at it, to the mother's death."],
        ),
        sa(
            "The Laburnum Top: a tree as a machine",
            "Explain the machine image in Ted Hughes's poem.",
            "How does Ted Hughes compare the laburnum tree and the goldfinch to a machine? What is the tree like before and after the bird's visit?",
            [
                ("machine or engine", ["machine", "engine", "engine of her family", "machine starts", "machine starts up"]),
                ("the goldfinch", ["goldfinch", "bird", "gold finch"]),
                ("silence and stillness", ["silence", "silent", "stillness", "quiet", "still", "empty"]),
            ],
            "The tree is like a machine that starts up when the goldfinch arrives: she is the engine and the chicks are the 'engine of her family'. In silence and stillness before and after her visit the tree looks empty; life trembles through it only while the bird is inside.",
            ["hornbill", "the-laburnum-top", "literary-devices"],
            hints=["Ted Hughes uses the words 'machine' and 'engine'."],
        ),
        sa(
            "The Voice of the Rain: why 'Poem of Earth'?",
            "Explain the rain's comparison between itself and a poem.",
            "Why does the rain call itself the 'Poem of Earth'? Give two points.",
            [
                ("it rises from the earth as vapour", ["rises from the land", "rises from the earth", "from the land", "vapour", "vapor", "origin"]),
                ("it renews the earth and gives life", ["renews", "renew", "washes", "wash", "gives life", "life to seeds", "purifies", "purify"]),
                ("it returns unchanged to its origin", ["returns", "return", "goes back", "comes back", "back to its origin", "wanders", "wander"]),
            ],
            "The rain rises from the earth as vapour, wanders as clouds, comes down to wash the dry earth and give life to seeds, and then returns unchanged to its origin — just as a poem comes from the poet's heart and returns to the poet.",
            ["hornbill", "the-voice-of-the-rain", "theme"],
            hints=["Rain rises, gives life, and returns — the same cycle as a poem."],
        ),
    ],
    "childhood-and-father-to-son": [
        sa(
            "Childhood: when did it go?",
            "Recall the moments Markus Natten names in the poem.",
            "In Markus Natten's Childhood, name two moments when the poet felt his childhood had gone, and say where he finally finds it.",
            [
                ("heaven and hell were not real places", ["heaven and hell", "heaven", "hell", "real places", "not real"]),
                ("adults were hypocrites", ["adults", "hypocrisy", "hypocrites", "preached love", "did not practise", "did not practice", "not what they seem"]),
                ("in the face of an infant", ["infant", "infant's face", "face of an infant", "baby", "face of a child", "the child"]),
            ],
            "He felt childhood was gone when he realised that heaven and hell were not real places but ideas people talk about, and when he saw that adults were hypocrites who preached love but did not practise it. He concludes that his childhood is hidden in the face of an infant.",
            ["hornbill", "childhood", "theme"],
            hints=["The last stanza hides childhood 'in the face of an infant'."],
        ),
        sa(
            "Father to Son: what the father wants",
            "Explain the father's wish at the end of Elizabeth Jennings's poem.",
            "What does the father in Father to Son want to do at the end of the poem, and what does he ask of his son?",
            [
                ("forgiveness", ["forgive", "forgiveness", "pardon", "forgiving"]),
                ("start again / build a new relationship", ["start again", "begin again", "start afresh", "build a new", "have him back", "begin afresh", "from the beginning"]),
                ("love", ["love", "loves him", "affection", "care", "loves his son"]),
            ],
            "The father says he would have his son back and would like to build a new understanding from the beginning. He asks the son to forgive his mistakes, and he admits that he still loves him, though he cannot find the words to say so.",
            ["hornbill", "father-to-son", "theme"],
            hints=["Remember the father's line 'I would have him back'."],
        ),
        sa(
            "Simile and metaphor",
            "Explain the difference between two figures of speech.",
            "Explain the difference between a simile and a metaphor, using one example of each from the poems you have studied.",
            [
                ("simile uses like or as", ["like", "as"]),
                ("metaphor compares without like or as", ["without like or as", "without using like or as", "without like or as", "direct comparison", "directly", "does not use like or as", "doesn't use like or as"]),
                ("both are comparison / figures of speech", ["comparison", "compares two unlike", "unlike things", "figures of speech", "figure of speech", "compare"]),
            ],
            "A simile compares two unlike things using 'like' or 'as' (for example, the goldfinch is 'sleek as a lizard'). A metaphor compares them directly, without 'like' or 'as' (for example, the rain as the 'Poem of Earth'). Both are figures of speech based on comparison.",
            ["hornbill", "literary-devices", "poems"],
            difficulty="medium",
            hints=["One uses 'like' or 'as'; the other does not."],
        ),
    ],
    "the-summer-of-the-beautiful-white-horse": [
        sa(
            "The Garoghlanian family's name",
            "Explain what the family was famous for and why it matters in the story.",
            "What was the Garoghlanian family famous for, and why is that important to the story of the white horse?",
            [
                ("honesty", ["honesty", "honest", "truth", "truthfulness"]),
                ("poverty and pride", ["poverty", "poor", "pride", "proud"]),
                ("stealing the horse / borrowing it", ["stealing", "stole", "borrowed", "borrowing", "theft", "take the horse", "took the horse"]),
            ],
            "The Garoghlanian family was famous for its honesty and pride even though it was poor. That is why Aram is shocked at Mourad's 'stealing' of the white horse, and why the boys feel they must give it back.",
            ["snapshots", "beautiful-white-horse", "theme"],
            hints=["The family is 'poor' but 'honest' — both words matter."],
        ),
        sa(
            "John Byro and the returned horse",
            "Describe how the horse went back to its owner.",
            "How and where did the boys return the horse, and what did John Byro say about it?",
            [
                ("John Byro", ["john byro", "byro"]),
                ("his vineyard / barn", ["barn", "stable", "vineyard", "put it back", "returned the horse", "left the horse", "returned it"]),
                ("the family's honesty stood / Byro trusted them", ["honest", "honesty", "honour", "honor", "character", "trusted", "trust"]),
            ],
            "The boys took the horse to John Byro's vineyard and put it back in his barn. Byro, who had trusted the honesty of the boys' family, said the horse must have come back by itself, and the family's name for honesty remained unbroken.",
            ["snapshots", "beautiful-white-horse", "comprehension"],
            hints=["Byro is a kind Assyrian farmer who owns a vineyard."],
        ),
        sa(
            "Mourad's character",
            "Describe two qualities of Mourad.",
            "Describe two qualities of Mourad shown in The Summer of the Beautiful White Horse, with a reason for each.",
            [
                ("adventurous and full of fun", ["adventurous", "adventure", "mischievous", "fun", "fun-loving", "lively", "daring", "bold"]),
                ("fond of the horse and gentle with it", ["loves the horse", "love for the horse", "fond of animals", "tender", "gentle", "kind", "cares for the horse", "affection for the horse", "handles it with care", "treats it with care"]),
                ("honest / returns the horse", ["honest", "honesty", "conscience", "returns the horse", "returned the horse", "returns it", "gives it back", "gave it back", "gives the horse back"]),
            ],
            "Mourad is adventurous and full of fun, fond of animals and gentle with the horse, and at heart honest: he gives the horse back once he sees that the family's honour is at stake.",
            ["snapshots", "beautiful-white-horse", "character"],
            hints=["Think about how he rides and treats the horse, and what he finally does."],
        ),
    ],
    "the-address": [
        sa(
            "Why the narrator takes nothing",
            "Explain the narrator's decision at the end of The Address.",
            "Why does the narrator leave Mrs Dorling's house without taking her mother's things?",
            [
                ("the things belong to the past", ["past", "memories", "memory", "belong to the past", "lost world", "life that cannot be recovered", "old life"]),
                ("they are only objects", ["things", "objects", "furniture", "possessions", "belongings", "household things", "not people"]),
                ("she lets go and moves on", ["let go", "letting go", "lets go", "letting it go", "move on", "moves on", "moving on", "release", "cannot bring back", "cannot replace", "cannot recover", "forget"]),
            ],
            "She realises that the objects are only things: they belong to the past and cannot bring back her family. She lets go of the address and the lost world, and moves on with her own life.",
            ["snapshots", "the-address", "theme"],
            hints=["The title significance section says she releases herself from the address."],
        ),
        sa(
            "Mrs Dorling at house number 46",
            "Describe Mrs Dorling's behaviour when the narrator visits her.",
            "How does Mrs Dorling behave when the narrator visits house number 46? Mention her manner, her excuse, and whether she recognises the narrator.",
            [
                ("uneasy and defensive", ["uneasy", "defensive", "nervous", "unwilling", "does not want to give back", "refuses", "cannot give them back", "possessive", "reluctant"]),
                ("she claims she kept the things for safekeeping", ["safekeeping", "kept them all these years", "kept them safe", "kept the things", "protected", "kept them for her", "took them for safekeeping"]),
                ("she does not recognise the narrator", ["does not recognise", "doesn't recognise", "did not recognise", "does not recognize", "didn't recognize", "pretends not to know", "does not know her", "did not know her"]),
            ],
            "Mrs Dorling is uneasy and defensive. She does not recognise the narrator at first and claims she kept the things all these years for safekeeping; she clearly does not want to give them back.",
            ["snapshots", "the-address", "character"],
            hints=["She says she is busy and that the things were 'kept safe'."],
        ),
        sa(
            "The title The Address",
            "Explain what the address stands for in the story.",
            "Why is the story titled 'The Address'? Refer to the house number, the mother's things and what the narrator does with the address.",
            [
                ("house number 46", ["house number 46", "number 46", "46", "house 46", "house no 46"]),
                ("her mother's things", ["her mother's things", "mother's possessions", "mother's belongings", "the things", "the objects", "the past", "memories"]),
                ("she lets go of it / faces the past", ["let go", "lets go", "lets go of it", "letting go", "letting it go", "confront", "face the past", "faces the past", "face her past", "faces her past", "release", "move on", "moves on", "forget"]),
            ],
            "The address is house number 46, where her mother's things were kept during the war. It is the place she must visit to face her past; once she sees the objects, she lets the address go, because it holds things, not her family.",
            ["snapshots", "the-address", "theme"],
            hints=["The story gives the number 46 as the address."],
        ),
    ],
}
