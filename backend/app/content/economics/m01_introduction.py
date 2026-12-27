"""Module 1 — Introduction to Economics and the Central Problems."""

MODULE = {
    "slug": "introduction-to-economics",
    "title": "Introduction: Central Problems and the PPF",
    "description": (
        "What economics studies, why scarcity forces choices, how opportunity "
        "cost and the production possibility frontier model those choices, and "
        "the difference between micro and macro economics."
    ),
    "objectives": [
        "Define economics and distinguish microeconomics from macroeconomics",
        "Explain the three central problems of an economy",
        "Use the production possibility frontier and opportunity cost",
        "Distinguish positive from normative economics",
    ],
    "estimated_duration_minutes": 130,
    "lessons": [
        {
            "slug": "central-problems-and-production-possibility-frontier",
            "title": "Central Problems and the Production Possibility Frontier",
            "description": (
                "Scarcity and choice, the three central problems, opportunity cost "
                "with a full PPF table and diagram, and the meaning of positive and "
                "normative economics."
            ),
            "difficulty": "beginner",
            "minutes": 50,
            "tags": ["scarcity", "ppf", "opportunity-cost", "micro-macro"],
            "objectives": [
                "Explain scarcity, choice and the central problems",
                "Compute opportunity cost from a production possibility schedule",
                "Draw and interpret a PPF and explain why it is concave",
                "Distinguish positive and normative statements",
            ],
            "content": r'''# Central Problems and the Production Possibility Frontier

**Economics** studies how people and societies use **scarce resources** with alternative uses to satisfy unlimited wants. Because resources are scarce, every choice means giving something up. Adam Lionel Robbins described economics as the science of human behaviour concerned with the allocation of scarce means among competing ends.

## Microeconomics and macroeconomics

- **Microeconomics** studies individual units: a consumer, a household, a firm, a market for one good. Examples: price of wheat, demand for tea, a firm's output.
- **Macroeconomics** studies the economy as a whole: national income, aggregate demand, inflation, unemployment, growth. Examples: effect of a budget on total output.

## Three central problems of an economy

1. **What to produce and in what quantities?** Should land produce wheat or cotton? Goods are consumer goods (for direct use) or capital goods (used to make other goods).
2. **How to produce?** Choose production techniques: labour-intensive (more workers, less machinery) or capital-intensive (more machinery). A country with plenty of labour may choose labour-intensive methods.
3. **For whom to produce?** How is output divided among people? This is the problem of distribution.

Every economy faces these problems: a market economy answers them through prices, a centrally planned economy through a planning authority, and a mixed economy (like India) through both.

## Opportunity cost

**Opportunity cost** is the value of the next best alternative forgone. If a field can grow either wheat or sugarcane, and the farmer chooses sugarcane, the wheat that could have been grown on the next-best use is the opportunity cost.

## Production possibility frontier (PPF)

The **PPF** is a curve showing all combinations of two goods an economy can produce with full and efficient use of its given resources and technology.

Suppose the economy can produce wheat and cloth as follows:

| Combination | Wheat (lakh tonnes) | Cloth (lakh metres) |
|---|---|---|
| A | 0 | 30 |
| B | 10 | 27 |
| C | 20 | 22 |
| D | 30 | 15 |
| E | 40 | 0 |

Moving from A to B gives 10 extra wheat at the cost of 3 cloth. The opportunity cost of the first 10 lakh tonnes of wheat is 3 lakh metres of cloth. Moving from D to E gives the last 10 lakh tonnes of wheat at the cost of 15 lakh metres of cloth. The opportunity cost rises because resources are **not equally suited** to both goods: land good for wheat may be poor for cotton.

This rising opportunity cost is why the PPF is **concave to the origin** (bowed outward) as drawn below.

```text
Wheat
  ^
40|                                  * E
  |                          *
30|                    *
  |              *
20|        *
  |   *
10|*
  *-----------------------------------> Cloth
  0   5   10   15   20   25   30
```

Points on the curve (A to E) are **efficient** production points. A point **inside** the curve, such as (10 wheat, 15 cloth), shows unemployment or inefficiency: more of one good can be produced without giving up the other. A point **outside** the curve cannot be reached with present resources and technology.

**Shifts of the PPF:** if resources increase, technology improves or new resources are found, the PPF shifts to the right. A fall in resources or a natural disaster shifts it to the left.

## Growth and the PPF

An economy that devotes more resources to capital goods at the cost of consumer goods today may enjoy a larger PPF in future. This is the idea of growth: sacrificing present consumption can buy faster future growth.

## Positive and normative economics

- **Positive economics** studies "what is": it can be tested with data, for example "the price of onions rose 20 per cent in October".
- **Normative economics** studies "what ought to be": it involves value judgements, for example "the government must cap the price of onions".

## Common mistakes

- Saying a point inside the PPF shows scarcity. It shows **inefficiency or unemployment**; the boundary itself shows scarcity.
- Adding the opportunity cost of one good to another rather than stating it as units of the sacrificed good.
- Treating a normative statement as positive because it contains a number. A statement about what ought to be is normative even with figures.

## Quick revision

Scarcity -> choice -> three central problems: what, how, for whom. Opportunity cost = next best alternative forgone. PPF: boundary of achievable combinations; concave because of rising opportunity cost; inside = inefficiency; shift out = growth. Micro = single units; macro = economy-wide. Positive = what is; normative = what ought to be.
''',
            "resources": [
                {
                    "title": "NCERT — Statistics for Economics, Class XI (Chapter 1)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "NCERT — Indian Economic Development, Class XI",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
            ],
            "exercises": [
                {
                    "title": "Opportunity cost on a production possibility schedule",
                    "description": "Read the opportunity cost of moving along the PPF.",
                    "instructions": (
                        "An economy producing two goods moves from a combination of "
                        "60 units of good Y and 100 units of good X to a combination "
                        "of 50 units of good Y and 120 units of good X. What is the "
                        "opportunity cost of producing the extra 20 units of X, "
                        "measured in units of good Y?"
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "economics",
                    "starter": "Y falls from 60 to 50\nX rises from 100 to 120\nOpportunity cost (in units of Y) = ?\n",
                    "solution": "Good Y falls by 60 - 50 = 10 units when X rises from 100 to 120. Opportunity cost = 10 units of good Y.",
                    "tests": "",
                    "answer_spec": {
                        "value": 10,
                        "tolerance": 0,
                        "unit": "units of Y",
                        "label": "Opportunity cost",
                        "decimals": 0,
                    },
                    "hints": ["Measure how much of Y is given up for the extra X."],
                    "points": 10,
                    "minutes": 4,
                    "tags": ["opportunity-cost", "ppf"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 1 Assessment — Introduction and Central Problems",
        "description": "Scarcity, central problems, PPF, opportunity cost, micro and macro.",
        "passing_score": 70,
        "questions": [
            {
                "content": "The central problems of an economy arise mainly because:",
                "options": [
                    ("Human wants are unlimited while resources are scarce and have alternative uses", True),
                    ("Governments impose taxes", False),
                    ("People save money in banks", False),
                    ("Firms want to earn profit", False),
                ],
                "explanation": "Scarcity of resources relative to unlimited wants, with alternative uses, forces choices.",
            },
            {
                "content": "A point inside the production possibility frontier shows:",
                "options": [
                    ("Inefficient use of resources or unemployment", True),
                    ("Efficient production of both goods", False),
                    ("A combination that is impossible to produce", False),
                    ("An increase in technology", False),
                ],
                "explanation": "Inside the curve the economy can produce more of one good without reducing the other, so resources are not fully used.",
            },
            {
                "content": "The PPF is concave to the origin because:",
                "options": [
                    ("Opportunity cost increases as production of one good rises", True),
                    ("Opportunity cost is zero", False),
                    ("Resources are equally suited to both goods", False),
                    ("Demand is unlimited", False),
                ],
                "explanation": "Resources are not equally efficient in both uses, so each extra unit of one good costs more of the other.",
            },
            {
                "content": "Which statement is normative?",
                "options": [
                    ("The government should provide free textbooks to all students", True),
                    ("National income grew at 7 per cent last year", False),
                    ("The price of rice fell between June and July", False),
                    ("Unemployment rose to 8 per cent", False),
                ],
                "explanation": "It is a value judgement about what ought to be, so it is normative.",
            },
            {
                "content": "A tax on imports is likely to be studied in:",
                "options": [
                    ("Microeconomics only", True),
                    ("Macroeconomics only", False),
                    ("Both micro and macro", False),
                    ("Normative economics only", False),
                ],
                "explanation": "A tax on one good's imports affects that market's price and quantity, which is a microeconomic question.",
            },
            {
                "content": "If an economy uses more of its resources to produce capital goods, the likely long-run effect is:",
                "options": [
                    ("The PPF shifts outward in future", True),
                    ("The PPF shifts inward in future", False),
                    ("The PPF remains unchanged forever", False),
                    ("Opportunity cost becomes zero", False),
                ],
                "explanation": "Capital goods raise future productive capacity, so the PPF shifts right over time.",
            },
        ],
    },
    "projects": [],
}
