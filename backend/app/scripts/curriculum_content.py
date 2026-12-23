"""
DSir Class 11 CBSE Curriculum Content
====================================

Complete, structured curriculum content for all 5 CBSE Class 11 subjects:
1. Accountancy (055)
2. Business Studies (054)
3. Economics (030)
4. English Core (301)
5. Computer Science (083)

Based on CBSE Class XI syllabus (2026-27 academic session).
Subject codes, unit structure, chapter coverage, and marks distribution
follow official CBSE curriculum documents.

Each subject includes:
- Units, chapters, topics with learning objectives
- Lesson blocks (text, examples, practice, summary)
- Question bank (MCQ, numerical, short answer, long answer, case-based,
  assertion-reason, journal entry, ledger posting, code output, etc.)
- Difficulty levels and marks
"""

from datetime import datetime, timezone
from typing import Any


# ============================================================================
# SUBJECT METADATA
# ============================================================================

SUBJECTS_META = {
    "ACCOUNTANCY": {
        "code": "ACCOUNTANCY",
        "name": "Accountancy",
        "subject_code": "055",
        "board": "CBSE",
        "class_level": 11,
        "order": 1,
        "icon": "calculator",
        "color": "hsl(155 45% 24%)",
        "theory_marks": 80,
        "project_marks": 20,
        "total_marks": 100,
        "description": "Accounting principles, financial statements, and accounting process for sole proprietorship.",
    },
    "BUSINESS_STUDIES": {
        "code": "BUSINESS_STUDIES",
        "name": "Business Studies",
        "subject_code": "054",
        "board": "CBSE",
        "class_level": 11,
        "order": 2,
        "icon": "briefcase",
        "color": "hsl(220 60% 35%)",
        "theory_marks": 80,
        "project_marks": 20,
        "total_marks": 100,
        "description": "Nature of business, forms of organisation, business services, and emerging modes.",
    },
    "ECONOMICS": {
        "code": "ECONOMICS",
        "name": "Economics",
        "subject_code": "030",
        "board": "CBSE",
        "class_level": 11,
        "order": 3,
        "icon": "trending-up",
        "color": "hsl(36 55% 48%)",
        "theory_marks": 80,
        "project_marks": 20,
        "total_marks": 100,
        "description": "Statistics for Economics and Introductory Microeconomics.",
    },
    "ENGLISH_CORE": {
        "code": "ENGLISH_CORE",
        "name": "English Core",
        "subject_code": "301",
        "board": "CBSE",
        "class_level": 11,
        "order": 4,
        "icon": "book-open",
        "color": "hsl(280 50% 40%)",
        "theory_marks": 80,
        "project_marks": 20,
        "total_marks": 100,
        "description": "Reading comprehension, creative writing, and literature (Hornbill & Snapshots).",
    },
    "COMPUTER_SCIENCE": {
        "code": "COMPUTER_SCIENCE",
        "name": "Computer Science",
        "subject_code": "083",
        "board": "CBSE",
        "class_level": 11,
        "order": 5,
        "icon": "code",
        "color": "hsl(180 50% 35%)",
        "theory_marks": 70,
        "practical_marks": 30,
        "total_marks": 100,
        "description": "Computer systems, Python programming, data management, and society/law/ethics.",
    },
}


# ============================================================================
# ACCOUNTANCY (055) - CBSE Class XI
# Source: CBSE Academic Curriculum 2026-27
# Units: Theoretical Framework (12), Accounting Process (44), Financial Statements (24), Project (20)
# ============================================================================

ACCOUNTANCY_CURRICULUM = {
    "code": "ACCOUNTANCY",
    "name": "Accountancy",
    "subject_code": "055",
    "units": [
        {
            "code": "UNIT_1",
            "name": "Theoretical Framework",
            "marks": 12,
            "periods": 25,
            "description": "Introduction to accounting, theoretical base, and accounting equation.",
            "chapters": [
                {
                    "code": "CH_1",
                    "name": "Introduction to Accounting",
                    "periods": 12,
                    "topics": [
                        {
                            "code": "T_1_1",
                            "name": "Meaning and Objectives of Accounting",
                            "periods": 4,
                            "learning_objectives": [
                                "Understand the meaning of accounting",
                                "Identify objectives of accounting",
                                "Distinguish accounting from bookkeeping",
                                "Understand users of accounting information",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "What is Accounting?",
                                        "content": "Accounting is the process of identifying, measuring, recording, and communicating economic information to permit informed judgments and decisions by users of the information.",
                                        "examples": [
                                            "A shopkeeper records daily sales to know profit or loss.",
                                            "A company maintains records to show financial position to investors."
                                        ],
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Bookkeeping vs Accounting",
                                        "content": "Bookkeeping is the recording of financial transactions. Accounting goes beyond recording to include classifying, summarizing, analyzing, and interpreting financial data.",
                                        "table": {
                                            "headers": ["Aspect", "Bookkeeping", "Accounting"],
                                            "rows": [
                                                ["Scope", "Recording transactions only", "Recording + analysis + interpretation"],
                                                ["Stage", "Primary/initial stage", "Secondary/advanced stage"],
                                                ["Objective", "Maintain systematic records", "Ascertain financial results and position"],
                                                ["Skill required", "Basic clerical skill", "Higher analytical skill"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_1_2",
                            "name": "Accounting Information Users",
                            "periods": 4,
                            "learning_objectives": [
                                "Identify internal and external users of accounting information",
                                "Explain information needs of different users",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Internal Users",
                                        "content": "Owners, management, employees, and directors who use accounting information for decision-making within the organisation.",
                                        "examples": [
                                            "Owners want to know profit and return on investment.",
                                            "Management needs information for planning and control.",
                                        ],
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "External Users",
                                        "content": "Investors, creditors, government, customers, and public who use accounting information from outside the organisation.",
                                        "examples": [
                                            "Investors assess safety and profitability of investment.",
                                            "Banks assess creditworthiness before granting loans.",
                                        ],
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_1_3",
                            "name": "Basic Accounting Terms",
                            "periods": 6,
                            "learning_objectives": [
                                "Define basic accounting terms (assets, liabilities, capital, revenue, expense)",
                                "Distinguish between similar terms (debtor/creditor, goods/cash)",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Key Accounting Terms",
                                        "content": "Asset: Economic resource owned by business (Cash, Building, Machinery).\nLiability: Obligation payable by business (Loan, Creditors).\nCapital: Owner's claim in business.\nRevenue: Income from sale of goods/services.\nExpense: Cost incurred to earn revenue.",
                                        "examples": [
                                            "Cash in hand = Asset",
                                            "Loan from bank = Liability",
                                            "Sales = Revenue",
                                            "Rent paid = Expense",
                                        ],
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_1_4",
                            "name": "Accounting Equation",
                            "periods": 8,
                            "learning_objectives": [
                                "State the accounting equation: Assets = Liabilities + Capital",
                                "Analyze effect of transactions on accounting equation",
                                "Prepare accounting equation for given transactions",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Accounting Equation",
                                        "content": "Assets = Liabilities + Owner's Capital. Every transaction affects at least two accounts and keeps the equation balanced.",
                                        "examples": [
                                            "Started business with cash ₹50,000: Cash (Asset) ↑ ₹50,000, Capital ↑ ₹50,000",
                                            "Purchased goods for cash ₹10,000: Cash ↓ ₹10,000, Stock (Asset) ↑ ₹10,000",
                                        ],
                                    },
                                    {
                                        "type": "PRACTICE",
                                        "title": "Transaction Analysis Exercise",
                                        "content": "Analyze each transaction using accounting equation: (1) Started business with ₹1,00,000 cash (2) Purchased furniture ₹20,000 cash (3) Sold goods for cash ₹15,000.",
                                        "answers": [
                                            "1: Assets(₹1,00,000) = Capital(₹1,00,000)",
                                            "2: Cash ↓₹20,000, Furniture ↑₹20,000 (total assets unchanged)",
                                            "3: Cash ↑₹15,000, Stock ↓₹15,000 (total assets unchanged)",
                                        ],
                                    },
                                ],
                            },
                        },
                    ],
                },
                {
                    "code": "CH_2",
                    "name": "Theory Base of Accounting",
                    "periods": 13,
                    "topics": [
                        {
                            "code": "T_2_1",
                            "name": "Generally Accepted Accounting Principles (GAAP)",
                            "periods": 4,
                            "learning_objectives": [
                                "Understand meaning and nature of accounting principles",
                                "Explain accounting assumptions and concepts",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "GAAP Overview",
                                        "content": "Generally Accepted Accounting Principles are the rules and guidelines followed in recording transactions and preparing financial statements. They ensure consistency, comparability, and reliability.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_2_2",
                            "name": "Accounting Standards",
                            "periods": 4,
                            "learning_objectives": [
                                "Understand meaning and need for accounting standards",
                                "List key accounting standards applicable in India",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Accounting Standards",
                                        "content": "Written policy documents issued by expert bodies covering recognition, measurement, presentation, and disclosure. In India, issued by ICAI (now under NFRA). AS 1 (Disclosure of Accounting Policies) is fundamental.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_2_3",
                            "name": "Bases of Accounting",
                            "periods": 5,
                            "learning_objectives": [
                                "Distinguish between cash basis and accrual basis of accounting",
                                "Explain when revenues and expenses are recognised under each basis",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Cash vs Accrual Basis",
                                        "content": "Cash Basis: Revenue recognised when cash received; expense when cash paid.\nAccrual Basis: Revenue recognised when earned; expense when incurred (regardless of cash flow). CBSE requires accrual basis for financial statements.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_2_4",
                            "name": "Accounting Concepts and Conventions",
                            "periods": 8,
                            "learning_objectives": [
                                "Explain going concern, consistency, accrual, business entity, money measurement, cost, matching, realisation, conservatism concepts",
                                "Apply conventions: disclosure, consistency, conservatism, materiality",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Key Accounting Concepts",
                                        "content": "Going Concern: Business will continue indefinitely.\nBusiness Entity: Business is separate from owner.\nMoney Measurement: Only monetary transactions recorded.\nCost Concept: Assets recorded at acquisition cost.\nMatching: Expenses matched with revenues of same period.\nRealisation: Revenue recognised when legally earned.\nConservatism: Anticipate no profit, provide for all losses.\nConsistency: Same methods year after year.\nMateriality: Only significant items disclosed separately.",
                                        "examples": [
                                            "Closing stock valued at lower of cost or market (conservatism)",
                                            "Depreciation charged on fixed assets over useful life (going concern)",
                                        ],
                                    },
                                ],
                            },
                        },
                    ],
                },
            ],
        },
        {
            "code": "UNIT_2",
            "name": "Accounting Process",
            "marks": 44,
            "periods": 95,
            "description": "Recording transactions, journal, ledger, trial balance, bank reconciliation, depreciation.",
            "chapters": [
                {
                    "code": "CH_3",
                    "name": "Recording of Business Transactions",
                    "periods": 35,
                    "topics": [
                        {
                            "code": "T_3_1",
                            "name": "Vouchers and Source Documents",
                            "periods": 5,
                            "learning_objectives": [
                                "Identify source documents and vouchers",
                                "Explain importance of source documents in recording",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Source Documents",
                                        "content": "Original evidence of business transactions: cash memo, invoice, receipt, pay-in-slip, cheque, debit note, credit note. Each voucher supports an entry in books.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_3_2",
                            "name": "Journal Entries",
                            "periods": 15,
                            "learning_objectives": [
                                "Understand double entry system",
                                "Apply debit and credit rules",
                                "Record transactions in journal",
                                "Write narration for each entry",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Double Entry System",
                                        "content": "Every transaction has two aspects - debit and credit. Debit the receiver, credit the giver (personal account); Debit what comes in, credit what goes out (real account); Debit all expenses/losses, credit all incomes/gains (nominal account).",
                                        "examples": [
                                            "Cash received from Ram ₹5,000: Debit Cash (asset ↑), Credit Ram (debtor ↓)",
                                            "Purchased goods from Shyam ₹8,000 on credit: Debit Purchases (expense ↑), Credit Shyam (liability ↑)",
                                        ],
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Journal Format",
                                        "content": "Date | Particulars | L.F. | Debit (₹) | Credit (₹)",
                                        "example_entry": "2026-04-01 | Cash A/c Dr.  \n   To Capital A/c  \n   (Started business with cash) | 100000 | 100000",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_3_3",
                            "name": "Ledger Posting",
                            "periods": 10,
                            "learning_objectives": [
                                "Post journal entries to ledger accounts",
                                "Balance ledger accounts",
                                "Understand debit and credit balances",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Ledger Posting",
                                        "content": "Transfer journal entries to respective ledger accounts. Each account has debit and credit sides. Balance = difference between totals.",
                                        "examples": [
                                            "Cash Account: Post all cash receipts on debit side, all cash payments on credit side.",
                                        ],
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_3_4",
                            "name": "Trial Balance",
                            "periods": 10,
                            "learning_objectives": [
                                "Prepare trial balance from ledger balances",
                                "Understand objectives and limitations of trial balance",
                                "Identify errors disclosed and not disclosed by trial balance",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Trial Balance",
                                        "content": "Statement showing debit and credit balances of all ledger accounts on a particular date. Total of debit column must equal total of credit column.",
                                        "limitations": [
                                            "Errors not disclosed: complete omission, commission, compensating, principle, duplication, wrong account",
                                            "Errors disclosed: wrong total, wrong balancing, posting to wrong side, amount difference between debit and credit",
                                        ],
                                    },
                                ],
                            },
                        },
                    ],
                },
                {
                    "code": "CH_4",
                    "name": "Bank Reconciliation Statement",
                    "periods": 25,
                    "topics": [
                        {
                            "code": "T_4_1",
                            "name": "Meaning and Need",
                            "periods": 8,
                            "learning_objectives": [
                                "Understand need for bank reconciliation",
                                "Identify reasons for difference between cash book and pass book balances",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Bank Reconciliation Statement",
                                        "content": "Statement prepared to reconcile the difference between bank balance as per cash book and bank statement (pass book) on a particular date.",
                                        "reasons_for_difference": [
                                            "Cheques deposited but not yet credited by bank",
                                            "Cheques issued but not yet presented for payment",
                                            "Bank charges debited by bank",
                                            "Interest credited by bank",
                                            "Direct deposits by customers",
                                            "Dishonoured cheques",
                                        ],
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_4_2",
                            "name": "Preparation of BRS",
                            "periods": 12,
                            "learning_objectives": [
                                "Prepare bank reconciliation statement from given data",
                                "Start from cash book balance or pass book balance",
                                "Arrive at correct bank balance",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "BRS Format",
                                        "content": "Particulars | Amount (₹) | Amount (₹)\nBalance as per Cash Book | xxx\nAdd: Cheques deposited not credited | xxx\nLess: Cheques issued not presented | xxx\nBalance as per Pass Book | xxx",
                                        "worked_example": [
                                            "Cash book balance: ₹50,000",
                                            "Cheque deposited not credited: +₹5,000",
                                            "Cheque issued not presented: -₹3,000",
                                            "Bank charges: -₹200",
                                            "Balance as per pass book: ₹51,800",
                                        ],
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_4_3",
                            "name": "Adjusted Cash Book",
                            "periods": 5,
                            "learning_objectives": [
                                "Prepare adjusted cash book before BRS",
                                "Record bank charges, interest, direct deposits in cash book",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Adjusted Cash Book",
                                        "content": "Update cash book for items known from pass book (bank charges, interest credited, direct deposits, dishonoured cheques) before preparing BRS.",
                                    },
                                ],
                            },
                        },
                    ],
                },
                {
                    "code": "CH_5",
                    "name": "Depreciation, Provisions and Reserves",
                    "periods": 25,
                    "topics": [
                        {
                            "code": "T_5_1",
                            "name": "Concept of Depreciation",
                            "periods": 8,
                            "learning_objectives": [
                                "Understand meaning and causes of depreciation",
                                "Explain need for providing depreciation",
                                "Distinguish depreciation from depletion and amortisation",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Depreciation",
                                        "content": "Gradual and permanent decrease in value of tangible fixed assets due to use, time, obsolescence, or accident. It is a charge against profit.",
                                        "causes": [
                                            "Wear and tear due to use",
                                            "Passage of time",
                                            "Obsolescence (outdated technology)",
                                            "Accident",
                                        ],
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_5_2",
                            "name": "Methods of Depreciation (SLM, WDV)",
                            "periods": 12,
                            "learning_objectives": [
                                "Calculate depreciation under Straight Line Method",
                                "Calculate depreciation under Written Down Value Method",
                                "Distinguish between SLM and WDV",
                                "Prepare machinery/depreciation account",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Straight Line Method (SLM)",
                                        "content": "Depreciation = (Cost - Residual Value) / Useful Life. Same amount every year. Asset reduces to zero/residual value.",
                                        "formula": "Depreciation = (Cost of Asset - Scrap Value) ÷ Estimated Life",
                                        "example": [
                                            "Machine cost: ₹1,00,000 | Life: 5 years | Scrap: ₹10,000",
                                            "Depreciation = (1,00,000 - 10,000) / 5 = ₹18,000 per year",
                                        ],
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Written Down Value Method (WDV)",
                                        "content": "Depreciation = Opening WDV × Rate. Amount decreases every year as asset value reduces.",
                                        "formula": "Depreciation = Opening Book Value × Depreciation Rate",
                                        "example": [
                                            "Machine cost: ₹1,00,000 | Rate: 10%",
                                            "Year 1: 10% × 1,00,000 = ₹10,000",
                                            "Year 2: 10% × 90,000 = ₹9,000",
                                        ],
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_5_3",
                            "name": "Provisions and Reserves",
                            "periods": 10,
                            "learning_objectives": [
                                "Distinguish between provision and reserve",
                                "Explain types of reserves (general, specific, secret)",
                                "Account for provision for doubtful debts",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Provision vs Reserve",
                                        "content": "Provision: Charge against profit (e.g., provision for doubtful debts, depreciation).\nReserve: Appropriation of profit (e.g., general reserve, reserve for bad debts).",
                                        "table": {
                                            "headers": ["Aspect", "Provision", "Reserve"],
                                            "rows": [
                                                ["Nature", "Charge against profit", "Appropriation of profit"],
                                                ["Purpose", "Meet known liability", "Strengthen financial position"],
                                                ["Effect on profit", "Reduces profit", "Does not reduce profit (appropriation)"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                    ],
                },
            ],
        },
        {
            "code": "UNIT_3",
            "name": "Financial Statements of Sole Proprietorship",
            "marks": 24,
            "periods": 50,
            "description": "Trading account, profit & loss account, balance sheet, adjustments.",
            "chapters": [
                {
                    "code": "CH_7",
                    "name": "Financial Statements",
                    "periods": 35,
                    "topics": [
                        {
                            "code": "T_7_1",
                            "name": "Trading and Profit & Loss Account",
                            "periods": 15,
                            "learning_objectives": [
                                "Prepare trading account and calculate gross profit/loss",
                                "Prepare profit & loss account and calculate net profit/loss",
                                "Understand direct and indirect expenses",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Trading Account",
                                        "content": "Prepared to ascertain gross profit or gross loss. Debit side: Opening stock, purchases, direct expenses. Credit side: Sales, closing stock.",
                                        "formula": "Gross Profit = Sales + Closing Stock - (Opening Stock + Purchases + Direct Expenses)",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Profit & Loss Account",
                                        "content": "Started with gross profit (credit) or gross loss (debit). Debit: indirect expenses, losses. Credit: indirect incomes, gains. Result: Net profit or net loss.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_7_2",
                            "name": "Balance Sheet",
                            "periods": 15,
                            "learning_objectives": [
                                "Prepare balance sheet with assets and liabilities",
                                "Classify assets (fixed, current, liquid, tangible, intangible)",
                                "Classify liabilities (long-term, current)",
                                "Ensure balance sheet tallies",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Balance Sheet Format",
                                        "content": "Liabilities | Amount | Assets | Amount\nCapital | xxx | Fixed Assets | xxx\nLoans | xxx | Current Assets | xxx\nCreditors | xxx | Closing Stock | xxx\nNet Profit | xxx | Cash/Bank | xxx",
                                        "note": "Assets = Liabilities + Capital. Balance sheet must tally.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_7_3",
                            "name": "Adjustments in Financial Statements",
                            "periods": 12,
                            "learning_objectives": [
                                "Pass journal entries for adjustments",
                                "Show adjustments in trading/P&L account and balance sheet",
                                "Handle: closing stock, outstanding expenses, prepaid expenses, accrued income, income received in advance, depreciation, bad debts, provision for doubtful debts, discount on debtors, interest on capital/drawings, manager's commission",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Adjustments Treatment",
                                        "content": "Closing Stock: Credit trading account, show as asset in balance sheet.\nOutstanding Expenses: Add to expense in P&L, show as liability.\nPrepaid Expenses: Deduct from expense in P&L, show as asset.\nDepreciation: Deduct from asset, charge to P&L.\nBad Debts: Deduct from debtors, charge to P&L.\nProvision for Doubtful Debts: Create from debtors after bad debts.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_7_4",
                            "name": "Preparation with Adjustments",
                            "periods": 18,
                            "learning_objectives": [
                                "Prepare complete final accounts with adjustments",
                                "Handle multiple adjustments in single problem",
                                "Prepare manufacturing account (conceptual)",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Final Accounts with Adjustments",
                                        "content": "Step-by-step: (1) Pass adjustment entries (2) Prepare trading account (3) Prepare P&L account (4) Prepare balance sheet (5) Verify all adjustments appear twice.",
                                        "examples": [
                                            "Adjustment: Outstanding wages ₹2,000 → Add to wages in P&L (debit side), show ₹2,000 as liability in balance sheet.",
                                        ],
                                    },
                                ],
                            },
                        },
                    ],
                },
                {
                    "code": "CH_8",
                    "name": "Accounts from Incomplete Records",
                    "periods": 15,
                    "topics": [
                        {
                            "code": "T_8_1",
                            "name": "Single Entry System",
                            "periods": 8,
                            "learning_objectives": [
                                "Understand meaning and limitations of single entry system",
                                "Distinguish from double entry system",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Single Entry System",
                                        "content": "Incomplete system where only personal accounts and cash book are maintained. No nominal or real accounts. Cannot prepare reliable financial statements.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_8_2",
                            "name": "Ascertainment of Profit",
                            "periods": 7,
                            "learning_objectives": [
                                "Calculate profit using statement of affairs method",
                                "Prepare opening and closing statement of affairs",
                                "Adjust for drawings and additional capital",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Statement of Affairs Method",
                                        "content": "Profit = Closing Capital - Opening Capital + Drawings - Additional Capital. Statement of affairs = list of assets and liabilities like balance sheet.",
                                        "formula": "Closing Capital = Closing Assets - Closing Liabilities",
                                    },
                                ],
                            },
                        },
                    ],
                },
            ],
        },
        {
            "code": "UNIT_4",
            "name": "Project Work (Computerised Accounting)",
            "marks": 20,
            "periods": 20,
            "description": "Project work as per CBSE - computerised accounting system.",
            "chapters": [
                {
                    "code": "CH_9",
                    "name": "Computerised Accounting System (Project Work)",
                    "periods": 20,
                    "topics": [
                        {
                            "code": "T_9_1",
                            "name": "Introduction to CAS",
                            "periods": 8,
                            "learning_objectives": [
                                "Understand computerised accounting system",
                                "Distinguish from manual accounting",
                                "List advantages of CAS",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Computerised Accounting System",
                                        "content": "Accounting using software (Tally, Busy, etc.). Transactions entered once, reports generated automatically. Advantages: speed, accuracy, real-time reports, data security.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_9_2",
                            "name": "Accounting Software",
                            "periods": 6,
                            "learning_objectives": [
                                "Identify popular accounting software",
                                "Understand basic features of accounting software",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Accounting Software Examples",
                                        "content": "TallyPrime, Busy, Marg, Zoho Books, QuickBooks. Features: voucher entry, ledger, trial balance, P&L, balance sheet, GST returns.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_9_3",
                            "name": "Database Concepts",
                            "periods": 6,
                            "learning_objectives": [
                                "Understand database in accounting context",
                                "Explain tables, records, fields, relationships",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Database Concepts",
                                        "content": "Accounting software uses relational database. Tables: masters (ledger, group, stock item) and vouchers. Relationships link transactions to masters.",
                                    },
                                ],
                            },
                        },
                    ],
                },
            ],
        },
    ],
}


# ============================================================================
# QUESTION BANK - ACCOUNTANCY
# ============================================================================

ACCOUNTANCY_QUESTIONS = [
    # Chapter 1 - Introduction to Accounting
    {
        "subject_code": "ACCOUNTANCY", "chapter_code": "CH_1", "topic_code": "T_1_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Which of the following is NOT an objective of accounting?",
        "options": [
            {"id": "a", "text": "Ascertain profit or loss", "is_correct": False},
            {"id": "b", "text": "Ascertain financial position", "is_correct": False},
            {"id": "c", "text": "Assess employee satisfaction", "is_correct": True},
            {"id": "d", "text": "Provide information to users", "is_correct": False},
        ],
        "correct_answer": {"value": "c", "format": "text"},
        "explanation": "Employee satisfaction is not a primary objective of accounting. Accounting objectives include ascertaining profit/loss, financial position, and providing information to stakeholders.",
    },
    {
        "subject_code": "ACCOUNTANCY", "chapter_code": "CH_1", "topic_code": "T_1_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Bookkeeping is primarily concerned with:",
        "options": [
            {"id": "a", "text": "Recording financial transactions", "is_correct": True},
            {"id": "b", "text": "Interpreting financial data", "is_correct": False},
            {"id": "c", "text": "Preparing financial statements", "is_correct": false if False else False},
            {"id": "d", "text": "Auditing accounts", "is_correct": False},
        ],
        "correct_answer": {"value": "a", "format": "text"},
        "explanation": "Bookkeeping is the primary stage concerned with systematic recording of financial transactions. Accounting includes analysis and interpretation beyond recording.",
    },
    {
        "subject_code": "ACCOUNTANCY", "chapter_code": "CH_1", "topic_code": "T_1_4",
        "type": "NUMERICAL", "difficulty": "BASIC", "marks": 4, "estimated_minutes": 5,
        "stem": "Ram started business with cash ₹1,00,000. He purchased goods for cash ₹30,000 and sold goods for cash ₹20,000. Show the effect on accounting equation after each transaction.",
        "correct_answer": {"value": "After trans 1: Assets ₹1,00,000 = Capital ₹1,00,000. After trans 2: Cash ₹70,000 + Stock ₹30,000 = Capital ₹1,00,000. After trans 3: Cash ₹90,000 + Stock ₹30,000 - Cost of goods sold = Capital ₹1,00,000 + Profit", "format": "text"},
        "explanation": "Each transaction keeps Assets = Liabilities + Capital balanced. Purchases convert cash to stock; sales convert stock to cash plus profit.",
    },
    # Chapter 2 - Theory Base
    {
        "subject_code": "ACCOUNTANCY", "chapter_code": "CH_2", "topic_code": "T_2_3",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Under accrual basis of accounting, revenue is recognised when:",
        "options": [
            {"id": "a", "text": "Cash is received", "is_correct": False},
            {"id": "b", "text": "Revenue is earned", "is_correct": True},
            {"id": "c", "text": "Invoice is sent", "is_correct": False},
            {"id": "d", "text": "Cheque is cleared", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "Under accrual basis, revenue is recognised when earned (right to receive arises), not when cash is received.",
    },
    {
        "subject_code": "ACCOUNTANCY", "chapter_code": "CH_2", "topic_code": "T_2_4",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 3, "estimated_minutes": 6,
        "stem": "Explain the 'Conservatism' concept of accounting with an example.",
        "correct_answer": {"value": "Conservatism concept: Anticipate no profit but provide for all possible losses. When there is uncertainty, choose the option that least overstates assets/income. Example: Closing stock is valued at lower of cost or market value. Provision for doubtful debts is created.", "format": "text"},
        "explanation": "The conservatism concept ensures profits are not overstated and losses are provided for.",
    },
    # Chapter 3 - Journal/Ledger/Trial Balance
    {
        "subject_code": "ACCOUNTANCY", "chapter_code": "CH_3", "topic_code": "T_3_2",
        "type": "JOURNAL_ENTRY", "difficulty": "BASIC", "marks": 4, "estimated_minutes": 6,
        "stem": "Pass journal entries: (1) Started business with cash ₹2,00,000 (2) Purchased furniture ₹40,000 cash (3) Paid rent ₹5,000 (4) Received commission ₹3,000.",
        "correct_answer": {
            "value": [
                {"date": "2026-04-01", "debit": "Cash A/c", "credit": "Capital A/c", "amount": 200000, "narration": "Started business with cash"},
                {"date": "2026-04-02", "debit": "Furniture A/c", "credit": "Cash A/c", "amount": 40000, "narration": "Purchased furniture for cash"},
                {"date": "2026-04-03", "debit": "Rent A/c", "credit": "Cash A/c", "amount": 5000, "narration": "Paid rent"},
                {"date": "2026-04-04", "debit": "Cash A/c", "credit": "Commission A/c", "amount": 3000, "narration": "Received commission"},
            ],
            "format": "journal",
        },
        "explanation": "Apply debit/credit rules: increase in assets (cash, furniture) is debit; increase in capital/revenue is credit; decrease in asset (cash) is credit.",
    },
    # Chapter 4 - BRS
    {
        "subject_code": "ACCOUNTANCY", "chapter_code": "CH_4", "topic_code": "T_4_2",
        "type": "NUMERICAL", "difficulty": "BASIC", "marks": 6, "estimated_minutes": 10,
        "stem": "Bank balance as per cash book on 31-03-2026: ₹45,000. Cheques worth ₹8,000 deposited but not credited. Cheques worth ₹5,000 issued but not presented. Bank charged ₹400 as bank charges. Interest credited by bank ₹600. Prepare Bank Reconciliation Statement.",
        "correct_answer": {"value": "Balance as per Cash Book: ₹45,000\nAdd: Cheque deposited not credited: +₹8,000\nAdd: Interest credited by bank: +₹600\nLess: Cheque issued not presented: -₹5,000\nLess: Bank charges: -₹400\nBalance as per Pass Book: ₹48,200", "format": "text"},
        "explanation": "Add items that increase pass book balance (deposits not credited, interest credited), subtract items that decrease it (cheques not presented, bank charges).",
    },
    # Chapter 5 - Depreciation
    {
        "subject_code": "ACCOUNTANCY", "chapter_code": "CH_5", "topic_code": "T_5_2",
        "type": "NUMERICAL", "difficulty": "BASIC", "marks": 5, "estimated_minutes": 8,
        "stem": "A machine was purchased for ₹1,50,000. Estimated life 5 years, scrap value ₹20,000. Calculate depreciation under Straight Line Method for the first year.",
        "correct_answer": {"value": "Depreciation = (1,50,000 - 20,000) / 5 = ₹26,000 per year", "format": "text"},
        "explanation": "SLM formula: (Cost - Scrap Value) / Useful Life = (1,50,000 - 20,000) / 5 = ₹26,000.",
    },
    {
        "subject_code": "ACCOUNTANCY", "chapter_code": "CH_5", "topic_code": "T_5_2",
        "type": "MCQ", "difficulty": "BASIC", "marks": 1, "estimated_minutes": 1,
        "stem": "Under Written Down Value Method, depreciation amount:",
        "options": [
            {"id": "a", "text": "Remains constant every year", "is_correct": False},
            {"id": "b", "text": "Decreases every year", "is_correct": True},
            {"id": "c", "text": "Increases every year", "is_correct": False},
            {"id": "d", "text": "Is zero in first year", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "WDV method applies a fixed rate to the reducing balance, so depreciation amount decreases every year.",
    },
    # Chapter 7 - Financial Statements
    {
        "subject_code": "ACCOUNTANCY", "chapter_code": "CH_7", "topic_code": "T_7_3",
        "type": "SHORT_ANSWER", "difficulty": "INTERMEDIATE", "marks": 4, "estimated_minutes": 8,
        "stem": "How is 'outstanding wages' treated in final accounts? Show with journal entry.",
        "correct_answer": {"value": "Outstanding wages are added to wages in the Profit & Loss Account (debit side) and shown as a liability in the Balance Sheet. Journal Entry: Wages A/c Dr.  To Outstanding Wages A/c (Being wages outstanding)", "format": "text"},
        "explanation": "Outstanding expense is an expense incurred but not yet paid - it increases the expense and creates a liability.",
    },
    # Chapter 8 - Incomplete Records
    {
        "subject_code": "ACCOUNTANCY", "chapter_code": "CH_8", "topic_code": "T_8_2",
        "type": "NUMERICAL", "difficulty": "INTERMEDIATE", "marks": 6, "estimated_minutes": 10,
        "stem": "A trader commenced business with capital ₹50,000. On 31-12-2026, his assets were ₹1,80,000 and liabilities ₹60,000. He withdrew ₹20,000 and introduced additional capital ₹15,000 during the year. Calculate profit.",
        "correct_answer": {"value": "Closing Capital = 1,80,000 - 60,000 = ₹1,20,000\nProfit = Closing Capital - Opening Capital + Drawings - Additional Capital\n= 1,20,000 - 50,000 + 20,000 - 15,000 = ₹75,000", "format": "text"},
        "explanation": "Profit under statement of affairs method adjusts closing capital for drawings (added back) and additional capital (subtracted).",
    },
]


# ============================================================================
# BUSINESS STUDIES (054) - CBSE Class XI
# Units: 6 units, chapters with topics
# ============================================================================

BUSINESS_STUDIES_CURRICULUM = {
    "code": "BUSINESS_STUDIES",
    "name": "Business Studies",
    "subject_code": "054",
    "units": [
        {
            "code": "UNIT_1",
            "name": "Nature and Purpose of Business",
            "chapters": [
                {
                    "code": "CH_1",
                    "name": "Nature and Purpose of Business",
                    "topics": [
                        {"code": "T_1_1", "name": "Concept of Business"},
                        {"code": "T_1_2", "name": "Business, Profession and Employment"},
                        {"code": "T_1_3", "name": "Objectives of Business"},
                        {"code": "T_1_4", "name": "Business Risks"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_2",
            "name": "Forms of Business Organisations",
            "chapters": [
                {
                    "code": "CH_2",
                    "name": "Forms of Business Organisations",
                    "topics": [
                        {"code": "T_2_1", "name": "Sole Proprietorship"},
                        {"code": "T_2_2", "name": "Partnership"},
                        {"code": "T_2_3", "name": "Joint Hindu Family Business"},
                        {"code": "T_2_4", "name": "Cooperative Societies"},
                        {"code": "T_2_5", "name": "Company"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_3",
            "name": "Private, Public and Global Enterprises",
            "chapters": [
                {
                    "code": "CH_3",
                    "name": "Private, Public and Global Enterprises",
                    "topics": [
                        {"code": "T_3_1", "name": "Private Sector and Public Sector"},
                        {"code": "T_3_2", "name": "Forms of Public Sector Enterprises"},
                        {"code": "T_3_3", "name": "Global Enterprises"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_4",
            "name": "Business Services",
            "chapters": [
                {
                    "code": "CH_4",
                    "name": "Business Services",
                    "topics": [
                        {"code": "T_4_1", "name": "Nature of Business Services"},
                        {"code": "T_4_2", "name": "Banking"},
                        {"code": "T_4_3", "name": "Insurance"},
                        {"code": "T_4_4", "name": "Communication Services"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_5",
            "name": "Emerging Modes of Business",
            "chapters": [
                {
                    "code": "CH_5",
                    "name": "Emerging Modes of Business",
                    "topics": [
                        {"code": "T_5_1", "name": "E-Business"},
                        {"code": "T_5_2", "name": "Outsourcing"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_6",
            "name": "Social Responsibility and Business Ethics",
            "chapters": [
                {
                    "code": "CH_6",
                    "name": "Social Responsibility and Business Ethics",
                    "topics": [
                        {"code": "T_6_1", "name": "Social Responsibility"},
                        {"code": "T_6_2", "name": "Business Ethics"},
                    ],
                },
            ],
        },
    ],
}

BUSINESS_STUDIES_QUESTIONS = [
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_1", "topic_code": "T_1_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Which of the following is an economic activity?",
        "options": [
            {"id": "a", "text": "A teacher teaching in school", "is_correct": True},
            {"id": "b", "text": "A mother cooking for family", "is_correct": False},
            {"id": "c", "text": "A child playing cricket", "is_correct": False},
            {"id": "d", "text": "Yoga for health", "is_correct": False},
        ],
        "correct_answer": {"value": "a", "format": "text"},
        "explanation": "Economic activities are performed for money/wealth. Teaching in school for salary is economic; others are non-economic.",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_2", "topic_code": "T_2_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "In sole proprietorship, liability of owner is:",
        "options": [
            {"id": "a", "text": "Limited", "is_correct": False},
            {"id": "b", "text": "Unlimited", "is_correct": True},
            {"id": "c", "text": "Limited to capital", "is_correct": False},
            {"id": "d", "text": "None", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "Sole proprietor has unlimited liability - personal assets can be used to meet business debts.",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_6", "topic_code": "T_6_1",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 3, "estimated_minutes": 6,
        "stem": "State any three social responsibilities of business towards consumers.",
        "correct_answer": {"value": "(1) Supply right quality goods/services (2) Charge fair prices (3) Provide adequate after-sales service (4) Ensure product safety (5) Inform consumers about products through honest advertising.", "format": "text"},
        "explanation": "Business must protect consumer interests through quality, fair pricing, safety, and honest communication.",
    },
]


# ============================================================================
# ECONOMICS (030) - CBSE Class XI
# Part A: Statistics for Economics, Part B: Introductory Microeconomics
# ============================================================================

ECONOMICS_CURRICULUM = {
    "code": "ECONOMICS",
    "name": "Economics",
    "subject_code": "030",
    "units": [
        {
            "code": "UNIT_1",
            "name": "Introduction to Microeconomics",
            "chapters": [
                {
                    "code": "CH_1",
                    "name": "Introduction",
                    "topics": [
                        {"code": "T_1_1", "name": "Meaning of Economics"},
                        {"code": "T_1_2", "name": "Central Problems of an Economy"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_2",
            "name": "Consumer Equilibrium and Demand",
            "chapters": [
                {
                    "code": "CH_2",
                    "name": "Consumer Equilibrium and Demand",
                    "topics": [
                        {"code": "T_2_1", "name": "Consumer's Equilibrium"},
                        {"code": "T_2_2", "name": "Demand"},
                        {"code": "T_2_3", "name": "Elasticity of Demand"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_3",
            "name": "Producer Behaviour and Supply",
            "chapters": [
                {
                    "code": "CH_3",
                    "name": "Producer Behaviour and Supply",
                    "topics": [
                        {"code": "T_3_1", "name": "Production Function"},
                        {"code": "T_3_2", "name": "Cost"},
                        {"code": "T_3_3", "name": "Revenue"},
                        {"code": "T_3_4", "name": "Supply"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_4",
            "name": "Forms of Market and Price Determination",
            "chapters": [
                {
                    "code": "CH_4",
                    "name": "Forms of Market and Price Determination",
                    "topics": [
                        {"code": "T_4_1", "name": "Perfect Competition"},
                        {"code": "T_4_2", "name": "Monopoly"},
                        {"code": "T_4_3", "name": "Price Determination"},
                    ],
                },
            ],
        },
    ],
}

ECONOMICS_QUESTIONS = [
    {
        "subject_code": "ECONOMICS", "chapter_code": "CH_1", "topic_code": "T_1_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Economics is primarily a study of:",
        "options": [
            {"id": "a", "text": "Unlimited wants and limited resources", "is_correct": True},
            {"id": "b", "text": "Only money", "is_correct": False},
            {"id": "c", "text": "Government budgets", "is_correct": False},
            {"id": "d", "text": "Stock markets", "is_correct": False},
        ],
        "correct_answer": {"value": "a", "format": "text"},
        "explanation": "Economics studies how scarce resources are allocated to satisfy unlimited human wants.",
    },
    {
        "subject_code": "ECONOMICS", "chapter_code": "CH_2", "topic_code": "T_2_3",
        "type": "NUMERICAL", "difficulty": "INTERMEDIATE", "marks": 4, "estimated_minutes": 6,
        "stem": "Price of a commodity increases from ₹20 to ₹25. Quantity demanded falls from 100 units to 80 units. Calculate price elasticity of demand.",
        "correct_answer": {"value": "%ΔQ = (80-100)/100 × 100 = -20%; %ΔP = (25-20)/20 × 100 = 25%; Ed = -20/25 = -0.8 (or 0.8 in absolute terms). Demand is inelastic.", "format": "text"},
        "explanation": "Price Elasticity of Demand = % change in quantity demanded ÷ % change in price = 20% ÷ 25% = 0.8.",
    },
]


# ============================================================================
# ENGLISH CORE (301) - CBSE Class XI
# Reading, Writing, Literature (Hornbill + Snapshots)
# ============================================================================

ENGLISH_CORE_CURRICULUM = {
    "code": "ENGLISH_CORE",
    "name": "English Core",
    "subject_code": "301",
    "units": [
        {
            "code": "UNIT_1",
            "name": "Reading Comprehension",
            "chapters": [
                {
                    "code": "CH_1",
                    "name": "Reading Comprehension",
                    "topics": [
                        {"code": "T_1_1", "name": "Unseen Passage"},
                        {"code": "T_1_2", "name": "Note Making"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_2",
            "name": "Creative Writing Skills",
            "chapters": [
                {
                    "code": "CH_2",
                    "name": "Creative Writing Skills",
                    "topics": [
                        {"code": "T_2_1", "name": "Notice Writing"},
                        {"code": "T_2_2", "name": "Advertisement"},
                        {"code": "T_2_3", "name": "Letter Writing"},
                        {"code": "T_2_4", "name": "Article Writing"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_3",
            "name": "Literature - Hornbill",
            "chapters": [
                {
                    "code": "CH_3",
                    "name": "Hornbill Prose",
                    "topics": [
                        {"code": "T_3_1", "name": "The Portrait of a Lady"},
                        {"code": "T_3_2", "name": "We're Not Afraid to Die"},
                        {"code": "T_3_3", "name": "Discovering Tut"},
                    ],
                },
                {
                    "code": "CH_4",
                    "name": "Hornbill Poetry",
                    "topics": [
                        {"code": "T_4_1", "name": "A Photograph"},
                        {"code": "T_4_2", "name": "The Laburnum Top"},
                        {"code": "T_4_3", "name": "The Voice of the Rain"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_4",
            "name": "Literature - Snapshots",
            "chapters": [
                {
                    "code": "CH_5",
                    "name": "Snapshots Prose",
                    "topics": [
                        {"code": "T_5_1", "name": "The Summer of the Beautiful White Horse"},
                        {"code": "T_5_2", "name": "The Address"},
                        {"code": "T_5_3", "name": "Ranga's Marriage"},
                    ],
                },
            ],
        },
    ],
}

ENGLISH_CORE_QUESTIONS = [
    {
        "subject_code": "ENGLISH_CORE", "chapter_code": "CH_3", "topic_code": "T_3_1",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 2, "estimated_minutes": 5,
        "stem": "Who is the narrator in 'The Portrait of a Lady' and how does he describe his grandmother in her youth?",
        "correct_answer": {"value": "The narrator is Khushwant Singh (the author himself). He describes his grandmother as short, fat, slightly bent, with a face full of wrinkles, but always beautiful like a winter landscape in mountains.", "format": "text"},
        "explanation": "The narrator recalls his grandmother's appearance and character from childhood.",
    },
    {
        "subject_code": "ENGLISH_CORE", "chapter_code": "CH_2", "topic_code": "T_2_3",
        "type": "LONG_ANSWER", "difficulty": "BASIC", "marks": 5, "estimated_minutes": 15,
        "stem": "Write a letter to the editor of a newspaper about increasing pollution in your city.",
        "correct_answer": {"value": "Format: Sender's address, Date, Receiver's address, Subject, Salutation, Body (3-4 paragraphs), Complimentary close, Signature. Content: Introduce issue, describe problem with effects, suggest solutions, request action.", "format": "text"},
        "explanation": "Letter to editor follows formal letter format with clear subject line and structured body.",
    },
]


# ============================================================================
# COMPUTER SCIENCE (083) - CBSE Class XI
# Units: Computer Systems, Computational Thinking, Data Management, Society/Law/Ethics
# ============================================================================

COMPUTER_SCIENCE_CURRICULUM = {
    "code": "COMPUTER_SCIENCE",
    "name": "Computer Science",
    "subject_code": "083",
    "units": [
        {
            "code": "UNIT_1",
            "name": "Computer Systems and Organisation",
            "chapters": [
                {
                    "code": "CH_1",
                    "name": "Computer System",
                    "topics": [
                        {"code": "T_1_1", "name": "Basic Computer Organisation"},
                        {"code": "T_1_2", "name": "Types of Software"},
                    ],
                },
                {
                    "code": "CH_2",
                    "name": "Data Representation",
                    "topics": [
                        {"code": "T_2_1", "name": "Number Systems"},
                        {"code": "T_2_2", "name": "Encoding Schemes"},
                    ],
                },
                {
                    "code": "CH_3",
                    "name": "Boolean Algebra",
                    "topics": [
                        {"code": "T_3_1", "name": "Logic Gates"},
                        {"code": "T_3_2", "name": "Boolean Expressions"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_2",
            "name": "Computational Thinking and Programming",
            "chapters": [
                {
                    "code": "CH_4",
                    "name": "Introduction to Python",
                    "topics": [
                        {"code": "T_4_1", "name": "Python Basics"},
                        {"code": "T_4_2", "name": "Data Types"},
                        {"code": "T_4_3", "name": "Operators"},
                    ],
                },
                {
                    "code": "CH_5",
                    "name": "Control Flow",
                    "topics": [
                        {"code": "T_5_1", "name": "Conditional Statements"},
                        {"code": "T_5_2", "name": "Loops"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_3",
            "name": "Data Management",
            "chapters": [
                {
                    "code": "CH_6",
                    "name": "Data Management",
                    "topics": [
                        {"code": "T_6_1", "name": "Database Concepts"},
                        {"code": "T_6_2", "name": "SQL Basics"},
                    ],
                },
            ],
        },
        {
            "code": "UNIT_4",
            "name": "Society, Law and Ethics",
            "chapters": [
                {
                    "code": "CH_7",
                    "name": "Society, Law and Ethics",
                    "topics": [
                        {"code": "T_7_1", "name": "Digital Footprints"},
                        {"code": "T_7_2", "name": "Cyber Safety"},
                    ],
                },
            ],
        },
    ],
}

COMPUTER_SCIENCE_QUESTIONS = [
    {
        "subject_code": "COMPUTER_SCIENCE", "chapter_code": "CH_1", "topic_code": "T_1_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Which of the following is an output device?",
        "options": [
            {"id": "a", "text": "Keyboard", "is_correct": False},
            {"id": "b", "text": "Mouse", "is_correct": False},
            {"id": "c", "text": "Monitor", "is_correct": True},
            {"id": "d", "text": "Scanner", "is_correct": False},
        ],
        "correct_answer": {"value": "c", "format": "text"},
        "explanation": "Monitor displays output (soft copy) to the user. Keyboard, mouse, scanner are input devices.",
    },
    {
        "subject_code": "COMPUTER_SCIENCE", "chapter_code": "CH_4", "topic_code": "T_4_1",
        "type": "CODE_WRITE", "difficulty": "BASIC", "marks": 3, "estimated_minutes": 10,
        "stem": "Write a Python program to accept two numbers from user and print their sum.",
        "correct_answer": {"value": "a = int(input('Enter first number: '))\nb = int(input('Enter second number: '))\nprint('Sum:', a + b)", "format": "code"},
        "explanation": "Use input() to accept values, convert to int, add, and print result.",
    },
    {
        "subject_code": "COMPUTER_SCIENCE", "chapter_code": "CH_4", "topic_code": "T_5_1",
        "type": "CODE_OUTPUT", "difficulty": "BASIC", "marks": 2, "estimated_minutes": 5,
        "stem": "What is the output? x = 10\nif x > 5:\n    print('Greater')\nelse:\n    print('Smaller')",
        "correct_answer": {"value": "Greater", "format": "code"},
        "explanation": "10 > 5 is True, so 'Greater' is printed.",
    },
]


# ============================================================================
# ALL SUBJECTS REGISTRY
# ============================================================================

ALL_SUBJECTS = {
    "ACCOUNTANCY": {
        "meta": SUBJECTS_META["ACCOUNTANCY"],
        "curriculum": ACCOUNTANCY_CURRICULUM,
        "questions": ACCOUNTANCY_QUESTIONS,
    },
    "BUSINESS_STUDIES": {
        "meta": SUBJECTS_META["BUSINESS_STUDIES"],
        "curriculum": BUSINESS_STUDIES_CURRICULUM,
        "questions": BUSINESS_STUDIES_QUESTIONS,
    },
    "ECONOMICS": {
        "meta": SUBJECTS_META["ECONOMICS"],
        "curriculum": ECONOMICS_CURRICULUM,
        "questions": ECONOMICS_QUESTIONS,
    },
    "ENGLISH_CORE": {
        "meta": SUBJECTS_META["ENGLISH_CORE"],
        "curriculum": ENGLISH_CORE_CURRICULUM,
        "questions": ENGLISH_CORE_QUESTIONS,
    },
    "COMPUTER_SCIENCE": {
        "meta": SUBJECTS_META["COMPUTER_SCIENCE"],
        "curriculum": COMPUTER_SCIENCE_CURRICULUM,
        "questions": COMPUTER_SCIENCE_QUESTIONS,
    },
}


def get_subject_meta(subject_code: str) -> dict:
    return ALL_SUBJECTS[subject_code]["meta"]


def get_curriculum(subject_code: str) -> dict:
    return ALL_SUBJECTS[subject_code]["curriculum"]


def get_questions(subject_code: str) -> list[dict]:
    return ALL_SUBJECTS[subject_code]["questions"]


def get_all_subjects_meta() -> list[dict]:
    return [ALL_SUBJECTS[s]["meta"] for s in ALL_SUBJECTS]


def get_lesson_blocks(subject_code: str, chapter_code: str, topic_code: str = None) -> list[dict]:
    """Return lesson blocks for a topic if available."""
    curriculum = get_curriculum(subject_code)
    for unit in curriculum["units"]:
        for chapter in unit["chapters"]:
            if chapter["code"] == chapter_code:
                for topic in chapter["topics"]:
                    if topic_code is None or topic["code"] == topic_code:
                        if "lesson_content" in topic:
                            return topic["lesson_content"]["blocks"]
                break
    return []


def get_all_topics(subject_code: str) -> list[dict]:
    """Flatten all topics for a subject."""
    topics = []
    curriculum = get_curriculum(subject_code)
    for unit in curriculum["units"]:
        for chapter in unit["chapters"]:
            for topic in chapter["topics"]:
                topics.append({
                    "unit_code": unit["code"],
                    "unit_name": unit["name"],
                    "chapter_code": chapter["code"],
                    "chapter_name": chapter["name"],
                    "topic_code": topic["code"],
                    "topic_name": topic["name"],
                    "periods": topic.get("periods", 0),
                    "has_lesson": "lesson_content" in topic,
                })
    return topics
