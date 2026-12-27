"""Module 5 — Emerging Modes of Business."""

MODULE = {
    "slug": "emerging-modes-of-business",
    "title": "Emerging Modes of Business",
    "description": (
        "e-business and e-commerce, their models, benefits and risks, online "
        "payments and security, and outsourcing as a way of doing business."
    ),
    "objectives": [
        "Distinguish e-business from e-commerce",
        "Explain B2B, B2C and C2C models with examples",
        "Describe e-transactions, payment methods and security risks",
        "Explain outsourcing, BPO and KPO",
    ],
    "estimated_duration_minutes": 120,
    "lessons": [
        {
            "slug": "e-business-and-outsourcing",
            "title": "e-Business, e-Commerce and Outsourcing",
            "description": (
                "How digital networks change buying, selling and support functions, "
                "what makes online transactions safe, and why firms outsource work."
            ),
            "difficulty": "beginner",
            "minutes": 45,
            "tags": ["e-business", "e-commerce", "outsourcing", "online-payments"],
            "objectives": [
                "Define e-business and e-commerce and list their scope",
                "Explain e-business models with examples",
                "Identify risks and security measures in online transactions",
                "Distinguish BPO and KPO",
            ],
            "content": r'''# e-Business, e-Commerce and Outsourcing

**e-business** is the use of electronic networks (mainly the internet and mobile networks) to conduct business. **e-commerce** is narrower: buying and selling of goods and services online. So e-commerce is a part of e-business; e-business also covers internal processes such as e-procurement, supply chain management, online HR and customer support.

## Scope of e-business

- **B2B (business to business):** a firm sells to another firm, such as a tyre maker supplying a car factory through a purchase portal.
- **B2C (business to consumer):** a firm sells directly to final consumers, such as online grocery apps and garment stores' websites.
- **C2C (consumer to consumer):** consumers trade with each other through a platform, such as an online classifieds or resale app.
- **e-Procurement, e-auction, online trading:** business buying, price discovery by auction, and securities trading over the internet.

## Benefits of e-business

- **Easy formation** and low set-up cost compared with physical stores.
- **Wider reach** across cities and countries, open 24 hours.
- **Lower operating cost** for display, delivery tracking and customer service.
- **Convenience** for customers, with price comparisons and reviews.
- **Information sharing** with suppliers and partners, faster response to demand.

## Risks of e-business

- **Privacy and security:** personal data can be leaked or misused.
- **Fraud:** fake sellers, phishing messages, card fraud and identity theft.
- **Poor delivery and product mismatch:** goods may not match the description.
- **Technical failures:** server crashes and payment gateway failures.
- **Legal uncertainty:** contracts across borders raise tax and jurisdiction questions.

## Online payments and security

Common payment methods: debit card, credit card, net banking, UPI (Unified Payments Interface), mobile wallets, and cash on delivery (COD). For safety, users should check the website address, avoid sharing OTPs and PINs, use **digital signatures** for authenticity, and rely on **Secure Sockets Layer (SSL)** encrypted connections. A digital signature verifies the sender's identity and the integrity of the message; encryption converts data into a form that outsiders cannot read.

## Outsourcing

**Outsourcing** means contracting out a business process to an outside firm to cut cost, gain expertise and focus on core work.

- **BPO (Business Process Outsourcing):** routine processes such as call centres, payroll, billing and record keeping are run by another firm.
- **KPO (Knowledge Process Outsourcing):** high-value knowledge work such as research, data analysis and design is outsourced.
- **Business Process Re-engineering (BPR):** redesigning work processes from scratch to cut waste rather than merely moving the work out.

India is a leading destination for outsourcing because of its large English-speaking workforce, lower costs and technical skills. Risks of outsourcing include loss of control over processes, dependence on the vendor, and data privacy concerns.

## Worked calculation

A BPO firm runs a helpline where 15 agents handle 2,400 calls in an 8-hour shift.

```text
Total agent-hours = 15 × 8 = 120
Calls per agent-hour = 2,400 / 120 = 20
```

## Common mistakes

- Saying e-commerce and e-business are the same. e-commerce is buying and selling; e-business includes those plus internal electronic processes.
- Calling B2B a firm selling to consumers. B2B means firm-to-firm trade.
- Mixing up BPO and KPO. BPO handles routine processes; KPO handles knowledge-based work.

## Quick revision

e-business = electronic networks for all business processes. e-commerce = online buying and selling. Models: B2B, B2C, C2C. Benefits: reach, low cost, convenience. Risks: fraud, privacy, delivery. Payments: cards, UPI, wallets, net banking. Outsourcing: BPO (routine) and KPO (knowledge).
''',
            "resources": [
                {
                    "title": "NCERT — Business Studies, Class XI (Chapter 5)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "Reserve Bank of India — UPI and digital payments",
                    "url": "https://www.rbi.org.in/",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Calls handled per agent-hour",
                    "description": "Divide total calls by total agent-hours.",
                    "instructions": (
                        "A BPO has 15 agents. They handle 2,400 calls in an 8-hour "
                        "shift. Compute the average number of calls handled per "
                        "agent-hour."
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "business",
                    "starter": "Calls = 2,400\nAgents = 15, Hours = 8\nCalls per agent-hour = Calls / (Agents x Hours)\n",
                    "solution": "Agent-hours = 15 × 8 = 120; calls per agent-hour = 2,400 / 120 = 20",
                    "tests": "",
                    "answer_spec": {
                        "value": 20,
                        "tolerance": 0,
                        "unit": "calls",
                        "label": "Calls per agent-hour",
                        "decimals": 0,
                    },
                    "hints": ["First find total agent-hours: 15 × 8.", "Divide total calls by total agent-hours."],
                    "points": 5,
                    "minutes": 4,
                    "tags": ["bpo", "outsourcing"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 5 Assessment — Emerging Modes of Business",
        "description": "e-business, e-commerce, online payments and outsourcing.",
        "passing_score": 70,
        "questions": [
            {
                "content": "Which statement correctly distinguishes e-business from e-commerce?",
                "options": [
                    ("e-commerce is a part of e-business that covers buying and selling", True),
                    ("e-business is a part of e-commerce", False),
                    ("Both mean the same thing", False),
                    ("e-business does not use the internet", False),
                ],
                "explanation": "e-business covers all electronic business processes; e-commerce is its trading part.",
            },
            {
                "content": "A wholesaler supplies goods to a chain of retail stores through an online purchase portal. This is:",
                "options": [
                    ("B2B e-commerce", True),
                    ("B2C e-commerce", False),
                    ("C2C e-commerce", False),
                    ("KPO", False),
                ],
                "explanation": "The transaction is between two businesses, so it is B2B.",
            },
            {
                "content": "Which of the following is a security measure for online payments?",
                "options": [
                    ("Digital signature and SSL encryption", True),
                    ("Sharing the OTP with the delivery agent", False),
                    ("Using the same easy password on every site", False),
                    ("Sending card details over unsecured email", False),
                ],
                "explanation": "Digital signatures verify the sender, and SSL encrypts data between browser and server.",
            },
            {
                "content": "A company hands over its call centre and payroll operations to an outside firm. This is an example of:",
                "options": [
                    ("BPO", True),
                    ("KPO", False),
                    ("Business process re-engineering", False),
                    ("Venture capital", False),
                ],
                "explanation": "Routine processes such as call centres and payroll outsourced to another firm are BPO.",
            },
            {
                "content": "KPO differs from BPO because KPO:",
                "options": [
                    ("Involves high-value knowledge work such as research and analysis", True),
                    ("Always pays lower wages", False),
                    ("Needs no skilled workers", False),
                    ("Is illegal in India", False),
                ],
                "explanation": "KPO work is knowledge-intensive, such as research, analytics and design.",
            },
            {
                "content": "Which of these is a risk specific to e-business?",
                "options": [
                    ("Phishing and misuse of personal data", True),
                    ("Seasonal demand", False),
                    ("Cost of hiring a shop", False),
                    ("Transport strike", False),
                ],
                "explanation": "Phishing, data misuse and payment fraud are risks that arise from doing business online.",
            },
        ],
    },
    "projects": [],
}
