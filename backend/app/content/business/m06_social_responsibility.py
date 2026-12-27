"""Module 6 — Social Responsibility of Business and Business Ethics."""

MODULE = {
    "slug": "social-responsibility-and-business-ethics",
    "title": "Social Responsibility of Business and Business Ethics",
    "description": (
        "Why businesses owe duties to owners, workers, consumers, the community "
        "and the environment, how CSR works in India, and what business ethics "
        "means in daily decisions."
    ),
    "objectives": [
        "Define social responsibility and list kinds of responsibility",
        "State the arguments for and against social responsibility",
        "Describe responsibilities towards different interest groups",
        "Explain business ethics and environmental protection",
    ],
    "estimated_duration_minutes": 100,
    "lessons": [
        {
            "slug": "social-responsibility-business-ethics-environment",
            "title": "Social Responsibility, Ethics and the Environment",
            "description": (
                "The responsibilities of a business beyond profit: interest groups, "
                "CSR spending under the Companies Act, ethical decisions and the "
                "duties of business towards the environment."
            ),
            "difficulty": "beginner",
            "minutes": 45,
            "tags": ["social-responsibility", "csr", "business-ethics", "environment"],
            "objectives": [
                "Define social responsibility and kinds of responsibility",
                "Explain arguments for and against social responsibility",
                "Describe responsibilities towards different groups",
                "Explain business ethics and steps to protect the environment",
            ],
            "content": r'''# Social Responsibility, Ethics and the Environment

**Social responsibility** is a business's obligation to act in ways that protect and improve the welfare of society along with its own interests. It rests on the idea that a business uses society's resources, so it owes something back.

## Kinds of responsibility

- **Economic responsibility:** earn a fair return for owners and pay for the resources used.
- **Legal responsibility:** obey laws on taxes, wages, safety and pollution.
- **Ethical responsibility:** do what is fair even when the law does not compel it, such as not charging unfair prices in an emergency.
- **Discretionary responsibility:** voluntary effort for social causes, such as a school for children of workers.

These layers are often shown as a pyramid, with economic duties at the base and voluntary duties at the top.

## Arguments for social responsibility

1. **Public expectation:** society expects a business to behave well.
2. **Long-run survival:** a clean environment and a healthy community help the business itself.
3. **Moral justification:** businesses use society's resources and should repay it.
4. **Social power:** a large firm's decisions affect many people, so it must use that power responsibly.
5. **Avoids government regulation:** businesses that clean up their own act face fewer new laws.
6. **Better public image and loyal employees.**

## Arguments against

- The **primary duty is profit** to owners and shareholders.
- Managers are **not trained** in social work and may waste resources.
- Business **lacks accountability** to the public for social spending.
- It may **dilute competition** by burdening firms with costs outside their work.

## Responsibilities towards interest groups

| Group | Responsibility |
|---|---|
| Owners and investors | Fair return, accurate accounts, safeguards for capital |
| Workers | Fair wages, safe workplace, opportunities, respect for dignity |
| Consumers | Quality goods, fair prices, truthful advertising, grievance handling |
| Suppliers | Fair terms, prompt payment, no exploitation |
| Community | Employment, local development, support in disasters |
| Environment | Reduce pollution, conserve resources, use clean technology |

## CSR under Indian law

Section 135 of the **Companies Act, 2013** requires every company with a net worth of ₹500 crore or more, or turnover of ₹1,000 crore or more, or net profit of ₹5 crore or more during the immediately preceding financial year to spend at least **2 per cent** of its average net profit of the last three years on CSR activities. A CSR committee guides the spending. CSR is expected to be a strategic choice, not merely a legal duty.

## Business ethics

**Business ethics** is the set of moral standards and principles that guide business conduct. It deals with fairness, honesty, transparency and respect for stakeholders. Elements include honesty in dealings, respect for the law and public interest, fair treatment of workers and customers, and avoiding conflicts of interest.

Common unethical practices: selling substandard goods, misleading advertisements, bribery, insider trading, tax evasion and polluting rivers. Codes of conduct, whistle-blower policies and ethics training help build an ethical culture.

## Business and environmental protection

**Causes of environmental pollution:** random discharge of industrial waste into water and air, carbon fuels and smoke, excess use of pesticides and chemicals, and careless disposal of plastic and e-waste.

**Steps a business can take:**

1. Use cleaner fuels and renewable energy.
2. Install effluent treatment plants and scrubbers.
3. Adopt **3Rs** — reduce, reuse, recycle.
4. Design eco-friendly packaging and products.
5. Train employees in safety and environmental practices.
6. Get environmental clearances and audits done honestly.

## Common mistakes

- Writing that CSR is compulsory for every company. Only companies above the thresholds in Section 135 must spend.
- Treating social responsibility as charity only. It begins with lawful and fair conduct and includes economic and legal duties.
- Equating legal with ethical. An act can be legal and still be unethical, such as hidden charges in fine print.

## Quick revision

Social responsibility: economic, legal, ethical, discretionary. For: public expectation, survival, moral duty; Against: profit duty, lack of skill, cost. Section 135 CSR: 2 per cent of average net profit for companies above the stated thresholds. Ethics: fair, honest conduct. Environment: clean fuels, treatment plants, 3Rs, audits.
''',
            "resources": [
                {
                    "title": "NCERT — Business Studies, Class XI (Chapter 6)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "Ministry of Corporate Affairs — CSR in India",
                    "url": "https://www.mca.gov.in/content/mca/global/en/policies-and-schemes/csr.html",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "CSR spending under Section 135",
                    "description": "Apply the statutory percentage of average net profit.",
                    "instructions": (
                        "A company covered by Section 135 of the Companies Act, 2013 "
                        "has an average net profit of ₹8,00,00,000 for the last three "
                        "financial years. Compute the minimum amount it must spend on "
                        "CSR in rupees."
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "business",
                    "starter": "Average net profit = 8,00,00,000\nCSR rate = 2%\nCSR amount = ?\n",
                    "solution": "8,00,00,000 × 2% = ₹16,00,000",
                    "tests": "",
                    "answer_spec": {
                        "value": 1600000,
                        "tolerance": 0,
                        "unit": "₹",
                        "label": "Minimum CSR spending",
                        "decimals": 0,
                    },
                    "hints": ["Take 2 per cent of the average net profit of the last three years."],
                    "points": 10,
                    "minutes": 5,
                    "tags": ["csr", "companies-act"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 6 Assessment — Social Responsibility and Business Ethics",
        "description": "Kinds of responsibility, arguments, interest groups, CSR and environment.",
        "passing_score": 70,
        "questions": [
            {
                "content": "A company sets up a free school for children of its workers even though no law requires it. This is an example of:",
                "options": [
                    ("Discretionary responsibility", True),
                    ("Legal responsibility", False),
                    ("Economic responsibility", False),
                    ("Tax avoidance", False),
                ],
                "explanation": "Voluntary action for a social cause beyond legal duty is discretionary responsibility.",
            },
            {
                "content": "Which of the following is an argument AGAINST social responsibility of business?",
                "options": [
                    ("Managers are not trained in social work", True),
                    ("It improves the public image", False),
                    ("It helps long-run survival", False),
                    ("It reduces the need for new regulation", False),
                ],
                "explanation": "Opponents argue managers lack social-work skills and that owners' profits come first.",
            },
            {
                "content": "Under Section 135 of the Companies Act, 2013, covered companies must spend on CSR at least:",
                "options": [
                    ("2 per cent of average net profit of the last three years", True),
                    ("5 per cent of annual turnover", False),
                    ("2 per cent of paid-up capital", False),
                    ("10 per cent of net worth", False),
                ],
                "explanation": "The statutory amount is at least 2 per cent of the average net profit of the immediately preceding three financial years.",
            },
            {
                "content": "Truthful advertising and a proper grievance cell are chiefly responsibilities towards:",
                "options": [
                    ("Consumers", True),
                    ("Owners", False),
                    ("Suppliers", False),
                    ("Government regulators", False),
                ],
                "explanation": "Quality, fair price, honest advertising and complaint handling are duties towards consumers.",
            },
            {
                "content": "Which practice is unethical even if it may be legal?",
                "options": [
                    ("Hiding large charges in fine print so customers miss them", True),
                    ("Publishing an audited annual report", False),
                    ("Paying taxes on time", False),
                    ("Training employees in safety", False),
                ],
                "explanation": "Concealing material charges is deceptive conduct and violates fair dealing, even if technically allowed.",
            },
            {
                "content": "Installing an effluent treatment plant in a factory is mainly a step to:",
                "options": [
                    ("Prevent water pollution", True),
                    ("Increase employee salaries", False),
                    ("Reduce advertising cost", False),
                    ("Improve the credit rating only", False),
                ],
                "explanation": "Effluent treatment treats waste water before discharge, protecting water from pollution.",
            },
        ],
    },
    "projects": [],
}
