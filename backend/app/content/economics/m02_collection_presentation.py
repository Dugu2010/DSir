"""Module 2 — Collection, Organisation and Presentation of Data."""

MODULE = {
    "slug": "collection-organisation-presentation-of-data",
    "title": "Collection, Organisation and Presentation of Data",
    "description": (
        "Primary and secondary data, sampling and census methods, frequency "
        "distributions, tables, bar diagrams, pie charts, histograms and ogives."
    ),
    "objectives": [
        "Distinguish primary from secondary data and know their sources",
        "Explain census and sampling methods, including sampling error and bias",
        "Construct frequency distributions and class intervals",
        "Present data with tables and diagrams and interpret them",
    ],
    "estimated_duration_minutes": 140,
    "lessons": [
        {
            "slug": "data-sources-frequency-distributions-and-diagrams",
            "title": "Data: Sources, Frequency Distributions and Diagrams",
            "description": (
                "How to collect trustworthy data, turn raw numbers into a frequency "
                "distribution, and choose the right diagram for a table."
            ),
            "difficulty": "beginner",
            "minutes": 55,
            "tags": ["data-collection", "frequency-distribution", "diagrams", "sampling"],
            "objectives": [
                "Distinguish primary and secondary data",
                "Compare census and sample methods",
                "Construct class intervals and a frequency distribution",
                "Draw and interpret bar diagrams, histograms, pie charts and ogives",
            ],
            "content": r'''# Data: Sources, Frequency Distributions and Diagrams

**Data** are facts expressed in numbers or symbols. **Statistics** is the collection, organisation, presentation, analysis and interpretation of data.

## Primary and secondary data

- **Primary data** are collected for the first time by the investigator for a specific purpose: through direct personal interviews, telephone or internet surveys, questionnaires by mail, or observation by investigators.
- **Secondary data** were collected by someone else and are reused. Sources: government publications (Census, Economic Survey, NSSO reports), publications of banks and companies, journals, newspapers and websites.

Before using secondary data, check its **reliability, suitability and adequacy**: who collected it, why, when, how and how old it is.

## Census versus sample method

- **Census (complete enumeration):** every unit of the population is studied. Accurate but expensive and slow; used for the national census and small studies.
- **Sample method:** a part of the population is studied and conclusions drawn. Faster and cheaper, but results carry **sampling error**. More representative if the sample is large and unbiased.

**Sampling error** is the difference between a sample estimate and the true population value. **Non-sampling errors** arise from bad questions, recording mistakes, non-response or biased investigators, and can occur in both census and sample methods.

## Organising data

Raw data are arranged in **ascending or descending order** to form an array. Grouping data into **class intervals** makes the pattern clear.

Key terms:

- **Class limits** (10-20): lower limit 10, upper limit 20.
- **Class mark (mid-point)** = (lower + upper) / 2. For 30-40, mark = 35.
- **Class width** = upper limit - lower limit (with continuous classes).
- **Frequency** = number of observations in a class.

**Exclusive method:** the upper limit is excluded from the class; 20 goes into 20-30, not 10-20. **Inclusive method:** both limits are included; adjustments are made before drawing a histogram.

Example: test marks of 30 students grouped as:

| Marks | Number of students (frequency) |
|---|---|
| 0-10 | 2 |
| 10-20 | 6 |
| 20-30 | 10 |
| 30-40 | 8 |
| 40-50 | 4 |

**Cumulative frequency** adds frequencies upward or downward. "Less than 30" students = 2 + 6 + 10 = 18.

## Presentation: tables

A good table has a title, stub (row headings), caption (column headings), body, unit of measurement and source. Tables make comparisons easy and save space.

## Presentation: diagrams

- **Bar diagram:** rectangular bars of equal width separated by gaps, showing values of different categories. A **component bar diagram** shows parts of a total inside one bar.
- **Pie chart:** a circle divided into sectors; the angle of a sector = (value of component / total) × 360 degrees.
- **Histogram:** adjoining rectangles drawn over continuous class intervals; the area of each rectangle represents frequency. It is the graph of a frequency distribution.
- **Frequency polygon:** join the mid-points of the tops of histogram bars, or plot class marks against frequency.
- **Ogive (cumulative frequency curve):** a "less than" ogive plotted from lower limits with cumulative frequencies, or a "more than" ogive from upper limits. Ogives read the median and quartiles.

**Worked pie chart:** in a family budget of ₹24,000, food is ₹10,000.

```text
Angle for food = (10,000 / 24,000) × 360 = 150 degrees
```

## Common mistakes

- Removing the gaps in a plain bar diagram. Gaps distinguish it from a histogram.
- Using unadjusted inclusive classes in a histogram. Inclusive classes must first be converted to exclusive intervals.
- Calling all questionnaire-based studies primary data. A questionnaire reused from an old study gave secondary data to the new user.

## Quick revision

Primary: first-hand; secondary: reused, check reliability, suitability, adequacy. Census: all units, costly; sample: faster, sampling error. Class mark = (L + U)/2. Exclusive excludes upper limit. Diagrams: bar (categories), histogram (continuous classes), pie (angle = value/total × 360), ogive (cumulative frequency).
''',
            "resources": [
                {
                    "title": "NCERT — Statistics for Economics, Class XI (Chapter 2-3)",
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
                    "title": "Class mark of a continuous class",
                    "description": "Compute the mid-point of an exclusive class interval.",
                    "instructions": (
                        "In a frequency distribution with exclusive classes, the class "
                        "interval 30-40 has a class mark equal to what value?"
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "economics",
                    "starter": "Class limits: 30 and 40\nClass mark = (L + U) / 2 = ?\n",
                    "solution": "Class mark = (30 + 40) / 2 = 35",
                    "tests": "",
                    "answer_spec": {
                        "value": 35,
                        "tolerance": 0,
                        "unit": "",
                        "label": "Class mark",
                        "decimals": 0,
                    },
                    "hints": ["Add the two limits and divide by 2."],
                    "points": 5,
                    "minutes": 3,
                    "tags": ["class-mark", "statistics"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 2 Assessment — Collection, Organisation and Presentation of Data",
        "description": "Primary and secondary data, sampling, frequency distributions and diagrams.",
        "passing_score": 70,
        "questions": [
            {
                "content": "Data collected by the investigator for the first time from respondents is called:",
                "options": [
                    ("Primary data", True),
                    ("Secondary data", False),
                    ("Census data", False),
                    ("Published data", False),
                ],
                "explanation": "First-hand data collected for a specific purpose are primary data.",
            },
            {
                "content": "Which method of data collection studies every unit of the population?",
                "options": [
                    ("Census method", True),
                    ("Sample method", False),
                    ("Random survey", False),
                    ("Pilot survey", False),
                ],
                "explanation": "The census method covers all units; the sample method covers only a part.",
            },
            {
                "content": "In the exclusive method of classification with intervals 10-20, 20-30, the value 20 is included in:",
                "options": [
                    ("The class 20-30", True),
                    ("The class 10-20", False),
                    ("Both classes", False),
                    ("Neither class", False),
                ],
                "explanation": "Exclusive classes exclude the upper limit, so 20 belongs to the next class, 20-30.",
            },
            {
                "content": "A diagram that uses adjacent rectangles whose area represents frequency is a:",
                "options": [
                    ("Histogram", True),
                    ("Pie chart", False),
                    ("Plain bar diagram", False),
                    ("Pictogram", False),
                ],
                "explanation": "Histograms are drawn for continuous frequency distributions with no gaps between bars.",
            },
            {
                "content": "In a pie chart of a family's monthly expenditure of ₹30,000, the angle for rent of ₹7,500 is:",
                "options": [
                    ("90 degrees", True),
                    ("75 degrees", False),
                    ("60 degrees", False),
                    ("120 degrees", False),
                ],
                "explanation": "(7,500 / 30,000) × 360 = 90 degrees.",
            },
            {
                "content": "The cumulative frequency curve is called:",
                "options": [
                    ("An ogive", True),
                    ("A histogram", False),
                    ("A frequency polygon", False),
                    ("A scatter plot", False),
                ],
                "explanation": "Ogive is the graph of cumulative frequencies and helps locate the median.",
            },
        ],
    },
    "projects": [],
}
