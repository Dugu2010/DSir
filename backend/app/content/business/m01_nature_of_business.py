"""Module 1 — Nature and Purpose of Business."""

MODULE = {
    "slug": "nature-and-purpose-of-business",
    "title": "Nature and Purpose of Business",
    "description": (
        "What makes an activity a business, why businesses exist, how they are "
        "classified into industry and commerce, and why business risk cannot be "
        "avoided."
    ),
    "objectives": [
        "Define business and distinguish it from profession and employment",
        "State the economic and social objectives of business",
        "Classify business activities into industry and commerce",
        "Explain the nature and causes of business risk",
    ],
    "estimated_duration_minutes": 150,
    "lessons": [
        {
            "slug": "nature-purpose-and-classification-of-business",
            "title": "Business: Meaning, Objectives and Classification",
            "description": (
                "Human activities, characteristics of business, business versus "
                "profession versus employment, objectives of business, and the "
                "industry-commerce split."
            ),
            "difficulty": "beginner",
            "minutes": 50,
            "tags": ["business", "objectives", "industry", "commerce"],
            "objectives": [
                "Explain the characteristics of business",
                "Compare business, profession and employment",
                "State economic and social objectives of business",
                "Classify industry into primary, secondary and tertiary, and list auxiliaries to trade",
            ],
            "content": r'''# Business: Meaning, Objectives and Classification

Every day people do many things. Some activities are done out of love, such as helping a neighbour. Some are done to earn money, such as selling vegetables. **Business** refers to those human activities that are concerned with the production or exchange of goods and services with the main aim of earning profit through regular dealings.

## Characteristics of business

1. **Regular dealings:** one isolated sale of a house is not business. Repeated buying and selling is.
2. **Profit motive:** profit is the reward for risk and effort. It is the main objective, though not the only one.
3. **Risk and uncertainty:** sales, prices, demand and competition can change without warning. The owner bears this risk.
4. **Exchange of goods and services:** goods are bought for resale or converted into other goods; services are sold for a fee.
5. **Economic activity:** business is done to earn a living, so it is an economic activity and not a social or religious one.
6. **Dealings in goods and services:** a doctor charging a fee for consultation is providing a service.

## Business, profession and employment compared

| Basis | Business | Profession | Employment |
|---|---|---|---|
| Meaning | Production or exchange of goods and services for profit | Personal service of a specialised nature requiring training | Work done for another person for a fixed salary |
| Qualification | No fixed minimum qualification in most trades | Formal degree and practical training required | Skills as per the employer's need |
| Capital | Capital invested by the owner | Limited working capital for tools and office | No capital needed from the employee |
| Risk | Owner bears the risk of loss | Very little risk | No risk; salary is assured |
| Reward | Profit | Professional fee | Salary or wages |
| Transfer of interest | Transferable with conditions | Generally not transferable | Not transferable |

A chartered accountant who opens her own firm is running a profession. A teacher in a school is in employment. The same person can supply tuition as a side business.

## Objectives of business

- **Economic objectives:** profit, market share, innovation, productivity, and survival in the long run.
- **Social objectives:** supplying quality goods at fair prices, creating employment, protecting the environment, and supporting community welfare.
- **Human objectives:** fair pay, safe working conditions, growth opportunities, and respect for employees and customers.
- **National objectives:** paying taxes honestly, promoting exports, and following government policy.

Profit is a **condition** for continuing in business, while wealth creation for society is a **purpose**. This is why companies today publish sustainability reports along with financial reports.

## Classification of business activities

Business activities are grouped into **industry** and **commerce**.

**Industry** is concerned with the production of goods. It is divided into:

- **Primary industry:** extraction and cultivation of natural resources, such as farming, fishing, mining and dairy.
- **Secondary industry:** using primary materials to make finished goods. It includes manufacturing (sugar from sugarcane), construction (bridges, roads) and processing (fish canning).
- **Tertiary industry:** services that support production, such as transport and banking. These are also called services.

**Commerce** includes all activities that remove hindrances in the exchange of goods. The auxiliaries to trade are:

- **Transport** (moves goods), **banking** (provides finance and payment), **insurance** (covers risk), **warehousing** (stores goods until sale), **communication** (spreads information), and **advertising** (creates awareness).

## Concept check: which is a tertiary activity?

A sugar mill making sugar from sugarcane is secondary. A transporter moving that sugar from the mill to a city wholesaler is tertiary, because transport supports trade rather than producing a new good.

## Sources of business risk

Business risk arises from **natural causes** (floods, fire), **human causes** (strikes, theft, negligence), **economic causes** (price changes, competition, credit default) and **other causes** (government policy changes). Risk can be **insurable** (covered by insurance) or **non-insurable** (losses from poor decisions or market swings). The entrepreneur accepts non-insurable risk in return for profit.

## Common mistakes

- Saying "profit is the only objective of business". Both economic and social objectives exist, and they support each other over the long run.
- Treating a one-off sale or a hobby as business. Regular dealing and profit motive are required.
- Mixing up secondary industry and tertiary industry. Processing raw material is secondary; helping goods move or be sold is tertiary.

## Exam pointers

- Expect "Distinguish between business, profession and employment" and "Explain any four characteristics of business".
- "Why is business risk called inevitable?" is a classic application question. Use the four causes and give one example each.
- In case questions, classify each activity in the case as primary, secondary or tertiary, then name the auxiliary involved.

## Quick revision

Business = regular economic activity + profit motive + risk. Objectives are economic, social, human and national. Industry produces; commerce trades and supports trade. Risk comes from nature, people, the economy and policy.
''',
            "resources": [
                {
                    "title": "NCERT — Business Studies, Class XI (Chapter 1)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "CBSE Senior Secondary Business Studies (054) 2026-27 syllabus",
                    "url": "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/BusinessStudies_SecP2_2026-27.pdf",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Profit from a trading year",
                    "description": "Separate profit from revenue using the basic profit identity.",
                    "instructions": (
                        "A trader sells goods for ₹12,00,000 during the year. Cost of "
                        "goods sold is ₹8,40,000 and other expenses are ₹1,10,000. "
                        "Compute the profit for the year in rupees."
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "business",
                    "starter": "Revenue = 12,00,000\nTotal cost = 8,40,000 + 1,10,000\nProfit = ?\n",
                    "solution": "Profit = 12,00,000 - (8,40,000 + 1,10,000) = 12,00,000 - 9,50,000 = ₹2,50,000",
                    "tests": "",
                    "answer_spec": {
                        "value": 250000,
                        "tolerance": 0,
                        "unit": "₹",
                        "label": "Profit for the year",
                        "decimals": 0,
                    },
                    "hints": [
                        "Add cost of goods sold and other expenses to get total cost.",
                        "Profit is revenue minus total cost.",
                    ],
                    "points": 10,
                    "minutes": 5,
                    "tags": ["profit", "revenue", "business"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 1 Assessment — Nature and Purpose of Business",
        "description": "Characteristics, objectives, classification and risk in business.",
        "passing_score": 70,
        "questions": [
            {
                "content": "Which of the following is NOT a characteristic of business?",
                "options": [
                    ("Dealings in goods and services on a regular basis", False),
                    ("Profit motive", False),
                    ("Bearing of risk and uncertainty", False),
                    ("Working without pay to serve society", True),
                ],
                "explanation": "Business is an economic activity done regularly for profit and bears risk. Unpaid service is a social activity.",
            },
            {
                "content": "A cooperative dairy collects milk from farmers and sells it under one brand. Which industry is the dairy's collection and processing?",
                "options": [
                    ("Primary and secondary industry", True),
                    ("Tertiary industry only", False),
                    ("Commerce only", False),
                    ("Tertiary and commerce only", False),
                ],
                "explanation": "Milk collection from animals is primary industry; processing it into products is secondary industry.",
            },
            {
                "content": "Insurance, transport and warehousing are examples of:",
                "options": [
                    ("Auxiliaries to trade within commerce", True),
                    ("Primary industries", False),
                    ("Manufacturing industries", False),
                    ("Regulatory bodies", False),
                ],
                "explanation": "They remove hindrances in the exchange of goods, so they are auxiliaries to trade under commerce.",
            },
            {
                "content": "Which objective of business is served when a firm uses solar power in its plant?",
                "options": [
                    ("Social and environmental objective", True),
                    ("Economic objective of profit", False),
                    ("Human objective of employee growth", False),
                    ("National objective of exports", False),
                ],
                "explanation": "Protecting the environment is a social objective. Lower costs may also follow, but the direct aim is social responsibility.",
            },
            {
                "content": "A doctor who starts her own clinic after a medical degree is engaged in:",
                "options": [
                    ("A profession", True),
                    ("Employment", False),
                    ("A primary industry", False),
                    ("Auxiliary to trade", False),
                ],
                "explanation": "A profession requires specialised training and skill, charges a fee, and carries limited risk.",
            },
            {
                "content": "Which risk is usually NOT insurable?",
                "options": [
                    ("Loss from fire to a warehouse", False),
                    ("Loss of goods in transit due to an accident", False),
                    ("Loss because a rival launched a better product", True),
                    ("Theft of stock by a burglar", False),
                ],
                "explanation": "Market and competition losses are non-insurable business risks borne by the entrepreneur.",
            },
        ],
    },
    "projects": [],
}
