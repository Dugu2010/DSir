"""Curated local-tutor topic guides for common Class 11 commerce questions.

These notes are compiled from the seeded course chapters and are used only by
the local tutor (they are not seeded into the database and do not change any
lesson, revision sheet or chapter count). Each guide is attached to a real
seeded lesson so its links open real chapters and practice exercises.

A guide is only eligible for a question when every required word group is
present in the question, so it never hijacks a simpler question about one
chapter.
"""

from __future__ import annotations

TUTOR_TOPICS: list[dict] = [
    {
        "key": "journal-entries-and-posting",
        "title": "Journal Entries and Posting",
        "description": "How a journal entry is written and then posted to the ledger.",
        "anchor_lesson_slug": "rules-of-debit-and-credit-and-journal",
        "extra_lesson_slugs": ["ledger-posting-and-balancing"],
        "requires": [["journal"], ["post"]],
        "tags": ["journal", "posting", "ledger", "cbse"],
        "content_markdown": r'''# Journal Entries and Posting

## Journal entries and posting

A **journal entry** records a transaction in the journal, the book of original entry, in date order. It shows the account to be debited, the account to be credited and a short narration. **Posting** is the transfer of each debit and credit from the journal to the correct side of its ledger account, where the account is balanced.

## Key points

- Analyse every transaction into two accounts and decide which is debited and which is credited.
- Write the debit account first with "Dr", then the credit account on the next line starting with "To".
- Give a brief narration in brackets so the entry explains itself.
- Posting: a debit in the journal goes to the debit side of that ledger account; a credit goes to the credit side.
- Balance a ledger account with balance c/d, then bring the balance b/d to the opposite side for the next period.
- The journal is the book of original entry; the ledger is the principal book; the trial balance is prepared from ledger balances.

## Format

```text
JOURNAL
Date     Particulars                         L.F.   Debit (₹)   Credit (₹)
Apr 1    Cash A/c .......................... Dr          50,000
         To Capital A/c                                        50,000
         (Started business with cash)

POSTING TO THE LEDGER
Cash A/c        debit side   50,000
Capital A/c     credit side  50,000
```
''',
    },
    {
        "key": "depreciation-slm-wdv",
        "title": "Depreciation — Straight-Line and Written-Down-Value Methods",
        "description": "Compare the straight-line method and the written-down-value method.",
        "anchor_lesson_slug": "depreciation-and-straight-line-method",
        "extra_lesson_slugs": ["written-down-value-method"],
        "requires": [["straight", "slm"], ["written", "wdv"]],
        "tags": ["depreciation", "slm", "wdv", "cbse"],
        "content_markdown": r'''# Depreciation — Straight-Line and Written-Down-Value Methods

## Straight-line and written-down-value depreciation

**Depreciation** is the systematic allocation of the depreciable cost of a fixed asset over its useful life. The **straight-line method (SLM)** charges an equal amount every year on the original cost. The **written-down-value method (WDV)** charges a fixed percentage on the opening book value, so the annual charge falls each year.

## Key points

- SLM: annual charge = (Cost − Residual value) ÷ Useful life. The charge is the same every year.
- WDV: annual charge = Opening book value × Rate%. The charge is highest in year 1 and falls each year.
- Both methods charge the same total depreciation over the asset's life when the residual value is the same.
- SLM gives an equal burden each year; WDV gives a heavier burden in the early years.
- Do not depreciate below the residual value. A part-year asset is pro-rated for the months it was used.
- Entry each year: Depreciation A/c Dr, To Asset A/c (or To Provision for Depreciation A/c).

## Formula

```text
SLM: Annual depreciation = (Cost − Residual value) / Useful life
WDV: Depreciation = Opening book value × Rate%
     Closing book value = Opening book value − Depreciation
```

## Example

```text
Machine cost ₹1,00,000; residual value ₹10,000; useful life 3 years; WDV rate 20%
SLM: ₹30,000 each year (3 × 30,000 = 90,000)
WDV: Year 1 ₹20,000; Year 2 ₹16,000; Year 3 ₹12,800
```
''',
    },
    {
        "key": "demand-supply-shifts",
        "title": "Demand and Supply Shifts",
        "description": "What shifts demand and supply curves and what each shift does to equilibrium.",
        "anchor_lesson_slug": "consumer-equilibrium-demand-and-elasticity",
        "extra_lesson_slugs": [
            "production-costs-revenue-and-supply",
            "market-equilibrium-price-controls",
        ],
        "requires": [["demand"], ["supply"], ["shift"]],
        "tags": ["demand", "supply", "shift", "equilibrium", "cbse"],
        "content_markdown": r'''# Demand and Supply Shifts

## Demand and supply shifts

A **shift of the demand curve** means buyers want more or less at every price because of a non-price factor; a rightward shift is an increase in demand and a leftward shift is a decrease. A **shift of the supply curve** means sellers offer more or less at every price because of a non-price factor; a rightward shift is an increase in supply and a leftward shift is a decrease. A change in the good's own price causes a movement along the curve, not a shift.

## Key points

- Demand shifts: income (normal and inferior goods), price of substitutes and complements, tastes, population and expectations.
- Supply shifts: input costs, technology, taxes and subsidies, weather, number of sellers, prices of related goods and expectations.
- Demand increases (right shift): equilibrium price rises and quantity rises. Demand decreases: price falls and quantity falls.
- Supply increases (right shift): equilibrium price falls and quantity rises. Supply decreases: price rises and quantity falls.
- When both curves shift, the change in quantity is predictable in some cases but the price change can be uncertain; compare the size of the two shifts.

## Example

```text
Event                 Equilibrium price   Equilibrium quantity
Demand increases      rises               rises
Demand decreases      falls               falls
Supply increases      falls               rises
Supply decreases      rises               falls
Both increase         uncertain           rises
Both decrease         uncertain           falls
```
''',
    },
    {
        "key": "cost-vs-financial-accounting",
        "title": "Cost Accounting vs Financial Accounting",
        "description": "The purpose, users and reports of cost accounting compared with financial accounting.",
        "anchor_lesson_slug": "meaning-objectives-and-users-of-accounting",
        "extra_lesson_slugs": [],
        "requires": [["cost"], ["financial"], ["account"]],
        "tags": ["cost-accounting", "financial-accounting", "cbse"],
        "content_markdown": r'''# Cost Accounting vs Financial Accounting

## Cost accounting vs financial accounting

**Financial accounting** records all business transactions in money terms to prepare the profit and loss account and balance sheet, mainly for owners, investors, banks and tax authorities. **Cost accounting** records, classifies and analyses the cost of materials, labour and overheads to find the cost per product, job or service and to control costs for internal management.

## Key points

- Users: financial accounting serves external users; cost accounting serves internal management.
- Focus: financial accounting shows overall profit or loss and financial position; cost accounting shows the cost per unit, job or process.
- Reports: financial accounting prepares the trading and profit and loss account, balance sheet and cash flow statement; cost accounting prepares cost sheets, budgets and variance reports.
- Regulation: financial accounting follows the Companies Act and accounting standards; cost accounting has no fixed statutory format and is designed by management.
- Period: financial accounting reports at fixed intervals such as a year; cost accounting reports as often as management needs.
- Scope: financial accounting is historical and covers all transactions; cost accounting also uses estimates, standards and budgets.
- Both are complementary: cost accounting explains the cost behind the profit figure that financial accounting reports.

## Format

```text
Basis          Financial accounting             Cost accounting
Users          External: owners, investors,     Internal management
               banks, tax authorities
Focus          Overall profit and position     Cost per product or job
Reports        Annual P&L, balance sheet       Cost sheets, budgets,
                                               variance reports
Regulation     Statutory, accounting standards  No fixed statutory format
Objective      Profit, financial position      Cost control and decisions
```
''',
    },
]


def build_tutor_topic_notes(lesson_notes: list[dict]) -> list[dict]:
    """Attach each curated topic guide to its anchor lesson note.

    The guide reuses the anchor lesson's course, module, chapter link and
    practice exercises, and can link extra seeded lessons for a comparison.
    """
    by_slug = {
        str(note.get("lesson_slug") or ""): note
        for note in lesson_notes
        if note.get("lesson_slug")
    }
    topics: list[dict] = []
    for spec in TUTOR_TOPICS:
        anchor = by_slug.get(spec["anchor_lesson_slug"])
        if anchor is None:
            continue
        extra_lessons: list[dict] = []
        extra_exercises: list[dict] = []
        for slug in spec.get("extra_lesson_slugs") or []:
            note = by_slug.get(slug)
            if note is None:
                continue
            extra_lessons.append(
                {
                    "title": note.get("title"),
                    "slug": note.get("lesson_slug"),
                    "course_slug": note.get("course_slug"),
                }
            )
            extra_exercises.extend((note.get("exercises") or [])[:1])
        topics.append(
            {
                "title": spec["title"],
                "lesson_slug": anchor.get("lesson_slug"),
                "link_lesson_slug": anchor.get("lesson_slug"),
                "link_lesson_title": anchor.get("title"),
                "description": spec["description"],
                "content_markdown": spec["content_markdown"],
                "learning_objectives": [],
                "tags": list(spec.get("tags") or []),
                "module_title": anchor.get("module_title"),
                "course_title": anchor.get("course_title"),
                "course_slug": anchor.get("course_slug"),
                "exercises": list(anchor.get("exercises") or [])[:2],
                "extra_exercises": extra_exercises[:2],
                "module_exercises": anchor.get("module_exercises") or [],
                "extra_lessons": extra_lessons,
                "requires": spec["requires"],
                "lesson_order": 0,
                "is_topic_guide": True,
            }
        )
    return topics
