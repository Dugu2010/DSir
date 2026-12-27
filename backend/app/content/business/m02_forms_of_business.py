"""Module 2 — Forms of Business Organisation."""

MODULE = {
    "slug": "forms-of-business-organisation",
    "title": "Forms of Business Organisation",
    "description": (
        "Sole proprietorship, partnership, Hindu undivided family, cooperative "
        "societies and companies: their features, merits, limitations and the "
        "factors that decide the right form."
    ),
    "objectives": [
        "Describe the features, merits and limitations of sole proprietorship and partnership",
        "Explain HUF, cooperative societies and joint stock companies",
        "Compare forms of organisation on liability, control and continuity",
        "Choose a suitable form of organisation for a given business situation",
    ],
    "estimated_duration_minutes": 150,
    "lessons": [
        {
            "slug": "choosing-a-form-of-business-organisation",
            "title": "Forms of Business Organisation Compared",
            "description": (
                "From the corner shop to the public company: features, merits and "
                "demerits of each form, with a decision guide for case questions."
            ),
            "difficulty": "beginner",
            "minutes": 55,
            "tags": ["sole-proprietor", "partnership", "company", "cooperative"],
            "objectives": [
                "Explain the features of sole proprietorship and partnership",
                "Describe HUF, cooperative society and company features",
                "Compare forms on liability, capital and continuity",
                "Apply choice-of-form factors to business situations",
            ],
            "content": r'''# Forms of Business Organisation Compared

A business idea needs a legal shape. The shape decides who owns the business, who bears losses, how decisions are made, and what happens when an owner dies or leaves.

## Sole proprietorship

One person owns, manages and controls the business. Features: no separate legal identity, unlimited liability, sole control, no separate law to start (only licences and registration where needed).

- **Merits:** quick decisions, secrecy, direct motivation, easy to start and close, personal contact with customers.
- **Demerits:** limited capital, unlimited liability, limited managerial skill, uncertain continuity.
- **Typical use:** small retail shop, tailoring unit, local bakery.

## Partnership

**Indian Partnership Act, 1932** defines a partnership as the relation between persons who agree to share the profits of a business carried on by all or any of them acting for all. Partners are individually and collectively called a **firm**. A **partnership deed** records the name, capital, profit-sharing ratio, duties, rules on admission and retirement of partners, and dispute settlement. Registration with the Registrar of Firms is optional in India, but an unregistered firm cannot file a suit to enforce its rights.

- **Merits:** more capital and skills than a sole trader, shared risk, flexible agreement.
- **Demerits:** unlimited liability of partners, possible conflict between partners, lack of continuity, limited capital compared with a company.
- **Types of partners:** active, sleeping, secret, nominal, partner by estoppel and partner by holding out. A **partner by estoppel** is treated as a partner to outsiders because he allowed himself to be represented as one.

## Hindu Undivided Family (HUF)

Business owned by members of a Hindu family. The **Karta** (senior-most member) manages it; **coparceners** are members with a right by birth. Features: joint ownership, limited capital, Karta's unlimited liability, and continuity by the next Karta.

## Cooperative society

A voluntary association of persons registered under the **Cooperative Societies Act, 1912** to promote the economic interests of members. Principles: **one member, one vote**; service motive; limited return on capital; open membership.

- **Merits:** low cost, limited liability, democratic control, government support, stability.
- **Demerits:** limited resources, inefficient management, delay in decisions, need for government supervision.
- **Types:** consumers' cooperative stores, producers' cooperatives, marketing cooperatives, credit cooperatives, farming cooperatives.

## Joint stock company

An artificial person created by law under the **Companies Act, 2013**. Features: separate legal entity, perpetual succession, common seal (optional now), limited liability, transfer of shares, separation of ownership and management.

| Feature | Private company | Public company |
|---|---|---|
| Minimum members | 2 | 7 |
| Maximum members | 200 | No limit |
| Minimum directors | 2 | 3 |
| Use of the word "Limited" | Must end with "Private Limited" | Must end with "Limited" |
| Transfer of shares | Restricted | Free on the stock exchange |
| Public issue of prospectus | Not required | Required |

- **Merits of a company:** large capital, limited liability, transferable shares, continuity, professional management.
- **Demerits:** complex formation, heavy regulation and paperwork, separation of ownership and management can create conflicts, lack of secrecy.

## Choosing a form: the decision guide

1. **Nature of business:** a small service shop suits sole proprietorship; a bank or large manufacturer needs a company.
2. **Capital needed:** companies and cooperatives raise funds from many members.
3. **Liability:** activities with high risk favour limited liability forms.
4. **Control:** an owner who wants full control prefers sole proprietorship.
5. **Continuity:** companies and cooperatives continue beyond the life of members.
6. **Cost and legal formalities:** partnership and sole proprietorship are cheap and quick; a company is expensive to set up and run.

## Case technique

When a case describes a family sweet shop that wants to grow into a packaged-food brand, a strong answer first names the present form (sole proprietorship), lists two limits (capital, unlimited liability), then recommends a private limited company or an LLP for limited liability and growth capital. Notice how each recommendation links to a factor above.

## Common mistakes

- Writing that a private company can have 200 shareholders **excluding** current employees. The 200 limit excludes present and former employees who are members.
- Saying a partnership needs compulsory registration. It is optional, though unregistered firms face legal limits.
- Confusing "limited liability" with "limited capital". Liability concerns how much of the owner's personal property can be taken to pay business debts.

## Quick revision

Sole trader: one owner, unlimited liability, quick decisions. Partnership: 2 to 50 partners, deed, unlimited liability. HUF: Karta and coparceners. Cooperative: one member, one vote, service motive. Company: separate legal person, limited liability, perpetual succession, private 2-200 members, public 7 and above.
''',
            "resources": [
                {
                    "title": "NCERT — Business Studies, Class XI (Chapter 2)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "Companies Act, 2013 — Ministry of Corporate Affairs",
                    "url": "https://www.mca.gov.in/content/mca/global/en/acts-rules/ebooks/acts.html",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Partner's share of profit",
                    "description": "Divide firm profit by the agreed profit-sharing ratio.",
                    "instructions": (
                        "A firm has three partners sharing profits equally. Profit for "
                        "the year is ₹4,80,000. Compute one partner's share in rupees."
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "business",
                    "starter": "Profit = 4,80,000\nPartners = 3, equal share\nShare of one partner = ?\n",
                    "solution": "4,80,000 / 3 = ₹1,60,000",
                    "tests": "",
                    "answer_spec": {
                        "value": 160000,
                        "tolerance": 0,
                        "unit": "₹",
                        "label": "Each partner's share",
                        "decimals": 0,
                    },
                    "hints": [
                        "Equal sharing means each gets one third.",
                        "Divide the profit by the number of partners.",
                    ],
                    "points": 10,
                    "minutes": 5,
                    "tags": ["partnership", "profit-sharing"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 2 Assessment — Forms of Business Organisation",
        "description": "Sole proprietorship, partnership, HUF, cooperative and company.",
        "passing_score": 70,
        "questions": [
            {
                "content": "The maximum number of partners in a firm under the Companies Rules is:",
                "options": [
                    ("50", True),
                    ("20", False),
                    ("100", False),
                    ("No limit", False),
                ],
                "explanation": "The Companies (Miscellaneous Rules) 2014 raised the partnership limit to 50 partners.",
            },
            {
                "content": "Which law governs the registration of partnership firms?",
                "options": [
                    ("Indian Partnership Act, 1932", True),
                    ("Companies Act, 2013", False),
                    ("Cooperative Societies Act, 1912", False),
                    ("Indian Contract Act, 1872 only", False),
                ],
                "explanation": "The Indian Partnership Act, 1932 defines and regulates partnerships in India.",
            },
            {
                "content": "A person who never invested capital but is declared a partner to outsiders because he allowed his name to be used is a:",
                "options": [
                    ("Partner by estoppel", True),
                    ("Sleeping partner", False),
                    ("Secret partner", False),
                    ("Nominal partner who is never liable", False),
                ],
                "explanation": "A partner by estoppel or holding out is liable to third parties who dealt on the belief that he was a partner.",
            },
            {
                "content": "Which feature is common to a cooperative society and a company?",
                "options": [
                    ("Limited liability of members", True),
                    ("One member, one vote in both", False),
                    ("Free transfer of shares in both", False),
                    ("Service motive only in both", False),
                ],
                "explanation": "Both give members limited liability. Voting by shares applies to companies, not cooperatives.",
            },
            {
                "content": "Minimum number of members and directors in a public company:",
                "options": [
                    ("7 members and 3 directors", True),
                    ("2 members and 2 directors", False),
                    ("7 members and 2 directors", False),
                    ("50 members and 3 directors", False),
                ],
                "explanation": "Under the Companies Act, 2013 a public company needs at least 7 members and 3 directors.",
            },
            {
                "content": "A partnership firm is not registered. Which statement is correct?",
                "options": [
                    ("It can still do business, but cannot file a suit to enforce its rights", True),
                    ("It is illegal and must close", False),
                    ("It becomes a private limited company automatically", False),
                    ("It loses the right to share profits", False),
                ],
                "explanation": "Registration is optional, but an unregistered firm cannot sue third parties or its partners to enforce its rights.",
            },
        ],
    },
    "projects": [],
}
