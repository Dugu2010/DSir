"""Short-answer practice for Hornbill Prose I and II (modules 1 and 2)."""

from .exercises import sa

EXERCISES: dict[str, list[dict]] = {
    "the-portrait-of-a-lady": [
        sa(
            "The grandmother's village routine",
            "Recall the grandmother's daily habits in the village.",
            "Describe the grandmother's daily routine in the village. Say what she did at the temple, what she fed the village dogs, and what she did at home in the afternoon.",
            [
                ("temple and scriptures", ["temple", "scriptures", "reading the scriptures", "prayed at the temple"]),
                ("chapattis for the village dogs", ["chapatti", "chapattis", "stale chapattis", "bread", "chappatis"]),
                ("spinning wheel", ["spinning wheel", "spinning the wheel", "wheel", "spun yarn", "spinning"]),
            ],
            "In the village the grandmother woke the narrator, bathed and dressed him and walked with him to school. While the priest taught him, she sat in the temple reading the scriptures. At home she fed the village dogs with small stale chapattis, and in the afternoon she sat at her spinning wheel.",
            ["hornbill", "portrait-of-a-lady", "comprehension"],
            hints=["The temple, the dogs and the spinning wheel are the three pictures to remember."],
        ),
        sa(
            "The grandmother and the music lessons",
            "Explain the grandmother's reaction to the narrator's music lessons.",
            "How did the grandmother react when the narrator began music lessons in the city? Say what she thought music was meant for, and whether she objected aloud.",
            [
                ("music", ["music", "music lessons", "music lesson"]),
                ("meant for beggars and lower classes", ["beggars", "lower classes", "lower class", "beggars and lower classes", "lower-class"]),
                ("said nothing", ["said nothing", "did not say anything", "kept quiet", "did not object", "remained silent", "silent", "said no word"]),
            ],
            "She was disturbed when the narrator started music lessons, because in her view music was meant for beggars and the lower classes, not for gentlefolk. She said nothing, but her lips moved silently in prayer.",
            ["hornbill", "portrait-of-a-lady", "character"],
            difficulty="medium",
            hints=["Use the phrase 'she said nothing' — it shows her quiet disapproval."],
        ),
        sa(
            "The winter landscape simile",
            "Identify the simile used for the old grandmother and explain it.",
            "The narrator compares his aged grandmother to what? Write the comparison and name the literary device.",
            [
                ("winter landscape", ["winter landscape", "winter landscape in the mountains", "winter landscape of the mountains"]),
                ("simile", ["simile"]),
                ("pure white serenity", ["pure white serenity", "serenity", "peace and contentment", "white serenity", "spotless white"]),
            ],
            "He compares her to 'the winter landscape in the mountains, an expanse of pure white serenity breathing peace and contentment'. The comparison is a simile. It shows her white hair and white saree and her calm, peaceful nature.",
            ["hornbill", "portrait-of-a-lady", "literary-devices"],
            hints=["A comparison using 'like' or 'as' is a simile."],
        ),
    ],
    "were-not-afraid-to-die": [
        sa(
            "The voyage the family planned",
            "State where and when the voyage began and whose route it copied.",
            "Where and when did the narrator's family set sail, and whose voyage were they going to repeat?",
            [
                ("Plymouth", ["plymouth", "plymouth england", "plymouth in england"]),
                ("round the world", ["round the world", "around the world", "round-the-world", "world tour"]),
                ("Captain James Cook", ["captain james cook", "james cook", "captain cook", "cook"]),
            ],
            "In July 1976 the narrator and his family set sail from Plymouth, England, to duplicate the round-the-world voyage made 200 years earlier by Captain James Cook.",
            ["hornbill", "were-not-afraid-to-die", "comprehension"],
            hints=["The voyage copied an English explorer's route of 200 years earlier."],
        ),
        sa(
            "The wave of 2 January",
            "Describe what the huge wave did to the narrator and to Suzanne.",
            "What happened to the narrator and to Suzanne when the huge wave hit Wavewalker on 2 January? Give one injury or event for each.",
            [
                ("the narrator was thrown overboard or hurt", ["cracked ribs", "left ribs cracked", "ribs cracked", "broken ribs", "thrown overboard", "overboard", "smashed into the wheel", "head hit the wheel", "hit the wheel"]),
                ("a lifeline saved him", ["lifeline", "life line", "rope", "saved him", "saved by a lifeline"]),
                ("Suzanne was injured", ["bump above her eyes", "black eyes", "cut on her arm", "cut on the arm", "deep cut", "suzanne was injured", "sue was injured", "bump above her eye"]),
            ],
            "The wave threw the narrator overboard; a lifeline saved him, but his head smashed into the wheel and his left ribs cracked. Suzanne was thrown about the cabin and got a bump above her eyes, two black eyes and a deep cut on her arm.",
            ["hornbill", "were-not-afraid-to-die", "comprehension"],
            difficulty="medium",
            hints=["The narrator was saved by a lifeline. Check Sue's injuries in the summary."],
        ),
        sa(
            "Jonathan's words give the story its title",
            "Explain the title words spoken by six-year-old Jonathan.",
            "What did Jonathan say when he was asked if the children were afraid of dying, and what effect did his words have on the narrator?",
            [
                ("not afraid to die", ["not afraid", "aren't afraid", "are not afraid", "afraid to die", "not afraid of dying"]),
                ("together", ["together", "all be together"]),
                ("courage gave the narrator strength", ["courage", "strength", "new strength", "hope", "confidence", "gave him strength"]),
            ],
            "Jonathan said, 'We aren't afraid of dying if we can all be together — you and Mummy, Sue and I.' His courage moved the narrator and gave him new strength to fight on.",
            ["hornbill", "were-not-afraid-to-die", "theme"],
            hints=["The title comes directly from Jonathan's sentence."],
        ),
    ],
    "discovering-tut": [
        sa(
            "The discovery of Tutankhamun's tomb",
            "Name the discoverer, the place and the year.",
            "Who discovered Tutankhamun's tomb, where was it found, and in which year?",
            [
                ("Howard Carter", ["howard carter", "carter"]),
                ("Valley of the Kings", ["valley of the kings", "valley of kings"]),
                ("1922", ["1922", "in 1922"]),
            ],
            "The British archaeologist Howard Carter discovered the tomb in the Valley of the Kings in 1922.",
            ["hornbill", "discovering-tut", "comprehension"],
            hints=["The tomb was found in Egypt, in the Valley of the Kings."],
        ),
        sa(
            "What the 2005 CT scan showed",
            "State the medical finding of the 2005 scan and what it did not settle.",
            "What did the CT scan of Tutankhamun's mummy in 2005 show, and what question about him does it still leave open?",
            [
                ("CT scan", ["ct scan", "3d scan", "scan", "computed tomography"]),
                ("a fracture in the left thigh", ["fracture", "fractured thigh", "broken thigh", "fracture in the left thigh", "fractured leg", "broken leg", "thigh"]),
                ("the cause of death is still uncertain", ["cause of death", "how he died", "death remains uncertain", "cause of his death", "mystery of his death", "still uncertain", "remains uncertain"]),
            ],
            "The 3D CT scan in 2005 showed a fracture in the left thigh of the mummy. The exact cause of Tutankhamun's death still remains uncertain.",
            ["hornbill", "discovering-tut", "comprehension"],
            difficulty="medium",
            hints=["The lesson's key facts table lists the 2005 finding: a fracture in the left thigh."],
        ),
    ],
    "the-adventure": [
        sa(
            "The other world at Panipat",
            "Contrast the Battle of Panipat in Gaitonde's world and in the world he visited.",
            "In Gaitonde's own world the Marathas lost the Battle of Panipat. What was different in the world he visited on the train? Mention the result of the battle and the fate of Vishwasrao.",
            [
                ("the Marathas won", ["marathas won", "marathas were victorious", "maratha victory", "marathas defeated abdali", "abdali was routed", "abdali lost", "marathas win", "marathas had won"]),
                ("Vishwasrao survived", ["vishwasrao survived", "vishwasrao lived", "vishwasrao did not die", "vishwasrao narrowly missed the bullet", "bullet missed vishwasrao", "vishwasrao was alive", "missed the bullet", "vishwasrao escaped"]),
                ("Bombay was a British outpost", ["british raj", "british rule", "british outpost", "british", "held on lease", "leased", "east india house"]),
            ],
            "In the world Gaitonde visited, the Marathas won at Panipat: Abdali was routed, and Vishwasrao survived because the bullet narrowly missed him. Bombay was a small British outpost held on lease, where East India House still stood.",
            ["hornbill", "the-adventure", "comprehension"],
            difficulty="medium",
            hints=["In the other world's volume five, the Marathas won and Vishwasrao escaped the bullet."],
        ),
        sa(
            "Deshpande's scientific explanation",
            "Name the two theories Deshpande uses and what may have triggered the experience.",
            "Which two scientific ideas does Rajendra Deshpande use to explain Gaitonde's experience, and what does he suggest may have been the trigger?",
            [
                ("catastrophe theory", ["catastrophe theory"]),
                ("quantum theory or many worlds", ["quantum theory", "lack of determinism in quantum theory", "quantum", "many-worlds", "many worlds"]),
                ("the accident", ["accident", "hit by a truck", "truck", "injured", "injury"]),
            ],
            "Deshpande uses catastrophe theory and the lack of determinism in quantum theory (the many-worlds view). He suggests that the accident in which Gaitonde was hit by a truck may have triggered the switch between worlds.",
            ["hornbill", "the-adventure", "theme"],
            hints=["One theory is about small events deciding big outcomes; the other comes from quantum physics."],
        ),
    ],
    "silk-road": [
        sa(
            "The goal of the journey",
            "Name the mountain Middleton is heading for and explain the kora.",
            "Which mountain was Nick Middleton heading for, in which region, and what is the kora?",
            [
                ("Mount Kailash", ["mount kailash", "mt kailash", "kailash", "kailas"]),
                ("Tibet", ["tibet", "tibetan plateau", "changtang", "silk road"]),
                ("kora is the sacred circuit", ["sacred circuit", "circuit", "pilgrimage circuit", "circumambulation", "parikrama", "walk around the mountain"]),
            ],
            "Middleton was travelling across Tibet on the Silk Road towards Mount Kailash. The kora is the sacred circuit of the mountain, a pilgrimage walk around it.",
            ["hornbill", "silk-road", "comprehension"],
            hints=["The kora is a walk all the way around the mountain."],
        ),
        sa(
            "Companions and wildlife on the Changtang",
            "Name Middleton's driver, one interpreter and the wild herd animal of the plateau.",
            "Name Middleton's driver, the interpreter who travelled with him, and the wild herd animal that grazes on the Changtang.",
            [
                ("Tsetan", ["tsetan"]),
                ("Daniel", ["daniel"]),
                ("kyang (wild ass)", ["kyang", "wild ass", "wild asses"]),
            ],
            "His driver was Tsetan. Daniel was the interpreter who travelled with them and turned back at Hor. On the Changtang they saw gazelles and great herds of the wild ass, the kyang.",
            ["hornbill", "silk-road", "comprehension"],
            hints=["The interpreter leaves the party at Hor."],
        ),
    ],
}
