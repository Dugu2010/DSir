"""Module 6 — Consumer's Equilibrium and Demand."""

MODULE = {
    "slug": "consumer-equilibrium-and-demand",
    "title": "Consumer's Equilibrium and Demand",
    "description": (
        "Utility and indifference-curve approaches to consumer equilibrium, the "
        "law of demand, shifts versus movements, and price elasticity of demand."
    ),
    "objectives": [
        "Explain utility and consumer equilibrium in the utility approach",
        "Explain indifference curves and the budget line",
        "State the law of demand and distinguish movements from shifts",
        "Compute and classify price elasticity of demand",
    ],
    "estimated_duration_minutes": 170,
    "lessons": [
        {
            "slug": "consumer-equilibrium-demand-and-elasticity",
            "title": "Consumer Equilibrium, Demand and Elasticity",
            "description": (
                "How a consumer chooses a basket that gives maximum satisfaction, "
                "what the demand curve means, and how elasticity is measured with "
                "a worked example."
            ),
            "difficulty": "intermediate",
            "minutes": 60,
            "tags": ["utility", "demand", "elasticity", "consumer-equilibrium"],
            "objectives": [
                "Explain total and marginal utility and the law of diminishing marginal utility",
                "Derive consumer equilibrium in the utility approach",
                "Explain indifference curves and the budget line",
                "Compute price elasticity of demand and list factors affecting it",
            ],
            "content": r'''# Consumer Equilibrium, Demand and Elasticity

## Utility approach

**Utility** is the want-satisfying power of a good. **Total utility (TU)** is the satisfaction from consuming a given quantity; **marginal utility (MU)** is the additional satisfaction from one more unit.

```text
MU = TU(n) - TU(n-1)
```

The **law of diminishing marginal utility** states that as a consumer takes more units of a good in a given time, the marginal utility from each extra unit falls. A person drinking glasses of water gets great satisfaction from the first, less from the second, and so on.

**Consumer's equilibrium in the single-commodity case:** the consumer buys units of good X until

```text
MUx = Px (measured in money)
```

If MUx > Px, buying more raises satisfaction; if MUx < Px, the consumer should buy less.

**Two-commodity case:** with goods X and Y, equilibrium requires equal marginal utility per rupee:

```text
MUx / Px = MUy / Py = MUm
```

where MUm is the marginal utility of money, assumed constant. At this point the consumer gets maximum satisfaction from a given income.

## Indifference-curve approach

An **indifference curve** shows all combinations of two goods that give a consumer the same level of satisfaction. An **indifference map** shows a family of such curves.

Properties:

1. Indifference curves slope **downward** from left to right.
2. They are **convex to the origin**, because the marginal rate of substitution falls.
3. They **never intersect** each other.
4. A higher curve represents higher satisfaction.

The **budget line** shows combinations of two goods that a consumer can buy with a given income at given prices. Its slope is the price ratio Px/Py. Consumer equilibrium occurs where the budget line is **tangent** to the highest possible indifference curve.

## Demand

**Demand** is the quantity of a good a consumer is willing and able to buy at a given price in a given period. **Desire + ability to pay + willingness to spend** are all needed.

**Law of demand:** other things remaining the same, when the price of a good rises, quantity demanded falls, and when price falls, quantity demanded rises. The demand curve slopes downward because of the **income effect**, **substitution effect** and the arrival of new buyers at lower prices.

**Movement along the demand curve (change in quantity demanded):** caused only by the good's own price.

**Shift of the demand curve (change in demand):** caused by non-price factors such as income, prices of related goods, tastes, population and expectations. A rise in income increases demand for normal goods; for inferior goods, demand falls when income rises.

**Substitute goods** (tea and coffee): a rise in the price of tea increases the demand for coffee. **Complementary goods** (car and petrol): a rise in the price of a car reduces the demand for petrol.

## Price elasticity of demand (Ed)

Ed measures how responsive quantity demanded is to a change in price.

```text
Ed = (-) Percentage change in quantity demanded / Percentage change in price
```

**Percentage method (worked example):** price falls from ₹10 to ₹8; quantity demanded rises from 100 to 120 units.

```text
% change in price = (10 - 8) / 10 × 100 = 20%
% change in quantity = (120 - 100) / 100 × 100 = 20%
Ed = 20 / 20 = 1
```

So demand is **unitary elastic (Ed = 1)**.

**Degrees of elasticity:**

| Value of Ed | Type | Example |
|---|---|---|
| Ed = 0 | Perfectly inelastic | Essential medicine |
| 0 < Ed < 1 | Inelastic | Salt |
| Ed = 1 | Unitary elastic | A product with many close substitutes |
| 1 < Ed < ∞ | Elastic | Luxury brand |
| Ed = ∞ | Perfectly elastic | A firm in perfect competition |

**Total expenditure method:** if total spending on a good rises when price falls, Ed > 1; if it stays the same, Ed = 1; if it falls, Ed < 1.

**Factors affecting Ed:** nature of the good (necessities are inelastic), availability of substitutes, number of uses, postponement of use, income level, and the share of the good in the household budget.

## Common mistakes

- Saying "demand" for a change caused by price. Price changes quantity demanded (movement), not demand (shift).
- Treating tea and coffee as complements. They are substitutes for most consumers.
- Forgetting to take the absolute value of Ed. Price elasticity of demand is reported as a positive number.

## Quick revision

TU rises while MU is positive. Diminishing MU. Equilibrium: MUx/Px = MUy/Py = MUm, or budget line tangent to indifference curve. Demand slopes down; price causes movement, other factors cause shift. Ed = %ΔQ/%ΔP; degrees 0, <1, 1, >1, infinity; total expenditure test.
''',
            "resources": [
                {
                    "title": "NCERT — Introductory Microeconomics, Class XI (Chapter 2-4)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "CBSE Senior Secondary Economics (030) 2026-27 syllabus",
                    "url": "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/Economics_SecP2_2026-27.pdf",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Price elasticity of demand by the percentage method",
                    "description": "Compare percentage change in quantity with percentage change in price.",
                    "instructions": (
                        "The price of a good falls from ₹10 to ₹8 and quantity demanded "
                        "rises from 100 units to 120 units. Compute price elasticity of "
                        "demand (absolute value)."
                    ),
                    "type": "numeric_answer",
                    "difficulty": "medium",
                    "language": "economics",
                    "starter": "Price falls 10 -> 8\nQuantity rises 100 -> 120\nEd = %ΔQ / %ΔP = ?\n",
                    "solution": "%ΔP = (10-8)/10 × 100 = 20%; %ΔQ = (120-100)/100 × 100 = 20%; Ed = 20/20 = 1",
                    "tests": "",
                    "answer_spec": {
                        "value": 1,
                        "tolerance": 0.01,
                        "unit": "",
                        "label": "Price elasticity of demand",
                        "decimals": 2,
                    },
                    "hints": [
                        "Use the original price (10) and original quantity (100) as the base.",
                        "Divide the percentage change in quantity by the percentage change in price.",
                    ],
                    "points": 10,
                    "minutes": 6,
                    "tags": ["elasticity", "demand"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 6 Assessment — Consumer Equilibrium and Demand",
        "description": "Utility, indifference curves, demand and elasticity.",
        "passing_score": 70,
        "questions": [
            {
                "content": "A consumer buying a single good reaches equilibrium when:",
                "options": [
                    ("Marginal utility equals the price paid", True),
                    ("Total utility is zero", False),
                    ("Marginal utility is at its maximum", False),
                    ("Price is above marginal utility", False),
                ],
                "explanation": "The consumer keeps buying until MU equals price; beyond that point each extra unit costs more satisfaction than it gives.",
            },
            {
                "content": "Which property do indifference curves NOT have?",
                "options": [
                    ("They can intersect each other", True),
                    ("They slope downward to the right", False),
                    ("They are convex to the origin", False),
                    ("A higher curve means higher satisfaction", False),
                ],
                "explanation": "Two indifference curves cannot intersect, because that would mean two different satisfaction levels for the same bundle.",
            },
            {
                "content": "Tea and coffee are usually:",
                "options": [
                    ("Substitute goods", True),
                    ("Complementary goods", False),
                    ("Inferior goods", False),
                    ("Giffen goods", False),
                ],
                "explanation": "A rise in the price of tea raises the demand for coffee, so they are substitutes.",
            },
            {
                "content": "A movement along the demand curve is caused by:",
                "options": [
                    ("A change in the price of the good itself", True),
                    ("A change in consumer income", False),
                    ("A change in tastes", False),
                    ("A change in the price of a related good", False),
                ],
                "explanation": "Only a price change moves quantity demanded along the same curve; other factors shift the curve.",
            },
            {
                "content": "Demand for salt is best described as:",
                "options": [
                    ("Inelastic (0 < Ed < 1)", True),
                    ("Perfectly elastic", False),
                    ("Elastic (Ed > 1)", False),
                    ("Unitary elastic", False),
                ],
                "explanation": "Salt is a necessity with no close substitutes, so quantity demanded changes little when price changes.",
            },
            {
                "content": "If a fall in price raises total expenditure on a good, then demand is:",
                "options": [
                    ("Elastic (Ed > 1)", True),
                    ("Inelastic (Ed < 1)", False),
                    ("Unitary elastic (Ed = 1)", False),
                    ("Perfectly inelastic (Ed = 0)", False),
                ],
                "explanation": "Under elastic demand, a price fall raises quantity demanded proportionately more, so total spending rises.",
            },
        ],
    },
    "projects": [],
}
