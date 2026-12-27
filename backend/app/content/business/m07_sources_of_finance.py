"""Module 7 — Sources of Business Finance."""

MODULE = {
    "slug": "sources-of-business-finance",
    "title": "Sources of Business Finance",
    "description": (
        "Where a business gets money: owned and borrowed capital, short-term and "
        "long-term sources, their merits and limits, and how to choose between them."
    ),
    "objectives": [
        "Classify sources of finance by period, ownership and generation",
        "Explain shares, debentures, retained earnings, trade credit, factoring and leases",
        "State merits and limitations of each major source",
        "Choose a suitable source for a stated business need",
    ],
    "estimated_duration_minutes": 130,
    "lessons": [
        {
            "slug": "sources-of-business-finance-compared",
            "title": "Sources of Business Finance Compared",
            "description": (
                "Owned versus borrowed funds, long-term versus short-term sources, "
                "and the factors that decide which source fits a business."
            ),
            "difficulty": "intermediate",
            "minutes": 50,
            "tags": ["finance", "equity", "debentures", "trade-credit"],
            "objectives": [
                "Classify sources of finance",
                "Explain equity shares, preference shares and debentures",
                "Describe retained earnings, trade credit, factoring and lease financing",
                "Apply factors affecting choice of finance to cases",
            ],
            "content": r'''# Sources of Business Finance Compared

No business can run without funds. **Finance** is required for fixed assets, working capital and expansion. Sources are classified in three ways:

1. **By period:** long-term (more than 5 years), medium-term (1 to 5 years), short-term (up to 1 year).
2. **By ownership:** **owned funds** (equity, retained earnings) that carry no fixed repayment, and **borrowed funds** (loans, debentures) that must be repaid with interest.
3. **By generation:** internal sources (retained earnings) and external sources (shares, loans).

## Share capital

- **Equity shares:** owners' capital. Equity shareholders get dividends only if profits allow, bear the highest risk, and have voting rights. Merits: no fixed charge on profit, permanent capital, no repayment. Limits: equity is diluted and dividends are not tax-deductible.
- **Preference shares:** get a fixed dividend before equity shareholders and priority in repayment, usually without voting rights. Merits: fixed return and no dilution of control. Limits: dividend is still payable only out of profits, and the rate may be higher than on debt.

## Retained earnings (ploughed-back profit)

Profit kept in the business instead of being distributed. Merits: no cost of issue, no fixed charge, increases owner's stake, useful for expansion. Limits: suitable only for firms with steady profits, and excessive retention can annoy shareholders.

## Borrowed funds

- **Debentures:** acknowledgements of debt issued by a company, usually carrying a fixed interest rate and secured by assets. Merits: fixed cost, no dilution of control, interest is a deductible expense. Limits: interest must be paid even in loss years, and assets are pledged.
- **Term loans from banks and financial institutions:** repaid over a fixed period. Merits: easy for established firms; limits: collateral and covenants.
- **Public deposits:** short-to-medium-term deposits accepted from the public at fixed rates. Not available to all firms; regulated by the RBI for companies.
- **Trade credit:** credit allowed by suppliers for purchases. A source of working capital; it raises the cost of goods if a cash discount is lost and can strain supplier relations.
- **Factoring:** a firm sells its receivables to a factor who collects them for a fee. Gives immediate cash but reduces the amount received.
- **Lease financing:** a firm uses an asset for a fixed rent without buying it. **Financial lease** is long-term with the risk and reward passed to the lessee; **operating lease** is short-term and cancellable, with the lessor maintaining the asset.
- **Commercial paper:** unsecured short-term promissory note issued by large, highly rated firms.
- **Venture capital:** equity for high-risk new firms with growth potential.

## Choosing a source: key factors

| Factor | Effect on choice |
|---|---|
| Cost | Debt interest is often cheaper than equity because interest is tax-deductible |
| Risk | Debt increases fixed obligation; a loss year can make repayment hard |
| Control | Equity dilutes control; debt keeps it with owners |
| Tax benefit | Interest is deductible; dividends are not |
| Flexibility | Retained earnings and public deposits are flexible |
| Duration of need | Short-term needs match trade credit and factoring |
| Legal formalities | Equity and debentures need SEBI and Companies Act compliance |

## Worked example: funds raised by an equity issue

A company issues 2,00,000 equity shares of face value ₹10 each at a premium of ₹5 per share.

```text
Issue price per share = ₹10 + ₹5 = ₹15
Amount raised = 2,00,000 × 15 = ₹30,00,000
Of this, ₹20,00,000 is share capital and ₹10,00,000 is securities premium
```

## Common mistakes

- Saying preference shareholders always have voting rights. Normally they vote only on matters affecting their rights.
- Calling debenture holders owners. They are creditors of the company.
- Treating trade credit as free. Missing the cash discount is an implicit cost.

## Quick revision

Owned funds: equity, retained earnings. Borrowed: debentures, loans, public deposits, commercial paper. Short-term: trade credit, factoring, bank overdraft. Lease: use without ownership. Choose by cost, risk, control, tax and duration.
''',
            "resources": [
                {
                    "title": "NCERT — Business Studies, Class XI (Chapter 7)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "Securities and Exchange Board of India",
                    "url": "https://www.sebi.gov.in/",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Amount raised by an equity issue at a premium",
                    "description": "Use the issue price including premium, not the face value.",
                    "instructions": (
                        "A company issues 2,00,000 equity shares of face value ₹10 each "
                        "at a premium of ₹5 per share. Compute the total amount raised "
                        "in rupees."
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "business",
                    "starter": "Shares = 2,00,000\nFace value = ₹10, Premium = ₹5\nIssue price = ₹15\nAmount raised = ?\n",
                    "solution": "Issue price = 10 + 5 = ₹15 per share; amount raised = 2,00,000 × 15 = ₹30,00,000",
                    "tests": "",
                    "answer_spec": {
                        "value": 3000000,
                        "tolerance": 0,
                        "unit": "₹",
                        "label": "Total amount raised",
                        "decimals": 0,
                    },
                    "hints": ["Add the premium to the face value to get the issue price."],
                    "points": 10,
                    "minutes": 5,
                    "tags": ["equity", "premium", "finance"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 7 Assessment — Sources of Business Finance",
        "description": "Owned and borrowed funds, short-term sources and choice of finance.",
        "passing_score": 70,
        "questions": [
            {
                "content": "Which of the following is an owned source of finance?",
                "options": [
                    ("Retained earnings", True),
                    ("Debentures", False),
                    ("Trade credit", False),
                    ("Bank term loan", False),
                ],
                "explanation": "Retained earnings are the owners' reinvested profit, so they are owned capital.",
            },
            {
                "content": "Debenture holders are best described as:",
                "options": [
                    ("Creditors of the company", True),
                    ("Owners of the company", False),
                    ("Partners of the company", False),
                    ("Preference shareholders", False),
                ],
                "explanation": "Debentures are debt instruments, so debenture holders are creditors who receive fixed interest.",
            },
            {
                "content": "In factoring, a firm:",
                "options": [
                    ("Sells its receivables to a factor for immediate cash", True),
                    ("Issues new equity shares to the public", False),
                    ("Borrows from a foreign bank", False),
                    ("Leases machinery from a supplier", False),
                ],
                "explanation": "A factor buys receivables at a discount and collects them from customers.",
            },
            {
                "content": "In a financial lease, the lessee usually:",
                "options": [
                    ("Bears the risk and reward of owning the asset during the lease", True),
                    ("Can cancel the lease at any time without cost", False),
                    ("Gets no use of the asset", False),
                    ("Is not required to pay rent", False),
                ],
                "explanation": "A financial lease is long-term and transfers the risks and rewards of ownership to the lessee.",
            },
            {
                "content": "Why do many companies prefer debt when it is cheap?",
                "options": [
                    ("Interest is a deductible expense while dividends are not", True),
                    ("Debt never has to be repaid", False),
                    ("Debt gives voting rights to lenders", False),
                    ("Debt reduces fixed obligations", False),
                ],
                "explanation": "Interest reduces taxable profit, so debt is often cheaper after tax; dividends come from post-tax profit.",
            },
            {
                "content": "Which source is most suitable to finance a seasonal rise in inventory for three months?",
                "options": [
                    ("Trade credit or bank cash credit", True),
                    ("Issue of equity shares", False),
                    ("Issue of debentures for 10 years", False),
                    ("Venture capital", False),
                ],
                "explanation": "Short-term working capital needs match short-term sources such as trade credit and cash credit.",
            },
        ],
    },
    "projects": [],
}
