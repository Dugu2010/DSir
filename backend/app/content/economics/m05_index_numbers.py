"""Module 5 — Index Numbers."""

MODULE = {
    "slug": "index-numbers",
    "title": "Index Numbers",
    "description": (
        "How index numbers measure changes in prices, cost of living and physical "
        "quantities, with simple, weighted, Laspeyres, Paasche and Fisher methods."
    ),
    "objectives": [
        "Define an index number and state its uses and limitations",
        "Compute simple aggregative and simple average of price relatives",
        "Compute Laspeyres, Paasche and Fisher price index numbers",
        "Explain consumer price index and its link to inflation",
    ],
    "estimated_duration_minutes": 150,
    "lessons": [
        {
            "slug": "constructing-price-index-numbers",
            "title": "Constructing and Reading Index Numbers",
            "description": (
                "Base year, current year and weights: how price index numbers are "
                "built, with a full Laspeyres and Paasche calculation."
            ),
            "difficulty": "intermediate",
            "minutes": 55,
            "tags": ["index-numbers", "laspeyres", "paasche", "inflation"],
            "objectives": [
                "Explain index numbers, base year and price relatives",
                "Compute a simple aggregative index",
                "Compute Laspeyres, Paasche and Fisher indices",
                "Interpret CPI, WPI and inflation",
            ],
            "content": r'''# Constructing and Reading Index Numbers

An **index number** is a statistical device that measures the relative change in a variable or a group of variables between two periods or places. It expresses the current value as a percentage of a base value.

```text
Index for the current year = (Current value / Base value) × 100
```

The **base year** is the reference period; the **current year** is the period compared. A price index of 125 in 2025 with base 2011-12 = 100 means prices are 25 per cent higher than in the base year.

## Uses of index numbers

- Measure changes in the **price level** and the cost of living.
- Deflate money values to find **real** wages or real income.
- Guide government policy on wages, dearness allowance and taxes.
- Measure changes in production or consumption quantities.
- Compare economic conditions across countries.

## Limitations

- Index numbers are **averages**, so they may not represent every item.
- A poor choice of base year, items or weights gives misleading results.
- Prices differ by place and quality, and index numbers may not capture this.
- Comparisons over long periods are unreliable because consumption patterns change.

## Simple aggregative price index

```text
P01 = (Σp1 / Σp0) × 100
```

Example: base year prices (p0) 10, 20, 30; current prices (p1) 12, 25, 36.

```text
Σp1 = 73, Σp0 = 60
P01 = (73 / 60) × 100 = 121.67
```

This simple method ignores the importance of each item. Weighting corrects that.

## Weighted price indices

A commodity with a larger budget share should carry more weight. Weights may be base-year quantities (q0) or current-year quantities (q1).

### Laspeyres price index (base-year quantities as weights)

```text
L = (Σp1q0 / Σp0q0) × 100
```

### Paasche price index (current-year quantities as weights)

```text
P = (Σp1q1 / Σp0q1) × 100
```

### Fisher's ideal index

The geometric mean of Laspeyres and Paasche:

```text
F = sqrt(L × P)
```

### Worked example

| Commodity | p0 | p1 | q0 | q1 | p1q0 | p0q0 | p1q1 | p0q1 |
|---|---|---|---|---|---|---|---|---|
| A | 10 | 12 | 5 | 6 | 60 | 50 | 72 | 60 |
| B | 20 | 25 | 4 | 3 | 100 | 80 | 75 | 60 |
| Total | | | | | 160 | 130 | 147 | 120 |

```text
Laspeyres = (160 / 130) × 100 = 123.08
Paasche = (147 / 120) × 100 = 122.50
Fisher = sqrt(123.08 × 122.50) = sqrt(15,077.3) ≈ 122.79
```

All three show prices in the current year are about 23 per cent higher than in the base year. Laspeyres uses the old basket and tends to overstate; Paasche uses the current basket and tends to understate.

## Consumer price index and inflation

The **Consumer Price Index (CPI)** measures the change in retail prices of a fixed basket of goods and services bought by a typical family. It is used to compute dearness allowance and to measure retail **inflation**.

```text
Inflation rate = [(CPI current - CPI previous) / CPI previous] × 100
```

If CPI rises from 180 to 189, inflation = (9/180) × 100 = 5 per cent. The **Wholesale Price Index (WPI)** tracks prices at the wholesale level, while the CPI tracks retail prices paid by consumers.

## Common mistakes

- Using quantities as weights without checking whether the question gives base-year or current-year quantities.
- Writing an index as a percentage change when it is an index value. 120 means a 20 per cent rise over the base, not a 120 per cent rise.
- Mixing up Laspeyres and Paasche formulas: Laspeyres uses q0, Paasche uses q1.

## Quick revision

Index = (current / base) × 100. Simple aggregative: Σp1/Σp0 × 100. Laspeyres = Σp1q0/Σp0q0 × 100. Paasche = Σp1q1/Σp0q1 × 100. Fisher = sqrt(L × P). CPI measures retail prices; inflation = change in CPI / previous CPI × 100.
''',
            "resources": [
                {
                    "title": "NCERT — Statistics for Economics, Class XI (Index Numbers)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "Ministry of Statistics and Programme Implementation — CPI",
                    "url": "https://www.mospi.gov.in/",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Laspeyres price index",
                    "description": "Apply base-year quantities as weights.",
                    "instructions": (
                        "In the base year, the price of a basket of goods is ₹130 and "
                        "in the current year the same base-year quantities cost ₹160. "
                        "Compute the Laspeyres price index (base year = 100). Give "
                        "your answer to two decimal places."
                    ),
                    "type": "numeric_answer",
                    "difficulty": "medium",
                    "language": "economics",
                    "starter": "Σp0q0 = 130, Σp1q0 = 160\nL = (Σp1q0 / Σp0q0) × 100 = ?\n",
                    "solution": "L = (160 / 130) × 100 = 123.08",
                    "tests": "",
                    "answer_spec": {
                        "value": 123.08,
                        "tolerance": 0.05,
                        "unit": "",
                        "label": "Laspeyres price index",
                        "decimals": 2,
                    },
                    "hints": ["Divide current-year cost of the base basket by base-year cost, then multiply by 100."],
                    "points": 10,
                    "minutes": 5,
                    "tags": ["laspeyres", "index-numbers"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 5 Assessment — Index Numbers",
        "description": "Price index construction, Laspeyres, Paasche, Fisher, CPI and inflation.",
        "passing_score": 70,
        "questions": [
            {
                "content": "A simple aggregative price index where Σp1 = 90 and Σp0 = 72 equals:",
                "options": [
                    ("125", True),
                    ("118", False),
                    ("90", False),
                    ("80", False),
                ],
                "explanation": "P01 = (90 / 72) × 100 = 125.",
            },
            {
                "content": "The Laspeyres price index uses as weights:",
                "options": [
                    ("Base-year quantities", True),
                    ("Current-year quantities", False),
                    ("Base-year prices", False),
                    ("Current-year prices", False),
                ],
                "explanation": "Laspeyres = (Σp1q0 / Σp0q0) × 100, so it uses quantities of the base year.",
            },
            {
                "content": "If the CPI rises from 150 to 165, the rate of inflation is:",
                "options": [
                    ("10 per cent", True),
                    ("15 per cent", False),
                    ("9 per cent", False),
                    ("6.6 per cent", False),
                ],
                "explanation": "(165 - 150) / 150 × 100 = 15/150 × 100 = 10 per cent.",
            },
            {
                "content": "Fisher's ideal index is:",
                "options": [
                    ("The geometric mean of the Laspeyres and Paasche indices", True),
                    ("The arithmetic mean of the Laspeyres and Paasche indices", False),
                    ("The simple aggregative index", False),
                    ("The ratio of current and base prices", False),
                ],
                "explanation": "Fisher = sqrt(L × P), the geometric mean of the two weighted indices.",
            },
            {
                "content": "Which index measures retail prices paid by a typical consumer?",
                "options": [
                    ("Consumer Price Index", True),
                    ("Wholesale Price Index", False),
                    ("Index of Industrial Production", False),
                    ("Simple price relative", False),
                ],
                "explanation": "CPI uses a fixed basket of consumer goods and services at retail prices.",
            },
            {
                "content": "In the base year 2011-12 = 100, a price index of 140 in 2025 means:",
                "options": [
                    ("Prices are 40 per cent higher than in the base year", True),
                    ("Prices rose by 140 per cent", False),
                    ("Prices are 140 times the base year prices", False),
                    ("Prices fell by 40 per cent", False),
                ],
                "explanation": "An index of 140 shows a 40 per cent increase over the base period of 100.",
            },
        ],
    },
    "projects": [],
}
