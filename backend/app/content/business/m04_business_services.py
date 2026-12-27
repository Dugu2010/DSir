"""Module 4 — Business Services."""

MODULE = {
    "slug": "business-services",
    "title": "Business Services",
    "description": (
        "How banks, insurers, transporters, warehouses and communication firms "
        "support business, with the principles of insurance and the working of "
        "e-banking."
    ),
    "objectives": [
        "Classify business services and describe banking functions",
        "Explain the principles of insurance and types of insurance",
        "Describe transport, warehousing and communication services",
        "Apply the average clause in an insurance claim",
    ],
    "estimated_duration_minutes": 120,
    "lessons": [
        {
            "slug": "banking-insurance-transport-warehousing",
            "title": "Banking, Insurance and Other Business Services",
            "description": (
                "Banking functions and e-banking, seven principles of insurance, "
                "transport and warehousing, analysed through Indian examples."
            ),
            "difficulty": "beginner",
            "minutes": 50,
            "tags": ["banking", "insurance", "warehousing", "transport"],
            "objectives": [
                "Explain the functions of commercial banks and e-banking services",
                "State and apply the principles of insurance",
                "Distinguish types of insurance",
                "Describe the role of transport, warehousing and communication",
            ],
            "content": r'''# Banking, Insurance and Other Business Services

**Business services** are intangible activities that support production and trade. Unlike goods, a service cannot be stored, touched or owned; it is consumed as it is produced.

## Banking

A **commercial bank** accepts deposits and lends money. Its main functions are:

- **Primary functions:** accepting demand deposits (current, savings) and time deposits (fixed, recurring), advancing loans and cash credit, and creating credit.
- **Secondary functions:** agency services such as collecting cheques, paying bills and buying securities on a customer's behalf; general utility services such as lockers, letters of credit and foreign exchange.

**Types of accounts:** current account for businesses (no interest, many withdrawals), savings account (interest, limited withdrawals), fixed deposit (lump sum for a fixed term at higher interest), recurring deposit (regular monthly deposits).

**e-banking** lets customers use banking through the internet, mobile apps, ATMs, debit and credit cards, NEFT, RTGS, IMPS and UPI. Benefits: 24x7 access, lower cost, faster settlement, convenience. Risks: fraud, phishing and data theft, so banks use two-factor authentication and encryption.

## Insurance

Insurance spreads the risk of a loss over many people. The insured pays a **premium** to the insurer; the insurer pays the **claim** if the insured event happens.

### Principles of insurance

1. **Utmost good faith:** both parties must disclose every material fact honestly.
2. **Insurable interest:** the insured must suffer a financial loss if the event occurs.
3. **Indemnity:** a general insurance claim cannot exceed the actual loss, so the insured neither gains nor loses.
4. **Contribution:** if the same property is insured with several insurers, they share the loss in proportion to their policies.
5. **Subrogation:** after paying the claim, the insurer acquires the insured's right to recover the loss from a third party at fault.
6. **Mitigation:** the insured must take reasonable steps to reduce the loss.
7. **Causa proxima:** the nearest dominant cause decides whether the claim is payable.

### Types of insurance

- **Life insurance** (not a contract of indemnity): protection for the family and long-term savings. Examples: term insurance, endowment, money-back plans.
- **Fire insurance:** loss of property or stock due to fire.
- **Marine insurance:** loss of cargo or ship during sea transport.
- **Health insurance:** medical expenses of the insured.

### Average clause

When stock is under-insured, the insurer pays only in proportion to the insurance taken:

```text
Claim = Loss × Insured amount / Value of stock on the date of loss
```

Stock worth ₹5,00,000 is insured for ₹4,00,000. A fire destroys stock worth ₹1,00,000.

```text
Claim = 1,00,000 × 4,00,000 / 5,00,000 = ₹80,000
```

The owner bears the remaining ₹20,000, which is the price of under-insurance.

## Transport, warehousing and communication

- **Transport** moves goods and people by road, rail, water, air and pipelines. It creates **place utility** by moving goods to where they are wanted.
- **Warehousing** stores goods between production and sale. Types: bonded warehouses (imported goods kept till duty is paid), government warehouses (FCI), private warehouses, public warehouses, and cooperative warehouses. Warehousing creates **time utility**.
- **Communication** services include postal and courier services, telecom (BSNL, Jio, Airtel), and broadcasting. They spread information, which is essential for marketing and management.

## Common mistakes

- Saying life insurance is a contract of indemnity. It is not: a human life cannot be valued in money, so a fixed sum is paid.
- Treating an overdraft as a time deposit. It is a loan facility on a current account.
- Forgetting to apply the average clause. In under-insurance numericals, the claim is always reduced in proportion.

## Quick revision

Bank: deposits, loans, agency and utility services; e-banking adds 24x7 digital access. Insurance principles: utmost good faith, insurable interest, indemnity, contribution, subrogation, mitigation, causa proxima. Under-insurance cuts the claim in proportion. Transport gives place utility; warehousing gives time utility.
''',
            "resources": [
                {
                    "title": "NCERT — Business Studies, Class XI (Chapter 4)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "Insurance Regulatory and Development Authority of India",
                    "url": "https://irdai.gov.in/",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Insurance claim under the average clause",
                    "description": "Under-insurance reduces the claim in proportion to the insured value.",
                    "instructions": (
                        "Stock worth ₹5,00,000 on the date of a fire was insured for "
                        "₹4,00,000. Stock worth ₹1,00,000 was destroyed. Compute the "
                        "amount the insurer will pay under the average clause, in rupees."
                    ),
                    "type": "numeric_answer",
                    "difficulty": "medium",
                    "language": "business",
                    "starter": "Insured = 4,00,000\nStock value = 5,00,000\nLoss = 1,00,000\nClaim = Loss x Insured / Value\n",
                    "solution": "Claim = 1,00,000 × 4,00,000 / 5,00,000 = ₹80,000",
                    "tests": "",
                    "answer_spec": {
                        "value": 80000,
                        "tolerance": 0,
                        "unit": "₹",
                        "label": "Insurance claim payable",
                        "decimals": 0,
                    },
                    "hints": [
                        "The policy covers only four-fifths of the stock value.",
                        "Multiply the loss by 4,00,000/5,00,000.",
                    ],
                    "points": 10,
                    "minutes": 6,
                    "tags": ["insurance", "indemnity", "average-clause"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 4 Assessment — Business Services",
        "description": "Banking, insurance, transport, warehousing and communication.",
        "passing_score": 70,
        "questions": [
            {
                "content": "Which of the following is a primary function of a commercial bank?",
                "options": [
                    ("Accepting deposits and granting loans", True),
                    ("Providing lockers", False),
                    ("Collecting cheques for customers", False),
                    ("Buying shares on behalf of customers", False),
                ],
                "explanation": "Accepting deposits and lending are the primary functions; lockers and collections are secondary services.",
            },
            {
                "content": "The principle that a general insurance claim should not exceed the actual loss is:",
                "options": [
                    ("Indemnity", True),
                    ("Utmost good faith", False),
                    ("Contribution", False),
                    ("Causa proxima", False),
                ],
                "explanation": "Indemnity restores the insured to the same financial position as before the loss.",
            },
            {
                "content": "Life insurance is different from fire insurance because:",
                "options": [
                    ("Life insurance is not a contract of indemnity", True),
                    ("Life insurance has no premium", False),
                    ("Fire insurance has no insurable interest", False),
                    ("Life insurance covers only one year", False),
                ],
                "explanation": "Human life cannot be valued in money, so a fixed sum is paid; it is not a contract of indemnity.",
            },
            {
                "content": "A warehouse used to store imported goods until customs duty is paid is called a:",
                "options": [
                    ("Bonded warehouse", True),
                    ("Public warehouse", False),
                    ("Cooperative warehouse", False),
                    ("Private warehouse", False),
                ],
                "explanation": "Bonded warehouses keep imported goods until duty is paid; they are licensed by the government.",
            },
            {
                "content": "NEFT, RTGS and UPI are examples of:",
                "options": [
                    ("e-banking payment systems", True),
                    ("Types of insurance", False),
                    ("Warehouse categories", False),
                    ("Credit rating agencies", False),
                ],
                "explanation": "These are electronic funds transfer systems offered through e-banking.",
            },
            {
                "content": "Transport creates place utility, while warehousing creates:",
                "options": [
                    ("Time utility", True),
                    ("Form utility", False),
                    ("Possession utility only", False),
                    ("No utility", False),
                ],
                "explanation": "Storage keeps goods available until they are needed, which is time utility.",
            },
        ],
    },
    "projects": [],
}
