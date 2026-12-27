"""Short-answer practice for Snapshots II (module 5)."""

from .exercises import sa

EXERCISES: dict[str, list[dict]] = {
    "mothers-day": [
        sa(
            "The spell in Mother's Day",
            "Explain how Mrs Fitzgerald helps Mrs Pearson and what changes.",
            "How does Mrs Fitzgerald help Mrs Pearson, what happens after the spell, and what is the result for the family?",
            [
                ("they exchange personalities", ["exchange personalities", "exchanges their personalities", "swap personalities", "their personalities are exchanged", "personalities are exchanged", "exchanged personalities", "swapped personalities", "personalities", "exchanged", "swapped"]),
                ("Mrs Pearson becomes bold and stands up for herself", ["stand up for herself", "stands up for herself", "bold", "confident", "assertive", "self-respect", "firm", "sharp", "speaks up"]),
                ("the family learns to respect her", ["respect", "treat her better", "realise", "realize", "shocked", "forced to see", "see the mother as a person", "learns to value", "value her"]),
            ],
            "Mrs Fitzgerald uses a spell to exchange their personalities, so Mrs Pearson becomes bold. The 'new' Mrs Pearson refuses to be a servant and tells her family to treat her with respect. They are shocked, but they are forced to see her as a person; later the two women exchange back, while Annie keeps her new confidence.",
            ["snapshots", "mothers-day", "theme"],
            difficulty="medium",
            hints=["The spell swaps the two women's personalities, not their bodies."],
        ),
        sa(
            "How the Pearsons treat the mother",
            "Give one concrete example of the family's behaviour towards Mrs Pearson.",
            "Give one example from the play that shows how Mrs Pearson's family treats her, and name the family members involved.",
            [
                ("they expect her to fetch and serve", ["fetch tea", "bring tea", "orders tea", "fetch", "wait on", "waiting on", "serve", "servant", "doormat", "run errands", "tea"]),
                ("George, Doris and Cyril", ["george", "doris", "cyril", "husband", "children", "son", "daughter"]),
                ("she is taken for granted", ["taken for granted", "take her for granted", "takes her for granted", "no thanks", "unappreciated", "does everything for", "no respect", "selfish", "not thanked"]),
            ],
            "Her husband George and her children Doris and Cyril expect her to fetch tea and wait on them. They take her for granted and never thank her for running the house.",
            ["snapshots", "mothers-day", "comprehension"],
            hints=["Think of the first scene: what does George ask for as soon as he comes home?"],
        ),
    ],
    "birth": [
        sa(
            "Dr Andrew refuses to give up",
            "Describe the newborn's condition and what Andrew did to save it.",
            "What was wrong with the baby when it was born, and what did Dr Andrew do to revive it?",
            [
                ("the baby was blue and limp and did not breathe", ["blue", "limp", "did not breathe", "didn't breathe", "not breathing", "no breath", "stillborn", "lifeless"]),
                ("hot and cold water", ["hot and cold water", "hot water and cold water", "hot water", "cold water", "basin of hot water", "dipped"]),
                ("he stimulated the chest and worked the arms and legs", ["stimulates the chest", "stimulated the chest", "stimulated its chest", "chest", "worked its arms and legs", "arms and legs", "rubbed", "rubbing", "rubs"]),
            ],
            "The baby was born blue and limp and did not breathe. Andrew refused to accept that it was dead: he dipped it alternately in hot and cold water, stimulated its chest and worked its arms and legs until the little chest rose and the baby cried.",
            ["snapshots", "birth", "comprehension"],
            hints=["The summary says he used 'a basin of hot water and then cold water' and worked the baby's arms and legs."],
        ),
        sa(
            "The nurse's despair",
            "Explain the part the older nurse plays in Birth.",
            "What was the nurse's attitude when the baby did not breathe, and how did her attitude affect Dr Andrew?",
            [
                ("she gave up and thought the baby was dead", ["gave up", "gave up hope", "thinks the baby is dead", "thinks it is dead", "says the baby is dead", "no hope", "despair", "hopeless", "said it was dead"]),
                ("her despair sets off Andrew", ["contrast", "sets off", "challenges andrew", "makes andrew more determined", "andrew refuses", "opposite", "foil", "against her despair", "pushes andrew"]),
                ("Andrew's determination and perseverance", ["determination", "determined", "perseverance", "persistent", "never give up", "refuses to give up", "refuses to accept", "refused to give up"]),
            ],
            "The experienced nurse gave up hope, said the baby was dead and turned away to attend to the mother. Her despair contrasts with Andrew's youth and determination, and it sets off his refusal to surrender until the baby breathed.",
            ["snapshots", "birth", "character"],
            hints=["The nurse and the young doctor react in opposite ways to the same crisis."],
        ),
    ],
    "the-tale-of-melon-city": [
        sa(
            "How the king comes to be hanged",
            "Trace the chain of events that ends with the king on the noose.",
            "How does the king come to be hanged in The Tale of Melon City? Mention the arch, the passing of blame, and the measuring of the men.",
            [
                ("the arch knocked off his crown", ["arch", "crown", "crown was knocked off", "arch was too low", "the arch was too low", "knocked off his crown", "banged the crown"]),
                ("the blame is passed from one person to another", ["blame", "blamed", "pass the blame", "passing the blame", "chain of blame", "shifts the blame", "shift the blame", "culprit", "builder", "masons", "architect"]),
                ("the noose is high and only the king fits", ["tallest", "tall enough", "measured", "noose", "only one man", "only he was tall", "only the king", "measured one by one"]),
            ],
            "The king's crown was knocked off by the low arch he had ordered built. He orders the builder hanged, then the workmen, the masons and the architect, who all pass the blame until the wisest man blames the arch and the king must hang someone. The noose is set high, every man is measured, and only the king is tall enough.",
            ["snapshots", "melon-city", "comprehension"],
            difficulty="medium",
            hints=["The noose was 'set up somewhat high'."],
        ),
        sa(
            "What the poem satirises",
            "Explain the target of Vikram Seth's satire.",
            "What does The Tale of Melon City satirise? Mention two things.",
            [
                ("false justice and the 'just' king", ["justice", "the just king", "just king", "unjust", "claims to be just", "law", "court"]),
                ("foolish rulers, ministers and empty customs", ["government", "ministers", "rulers", "kingship", "custom", "customs", "blame", "corrupt", "just and placid"]),
                ("the unthinking crowd and the idiot's answer", ["crowd", "mob", "people", "idiot", "fool", "unthinking", "the people's wisdom", "wisdom of the crowd", "melon"]),
            ],
            "It satirises false justice and the king who calls himself 'just and placid' while ordering innocent men to be hanged. It also mocks a government whose ministers and wise men shift blame and follow empty customs, and an unthinking crowd that accepts a melon as its ruler.",
            ["snapshots", "melon-city", "theme"],
            hints=["The king calls himself 'just and placid' — the poem tests that claim."],
        ),
    ],
}
