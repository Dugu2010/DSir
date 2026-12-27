"""Module 3 — Measures of Central Tendency."""

MODULE = {
    "slug": "measures-of-central-tendency",
    "title": "Measures of Central Tendency",
    "description": (
        "Arithmetic mean by three methods, median and quartiles, mode, the "
        "relationship between them, and when each average is the right choice."
    ),
    "objectives": [
        "Compute the arithmetic mean by direct, assumed mean and step-deviation methods",
        "Compute median, mode and quartiles for raw and grouped data",
        "State the empirical relationship between mean, median and mode",
        "Choose an appropriate average and state its merits and limitations",
    ],
    "estimated_duration_minutes": 170,
    "lessons": [
        {
            "slug": "mean-median-mode-and-quartiles",
            "title": "Mean, Median, Mode and Quartiles",
            "description": (
                "Three ways to find the centre of a distribution, with worked "
                "calculations for each and guidance on choosing the right average."
            ),
            "difficulty": "intermediate",
            "minutes": 60,
            "tags": ["mean", "median", "mode", "statistics"],
            "objectives": [
                "Calculate mean by direct, assumed mean and step-deviation methods",
                "Calculate median, quartiles and mode",
                "Apply the empirical relation Mode = 3 Median - 2 Mean",
                "State merits and limitations of each average",
            ],
            "content": r'''# Mean, Median, Mode and Quartiles

A **measure of central tendency** is a single value that represents the centre of a data set. The three common averages are the arithmetic mean, median and mode.

## Arithmetic mean

The mean is the sum of all values divided by their number.

```text
Mean (raw data) = Σx / n
Mean (grouped data, direct) = Σfx / Σf
```

**Example (raw data):** marks 12, 18, 25, 30, 35.

```text
Σx = 120, n = 5, mean = 120 / 5 = 24
```

**Assumed mean method:** choose a value A near the centre, then

```text
Mean = A + Σd / n, where d = x - A
```

Using A = 25: d values are -13, -7, 0, 5, 10, so Σd = -5 and mean = 25 - 1 = 24.

**Step-deviation method:** d' = (x - A) / h, where h is the common class width.

```text
Mean = A + (Σfd' / Σf) × h
```

For grouped data, x is the class mark. Example with classes 10-20, 20-30, 30-40 and frequencies 4, 6, 10:

| Class | f | mark x | fx |
|---|---|---|---|
| 10-20 | 4 | 15 | 60 |
| 20-30 | 6 | 25 | 150 |
| 30-40 | 10 | 35 | 350 |
| Total | 20 | | 560 |

```text
Mean = 560 / 20 = 28
```

**Weighted mean:** when items differ in importance, mean = Σwx / Σw. For marks 60 and 80 with weights 2 and 3: (120 + 240) / 5 = 72.

## Median

The median is the middle value when data are arranged in order. It divides the data into two equal parts; half the items lie below it and half above.

- For **odd n**, median is the value at position (n + 1) / 2.
- For **even n**, median is the mean of the values at positions n/2 and n/2 + 1.

**Example:** 5, 7, 8, 10, 12, 15 (n = 6). Middle positions are 3 and 4, values 8 and 10. Median = (8 + 10) / 2 = 9.

**Grouped data:**

```text
Median = L + [(n/2 - c.f.) / f] × h
```

where L is the lower limit of the median class, c.f. the cumulative frequency of the class before it, f the frequency of the median class and h the class width. **Quartiles** use n/4 for Q1 and 3n/4 for Q3 in the same formula.

## Mode

The mode is the value that occurs most often. For a discrete series with a clear peak, it is easy to spot. For a grouped distribution:

```text
Mode = L + [D1 / (D1 + D2)] × h
```

where D1 = frequency of the modal class minus frequency of the class before it, D2 = frequency of the modal class minus frequency of the class after it, L = lower limit of the modal class, h = class width.

## Relationship between the three

For a moderately skewed distribution:

```text
Mode = 3 Median - 2 Mean
```

If mean = 30 and median = 32, mode = 3(32) - 2(30) = 96 - 60 = 36.

## Choosing the right average

| Average | Merits | Limitations |
|---|---|---|
| Mean | Based on all values; suitable for further algebra | Affected by extreme values; may not be an actual value |
| Median | Not affected by extreme values; can be found for open-end classes | Ignores the size of extreme values; less suited to algebra |
| Mode | Useful for qualitative data and items of common size | May be absent, or two modes may exist; not based on all values |

Use the **mean** when the data are fairly symmetric, the **median** when income or wealth has outliers, and the **mode** when the most common size matters, such as the most demanded shoe size.

## Common mistakes

- Forgetting to arrange the data before finding the median.
- Using n/2 without the cumulative frequency adjustment in the median formula.
- Applying the empirical relation to any distribution. It is an approximate relation for moderately skewed distributions.

## Quick revision

Mean = Σx/n = Σfx/Σf = A + Σfd'/Σf × h. Median = middle value or L + [(n/2 - c.f.)/f]h. Mode = L + [D1/(D1+D2)]h. Empirical: Mode = 3 Median - 2 Mean. Mean uses all values; median resists outliers; mode shows the most frequent value.
''',
            "resources": [
                {
                    "title": "NCERT — Statistics for Economics, Class XI (Chapter 5)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "Ministry of Statistics and Programme Implementation — statistical methods",
                    "url": "https://www.mospi.gov.in/",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Median of an even number of observations",
                    "description": "Average the two middle values of an even set.",
                    "instructions": "Find the median of the observations 5, 7, 8, 10, 12, 15.",
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "economics",
                    "starter": "n = 6, arranged already\nMiddle values = 8 and 10\nMedian = ?\n",
                    "solution": "n = 6, so the median is the mean of the 3rd and 4th values: (8 + 10) / 2 = 9",
                    "tests": "",
                    "answer_spec": {
                        "value": 9,
                        "tolerance": 0,
                        "unit": "",
                        "label": "Median",
                        "decimals": 0,
                    },
                    "hints": ["For even n, take the average of the two middle observations."],
                    "points": 5,
                    "minutes": 3,
                    "tags": ["median", "statistics"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 3 Assessment — Measures of Central Tendency",
        "description": "Mean, median, mode, quartiles and choosing an average.",
        "passing_score": 70,
        "questions": [
            {
                "content": "The arithmetic mean of 10, 20, 30, 40 and 50 is:",
                "options": [
                    ("30", True),
                    ("25", False),
                    ("35", False),
                    ("40", False),
                ],
                "explanation": "Sum = 150, n = 5, mean = 150 / 5 = 30.",
            },
            {
                "content": "Which average is least affected by extreme values?",
                "options": [
                    ("Median", True),
                    ("Arithmetic mean", False),
                    ("Weighted mean", False),
                    ("Geometric mean", False),
                ],
                "explanation": "The median depends on position, not on the size of extreme values, so outliers barely affect it.",
            },
            {
                "content": "If mean = 20 and median = 22, the approximate mode using the empirical relation is:",
                "options": [
                    ("26", True),
                    ("18", False),
                    ("24", False),
                    ("22", False),
                ],
                "explanation": "Mode = 3 Median - 2 Mean = 3(22) - 2(20) = 66 - 40 = 26.",
            },
            {
                "content": "For a grouped distribution, the class mark used in the mean is:",
                "options": [
                    ("Mid-point of the class interval", True),
                    ("Lower limit of the class", False),
                    ("Upper limit of the class", False),
                    ("Class width", False),
                ],
                "explanation": "The mid-point (lower + upper)/2 represents every observation in the class for the calculation.",
            },
            {
                "content": "To find the most common shoe size sold in a shop, the best average is the:",
                "options": [
                    ("Mode", True),
                    ("Mean", False),
                    ("Median", False),
                    ("Quartile", False),
                ],
                "explanation": "The mode is the most frequently occurring value, which is exactly what 'most common size' means.",
            },
            {
                "content": "In the step-deviation method, the formula for the mean is:",
                "options": [
                    ("A + (Σfd' / Σf) × h", True),
                    ("A + Σd / n", False),
                    ("Σfx / Σf", False),
                    ("L + [(n/2 - c.f.)/f] × h", False),
                ],
                "explanation": "Step-deviation uses d' = (x - A)/h and multiplies the average deviation by h.",
            },
        ],
    },
    "projects": [],
}
