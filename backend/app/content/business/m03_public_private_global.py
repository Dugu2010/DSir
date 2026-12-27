"""Module 3 — Public, Private and Global Enterprises."""

MODULE = {
    "slug": "public-private-and-global-enterprises",
    "title": "Public, Private and Global Enterprises",
    "description": (
        "How the public sector is organised, how its role changed after 1991, "
        "what global enterprises are, and how public-private partnerships and "
        "joint ventures share risk."
    ),
    "objectives": [
        "Describe departmental undertakings, statutory corporations and government companies",
        "Assess the changing role of the public sector",
        "Explain the features of global enterprises and joint ventures",
        "Describe public-private partnership models",
    ],
    "estimated_duration_minutes": 120,
    "lessons": [
        {
            "slug": "public-private-and-global-enterprises-explained",
            "title": "Public, Private and Global Enterprises",
            "description": (
                "Forms of public sector organisation, the shift after new economic "
                "policy 1991, MNC features, joint ventures and PPP."
            ),
            "difficulty": "beginner",
            "minutes": 45,
            "tags": ["public-sector", "mnc", "joint-venture", "ppp"],
            "objectives": [
                "Compare three forms of public sector organisation",
                "State the reasons for and against public sector units",
                "List the features of global enterprises",
                "Explain joint ventures and public-private partnership",
            ],
            "content": r'''# Public, Private and Global Enterprises

Businesses in India belong mainly to the **private sector** (owned by individuals or companies) or the **public sector** (owned by government). Sometimes the two combine, as in a joint venture or a public-private partnership.

## Forms of public sector organisation

**Departmental undertaking.** The oldest and simplest form: a department of the government, run by a ministry, for example the Railways. It is financed from the annual budget, has no separate legal entity, and its staff are government servants. Merits: control by Parliament, revenue to the government, secrecy in strategic matters. Demerits: delays from red tape, no flexibility, and political interference.

**Statutory corporation.** Created by a special Act of Parliament or a state legislature, which defines its objects, powers and functions. Examples: Life Insurance Corporation of India (LIC) and Food Corporation of India (FCI). It is a separate legal entity, financially independent, and its employees are not government servants. Merits: autonomy and quick decisions. Demerits: the Act may be rigid and amending it takes time; the board may be nominated by the government.

**Government company.** A company registered under the Companies Act, 2013 in which at least **51 per cent** of the paid-up share capital is held by the government (central, state or both). Example: Bharat Heavy Electricals Limited (BHEL). It has a separate legal identity, limited liability and full Companies Act compliance. Merits: easy to form, clear authority under company law. Demerits: the government may still control the board, and the company may be exempted from some rules.

## Role and changing role of the public sector

After independence, public sector units were set up for **industrial development**, **balance of payments** (import substitution), **infrastructure**, **regional development** and **social welfare**. Over time, many ran at a loss.

Since the **New Economic Policy of 1991**, government policy reduced the number of sectors reserved for the public sector (now only a few strategic sectors), allowed disinvestment of government shares, and gave private firms more freedom and competition. The aim is efficiency and the use of private capital, while the government keeps control over security-related and strategic areas. **Disinvestment** means the sale of government equity in a public sector unit to private investors or the public.

## Global enterprises (multinational corporations)

A global enterprise is a business operating in more than one country, with headquarters in a home country and branches, subsidiaries or affiliates abroad. Features:

1. **Huge capital resources** and large spending on research and development.
2. **Advanced technology** and modern methods of production.
3. **Product innovation** and global brand marketing.
4. **Centralised control** through the parent company.
5. Ability to **operate in many countries** and shift production where costs are lower.

Benefits to the host country include jobs, technology transfer and export earnings. Risks include dominance by a foreign business, loss of domestic firms, and profit remittance abroad.

## Joint ventures and public-private partnership

A **joint venture** is a business formed by two or more partners, at least one of which is a foreign partner or a different type of organisation. Examples: Maruti Suzuki (Indian government and Suzuki) and Airtel in several African markets. Joint ventures bring shared capital, shared risk, new technology and local knowledge.

**Public-Private Partnership (PPP)** is an arrangement in which the government and private firms share the risks and costs of a project. Models include:

- **BOOT** — the private partner **Builds**, **Operates** and **Owns** the project for a stated period, then **Transfers** it to the government (for example a toll road).
- **BOO** — **Build**, **Own** and **Operate**, with no transfer.
- **BOLT** — **Build**, **Operate**, **Lease** and **Transfer**.

Roads, metros, airports and hospitals use PPP models to share the burden on public finances.

## Common mistakes

- Calling a government company one where government holds **all** shares. The legal test is at least 51 per cent of paid-up share capital.
- Confusing disinvestment with privatisation. Disinvestment is any sale of government equity, even a minority stake; full privatisation is the sale of control.
- Saying PPP means the government gives money. In PPP the private partner also invests and takes on risks for a limited period.

## Quick revision

Departmental: part of government, no separate entity. Corporation: made by special Act, autonomous. Government company: Companies Act, at least 51 per cent government capital. 1991 policy: reduced reservation and disinvestment. MNCs: large capital, technology, innovation, central control. JV and PPP: shared risk.
''',
            "resources": [
                {
                    "title": "NCERT — Business Studies, Class XI (Chapter 3)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "Department of Investment and Public Asset Management — disinvestment",
                    "url": "https://dipam.gov.in/",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Minimum government shareholding",
                    "description": "Apply the Companies Act test for a government company.",
                    "instructions": (
                        "A company registered under the Companies Act, 2013 needs to "
                        "be classified as a government company. What minimum percentage "
                        "of its paid-up share capital must the government hold? Answer "
                        "with the number only (for example, 60 for 60 per cent)."
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "business",
                    "starter": "Government holding must be at least ___ per cent.\n",
                    "solution": "At least 51 per cent of paid-up share capital must be held by the central or state government or both.",
                    "tests": "",
                    "answer_spec": {
                        "value": 51,
                        "tolerance": 0,
                        "unit": "%",
                        "label": "Minimum government holding",
                        "decimals": 0,
                    },
                    "hints": ["It is a simple majority of paid-up share capital."],
                    "points": 5,
                    "minutes": 3,
                    "tags": ["public-sector", "government-company"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 3 Assessment — Public, Private and Global Enterprises",
        "description": "Public sector forms, disinvestment, MNCs, joint ventures and PPP.",
        "passing_score": 70,
        "questions": [
            {
                "content": "Which form of public enterprise is created by a special Act of Parliament and has a separate legal entity?",
                "options": [
                    ("Statutory corporation", True),
                    ("Departmental undertaking", False),
                    ("Government company", False),
                    ("Partnership firm", False),
                ],
                "explanation": "A statutory corporation is set up by a special Act that defines its powers and functions.",
            },
            {
                "content": "Selling part of the government's shareholding in a public sector undertaking is called:",
                "options": [
                    ("Disinvestment", True),
                    ("Nationalisation", False),
                    ("Memorandum of association", False),
                    ("Outsourcing", False),
                ],
                "explanation": "Disinvestment is the sale of government equity in a public sector unit.",
            },
            {
                "content": "In a BOOT public-private partnership, the private partner:",
                "options": [
                    ("Builds and operates the project for a period, then transfers it to the government", True),
                    ("Builds the project and hands it over at once", False),
                    ("Only leases the project from the government", False),
                    ("Runs the project forever without transfer", False),
                ],
                "explanation": "BOOT stands for Build, Operate, Own, Transfer after the agreed period.",
            },
            {
                "content": "Which is NOT a feature of a global enterprise?",
                "options": [
                    ("Decentralised control by each host government", True),
                    ("Huge capital resources", False),
                    ("Product innovation", False),
                    ("Centralised control from the parent company", False),
                ],
                "explanation": "Global enterprises keep centralised control in the parent company, not in host governments.",
            },
            {
                "content": "A company registered under the Companies Act in which both the central government and a state government together hold 55 per cent of paid-up capital is:",
                "options": [
                    ("A government company", True),
                    ("A statutory corporation", False),
                    ("A departmental undertaking", False),
                    ("A joint venture that is not a company", False),
                ],
                "explanation": "Any company with at least 51 per cent government holding, central, state or both, is a government company.",
            },
            {
                "content": "The main reason for adopting a public-private partnership for metro rail is to:",
                "options": [
                    ("Share the cost and risk between government and private partners", True),
                    ("Avoid any role for the government", False),
                    ("Increase the number of public sector departments", False),
                    ("Keep all profits with the government", False),
                ],
                "explanation": "PPP shares investment, risk and expertise between the government and private partners.",
            },
        ],
    },
    "projects": [],
}
