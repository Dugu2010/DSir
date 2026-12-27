"""Module 8 — Perfect Competition and Market Equilibrium."""

MODULE = {
    "slug": "perfect-competition-and-market-equilibrium",
    "title": "Perfect Competition and Market Equilibrium",
    "description": (
        "Features of perfect competition, how market demand and supply determine "
        "price, the effect of shifts, and simple applications such as price "
        "ceilings and price floors."
    ),
    "objectives": [
        "Explain the features of perfect competition",
        "Determine equilibrium price and quantity from demand and supply",
        "Analyse the effect of shifts in demand and supply",
        "Explain price ceilings and price floors with examples",
    ],
    "estimated_duration_minutes": 140,
    "lessons": [
        {
            "slug": "market-equilibrium-price-controls",
            "title": "Market Equilibrium and Price Controls",
            "description": (
                "Equilibrium as the crossing point of demand and supply, solved by "
                "equations and a table, with the effects of price ceilings and price "
                "floors."
            ),
            "difficulty": "intermediate",
            "minutes": 50,
            "tags": ["perfect-competition", "equilibrium", "price-ceiling", "price-floor"],
            "objectives": [
                "State the features of perfect competition",
                "Find equilibrium price and quantity from demand and supply schedules",
                "Explain how shifts change equilibrium",
                "Distinguish price ceiling from price floor with examples",
            ],
            "content": r'''# Market Equilibrium and Price Controls

## Perfect competition

A market is perfectly competitive when:

1. There are **many buyers and sellers**, each too small to influence price.
2. The product is **homogeneous** (identical across sellers).
3. Firms are **free to enter and exit**.
4. Buyers and sellers have **perfect information**.
5. There is **perfect mobility** of factors of production.

Because no single firm can affect the price, a firm is a **price taker**. The industry's demand and supply curves determine the price, and each firm faces a horizontal demand curve at that price. Agricultural markets such as a local vegetable market come close to this model.

## Market equilibrium

**Equilibrium** occurs where market demand equals market supply at a price. At that price there is no tendency for price to change.

**Worked example:** market demand Qd = 100 - 2P; market supply Qs = 20 + 2P, where Q is in units and P in rupees.

```text
At equilibrium, Qd = Qs
100 - 2P = 20 + 2P
100 - 20 = 2P + 2P
80 = 4P
P = 20
Q = 100 - 2(20) = 60 units
```

Equilibrium price = ₹20 and equilibrium quantity = 60 units.

**Table check:**

| Price (₹) | Quantity demanded | Quantity supplied | Situation |
|---|---|---|---|
| 10 | 80 | 40 | Shortage (excess demand) of 40 |
| 20 | 60 | 60 | Equilibrium |
| 30 | 40 | 80 | Surplus (excess supply) of 40 |

When price is below equilibrium, buyers want more than sellers offer; competition among buyers pushes price up. When price is above equilibrium, unsold stock pushes price down. Both forces bring price back to ₹20.

## Shifts in demand and supply

- **Increase in demand** (demand shifts right): equilibrium price and quantity both rise.
- **Decrease in demand**: price and quantity both fall.
- **Increase in supply** (supply shifts right): price falls, quantity rises.
- **Decrease in supply**: price rises, quantity falls.

If demand and supply shift together, the change in one of price or quantity may be uncertain. For example, if both rise, quantity definitely rises, but price rises, falls or stays the same depending on which shift is larger. A careful answer states both effects and then explains the net effect.

## Simple applications of demand and supply

### Price ceiling

A **price ceiling** is a legal maximum price, set **below** the equilibrium price to protect consumers. Example: rent control or a ceiling on the price of an essential medicine.

At the ceiling price, quantity demanded exceeds quantity supplied, creating a **shortage**. Effects: queues, rationing, black market at prices above the ceiling, and poor quality if sellers cut corners. It works when it is enforced and if the government supplies the gap through imports or public distribution.

### Price floor

A **price floor** is a legal minimum price, set **above** the equilibrium price to protect producers. Example: the Minimum Support Price (MSP) for crops or a statutory minimum wage.

At the floor price, quantity supplied exceeds quantity demanded, creating a **surplus**. The government may buy the surplus (as it does for wheat and rice under MSP) and store it. Price floors can lead to overproduction and a cost to the exchequer.

## Common mistakes

- Setting a price ceiling above equilibrium. It then has no effect, because the market is already at a lower price.
- Saying price ceilings create a surplus. Ceilings create shortages; floors create surpluses.
- Treating a firm's demand under perfect competition as downward sloping. The firm is a price taker, so its demand is horizontal.

## Quick revision

Perfect competition: many buyers and sellers, homogeneous product, free entry and exit, perfect information. Equilibrium: Qd = Qs. Excess demand pushes price up, excess supply pushes it down. Demand up: P and Q up. Supply up: P down, Q up. Price ceiling below equilibrium: shortage. Price floor above equilibrium: surplus.
''',
            "resources": [
                {
                    "title": "NCERT — Introductory Microeconomics, Class XI (Chapter 5, Market Equilibrium)",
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
                    "title": "Equilibrium price from demand and supply equations",
                    "description": "Set quantity demanded equal to quantity supplied.",
                    "instructions": (
                        "In a market, quantity demanded Qd = 100 - 2P and quantity "
                        "supplied Qs = 20 + 2P. Find the equilibrium price in rupees."
                    ),
                    "type": "numeric_answer",
                    "difficulty": "medium",
                    "language": "economics",
                    "starter": "Qd = 100 - 2P\nQs = 20 + 2P\nQd = Qs => solve for P\n",
                    "solution": "100 - 2P = 20 + 2P => 80 = 4P => P = ₹20; equilibrium quantity = 60 units",
                    "tests": "",
                    "answer_spec": {
                        "value": 20,
                        "tolerance": 0,
                        "unit": "₹",
                        "label": "Equilibrium price",
                        "decimals": 0,
                    },
                    "hints": [
                        "Set Qd = Qs and bring the P terms to one side.",
                        "80 = 4P, so divide both sides by 4.",
                    ],
                    "points": 10,
                    "minutes": 6,
                    "tags": ["equilibrium", "perfect-competition"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 8 Assessment — Perfect Competition and Market Equilibrium",
        "description": "Competitive markets, equilibrium, shifts, price ceilings and floors.",
        "passing_score": 70,
        "questions": [
            {
                "content": "A firm under perfect competition is called a price taker because:",
                "options": [
                    ("It is too small to influence the market price", True),
                    ("It sets the price for the whole industry", False),
                    ("Its product is unique", False),
                    ("There are only a few sellers", False),
                ],
                "explanation": "Many small firms sell an identical product, so each must accept the market price.",
            },
            {
                "content": "If Qd = 80 - P and Qs = 20 + 2P, the equilibrium price is:",
                "options": [
                    ("₹20", True),
                    ("₹30", False),
                    ("₹15", False),
                    ("₹40", False),
                ],
                "explanation": "80 - P = 20 + 2P gives 60 = 3P, so P = ₹20 and Q = 60.",
            },
            {
                "content": "When the market price is above the equilibrium price, there is:",
                "options": [
                    ("Excess supply, which pushes price down", True),
                    ("Excess demand, which pushes price up", False),
                    ("Exact market clearing", False),
                    ("A shortage of goods", False),
                ],
                "explanation": "Sellers offer more than buyers want, so unsold stock leads sellers to cut the price.",
            },
            {
                "content": "An increase in market supply, demand unchanged, leads to:",
                "options": [
                    ("Lower equilibrium price and higher quantity", True),
                    ("Higher price and higher quantity", False),
                    ("Higher price and lower quantity", False),
                    ("No change in price or quantity", False),
                ],
                "explanation": "A rightward shift of supply moves the equilibrium down the demand curve: price falls, quantity rises.",
            },
            {
                "content": "A price ceiling fixed below the equilibrium price creates:",
                "options": [
                    ("A shortage, because quantity demanded exceeds quantity supplied", True),
                    ("A surplus, because supply exceeds demand", False),
                    ("No effect on the market", False),
                    ("A rise in equilibrium price", False),
                ],
                "explanation": "At a legally lower price, buyers want more and sellers offer less, so there is excess demand.",
            },
            {
                "content": "The Minimum Support Price for crops is an example of:",
                "options": [
                    ("A price floor set above equilibrium", True),
                    ("A price ceiling set below equilibrium", False),
                    ("A tax on farm produce", False),
                    ("A subsidy on imports", False),
                ],
                "explanation": "MSP protects farmers by guaranteeing a minimum price above the market level, creating a surplus the government may buy.",
            },
        ],
    },
    "projects": [
        {
            "title": "Project — Survey, Statistics and Economic Reasoning File",
            "description": (
                "Collect real data on a local economic question, summarise it with "
                "statistics, and explain it using demand and supply reasoning in a "
                "CBSE-style project file."
            ),
            "requirements": (
                "1. Choose a question such as household spending on a product, "
                "prices of vegetables over two months, or monthly pocket money.\n"
                "2. Collect primary data from at least 20 respondents or 20 price "
                "observations; keep the raw data table.\n"
                "3. Present the data in a frequency distribution and one diagram "
                "(bar diagram, histogram or pie chart).\n"
                "4. Compute mean, median and mode, and state which average is most "
                "useful here and why.\n"
                "5. Explain the findings using demand or supply concepts and draw "
                "the relevant curve.\n"
                "6. State two limitations of your data collection."
            ),
            "difficulty": "medium",
            "is_capstone": True,
            "estimated_duration_hours": 12,
            "skill_tags": ["data-collection", "statistics", "demand-supply", "project"],
            "starter_files": {
                "README.md": (
                    "Economics project workbook. Keep raw observations in the CSV "
                    "and every calculation visible in the report."
                ),
                "observations.csv": "respondent_or_day,item,value,unit,notes\n",
            },
            "rubric": [
                {"criterion": "Clear question and sound data collection method", "points": 15},
                {"criterion": "Raw data and frequency distribution correct", "points": 15},
                {"criterion": "Diagram drawn and labelled properly", "points": 15},
                {"criterion": "Mean, median and mode correct with justification", "points": 20},
                {"criterion": "Economic explanation using demand/supply", "points": 25},
                {"criterion": "Limitations and conclusion", "points": 10},
            ],
        }
    ],
}
