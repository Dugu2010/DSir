"""Module 7 — Producer Behaviour and Supply."""

MODULE = {
    "slug": "producer-behaviour-and-supply",
    "title": "Producer Behaviour, Costs and Supply",
    "description": (
        "Production in the short run, the law of variable proportions, cost and "
        "revenue curves, the law of supply, shifts in supply and elasticity of "
        "supply."
    ),
    "objectives": [
        "Explain the production function and the law of variable proportions",
        "Distinguish fixed and variable costs and compute cost curves",
        "Compute total, average and marginal revenue",
        "State the law of supply and compute elasticity of supply",
    ],
    "estimated_duration_minutes": 170,
    "lessons": [
        {
            "slug": "production-costs-revenue-and-supply",
            "title": "Production, Costs, Revenue and Supply",
            "description": (
                "From the short-run production function to cost curves and the "
                "supply curve, with worked calculations for each."
            ),
            "difficulty": "intermediate",
            "minutes": 60,
            "tags": ["production", "cost", "revenue", "supply", "elasticity"],
            "objectives": [
                "Explain total, average and marginal product and the three stages of production",
                "Compute TC, AC, AVC, AFC and MC",
                "Compute TR, AR and MR",
                "Explain the law of supply and elasticity of supply",
            ],
            "content": r'''# Production, Costs, Revenue and Supply

## Production in the short run

The **short run** is a period in which at least one factor, usually capital, is fixed. The **short-run production function** shows output as a function of one variable factor (labour), with capital fixed.

- **Total product (TP):** total output from all units of labour.
- **Average product (AP):** TP / units of labour.
- **Marginal product (MP):** change in TP from one more unit of labour.

The **law of variable proportions** describes three stages as more of the variable factor is added:

1. **Increasing returns:** MP rises because the fixed factor is better used.
2. **Diminishing returns:** MP falls, though it stays positive. This is the most common stage a firm operates in.
3. **Negative returns:** MP becomes negative; adding more workers reduces total output.

The rational producer stays in stage two, where MP is positive and falling.

## Costs

- **Fixed costs (TFC):** do not vary with output (rent, insurance, salaries of permanent managers).
- **Variable costs (TVC):** vary with output (raw material, casual wages, power).
- **Total cost (TC) = TFC + TVC**.
- **Average cost (AC) = TC / Q**; **AVC = TVC / Q**; **AFC = TFC / Q**.
- **Marginal cost (MC)** is the addition to total cost from one more unit.

**Worked example:** TFC = ₹500; TVC at 20 units = ₹4,500.

```text
TC = 500 + 4,500 = ₹5,000
AC = 5,000 / 20 = ₹250
AVC = 4,500 / 20 = ₹225
AFC = 500 / 20 = ₹25
```

The AC curve is **U-shaped** because AFC keeps falling while AVC first falls and then rises. MC also falls at first and then rises, cutting AC and AVC at their minimum points.

## Revenue

- **Total revenue (TR) = P × Q**.
- **Average revenue (AR) = TR / Q = price**.
- **Marginal revenue (MR)** is the addition to TR from selling one more unit.

Under perfect competition, price is fixed, so AR = MR and both are a horizontal line. Under other market forms, a firm must lower price to sell more, so MR falls and lies below AR.

## Supply

**Supply** is the quantity of a good a seller is willing and able to offer for sale at a given price in a given period. The **law of supply** states that other things remaining the same, quantity supplied rises with price. The supply curve slopes upward.

**Movement along the supply curve:** caused by a change in the good's own price (extension at higher price, contraction at lower price).

**Shift of the supply curve:** caused by non-price factors such as input prices, technology, taxes and subsidies, prices of related goods, and the number of sellers. A fall in input prices or an improvement in technology shifts supply to the right.

## Elasticity of supply (Es)

```text
Es = Percentage change in quantity supplied / Percentage change in price
```

If price rises by 10 per cent and quantity supplied rises by 25 per cent, Es = 2.5 (elastic).

**Factors affecting Es:** time period (supply is more elastic in the long run), nature of the good (durable goods are less elastic in the short run), availability of inputs, cost of production, and the firm's ability to store or shift production.

## Common mistakes

- Treating fixed cost as zero when output is zero. TC equals TFC at zero output.
- Saying MC is the cost per unit. MC is the change in total cost, not TC/Q.
- Confusing a movement along the supply curve with a shift. Price changes cause movement; input costs and technology cause shifts.

## Quick revision

Short run: one factor fixed. TP, AP, MP; law of variable proportions: increasing, diminishing, negative returns. TC = TFC + TVC; AC = TC/Q; MC cuts AC at its minimum. TR = P×Q; AR = P; under perfect competition AR = MR. Supply rises with price; price causes movement, other factors cause shift. Es = %ΔQs/%ΔP.
''',
            "resources": [
                {
                    "title": "NCERT — Introductory Microeconomics, Class XI (Chapter 5)",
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
                    "title": "Average cost from total fixed and variable costs",
                    "description": "Find TC first, then divide by output.",
                    "instructions": (
                        "A firm produces 20 units. Its total fixed cost is ₹500 and "
                        "total variable cost is ₹4,500. Compute the average cost in "
                        "rupees."
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "economics",
                    "starter": "TFC = 500, TVC = 4,500, Q = 20\nTC = TFC + TVC\nAC = TC / Q = ?\n",
                    "solution": "TC = 500 + 4,500 = ₹5,000; AC = 5,000 / 20 = ₹250",
                    "tests": "",
                    "answer_spec": {
                        "value": 250,
                        "tolerance": 0,
                        "unit": "₹",
                        "label": "Average cost",
                        "decimals": 0,
                    },
                    "hints": ["Total cost is the sum of fixed and variable costs."],
                    "points": 10,
                    "minutes": 4,
                    "tags": ["cost", "average-cost"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 7 Assessment — Producer Behaviour and Supply",
        "description": "Production, costs, revenue and supply.",
        "passing_score": 70,
        "questions": [
            {
                "content": "In the short run, which factor is usually fixed?",
                "options": [
                    ("Capital (plant and machinery)", True),
                    ("Labour", False),
                    ("Raw material", False),
                    ("Power", False),
                ],
                "explanation": "The short run is defined as a period in which at least one factor, typically capital, cannot be changed.",
            },
            {
                "content": "When marginal product becomes negative, total product:",
                "options": [
                    ("Falls as more of the variable factor is added", True),
                    ("Rises faster", False),
                    ("Stays constant", False),
                    ("Becomes zero immediately", False),
                ],
                "explanation": "Negative MP means each extra worker reduces total output, which happens in the third stage.",
            },
            {
                "content": "At zero output, total cost equals:",
                "options": [
                    ("Total fixed cost", True),
                    ("Zero", False),
                    ("Total variable cost", False),
                    ("Marginal cost", False),
                ],
                "explanation": "Fixed costs must be paid even when nothing is produced, so TC = TFC at Q = 0.",
            },
            {
                "content": "Under perfect competition, a firm's average revenue curve is:",
                "options": [
                    ("A horizontal straight line equal to price", True),
                    ("Downward sloping", False),
                    ("Vertical", False),
                    ("U-shaped", False),
                ],
                "explanation": "The firm is a price taker, so AR = MR = price at every level of output.",
            },
            {
                "content": "An improvement in technology used in production will:",
                "options": [
                    ("Shift the supply curve to the right", True),
                    ("Shift the supply curve to the left", False),
                    ("Cause a movement up along the supply curve", False),
                    ("Leave supply unchanged", False),
                ],
                "explanation": "Better technology lowers the cost of output, so more can be supplied at each price; supply shifts right.",
            },
            {
                "content": "If a 10 per cent rise in price raises quantity supplied by 25 per cent, elasticity of supply is:",
                "options": [
                    ("2.5", True),
                    ("0.4", False),
                    ("1.0", False),
                    ("15", False),
                ],
                "explanation": "Es = 25% / 10% = 2.5, which is elastic.",
            },
        ],
    },
    "projects": [],
}
