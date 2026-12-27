"""Module 4 — Correlation."""

MODULE = {
    "slug": "correlation",
    "title": "Correlation",
    "description": (
        "Positive, negative and zero correlation, scatter diagrams, Karl "
        "Pearson's coefficient and Spearman's rank correlation with worked "
        "calculations."
    ),
    "objectives": [
        "Define correlation and classify its types",
        "Read correlation from a scatter diagram",
        "Compute Karl Pearson's coefficient of correlation",
        "Compute Spearman's rank correlation and interpret it",
    ],
    "estimated_duration_minutes": 150,
    "lessons": [
        {
            "slug": "karl-pearson-and-spearman-correlation",
            "title": "Karl Pearson and Spearman Rank Correlation",
            "description": (
                "How two variables move together, two ways to measure the "
                "relationship, and what the coefficient does and does not prove."
            ),
            "difficulty": "intermediate",
            "minutes": 55,
            "tags": ["correlation", "karl-pearson", "spearman", "statistics"],
            "objectives": [
                "Explain positive, negative and zero correlation",
                "Use scatter diagrams to judge correlation",
                "Compute Karl Pearson's r",
                "Compute Spearman's rank correlation and interpret the result",
            ],
            "content": r'''# Karl Pearson and Spearman Rank Correlation

**Correlation** is a statistical tool that shows whether two variables move together and how strongly. For example, height and weight of students, or price and quantity demanded of a good.

## Types of correlation

- **Positive correlation:** both variables move in the same direction. As temperature rises, ice-cream sales rise.
- **Negative correlation:** one rises while the other falls. As price rises, quantity demanded falls.
- **Zero (no) correlation:** the variables do not move together.

On **direction** and **degree**, correlation can be **linear** (straight-line movement) or **non-linear** (curved). A **scatter diagram** plots each pair as a point; points clustered along an upward line suggest positive correlation, a downward line negative, and a random cloud no correlation.

## Karl Pearson's coefficient of correlation

Denoted by r, it measures the degree of **linear** relationship between two variables:

```text
r = Σxy / sqrt(Σx² × Σy²)
```

where x = X - X̄ and y = Y - Ȳ are deviations from the means. Another form:

```text
r = [n ΣXY - ΣX ΣY] / sqrt([n ΣX² - (ΣX)²] × [n ΣY² - (ΣY)²])
```

The value of r always lies between **-1 and +1**.

- r = +1: perfect positive correlation.
- r = -1: perfect negative correlation.
- r = 0: no linear correlation.

### Worked example

Given Σx² = 40, Σy² = 90 and Σxy = 54 for a set of observations:

```text
r = 54 / sqrt(40 × 90) = 54 / sqrt(3600) = 54 / 60 = 0.9
```

r = 0.9 means a strong positive linear relationship.

**Properties and caution:** r is independent of the units of measurement and is symmetric (the correlation between X and Y equals that between Y and X). Correlation does **not** prove causation: a third variable may drive both, as both ice-cream sales and drowning deaths rise in summer.

## Spearman's rank correlation

When data are qualitative, such as beauty ranks or rankings of performance, values can be converted to ranks. The formula is:

```text
rs = 1 - [6 Σd²] / [n(n² - 1)]
```

where d is the difference between the ranks of each item in the two series and n is the number of items. If ties occur, give each tied value the average of the ranks they would have taken.

### Worked example

| Item | Rank in X | Rank in Y | d | d² |
|---|---|---|---|---|
| A | 1 | 2 | -1 | 1 |
| B | 2 | 1 | 1 | 1 |
| C | 3 | 4 | -1 | 1 |
| D | 4 | 3 | 1 | 1 |
| Total | | | | 4 |

Here Σd² = 4 for n = 4, so

```text
rs = 1 - [6 × 4] / [4(16 - 1)] = 1 - 24/60 = 1 - 0.4 = 0.6
```

The ranks agree fairly strongly and positively.

## Common mistakes

- Treating a high r as proof of cause and effect. r only measures association.
- Using Pearson's r for ranked qualitative data where Spearman is appropriate.
- Forgetting to give average ranks to tied values before computing d.

## Quick revision

Correlation: positive, negative, zero. Scatter diagram shows the direction. Pearson r = Σxy / sqrt(Σx²Σy²), lies between -1 and 1, measures linear relation. Spearman rs = 1 - 6Σd²/[n(n²-1)] for ranks. Correlation is not causation.
''',
            "resources": [
                {
                    "title": "NCERT — Statistics for Economics, Class XI (Correlation)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "Ministry of Statistics and Programme Implementation",
                    "url": "https://www.mospi.gov.in/",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Spearman rank correlation with four items",
                    "description": "Apply the rank correlation formula.",
                    "instructions": (
                        "For four items, the squared differences of ranks give "
                        "Σd² = 2. Compute Spearman's rank correlation coefficient rs. "
                        "Give your answer to two decimal places."
                    ),
                    "type": "numeric_answer",
                    "difficulty": "medium",
                    "language": "economics",
                    "starter": "n = 4, Σd² = 2\nrs = 1 - 6Σd² / [n(n² - 1)] = ?\n",
                    "solution": "rs = 1 - 6(2) / [4(16 - 1)] = 1 - 12/60 = 1 - 0.2 = 0.8",
                    "tests": "",
                    "answer_spec": {
                        "value": 0.8,
                        "tolerance": 0.01,
                        "unit": "",
                        "label": "Spearman's rank correlation",
                        "decimals": 2,
                    },
                    "hints": [
                        "n(n² - 1) = 4 × 15 = 60.",
                        "Substitute Σd² = 2 and simplify.",
                    ],
                    "points": 10,
                    "minutes": 6,
                    "tags": ["spearman", "rank-correlation"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 4 Assessment — Correlation",
        "description": "Types of correlation, scatter diagrams, Pearson r and Spearman rs.",
        "passing_score": 70,
        "questions": [
            {
                "content": "When price rises and quantity demanded falls, the correlation between them is:",
                "options": [
                    ("Negative", True),
                    ("Positive", False),
                    ("Zero", False),
                    ("Perfectly positive", False),
                ],
                "explanation": "The variables move in opposite directions, so the correlation is negative.",
            },
            {
                "content": "The value of Karl Pearson's coefficient of correlation lies between:",
                "options": [
                    ("-1 and +1", True),
                    ("0 and 1", False),
                    ("-1 and 0", False),
                    ("0 and 100", False),
                ],
                "explanation": "r ranges from -1 (perfect negative) through 0 (no linear relation) to +1 (perfect positive).",
            },
            {
                "content": "If Σx² = 50, Σy² = 32 and Σxy = 32, then r equals:",
                "options": [
                    ("0.8", True),
                    ("0.64", False),
                    ("0.9", False),
                    ("0.5", False),
                ],
                "explanation": "r = 32 / sqrt(50 × 32) = 32 / sqrt(1600) = 32/40 = 0.8.",
            },
            {
                "content": "Spearman's rank correlation is most suitable when:",
                "options": [
                    ("Data are qualitative or expressed as ranks", True),
                    ("Data are measured in rupees", False),
                    ("One variable is time", False),
                    ("You need to prove causation", False),
                ],
                "explanation": "Spearman's method works with ranks, for example ranking of performance or beauty.",
            },
            {
                "content": "A strong positive correlation between ice-cream sales and drowning deaths in summer shows that:",
                "options": [
                    ("A third factor (hot weather) may influence both; correlation is not causation", True),
                    ("Eating ice cream causes drowning", False),
                    ("The two variables must be in the same units", False),
                    ("The correlation coefficient must be zero", False),
                ],
                "explanation": "Spurious correlation can come from a common cause; association does not establish cause and effect.",
            },
            {
                "content": "In a scatter diagram, points that cluster along a downward-sloping straight line show:",
                "options": [
                    ("A strong negative linear correlation", True),
                    ("No correlation", False),
                    ("A strong positive linear correlation", False),
                    ("A non-linear positive correlation", False),
                ],
                "explanation": "A downward trend means as one variable rises, the other falls: negative correlation.",
            },
        ],
    },
    "projects": [],
}
