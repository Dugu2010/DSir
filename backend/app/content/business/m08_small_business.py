"""Module 8 — Small Business and Entrepreneurship (MSME)."""

MODULE = {
    "slug": "msme-and-entrepreneurship",
    "title": "MSMEs and Business Entrepreneurship",
    "description": (
        "The role, problems and support of micro, small and medium enterprises, "
        "what makes an entrepreneur, start-ups, and intellectual property rights."
    ),
    "objectives": [
        "Classify micro, small and medium enterprises and state their role in India",
        "Explain the problems faced by small businesses and government support",
        "Describe entrepreneurship, its characteristics and functions",
        "Explain start-ups and the main types of intellectual property rights",
    ],
    "estimated_duration_minutes": 120,
    "lessons": [
        {
            "slug": "msme-entrepreneurship-and-ipr",
            "title": "MSMEs, Entrepreneurship and Intellectual Property",
            "description": (
                "Why small firms matter to the Indian economy, how MSMEs are "
                "classified, what entrepreneurs do, and how patents, copyrights, "
                "trademarks and designs protect ideas."
            ),
            "difficulty": "beginner",
            "minutes": 45,
            "tags": ["msme", "entrepreneurship", "startup", "ipr"],
            "objectives": [
                "Classify MSMEs and state their role in the economy",
                "List problems of small business and government support measures",
                "Explain the meaning, characteristics and functions of an entrepreneur",
                "Distinguish patent, copyright, trademark and design",
            ],
            "content": r'''# MSMEs, Entrepreneurship and Intellectual Property

**Micro, Small and Medium Enterprises (MSMEs)** are businesses that invest relatively little in plant, machinery or equipment, and have limited turnover. In India they are registered under the **MSMED Act, 2006**, which classifies manufacturing and service enterprises as micro, small or medium by the investment in plant and machinery (for manufacturing) or equipment (for services) and by annual turnover. The numeric limits are revised by government notification from time to time; the revised limits notified in 2025 are given in the table below, and the current figures should always be checked on the official MSME portal.

| Category | Investment in plant and machinery / equipment | Annual turnover |
|---|---|---|
| Micro | Up to ₹2.5 crore | Up to ₹10 crore |
| Small | Up to ₹25 crore | Up to ₹100 crore |
| Medium | Up to ₹125 crore | Up to ₹500 crore |

## Role of MSMEs in the Indian economy

1. **Employment generation:** they use labour-intensive methods, so they create many jobs per unit of capital.
2. **Balanced regional development:** they can be set up in villages and small towns, spreading industry.
3. **Contribution to exports** and to manufacturing output.
4. **Support to large firms** as suppliers of components and services.
5. **Entrepreneurship development** and use of local resources and skills.
6. **Raised standard of living** by making goods available at lower prices.

## Problems of small business

- **Inadequate finance:** banks hesitate without collateral; working capital is scarce.
- **Marketing problems:** weak bargaining power and competition from big brands.
- **Raw material and technology:** poor quality, high prices, and limited access to modern machines.
- **Administrative burden:** licences and compliance cost more for a small firm.
- **Skilled labour:** difficulty attracting and retaining trained workers.

**Government support:** MSME Development Institutes, District Industries Centres, credit guarantee schemes, the Udyam registration portal, cluster development, and access to the Government e-Marketplace (GeM).

## Entrepreneurship

An **entrepreneur** is a person who spots an opportunity, gathers resources, and creates a new business while bearing the risk. **Entrepreneurship** is the process of creating and managing a new venture for value.

**Characteristics:** need for achievement, initiative, risk-bearing, creativity and innovation, leadership, hard work, persistence, and the ability to see opportunities where others see problems.

**Functions:** planning the venture, raising funds, arranging resources, organising production or service, marketing, managing people, and taking decisions under uncertainty.

## Start-ups

A **start-up** is a new business designed for fast growth, usually based on a new product, service or business model. In India, DPIIT recognises eligible start-ups under **Startup India**, giving them benefits such as easier compliance and access to funding. Start-ups face high uncertainty, so they often seek **venture capital** or angel investment.

## Intellectual property rights (IPR)

- **Patent:** protection for a new invention. In India, a patent lasts **20 years** from the date of filing.
- **Copyright:** protection for original creative works such as books, music, films and software.
- **Trademark:** protection for a brand name, logo or slogan that identifies a product.
- **Design:** protection for the appearance and shape of an article.
- **Geographical indication:** protection for products linked to a place, such as Darjeeling tea.

IPR encourages innovation by giving creators a limited monopoly while the work is used commercially, and disclosure of the invention lets others build on it after the term ends.

## Common mistakes

- Using the investment limit alone to classify an MSME. Both investment and turnover tests must be satisfied to remain in a category.
- Confusing a patent with a copyright. Patents protect inventions; copyrights protect creative expression.
- Listing "profit only" as the aim of an entrepreneur. Risk-bearing, innovation and organisation are also central.

## Quick revision

MSMEs: micro, small, medium by investment and turnover; big role in jobs, regional growth, exports. Problems: finance, marketing, raw material, compliance, skilled labour. Entrepreneur: opportunity + resources + risk. IPR: patent 20 years, copyright for creative works, trademark for brands, design for appearance.
''',
            "resources": [
                {
                    "title": "NCERT — Business Studies, Class XI (Small Business)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "Ministry of Micro, Small and Medium Enterprises — MSME classification",
                    "url": "https://msme.gov.in/",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Term of a patent in India",
                    "description": "Recall the statutory term of a patent.",
                    "instructions": (
                        "For how many years is a patent granted in India under the "
                        "Patents Act, 1970, counted from the date of filing? Answer in "
                        "years."
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "business",
                    "starter": "Patent term in India = ___ years (from the date of filing).\n",
                    "solution": "A patent is granted for 20 years from the date of filing the application.",
                    "tests": "",
                    "answer_spec": {
                        "value": 20,
                        "tolerance": 0,
                        "unit": "years",
                        "label": "Patent term",
                        "decimals": 0,
                    },
                    "hints": ["It is two decades from the filing date."],
                    "points": 5,
                    "minutes": 3,
                    "tags": ["ipr", "patent"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 8 Assessment — MSMEs and Business Entrepreneurship",
        "description": "MSME classification, role, problems, entrepreneurship and IPR.",
        "passing_score": 70,
        "questions": [
            {
                "content": "Which Act provides for the classification of micro, small and medium enterprises in India?",
                "options": [
                    ("MSMED Act, 2006", True),
                    ("Companies Act, 2013", False),
                    ("Indian Partnership Act, 1932", False),
                    ("Consumer Protection Act, 2019", False),
                ],
                "explanation": "The Micro, Small and Medium Enterprises Development Act, 2006 provides the framework.",
            },
            {
                "content": "MSMEs help balanced regional development mainly because they:",
                "options": [
                    ("Can be set up in rural and semi-urban areas with local resources", True),
                    ("Are always owned by the government", False),
                    ("Need huge investment in plant and machinery", False),
                    ("Import all their raw material", False),
                ],
                "explanation": "Lower investment needs let small units start in small towns and villages, spreading industry.",
            },
            {
                "content": "Which of the following is a problem faced by small businesses?",
                "options": [
                    ("Difficulty in raising adequate finance", True),
                    ("Excessively low compliance cost", False),
                    ("Too many skilled workers", False),
                    ("Guaranteed export orders", False),
                ],
                "explanation": "Small firms often lack collateral and face high borrowing costs; finance is a classic problem.",
            },
            {
                "content": "An entrepreneur is best described as a person who:",
                "options": [
                    ("Spots an opportunity, organises resources and bears the risk", True),
                    ("Works for a fixed salary in a factory", False),
                    ("Lends money to businesses for interest", False),
                    ("Buys shares on the stock exchange daily", False),
                ],
                "explanation": "Entrepreneurs identify opportunities, combine resources and carry the risk of the venture.",
            },
            {
                "content": "A new invention of a water-saving irrigation device is best protected by:",
                "options": [
                    ("A patent", True),
                    ("A copyright", False),
                    ("A trademark", False),
                    ("A geographical indication", False),
                ],
                "explanation": "Patents protect new inventions; copyrights protect creative works.",
            },
            {
                "content": "Which of the following is NOT a typical characteristic of entrepreneurship?",
                "options": [
                    ("Avoiding all risk at any cost", True),
                    ("Initiative", False),
                    ("Innovation", False),
                    ("Persistence in the face of failure", False),
                ],
                "explanation": "Entrepreneurs assess and bear calculated risk; avoiding risk entirely is not an entrepreneurial trait.",
            },
        ],
    },
    "projects": [],
}
