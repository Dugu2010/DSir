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
                        {
                            "code": "T_1_1",
                            "name": "Concept of Business",
                            "periods": 6,
                            "learning_objectives": [
                                "Understand the meaning and characteristics of business",
                                "Distinguish business from profession and employment",
                                "Explain economic and non-economic activities",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "What is Business?",
                                        "content": "Business is an economic activity involving the production, purchase, sale, or exchange of goods and services with the objective of earning profit. It satisfies human needs and wants through the creation of utility.",
                                        "examples": [
                                            "A shopkeeper selling groceries to customers.",
                                            "A manufacturer producing shoes for the market.",
                                            "A transporter moving goods from one place to another.",
                                        ],
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Characteristics of Business",
                                        "content": "1. Economic activity: undertaken to earn money.\n2. Production or procurement of goods/services.\n3. Sale or exchange of goods/services.\n4. Dealings in goods and services on a regular basis.\n5. Profit earning as the primary objective.\n6. Element of risk and uncertainty.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Business vs Profession vs Employment",
                                        "table": {
                                            "headers": ["Basis", "Business", "Profession", "Employment"],
                                            "rows": [
                                                ["Nature", "Economic activity providing goods/services", "Rendering specialised personal services", "Working under contract of service"],
                                                ["Qualification", "No minimum qualification required", "Professional qualification required", "Qualification as prescribed by employer"],
                                                ["Reward", "Profit", "Professional fee", "Salary/wages"],
                                                ["Capital investment", "Required", "Limited or none", "Not required"],
                                                ["Risk", "Present", "Limited", "No risk"],
                                                ["Transfer of interest", "Possible", "Not possible", "Not possible"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_1_2",
                            "name": "Business, Profession and Employment",
                            "periods": 6,
                            "learning_objectives": [
                                "Define business, profession, and employment",
                                "Compare the three modes of economic activity",
                                "Identify examples of each",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Business",
                                        "content": "Business involves production or purchase of goods/services for sale to earn profit. Example: A retail store owner.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Profession",
                                        "content": "Profession involves rendering of specialised personal services based on professional knowledge and training. Example: A chartered accountant, doctor, lawyer.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Employment",
                                        "content": "Employment means working under a contract of service for an employer in return for wages or salary. Example: An office clerk, factory worker.",
                                    },
                                    {
                                        "type": "PRACTICE",
                                        "title": "Classify the Activity",
                                        "content": "Classify each as business, profession, or employment: (1) A tailor stitching clothes for customers (2) A doctor running a clinic (3) A bank cashier.",
                                        "answers": [
                                            "1: Business - sells goods/services for profit",
                                            "2: Profession - specialised service with qualification",
                                            "3: Employment - works for salary under contract",
                                        ],
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_1_3",
                            "name": "Objectives of Business",
                            "periods": 8,
                            "learning_objectives": [
                                "Explain economic objectives (profit, survival, growth)",
                                "Explain social objectives (customer satisfaction, employee welfare, social responsibility)",
                                "Explain human objectives (employee satisfaction, development)",
                                "Explain national objectives (social justice, self-sufficiency)",
                                "Explain global objectives (international trade, global competitiveness)",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Economic Objectives",
                                        "content": "Profit earning: primary objective for survival and growth. Survival: business must continue operating. Growth: expansion, diversification, increased market share.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Social Objectives",
                                        "content": "Customer satisfaction: quality products at fair prices. Employee welfare: fair wages, safe working conditions. Social responsibility: contributing to community development.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Human Objectives",
                                        "content": "Employee satisfaction through fair treatment, recognition, and development opportunities. Labour welfare programs and participative management.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "National Objectives",
                                        "content": "Creating employment, promoting social justice, producing goods according to national priorities, self-sufficiency, and contributing to national revenue through taxes.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Global Objectives",
                                        "content": "Raising competitiveness in global markets, improving the image of the nation as an exporter, and earning foreign exchange.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_1_4",
                            "name": "Business Risks",
                            "periods": 6,
                            "learning_objectives": [
                                "Define business risk",
                                "Identify causes of business risk",
                                "Explain the nature of risk (uncertainty, essential part of business)",
                                "Distinguish between insurable and non-insurable risks",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Nature of Business Risk",
                                        "content": "Business risk refers to the possibility of inadequate profits or losses due to uncertainties or unexpected events. Risk is inherent in every business and cannot be eliminated entirely.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Causes of Business Risk",
                                        "content": "1. Natural causes: flood, earthquake, lightning.\n2. Human causes: dishonesty, negligence, strikes.\n3. Economic causes: change in demand, competition, price changes.\n4. Other causes: political disturbances, mechanical failures, changes in government policy.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Insurable vs Non-Insurable Risks",
                                        "table": {
                                            "headers": ["Aspect", "Insurable Risks", "Non-Insurable Risks"],
                                            "rows": [
                                                ["Examples", "Fire, theft, accident", "Change in fashion, obsolescence"],
                                                ["Loss estimation", "Possible to estimate", "Difficult to estimate"],
                                                ["Compensation", "Insurance company compensates", "Business bears the loss"],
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
            "code": "UNIT_2",
            "name": "Forms of Business Organisations",
            "chapters": [
                {
                    "code": "CH_2",
                    "name": "Forms of Business Organisations",
                    "topics": [
                        {
                            "code": "T_2_1",
                            "name": "Sole Proprietorship",
                            "periods": 8,
                            "learning_objectives": [
                                "Define sole proprietorship",
                                "Explain features, merits, and limitations",
                                "Identify suitability",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Sole Proprietorship",
                                        "content": "A business owned, managed, and controlled by one individual who bears all risks and enjoys all profits. The simplest and most common form of business organisation.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Features",
                                        "content": "Single ownership, one-man control, unlimited liability, no legal formalities, sole risk bearer and profit recipient, limited life tied to the owner.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Merits and Limitations",
                                        "table": {
                                            "headers": ["Merits", "Limitations"],
                                            "rows": [
                                                ["Easy formation and closure", "Limited capital (owner's savings only)"],
                                                ["Quick decision making", "Unlimited liability of owner"],
                                                ["Direct motivation (all profits to owner)", "Limited managerial ability"],
                                                ["Flexibility in operations", "Limited life (ends with owner's death/insolvency)"],
                                                ["Personal touch with customers", "Difficult to raise large funds"],
                                            ],
                                        },
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Suitability",
                                        "content": "Suitable where market is local, customers need personal attention, capital requirements are small, and risks are moderate. Examples: grocery store, tailor, freelance consultant.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_2_2",
                            "name": "Partnership",
                            "periods": 10,
                            "learning_objectives": [
                                "Define partnership under Indian Partnership Act 1932",
                                "Explain features, merits, and limitations",
                                "Distinguish between types of partners",
                                "Understand partnership deed",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Partnership",
                                        "content": "Partnership is the relation between persons who have agreed to share the profits of a business carried on by all or any of them acting for all. Governed by Indian Partnership Act, 1932.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Features",
                                        "content": "Two or more persons, agreement (partnership deed), lawful business, profit sharing, mutual agency, unlimited liability, joint ownership, no separate legal entity.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Types of Partners",
                                        "content": "Active partner: takes part in daily business. Sleeping partner: contributes capital, shares profits, no active role. Nominal partner: lends name only. Partner by estoppel: represents self as partner. Partner by holding out: allows self to be represented as partner.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Merits and Limitations",
                                        "table": {
                                            "headers": ["Merits", "Limitations"],
                                            "rows": [
                                                ["Easy formation", "Unlimited liability of all partners"],
                                                ["More capital and talent", "Possible conflicts among partners"],
                                                ["Shared risk", "Implied authority - one partner binds all"],
                                                ["Better decisions (consultation)", "Limited life (death/insolvency of partner dissolves firm)"],
                                                ["Public confidence", "Difficult to transfer interest"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_2_3",
                            "name": "Joint Hindu Family Business",
                            "periods": 6,
                            "learning_objectives": [
                                "Define Joint Hindu Family Business",
                                "Explain features, merits, limitations",
                                "Distinguish between Karta and coparceners",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Joint Hindu Family Business",
                                        "content": "A form of business organisation owned and carried on by members of a Hindu Undivided Family (HUF). Governed by Hindu Law. The eldest member (Karta) manages the business.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Features",
                                        "content": "Formation by birth in the family, Karta has control, membership by birth, liability of Karta is unlimited (coparceners' liability limited to share), continuity across generations.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Merits and Limitations",
                                        "table": {
                                            "headers": ["Merits", "Limitations"],
                                            "rows": [
                                                ["Assured share in profits", "Limited resources"],
                                                ["Karta's effective control", "Unlimited liability of Karta"],
                                                ["Continuity of business", "Karta's dominance may cause conflicts"],
                                                ["Loyalty and cooperation", "Limited managerial skills"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_2_4",
                            "name": "Cooperative Societies",
                            "periods": 8,
                            "learning_objectives": [
                                "Define cooperative society",
                                "Explain features, merits, limitations",
                                "Identify types of cooperative societies",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Cooperative Society",
                                        "content": "A voluntary association of persons who come together to achieve common economic interests through a democratically controlled organisation. Registered under Cooperative Societies Act.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Features",
                                        "content": "Voluntary association, democratic control (one member one vote), limited liability, service motive, surplus distributed as bonus, state control.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Merits and Limitations",
                                        "table": {
                                            "headers": ["Merits", "Limitations"],
                                            "rows": [
                                                ["Easy formation", "Limited capital"],
                                                ["Democratic management", "Inefficient management"],
                                                ["Limited liability", "Lack of secrecy"],
                                                ["Stable existence", "Government regulation"],
                                                ["Self-governance", "Conflicts among members"],
                                            ],
                                        },
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Types",
                                        "content": "Consumer cooperatives, producer cooperatives, marketing cooperatives, credit cooperatives, housing cooperatives, farming cooperatives.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_2_5",
                            "name": "Company",
                            "periods": 10,
                            "learning_objectives": [
                                "Define company under Companies Act",
                                "Explain features, merits, limitations",
                                "Distinguish between private and public company",
                                "Understand formation stages",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Company",
                                        "content": "A company is a voluntary association of persons incorporated under the Companies Act, having a separate legal entity, perpetual succession, and common seal. It is an artificial person created by law.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Features",
                                        "content": "Separate legal entity, perpetual succession, limited liability, transferability of shares, common seal, capacity to sue and be sued, separation of ownership from management.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Merits and Limitations",
                                        "table": {
                                            "headers": ["Merits", "Limitations"],
                                            "rows": [
                                                ["Limited liability", "Complex legal formalities"],
                                                ["Large capital through shares", "Lack of secrecy"],
                                                ["Perpetual succession", "Delay in decisions"],
                                                ["Transferable shares", "Excessive government regulation"],
                                                ["Professional management", "Conflict of interest (owners vs managers)"],
                                            ],
                                        },
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Private vs Public Company",
                                        "content": "Private company: restricts transfer of shares, limits members to 200, cannot invite public to subscribe. Public company: no restriction on share transfer, minimum 7 members, can invite public to subscribe to shares/debentures.",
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
            "name": "Private, Public and Global Enterprises",
            "chapters": [
                {
                    "code": "CH_3",
                    "name": "Private, Public and Global Enterprises",
                    "topics": [
                        {
                            "code": "T_3_1",
                            "name": "Private Sector and Public Sector",
                            "periods": 8,
                            "learning_objectives": [
                                "Define private sector and public sector",
                                "Compare features of both",
                                "Identify examples",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Private Sector",
                                        "content": "Businesses owned and managed by individuals or private organisations. Objective: profit. Examples: Tata Group, Reliance Industries.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Public Sector",
                                        "content": "Enterprises owned and managed by government (central/state). Objective: public welfare and service. Examples: Indian Railways, SAIL, BSNL.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Private vs Public Sector",
                                        "table": {
                                            "headers": ["Basis", "Private Sector", "Public Sector"],
                                            "rows": [
                                                ["Ownership", "Individuals/private firms", "Government"],
                                                ["Objective", "Profit", "Public welfare/service"],
                                                ["Capital", "Private sources", "Government funds"],
                                                ["Control", "Owners/management", "Government officials"],
                                                ["Examples", "Tata, Reliance, Infosys", "Indian Railways, LIC, ONGC"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_3_2",
                            "name": "Forms of Public Sector Enterprises",
                            "periods": 8,
                            "learning_objectives": [
                                "Explain departmental undertaking, statutory corporation, government company",
                                "Compare the three forms",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Departmental Undertaking",
                                        "content": "Financed and managed by government departments. Example: Indian Railways, Posts and Telegraphs. No separate legal entity.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Statutory Corporation",
                                        "content": "Established by special Act of Parliament. Separate legal entity. Example: LIC, RBI, SBI, Air India.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Government Company",
                                        "content": "Company where government holds not less than 51% paid-up capital. Registered under Companies Act. Example: SAIL, BHEL, NTPC.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Comparison of Public Sector Enterprises",
                                        "table": {
                                            "headers": ["Basis", "Departmental Undertaking", "Statutory Corporation", "Government Company"],
                                            "rows": [
                                                ["Formation", "Government decision", "Special Act of Parliament", "Companies Act"],
                                                ["Legal entity", "No separate entity", "Separate legal entity", "Separate legal entity"],
                                                ["Financing", "Government treasury", "Government + borrowings", "Share capital + loans"],
                                                ["Staffing", "Civil servants", "Own employees", "Own employees"],
                                                ["Accountability", "To concerned ministry", "To Parliament", "To Parliament + Companies Act"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_3_3",
                            "name": "Global Enterprises",
                            "periods": 8,
                            "learning_objectives": [
                                "Define global enterprises (MNCs)",
                                "Explain features, merits, limitations",
                                "Identify examples",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Global Enterprises / MNCs",
                                        "content": "Companies that operate in multiple countries with headquarters in one country and operations/ subsidiaries in others. Example: Coca-Cola, Microsoft, Samsung, Unilever.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Features",
                                        "content": "Huge capital, foreign collaboration, advanced technology, product innovation, marketing strategies, centralised control, expansion into multiple markets.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Merits and Limitations",
                                        "table": {
                                            "headers": ["Merits", "Limitations"],
                                            "rows": [
                                                ["Large-scale production", "Domination over domestic firms"],
                                                ["Advanced technology", "Profit repatriation abroad"],
                                                ["Professional management", "Limited benefit to local economy"],
                                                ["Market expansion", "Cultural impact"],
                                                ["Research and development", "Possible monopoly practices"],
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
            "code": "UNIT_4",
            "name": "Business Services",
            "chapters": [
                {
                    "code": "CH_4",
                    "name": "Business Services",
                    "topics": [
                        {
                            "code": "T_4_1",
                            "name": "Nature of Business Services",
                            "periods": 8,
                            "learning_objectives": [
                                "Define business services",
                                "Explain features (intangibility, inconsistency, inseparability, inventory, involvement)",
                                "Distinguish goods from services",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Business Services",
                                        "content": "Business services are activities that facilitate trade and commerce but do not result in production of tangible goods. Examples: banking, insurance, transport, warehousing, communication.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Features of Services",
                                        "content": "Intangibility: cannot be touched or seen. Inconsistency: service varies each time. Inseparability: production and consumption happen together. Inventory: cannot be stored. Involvement: customer participation required.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Goods vs Services",
                                        "table": {
                                            "headers": ["Basis", "Goods", "Services"],
                                            "rows": [
                                                ["Nature", "Tangible", "Intangible"],
                                                ["Production and consumption", "Separate", "Simultaneous"],
                                                ["Storage", "Can be stored", "Cannot be stored"],
                                                ["Transfer of ownership", "Possible", "Not possible"],
                                                ["Quality", "Standardised", "Varies each time"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_4_2",
                            "name": "Banking",
                            "periods": 10,
                            "learning_objectives": [
                                "Define banking and explain types of banks",
                                "Explain types of bank accounts",
                                "Describe e-banking facilities",
                                "Understand functions of commercial banks",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Types of Banks",
                                        "content": "Commercial banks: accept deposits, grant loans (SBI, HDFC). Cooperative banks: serve specific communities. Development banks: provide long-term finance (NABARD, SIDBI). Central bank: RBI - regulates banking system.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Types of Bank Accounts",
                                        "content": "Savings account: for individuals, earns interest. Current account: for businesses, no interest, overdraft facility. Fixed deposit: lump sum for fixed period, higher interest. Recurring deposit: monthly fixed amount.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "E-Banking",
                                        "content": "Electronic banking includes ATM, internet banking, mobile banking, NEFT, RTGS, IMPS, UPI, debit/credit cards. Benefits: 24x7 access, convenience, reduced paperwork.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_4_3",
                            "name": "Insurance",
                            "periods": 10,
                            "learning_objectives": [
                                "Define insurance",
                                "Explain principles of insurance",
                                "Distinguish between life and general insurance",
                                "Identify types of insurance policies",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Insurance",
                                        "content": "Insurance is a contract whereby the insurer agrees to compensate the insured for loss/damage in exchange for premium. It pools risks and provides financial protection.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Principles of Insurance",
                                        "content": "Utmost good faith: disclosure of all material facts. Insurable interest: insured must have financial interest. Indemnity: compensation limited to actual loss. Proximate cause: nearest cause of loss. Subrogation: insurer takes over rights after payment. Contribution: multiple insurers share loss.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Life vs General Insurance",
                                        "content": "Life insurance: covers human life (whole life, endowment, term). General insurance: covers property, health, motor, fire, marine, travel, accident.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_4_4",
                            "name": "Communication Services",
                            "periods": 6,
                            "learning_objectives": [
                                "Explain role of communication in business",
                                "Identify types of communication services",
                                "Describe postal and telecom services",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Communication Services",
                                        "content": "Communication services facilitate exchange of information among businesses, customers, and stakeholders. Essential for coordination and decision-making.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Postal Services",
                                        "content": "Financial services (savings, money order), mail services (letters, parcels), allied services (registration, insurance, speed post, courier). Provided by India Post.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Telecom Services",
                                        "content": "Cellular mobile services, radio paging, fixed line services, cable services, VSAT, broadband, internet services. Providers: BSNL, Airtel, Jio, Vodafone Idea.",
                                    },
                                ],
                            },
                        },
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
                        {
                            "code": "T_5_1",
                            "name": "E-Business",
                            "periods": 8,
                            "learning_objectives": [
                                "Define e-business",
                                "Explain scope (B2B, B2C, C2C, intra-B)",
                                "Compare e-business with traditional business",
                                "Understand benefits and limitations",
                                "Describe online transactions and security",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "E-Business",
                                        "content": "E-business means conducting business processes over the internet. Includes buying/selling, servicing customers, collaborating with partners, and internal electronic transactions.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Scope of E-Business",
                                        "content": "B2B (business to business): firm to firm. B2C (business to consumers): firm to customers (e.g., Amazon). C2C (consumer to consumer): consumer to consumer (e.g., OLX). Intra-B: within a firm.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "E-Business vs Traditional Business",
                                        "table": {
                                            "headers": ["Basis", "E-Business", "Traditional Business"],
                                            "rows": [
                                                ["Formation", "Easy, low cost", "Difficult, high cost"],
                                                ["Physical presence", "Not required", "Required"],
                                                ["Operating cost", "Low", "High"],
                                                ["Market reach", "National/global", "Local/regional"],
                                                ["Transaction speed", "Fast", "Slow"],
                                                ["Nature of contact", "Indirect (online)", "Direct (face-to-face)"],
                                            ],
                                        },
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Benefits and Limitations",
                                        "content": "Benefits: easy to start, low cost, global reach, convenience, 24x7 operation. Limitations: low personal touch, delivery delay, security concerns, technology dependence, inability to touch/feel products.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Online Transactions",
                                        "content": "Steps: registration, placing order, payment (credit/debit card, net banking, UPI, cash on delivery), delivery. Security: encryption, digital signatures, SSL certificates, secure payment gateways.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_5_2",
                            "name": "Outsourcing",
                            "periods": 6,
                            "learning_objectives": [
                                "Define outsourcing",
                                "Explain need and scope",
                                "Identify benefits and concerns",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Outsourcing",
                                        "content": "Outsourcing is contracting out non-core business activities to external specialised agencies. Examples: customer support, data entry, payroll, IT services.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Need for Outsourcing",
                                        "content": "Focus on core activities, cost savings, access to specialised expertise, operational efficiency, flexibility, competitive advantage.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Benefits and Concerns",
                                        "table": {
                                            "headers": ["Benefits", "Concerns"],
                                            "rows": [
                                                ["Cost reduction", "Loss of control"],
                                                ["Focus on core activities", "Data confidentiality risks"],
                                                ["Specialised expertise", "Quality concerns"],
                                                ["Operational efficiency", "Hidden costs"],
                                                ["Scalability", "Dependency on vendor"],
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
            "code": "UNIT_6",
            "name": "Social Responsibility and Business Ethics",
            "chapters": [
                {
                    "code": "CH_6",
                    "name": "Social Responsibility and Business Ethics",
                    "topics": [
                        {
                            "code": "T_6_1",
                            "name": "Social Responsibility",
                            "periods": 10,
                            "learning_objectives": [
                                "Define social responsibility of business",
                                "Explain need for social responsibility",
                                "Identify responsibility towards different stakeholders",
                                "Distinguish social responsibility from legal obligation",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Social Responsibility",
                                        "content": "Social responsibility is the obligation of business to make decisions and take actions that are desirable in terms of the objectives and values of society, beyond profit-making.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Need for Social Responsibility",
                                        "content": "Public image, avoidance of government regulation, survival and growth, employee satisfaction, consumer awareness, trusteehip concept.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Responsibility Towards Stakeholders",
                                        "content": "Towards owners: fair return on investment. Towards employees: fair wages, safe conditions. Towards consumers: quality products, fair prices. Towards government: tax payment, law compliance. Towards community: environment protection, community development.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Social Responsibility vs Legal Obligation",
                                        "table": {
                                            "headers": ["Basis", "Social Responsibility", "Legal Obligation"],
                                            "rows": [
                                                ["Nature", "Voluntary/ethical", "Mandatory by law"],
                                                ["Scope", "Beyond legal requirements", "Minimum required conduct"],
                                                ["Enforcement", "Social pressure", "Legal penalties"],
                                                ["Objective", "Society's welfare", "Legal compliance"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_6_2",
                            "name": "Business Ethics",
                            "periods": 6,
                            "learning_objectives": [
                                "Define business ethics",
                                "Identify elements of business ethics",
                                "Explain importance of ethics in business",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Business Ethics",
                                        "content": "Business ethics are moral principles and values that guide business behaviour - what is right and wrong in business conduct. Based on societal values of honesty, fairness, and respect.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Elements of Business Ethics",
                                        "content": "Top management commitment, publication of code of conduct, establishment of compliance mechanisms, involvement of employees, measuring results.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Importance",
                                        "content": "Builds reputation and trust, improves employee morale, attracts customers and investors, avoids legal problems, contributes to long-term success.",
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

BUSINESS_STUDIES_QUESTIONS = [
    # Chapter 1 - Nature and Purpose of Business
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
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_1", "topic_code": "T_1_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Which of the following is NOT a characteristic of business?",
        "options": [
            {"id": "a", "text": "Economic activity", "is_correct": False},
            {"id": "b", "text": "Profit earning", "is_correct": False},
            {"id": "c", "text": "Production or sale of goods/services", "is_correct": False},
            {"id": "d", "text": "One-time transaction only", "is_correct": True},
        ],
        "correct_answer": {"value": "d", "format": "text"},
        "explanation": "Business involves regular dealings in goods/services, not one-time transactions.",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_1", "topic_code": "T_1_3",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 3, "estimated_minutes": 6,
        "stem": "State any three economic objectives of business.",
        "correct_answer": {"value": "(1) Profit earning (2) Survival (3) Growth", "format": "text"},
        "explanation": "Economic objectives focus on profitability, continuity, and expansion of the business.",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_1", "topic_code": "T_1_4",
        "type": "MCQ", "difficulty": "BASIC", "marks": 1, "estimated_minutes": 1,
        "stem": "Which of the following is a natural cause of business risk?",
        "options": [
            {"id": "a", "text": "Employee strike", "is_correct": False},
            {"id": "b", "text": "Flood", "is_correct": True},
            {"id": "c", "text": "Change in government policy", "is_correct": False},
            {"id": "d", "text": "Obsolescence", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "Natural causes include flood, earthquake, lightning, etc.",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_1", "topic_code": "T_1_4",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 4, "estimated_minutes": 8,
        "stem": "Explain any two human causes of business risk with examples.",
        "correct_answer": {"value": "(1) Dishonesty: employees leaking trade secrets or committing fraud. (2) Negligence: carelessness leading to accidents or loss of goods.", "format": "text"},
        "explanation": "Human causes arise from acts of employees or other people.",
    },
    # Chapter 2 - Forms of Business Organisations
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
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_2", "topic_code": "T_2_1",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 4, "estimated_minutes": 8,
        "stem": "State any two merits and two limitations of sole proprietorship.",
        "correct_answer": {"value": "Merits: (1) Easy formation and closure (2) Quick decision making. Limitations: (1) Limited capital (2) Unlimited liability.", "format": "text"},
        "explanation": "Sole proprietorship is simple but has limitations in capital and liability.",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_2", "topic_code": "T_2_2",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Partnership is governed by which Act in India?",
        "options": [
            {"id": "a", "text": "Companies Act, 2013", "is_correct": False},
            {"id": "b", "text": "Indian Partnership Act, 1932", "is_correct": True},
            {"id": "c", "text": "Cooperative Societies Act", "is_correct": False},
            {"id": "d", "text": "Indian Contract Act, 1872", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "Partnership firms in India are governed by the Indian Partnership Act, 1932.",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_2", "topic_code": "T_2_2",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 3, "estimated_minutes": 6,
        "stem": "What is a partnership deed? State any two contents.",
        "correct_answer": {"value": "A partnership deed is a written agreement among partners. Contents: (1) Profit-sharing ratio (2) Capital contribution of each partner (3) Rights and duties of partners (4) Interest on capital/drawings.", "format": "text"},
        "explanation": "Partnership deed regulates the relationship among partners.",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_2", "topic_code": "T_2_3",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "In Joint Hindu Family Business, the head of the family who manages the business is called:",
        "options": [
            {"id": "a", "text": "Director", "is_correct": False},
            {"id": "b", "text": "Karta", "is_correct": True},
            {"id": "c", "text": "Manager", "is_correct": False},
            {"id": "d", "text": "Proprietor", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "Karta is the eldest male member who manages the Joint Hindu Family Business.",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_2", "topic_code": "T_2_4",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "In a cooperative society, each member has how many votes?",
        "options": [
            {"id": "a", "text": "Based on capital contribution", "is_correct": False},
            {"id": "b", "text": "One vote per member", "is_correct": True},
            {"id": "c", "text": "Two votes per member", "is_correct": False},
            {"id": "d", "text": "No voting rights", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "Cooperative societies follow democratic principle: one member, one vote.",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_2", "topic_code": "T_2_5",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Minimum number of members required to form a public company is:",
        "options": [
            {"id": "a", "text": "2", "is_correct": False},
            {"id": "b", "text": "7", "is_correct": True},
            {"id": "c", "text": "50", "is_correct": False},
            {"id": "d", "text": "200", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "A public company requires minimum 7 members (Companies Act).",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_2", "topic_code": "T_2_5",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 4, "estimated_minutes": 8,
        "stem": "Distinguish between private company and public company on any two bases.",
        "correct_answer": {"value": "(1) Members: Private company max 200, public company minimum 7 no maximum. (2) Share transfer: Private restricts transfer, public allows free transfer.", "format": "text"},
        "explanation": "Private and public companies differ in membership limits and share transferability.",
    },
    # Chapter 3 - Private, Public and Global Enterprises
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_3", "topic_code": "T_3_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Indian Railways is an example of:",
        "options": [
            {"id": "a", "text": "Private sector", "is_correct": False},
            {"id": "b", "text": "Public sector", "is_correct": True},
            {"id": "c", "text": "Cooperative sector", "is_correct": False},
            {"id": "d", "text": "Joint sector", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "Indian Railways is owned and operated by the Government of India.",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_3", "topic_code": "T_3_2",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "LIC is an example of:",
        "options": [
            {"id": "a", "text": "Departmental undertaking", "is_correct": False},
            {"id": "b", "text": "Statutory corporation", "is_correct": True},
            {"id": "c", "text": "Government company", "is_correct": False},
            {"id": "d", "text": "Private company", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "LIC was established under a special Act of Parliament (LIC Act, 1956).",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_3", "topic_code": "T_3_3",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Which of the following is a global enterprise?",
        "options": [
            {"id": "a", "text": "A local kirana store", "is_correct": False},
            {"id": "b", "text": "Coca-Cola", "is_correct": True},
            {"id": "c", "text": "A village cooperative", "is_correct": False},
            {"id": "d", "text": "A family-owned shop", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "Coca-Cola operates in multiple countries globally.",
    },
    # Chapter 4 - Business Services
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_4", "topic_code": "T_4_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Which of the following is NOT a feature of services?",
        "options": [
            {"id": "a", "text": "Intangibility", "is_correct": False},
            {"id": "b", "text": "Inconsistency", "is_correct": False},
            {"id": "c", "text": "Can be stored as inventory", "is_correct": True},
            {"id": "d", "text": "Inseparability", "is_correct": False},
        ],
        "correct_answer": {"value": "c", "format": "text"},
        "explanation": "Services cannot be stored as inventory; they are perishable.",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_4", "topic_code": "T_4_2",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Which bank account is most suitable for a business person making frequent transactions?",
        "options": [
            {"id": "a", "text": "Savings account", "is_correct": False},
            {"id": "b", "text": "Current account", "is_correct": True},
            {"id": "c", "text": "Fixed deposit", "is_correct": False},
            {"id": "d", "text": "Recurring deposit", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "Current account is designed for businesses with frequent transactions and offers overdraft facility.",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_4", "topic_code": "T_4_3",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Which principle of insurance requires the insured to have a financial interest in the subject matter?",
        "options": [
            {"id": "a", "text": "Indemnity", "is_correct": False},
            {"id": "b", "text": "Insurable interest", "is_correct": True},
            {"id": "c", "text": "Utmost good faith", "is_correct": False},
            {"id": "d", "text": "Proximate cause", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "Insurable interest means the insured must stand to lose financially if the insured event occurs.",
    },
    # Chapter 5 - Emerging Modes of Business
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_5", "topic_code": "T_5_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Transactions between a business and its consumers through internet is called:",
        "options": [
            {"id": "a", "text": "B2B", "is_correct": False},
            {"id": "b", "text": "B2C", "is_correct": True},
            {"id": "c", "text": "C2C", "is_correct": False},
            {"id": "d", "text": "Intra-B", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "B2C (Business-to-Consumer) refers to transactions between business firms and consumers.",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_5", "topic_code": "T_5_2",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 3, "estimated_minutes": 6,
        "stem": "State any two benefits of outsourcing.",
        "correct_answer": {"value": "(1) Cost reduction (2) Focus on core activities", "format": "text"},
        "explanation": "Outsourcing helps reduce costs and allows business to concentrate on core competencies.",
    },
    # Chapter 6 - Social Responsibility and Business Ethics
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_6", "topic_code": "T_6_1",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 3, "estimated_minutes": 6,
        "stem": "State any three social responsibilities of business towards consumers.",
        "correct_answer": {"value": "(1) Supply right quality goods/services (2) Charge fair prices (3) Provide adequate after-sales service (4) Ensure product safety (5) Inform consumers through honest advertising.", "format": "text"},
        "explanation": "Business must protect consumer interests through quality, fair pricing, safety, and honest communication.",
    },
    {
        "subject_code": "BUSINESS_STUDIES", "chapter_code": "CH_6", "topic_code": "T_6_2",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Business ethics refers to:",
        "options": [
            {"id": "a", "text": "Following only laws", "is_correct": False},
            {"id": "b", "text": "Moral principles guiding business conduct", "is_correct": True},
            {"id": "c", "text": "Maximising profits at any cost", "is_correct": False},
            {"id": "d", "text": "Avoiding taxes", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "Business ethics are moral principles that distinguish right from wrong in business.",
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
                        {
                            "code": "T_1_1",
                            "name": "Meaning of Economics",
                            "periods": 8,
                            "learning_objectives": [
                                "Understand meaning of economics (scarcity definition)",
                                "Distinguish microeconomics and macroeconomics",
                                "Explain positive and normative economics",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Definitions of Economics",
                                        "content": "Wealth definition (Adam Smith): economics is the science of wealth. Welfare definition (Alfred Marshall): study of mankind in ordinary business of business. Scarcity definition (Lionel Robbins): economics is the science which studies human behaviour as a relationship between ends and scarce means which have alternative uses.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Economic Problems",
                                        "content": "Economic problem arises because: (1) Human wants are unlimited (2) Resources are limited/scarc (3) Resources have alternative uses. This leads to the problem of choice.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Microeconomics vs Macroeconomics",
                                        "content": "Microeconomics studies individual economic units (consumer, firm, market). Macroeconomics studies aggregates (national income, inflation, unemployment).",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Micro vs Macro Economics",
                                        "table": {
                                            "headers": ["Basis", "Microeconomics", "Macroeconomics"],
                                            "rows": [
                                                ["Scope", "Individual units", "Economy as a whole"],
                                                ["Example", "Consumer equilibrium", "National income"],
                                                ["Method", "Partial equilibrium", "General equilibrium"],
                                                ["Focus", "Price determination", "Income determination"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_1_2",
                            "name": "Central Problems of an Economy",
                            "periods": 10,
                            "learning_objectives": [
                                "Explain central problems: what, how, for whom to produce",
                                "Understand production possibility frontier (PPF)",
                                "Explain opportunity cost",
                                "Explain resource allocation in different economies",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Central Problems",
                                        "content": "Every economy faces three central problems: (1) What to produce? (2) How to produce? (3) For whom to produce? These arise due to scarcity of resources.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Production Possibility Frontier (PPF)",
                                        "content": "PPF shows all possible combinations of two goods that can be produced with full and efficient use of given resources. It is concave to origin due to increasing marginal opportunity cost.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Opportunity Cost",
                                        "content": "Opportunity cost is the value of the next best alternative foregone when a choice is made. Example: If land is used to grow wheat, the opportunity cost is the rice that could have been grown.",
                                    },
                                    {
                                        "type": "WORKED_EXAMPLE",
                                        "title": "PPF Example",
                                        "content": "An economy can produce only wheat and cloth. With all resources for wheat: 100 units wheat, 0 cloth. With all for cloth: 0 wheat, 100 cloth. PPF shows combinations like (80 wheat, 60 cloth), (60 wheat, 80 cloth). Moving from (80,60) to (60,80) means sacrificing 20 wheat for 20 cloth - opportunity cost of 20 cloth = 20 wheat.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Types of Economies",
                                        "content": "Centrally planned economy: government decides (e.g., North Korea). Market economy: price mechanism decides (e.g., USA). Mixed economy: both market and government (e.g., India).",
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
            "name": "Consumer Equilibrium and Demand",
            "chapters": [
                {
                    "code": "CH_2",
                    "name": "Consumer Equilibrium and Demand",
                    "topics": [
                        {
                            "code": "T_2_1",
                            "name": "Consumer's Equilibrium",
                            "periods": 12,
                            "learning_objectives": [
                                "Explain utility and marginal utility",
                                "State law of diminishing marginal utility",
                                "Explain consumer equilibrium under utility approach (MU = price)",
                                "Explain consumer equilibrium under indifference curve approach",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Utility and Marginal Utility",
                                        "content": "Utility is the want-satisfying power of a good. Total utility (TU) is total satisfaction from all units consumed. Marginal utility (MU) is addition to TU from consuming one more unit. MU = ΔTU / ΔQ.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Law of Diminishing Marginal Utility",
                                        "content": "As a consumer consumes more units of a good, the marginal utility from each additional unit goes on decreasing, other things being equal.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Consumer Equilibrium (One Commodity)",
                                        "content": "A consumer is in equilibrium when marginal utility per rupee spent is equal across goods: MUx / Px = MUy / Py = MUm (marginal utility of money). For one commodity: MU = Price.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Indifference Curve Approach",
                                        "content": "Consumer equilibrium occurs where budget line is tangent to the highest possible indifference curve. Conditions: MRSxy = Px/Py (slope of IC = slope of budget line), and IC is convex to origin.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Consumer Equilibrium Conditions",
                                        "table": {
                                            "headers": ["Approach", "Condition"],
                                            "rows": [
                                                ["Utility (one commodity)", "MU = Price"],
                                                ["Utility (two commodities)", "MUx/Px = MUy/Py = MUm"],
                                                ["Indifference curve", "MRS = Price ratio; IC convex to origin"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_2_2",
                            "name": "Demand",
                            "periods": 12,
                            "learning_objectives": [
                                "Define demand and distinguish from desire",
                                "Explain demand function and demand schedule",
                                "State law of demand",
                                "Explain movement along vs shift of demand curve",
                                "Identify factors affecting demand",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Demand",
                                        "content": "Demand is the quantity of a commodity that a consumer is willing and able to buy at various prices during a given period. Demand = desire + ability to pay + willingness to pay.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Law of Demand",
                                        "content": "Other things being equal, there is an inverse relationship between price of a commodity and its quantity demanded. When price rises, quantity demanded falls, and vice versa.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Demand Schedule and Demand Curve",
                                        "content": "Demand schedule shows price-quantity combinations in tabular form. Demand curve is the graphical representation, sloping downward from left to right.",
                                    },
                                    {
                                        "type": "WORKED_EXAMPLE",
                                        "title": "Demand Schedule Example",
                                        "content": "Price (₹/unit): 10, 20, 30, 40 | Quantity demanded: 100, 80, 60, 40 units. As price rises from ₹10 to ₹40, quantity demanded falls from 100 to 40 units.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Movement vs Shift of Demand Curve",
                                        "content": "Movement along demand curve: change due to price of the commodity itself. Shift of demand curve: change due to other factors (income, tastes, prices of related goods, expectations).",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Factors Affecting Demand",
                                        "content": "Price of the commodity, income of consumer, prices of related goods (substitutes/complements), tastes and preferences, consumer expectations, population, distribution of income.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_2_3",
                            "name": "Elasticity of Demand",
                            "periods": 10,
                            "learning_objectives": [
                                "Define price elasticity of demand",
                                "Calculate PED using percentage method",
                                "Classify demand as elastic, inelastic, unit elastic",
                                "Explain factors affecting price elasticity",
                                "Explain income elasticity and cross elasticity",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Price Elasticity of Demand (PED)",
                                        "content": "PED measures responsiveness of quantity demanded to change in price. PED = (% change in quantity demanded) / (% change in price). Since price and quantity move in opposite directions, PED is usually negative; we take absolute value.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Degrees of Elasticity",
                                        "content": "Perfectly elastic (Ed = ∞): any quantity demanded at one price. Elastic (Ed > 1): proportionate change in Q > proportionate change in P. Unit elastic (Ed = 1): proportionate changes equal. Inelastic (Ed < 1): proportionate change in Q < proportionate change in P. Perfectly inelastic (Ed = 0): quantity does not change with price.",
                                    },
                                    {
                                        "type": "WORKED_EXAMPLE",
                                        "title": "PED Calculation",
                                        "content": "Price rises from ₹20 to ₹25. Quantity demanded falls from 100 to 80 units.\n%ΔQ = (80-100)/100 × 100 = -20%\n%ΔP = (25-20)/20 × 100 = 25%\nPED = |-20%/25%| = 0.8 (inelastic, since < 1)",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Factors Affecting PED",
                                        "content": "Nature of commodity (necessity vs luxury), availability of substitutes, income proportion spent, number of uses, time period, price level, habit.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Other Elasticities",
                                        "content": "Income elasticity: responsiveness of demand to change in income. Cross elasticity: responsiveness of demand for one good to change in price of another good.",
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
            "name": "Producer Behaviour and Supply",
            "chapters": [
                {
                    "code": "CH_3",
                    "name": "Producer Behaviour and Supply",
                    "topics": [
                        {
                            "code": "T_3_1",
                            "name": "Production Function",
                            "periods": 10,
                            "learning_objectives": [
                                "Define production function",
                                "Distinguish short run and long run",
                                "Explain total product, average product, marginal product",
                                "State law of variable proportions",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Production Function",
                                        "content": "Production function expresses the relationship between inputs (factors of production) and output. Q = f(L, K, ...) where L = labour, K = capital.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Short Run vs Long Run",
                                        "content": "Short run: some factors fixed, some variable. Output can be changed only by varying variable factors. Long run: all factors are variable; firm can change scale of production.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "TP, AP, MP",
                                        "content": "Total Product (TP): total output. Average Product (AP) = TP / units of variable factor. Marginal Product (MP) = change in TP from one more unit of variable factor. MP = ΔTP / ΔL.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Law of Variable Proportions",
                                        "content": "In short run, as more units of a variable factor are applied to fixed factors, MP first increases, then decreases, and finally becomes negative. Three stages: increasing returns, diminishing returns, negative returns.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "TP, AP, MP Relationship",
                                        "table": {
                                            "headers": ["TP behaviour", "MP behaviour", "AP behaviour"],
                                            "rows": [
                                                ["TP increases at increasing rate", "MP rises", "AP rises"],
                                                ["TP increases at diminishing rate", "MP falls but positive", "AP rises then falls"],
                                                ["TP maximum", "MP = 0", "AP = MP"],
                                                ["TP falls", "MP negative", "AP falls"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_3_2",
                            "name": "Cost",
                            "periods": 12,
                            "learning_objectives": [
                                "Explain cost concepts: TC, TVC, TFC, AC, MC",
                                "Distinguish short run and long run costs",
                                "Explain behaviour of cost curves",
                                "Derive relationship between AC and MC",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Cost Concepts",
                                        "content": "Total Cost (TC) = Total Fixed Cost (TFC) + Total Variable Cost (TVC). Average Cost (AC) = TC / output. Marginal Cost (MC) = change in TC from one more unit. AFC = TFC/output, AVC = TVC/output.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Fixed vs Variable Cost",
                                        "content": "Fixed costs do not change with output (rent, interest). Variable costs change with output (raw materials, wages).",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Relationship between AC and MC",
                                        "content": "When MC < AC, AC falls. When MC = AC, AC is minimum. When MC > AC, AC rises. MC curve cuts AC curve at its minimum point.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Cost Curves in Short Run",
                                        "table": {
                                            "headers": ["Cost", "Behaviour", "Shape"],
                                            "rows": [
                                                ["TFC", "Constant", "Horizontal line"],
                                                ["TVC", "Increases with output", "Upward sloping"],
                                                ["TC", "Increases with output", "Upward sloping"],
                                                ["AFC", "Falls continuously", "Rectangular hyperbola"],
                                                ["AVC", "U-shaped", "U-shaped"],
                                                ["AC", "U-shaped", "U-shaped"],
                                                ["MC", "U-shaped", "U-shaped"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_3_3",
                            "name": "Revenue",
                            "periods": 8,
                            "learning_objectives": [
                                "Explain revenue concepts: TR, AR, MR",
                                "Derive relationship between AR, MR, and elasticity",
                                "Understand revenue curves under perfect competition and imperfect competition",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Revenue Concepts",
                                        "content": "Total Revenue (TR) = Price × Quantity. Average Revenue (AR) = TR / Quantity = Price. Marginal Revenue (MR) = change in TR from selling one more unit. MR = ΔTR / ΔQ.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Relationship between AR and MR",
                                        "content": "When MR > AR, AR rises. When MR = AR, AR is maximum. When MR < AR, AR falls. MR curve lies below AR curve (except at first unit). Under perfect competition, AR = MR (price is constant).",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_3_4",
                            "name": "Supply",
                            "periods": 10,
                            "learning_objectives": [
                                "Define supply",
                                "State law of supply",
                                "Explain supply schedule and supply curve",
                                "Distinguish movement along vs shift of supply curve",
                                "Identify factors affecting supply",
                                "Explain price elasticity of supply",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Supply",
                                        "content": "Supply is the quantity of a commodity that a producer is willing and able to offer for sale at various prices during a given period.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Law of Supply",
                                        "content": "Other things being equal, there is a direct relationship between price of a commodity and its quantity supplied. When price rises, quantity supplied rises, and vice versa.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Movement vs Shift of Supply Curve",
                                        "content": "Movement along supply curve: change due to price of the commodity itself. Shift of supply curve: change due to other factors (input prices, technology, taxes, number of firms, goals of producer, expected future prices).",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Price Elasticity of Supply (PES)",
                                        "content": "PES measures responsiveness of quantity supplied to change in price. PES = (% change in quantity supplied) / (% change in price). PES is positive since price and quantity supplied move in same direction.",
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
            "name": "Forms of Market and Price Determination",
            "chapters": [
                {
                    "code": "CH_4",
                    "name": "Forms of Market and Price Determination",
                    "topics": [
                        {
                            "code": "T_4_1",
                            "name": "Perfect Competition",
                            "periods": 12,
                            "learning_objectives": [
                                "Explain features of perfect competition",
                                "Determine equilibrium price and quantity under perfect competition",
                                "Explain firm's equilibrium in short run and long run",
                                "Understand shutdown point",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Features of Perfect Competition",
                                        "content": "Large number of buyers and sellers, homogeneous products, free entry and exit, perfect knowledge, perfect mobility of factors, no transport costs, price takers (firms cannot influence price).",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Price Determination",
                                        "content": "Equilibrium price is determined by market demand and market supply intersection. Individual firm is a price taker - accepts the market price.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Firm Equilibrium",
                                        "content": "A competitive firm is in equilibrium where MR = MC (or P = MC) and MC cuts MR from below. In long run, firms earn only normal profit (AR = AC).",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_4_2",
                            "name": "Monopoly",
                            "periods": 10,
                            "learning_objectives": [
                                "Explain features of monopoly",
                                "Determine equilibrium under monopoly",
                                "Compare monopoly with perfect competition",
                                "Understand price discrimination",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Features of Monopoly",
                                        "content": "Single seller, no close substitutes, barriers to entry, price maker, firm = industry, can earn abnormal profit in long run.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Monopoly Equilibrium",
                                        "content": "Monopolist maximises profit where MR = MC. Price is determined from demand curve at that output. Price > MC, so monopolist earns abnormal profit.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Perfect Competition vs Monopoly",
                                        "table": {
                                            "headers": ["Basis", "Perfect Competition", "Monopoly"],
                                            "rows": [
                                                ["Number of sellers", "Many", "One"],
                                                ["Product", "Homogeneous", "No close substitutes"],
                                                ["Price control", "Price taker", "Price maker"],
                                                ["Entry", "Free entry/exit", "Barriers to entry"],
                                                ["Profit (long run)", "Normal profit", "Abnormal profit possible"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_4_3",
                            "name": "Price Determination",
                            "periods": 8,
                            "learning_objectives": [
                                "Explain equilibrium price determination through demand and supply",
                                "Explain effects of shifts in demand/supply on equilibrium",
                                "Understand excess demand and excess supply",
                                "Explain price ceiling and price floor",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Market Equilibrium",
                                        "content": "Market equilibrium occurs where quantity demanded = quantity supplied. Equilibrium price clears the market - no excess demand or excess supply.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Shifts in Equilibrium",
                                        "content": "If demand increases (shift right), equilibrium price and quantity both rise. If supply increases (shift right), equilibrium price falls but quantity rises.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Price Ceiling and Price Floor",
                                        "content": "Price ceiling: maximum price fixed by government below equilibrium (e.g., essential medicines). Leads to excess demand/shortage. Price floor: minimum price fixed above equilibrium (e.g., minimum support price for crops). Leads to excess supply/surplus.",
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

ECONOMICS_QUESTIONS = [
    # Chapter 1 - Introduction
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
        "subject_code": "ECONOMICS", "chapter_code": "CH_1", "topic_code": "T_1_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Who gave the scarcity definition of economics?",
        "options": [
            {"id": "a", "text": "Adam Smith", "is_correct": False},
            {"id": "b", "text": "Alfred Marshall", "is_correct": False},
            {"id": "c", "text": "Lionel Robbins", "is_correct": True},
            {"id": "d", "text": "John Maynard Keynes", "is_correct": False},
        ],
        "correct_answer": {"value": "c", "format": "text"},
        "explanation": "Lionel Robbins gave the scarcity definition in his 1932 book 'An Essay on the Nature and Significance of Economic Science'.",
    },
    {
        "subject_code": "ECONOMICS", "chapter_code": "CH_1", "topic_code": "T_1_2",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Which of the following is NOT a central problem of an economy?",
        "options": [
            {"id": "a", "text": "What to produce?", "is_correct": False},
            {"id": "b", "text": "How to produce?", "is_correct": False},
            {"id": "c", "text": "For whom to produce?", "is_correct": False},
            {"id": "d", "text": "Where to produce?", "is_correct": True},
        ],
        "correct_answer": {"value": "d", "format": "text"},
        "explanation": "The three central problems are what, how, and for whom to produce.",
    },
    {
        "subject_code": "ECONOMICS", "chapter_code": "CH_1", "topic_code": "T_1_2",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 3, "estimated_minutes": 6,
        "stem": "What is opportunity cost? Give an example.",
        "correct_answer": {"value": "Opportunity cost is the value of the next best alternative foregone when a choice is made. Example: If a farmer uses land to grow wheat, the opportunity cost is the amount of rice that could have been grown on the same land.", "format": "text"},
        "explanation": "Opportunity cost arises due to scarcity and alternative uses of resources.",
    },
    # Chapter 2 - Consumer Equilibrium and Demand
    {
        "subject_code": "ECONOMICS", "chapter_code": "CH_2", "topic_code": "T_2_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "According to the law of diminishing marginal utility, as consumption of a good increases, marginal utility:",
        "options": [
            {"id": "a", "text": "Increases", "is_correct": False},
            {"id": "b", "text": "Decreases", "is_correct": True},
            {"id": "c", "text": "Remains constant", "is_correct": False},
            {"id": "d", "text": "First increases then decreases", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "Each additional unit provides less additional satisfaction than the previous one.",
    },
    {
        "subject_code": "ECONOMICS", "chapter_code": "CH_2", "topic_code": "T_2_1",
        "type": "MCQ", "difficulty": "BASIC", "marks": 1, "estimated_minutes": 1,
        "stem": "Consumer equilibrium condition for one commodity under utility approach is:",
        "options": [
            {"id": "a", "text": "MU > Price", "is_correct": False},
            {"id": "b", "text": "MU < Price", "is_correct": False},
            {"id": "c", "text": "MU = Price", "is_correct": True},
            {"id": "d", "text": "MU = 0", "is_correct": False},
        ],
        "correct_answer": {"value": "c", "format": "text"},
        "explanation": "A consumer is in equilibrium when marginal utility equals the price of the commodity.",
    },
    {
        "subject_code": "ECONOMICS", "chapter_code": "CH_2", "topic_code": "T_2_2",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "According to the law of demand, there is an ____ relationship between price and quantity demanded.",
        "options": [
            {"id": "a", "text": "Direct", "is_correct": False},
            {"id": "b", "text": "Inverse", "is_correct": True},
            {"id": "c", "text": "No", "is_correct": False},
            {"id": "d", "text": "Proportional", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "Law of demand states inverse relationship - as price rises, quantity demanded falls.",
    },
    {
        "subject_code": "ECONOMICS", "chapter_code": "CH_2", "topic_code": "T_2_2",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 3, "estimated_minutes": 6,
        "stem": "Distinguish between movement along demand curve and shift of demand curve.",
        "correct_answer": {"value": "Movement along demand curve occurs due to change in price of the commodity itself. Shift of demand curve occurs due to changes in other factors like income, tastes, prices of related goods.", "format": "text"},
        "explanation": "Only own-price change causes movement along the curve; all other factors shift the curve.",
    },
    {
        "subject_code": "ECONOMICS", "chapter_code": "CH_2", "topic_code": "T_2_3",
        "type": "NUMERICAL", "difficulty": "INTERMEDIATE", "marks": 4, "estimated_minutes": 6,
        "stem": "Price of a commodity increases from ₹20 to ₹25. Quantity demanded falls from 100 units to 80 units. Calculate price elasticity of demand.",
        "correct_answer": {"value": "%ΔQ = (80-100)/100 × 100 = -20%; %ΔP = (25-20)/20 × 100 = 25%; Ed = -20/25 = -0.8 (or 0.8 in absolute terms). Demand is inelastic.", "format": "text"},
        "explanation": "Price Elasticity of Demand = % change in quantity demanded ÷ % change in price = 20% ÷ 25% = 0.8.",
    },
    {
        "subject_code": "ECONOMICS", "chapter_code": "CH_2", "topic_code": "T_2_3",
        "type": "MCQ", "difficulty": "BASIC", "marks": 1, "estimated_minutes": 1,
        "stem": "If price elasticity of demand is greater than 1, demand is:",
        "options": [
            {"id": "a", "text": "Inelastic", "is_correct": False},
            {"id": "b", "text": "Elastic", "is_correct": True},
            {"id": "c", "text": "Unit elastic", "is_correct": False},
            {"id": "d", "text": "Perfectly inelastic", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "Ed > 1 means quantity demanded changes proportionately more than price - elastic demand.",
    },
    # Chapter 3 - Producer Behaviour
    {
        "subject_code": "ECONOMICS", "chapter_code": "CH_3", "topic_code": "T_3_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "In the short run, some factors of production are:",
        "options": [
            {"id": "a", "text": "All variable", "is_correct": False},
            {"id": "b", "text": "All fixed", "is_correct": False},
            {"id": "c", "text": "Some fixed, some variable", "is_correct": True},
            {"id": "d", "text": "None fixed", "is_correct": False},
        ],
        "correct_answer": {"value": "c", "format": "text"},
        "explanation": "Short run is a period where some factors are fixed and some are variable.",
    },
    {
        "subject_code": "ECONOMICS", "chapter_code": "CH_3", "topic_code": "T_3_2",
        "type": "MCQ", "difficulty": "BASIC", "marks": 1, "estimated_minutes": 1,
        "stem": "Marginal cost curve cuts average cost curve at:",
        "options": [
            {"id": "a", "text": "Maximum point of AC", "is_correct": False},
            {"id": "b", "text": "Minimum point of AC", "is_correct": True},
            {"id": "c", "text": "Any point", "is_correct": False},
            {"id": "d", "text": "Never cuts", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "When MC = AC, AC is at its minimum. MC curve cuts AC curve from below at its minimum.",
    },
    {
        "subject_code": "ECONOMICS", "chapter_code": "CH_3", "topic_code": "T_3_4",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "According to law of supply, there is a ____ relationship between price and quantity supplied.",
        "options": [
            {"id": "a", "text": "Direct", "is_correct": True},
            {"id": "b", "text": "Inverse", "is_correct": False},
            {"id": "c", "text": "No", "is_correct": False},
            {"id": "d", "text": "Proportional", "is_correct": False},
        ],
        "correct_answer": {"value": "a", "format": "text"},
        "explanation": "Law of supply states direct relationship - as price rises, quantity supplied rises.",
    },
    # Chapter 4 - Market Forms
    {
        "subject_code": "ECONOMICS", "chapter_code": "CH_4", "topic_code": "T_4_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Under perfect competition, a firm is a:",
        "options": [
            {"id": "a", "text": "Price maker", "is_correct": False},
            {"id": "b", "text": "Price taker", "is_correct": True},
            {"id": "c", "text": "Price setter", "is_correct": False},
            {"id": "d", "text": "None", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "A perfectly competitive firm cannot influence market price and accepts it as given.",
    },
    {
        "subject_code": "ECONOMICS", "chapter_code": "CH_4", "topic_code": "T_4_2",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "A monopolist is a:",
        "options": [
            {"id": "a", "text": "Price taker", "is_correct": False},
            {"id": "b", "text": "Price maker", "is_correct": True},
            {"id": "c", "text": "Price follower", "is_correct": False},
            {"id": "d", "text": "None", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "A monopolist has control over price due to absence of competition.",
    },
    {
        "subject_code": "ECONOMICS", "chapter_code": "CH_4", "topic_code": "T_4_3",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Market equilibrium occurs where:",
        "options": [
            {"id": "a", "text": "Demand > Supply", "is_correct": False},
            {"id": "b", "text": "Supply > Demand", "is_correct": False},
            {"id": "c", "text": "Demand = Supply", "is_correct": True},
            {"id": "d", "text": "Price = 0", "is_correct": False},
        ],
        "correct_answer": {"value": "c", "format": "text"},
        "explanation": "Equilibrium price is where quantity demanded equals quantity supplied.",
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
                        {
                            "code": "T_1_1",
                            "name": "Unseen Passage",
                            "periods": 10,
                            "learning_objectives": [
                                "Read and comprehend unseen passages",
                                "Answer questions based on passage (factual, inferential, vocabulary)",
                                "Improve reading speed and comprehension skills",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Unseen Passage - Reading Comprehension",
                                        "content": "Reading comprehension tests ability to understand, interpret, and analyse an unseen passage. Questions may be factual (direct answers from text), inferential (meaning implied), or vocabulary-based (meaning of words/phrases in context).",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Approach to Unseen Passages",
                                        "content": "1. Read the passage quickly to understand the main idea (skimming).\n2. Read the questions to know what to look for.\n3. Read the passage again carefully to locate answers (scanning).\n4. Answer in your own words where required.\n5. For vocabulary questions, understand the word from its context in the passage.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Types of Questions",
                                        "content": "Factual: answers directly available in passage. Inferential: require understanding and reasoning beyond the text. Vocabulary: synonyms, antonyms, one-word substitutes based on context. Main idea/theme: central message of the passage.",
                                    },
                                    {
                                        "type": "PRACTICE",
                                        "title": "Sample Practice Passage",
                                        "content": "Read: 'The Himalayas are not just mountains; they are a living, breathing ecosystem. Home to snow leopards, red pandas, and countless plant species, these mountains regulate climate across Asia. Glaciers feed major rivers - Ganga, Yamuna, Brahmaputra - that support millions of lives. Yet, climate change and unregulated tourism threaten this fragile environment.'\nQuestions: (1) What is the main idea of the passage? (2) Name two animals mentioned. (3) Which rivers are fed by Himalayan glaciers? (4) What threatens the Himalayan ecosystem?",
                                        "answers": [
                                            "1: The Himalayas are a vital ecosystem under threat from climate change and tourism.",
                                            "2: Snow leopard, red panda.",
                                            "3: Ganga, Yamuna, Brahmaputra.",
                                            "4: Climate change and unregulated tourism.",
                                        ],
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_1_2",
                            "name": "Note Making",
                            "periods": 10,
                            "learning_objectives": [
                                "Make notes from a given passage",
                                "Use abbreviations and symbols appropriately",
                                "Create summary from notes",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Note Making",
                                        "content": "Note making is the process of recording important points from a passage in a structured format. It involves identifying main ideas, supporting details, and organising them hierarchically using headings, sub-headings, and abbreviations.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Format of Notes",
                                        "content": "Title: appropriate title reflecting content.\nMain headings: numbered (1, 2, 3...).\nSub-headings: lettered (a, b, c...).\nPoints: indented details under sub-headings.\nKey to abbreviations: list of short forms used with their full forms.\nSummary: brief paragraph (80-100 words) based on notes.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Common Abbreviations",
                                        "content": "govt. - government, edu. - education, & - and, w.r.t. - with reference to, b/w - between, excl. - excluding, approx. - approximately, max. - maximum, min. - minimum, viz. - namely, i.e. - that is, e.g. - for example.",
                                    },
                                    {
                                        "type": "PRACTICE",
                                        "title": "Note Making Exercise",
                                        "content": "Read a paragraph about environmental pollution and make notes with suitable heading, sub-headings, abbreviations, and write a summary.",
                                        "answers": [
                                            "Sample: Title: Environmental Pollution. 1. Causes: a. Industrial waste b. Vehicle emissions c. Deforestation. 2. Effects: a. Health hazards b. Climate change c. Water contamination. 3. Solutions: a. Renewable energy b. Afforestation c. Waste management.",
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
            "name": "Creative Writing Skills",
            "chapters": [
                {
                    "code": "CH_2",
                    "name": "Creative Writing Skills",
                    "topics": [
                        {
                            "code": "T_2_1",
                            "name": "Notice Writing",
                            "periods": 8,
                            "learning_objectives": [
                                "Understand format and purpose of a notice",
                                "Write notices for various occasions",
                                "Use appropriate language and tone",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Notice Writing",
                                        "content": "A notice is a formal written or printed announcement informing people about an event, occasion, or important information. It is displayed on notice boards or published in newspapers.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Format of Notice",
                                        "content": "NAME OF ORGANISATION/SCHOOL (top centre)\nNOTICE (below name)\nDate\nHeading/Title\nBody: Who, what, when, where, why\nSignature, Name, Designation",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Key Points",
                                        "content": "Word limit: 40-50 words. Language: formal, passive voice, third person. Tense: future for upcoming events. Boxed format for presentation.",
                                    },
                                    {
                                        "type": "WORKED_EXAMPLE",
                                        "title": "Sample Notice",
                                        "content": "XYZ SCHOOL\nNOTICE\n10th March 2026\nInter-School Debate Competition\nAll students are hereby informed that the school is organising an Inter-School Debate Competition on 25th March 2026 at 10:00 a.m. in the school auditorium. Interested students may register with their class teachers by 20th March.\nSd/- Secretary, Literary Club",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_2_2",
                            "name": "Advertisement",
                            "periods": 8,
                            "learning_objectives": [
                                "Understand purpose and types of advertisements",
                                "Write classified and commercial advertisements",
                                "Use catchy language and relevant details",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Advertisement Writing",
                                        "content": "Advertisements are public notices promoting goods, services, or events. Types: classified (to-let, sale-purchase, situation vacant, education, matrimonial) and commercial (display ads for products/services).",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Classified Advertisement Format",
                                        "content": "Word limit: 50 words. Concise, catchy, with contact details. Categories: situation vacant, sale and purchase, to-let, educational, missing, matrimonial.",
                                    },
                                    {
                                        "type": "WORKED_EXAMPLE",
                                        "title": "Sample Classified Ad",
                                        "content": "SITUATION VACANT\nReputed school requires PGT English. B.Ed. with 3 years' experience. Salary negotiable. Apply with resume to Principal, ABC School, Delhi-110001 within 10 days. Contact: 9876543210.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_2_3",
                            "name": "Letter Writing",
                            "periods": 10,
                            "learning_objectives": [
                                "Write formal letters (to editor, authorities, businesses)",
                                "Use correct letter format",
                                "Apply appropriate tone and language",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Formal Letter Writing",
                                        "content": "Formal letters are written to authorities, editors, businesses, or institutions for official purposes. Language is formal, polite, and to the point.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Format of Formal Letter",
                                        "content": "Sender's Address\nDate\nReceiver's Address\nSubject\nSalutation (Sir/Madam)\nBody (3-4 paragraphs: introduction, details, request/action)\nComplimentary close (Yours faithfully/sincerely)\nSignature, Name, Designation",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Types of Formal Letters",
                                        "content": "Letter to editor (public issues), letter to principal/school authorities, letter to business firms (orders/complaints), letter to government departments.",
                                    },
                                    {
                                        "type": "WORKED_EXAMPLE",
                                        "title": "Sample Letter to Editor",
                                        "content": "12, Green Park\nNew Delhi - 110016\n10th March 2026\nThe Editor\nThe Times of India\nNew Delhi\nSubject: Rising Air Pollution in Delhi\nSir,\nThrough your esteemed daily, I wish to draw attention to the alarming rise in air pollution in Delhi. The AQI frequently crosses hazardous levels, affecting children and elderly. I urge authorities to enforce odd-even vehicle scheme strictly and promote public transport.\nYours faithfully,\nRahul Sharma",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_2_4",
                            "name": "Article Writing",
                            "periods": 8,
                            "learning_objectives": [
                                "Write articles on current and social issues",
                                "Structure article with title, introduction, body, conclusion",
                                "Use appropriate language and style",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Article Writing",
                                        "content": "An article is a piece of writing expressing views on a topic of social relevance, published in magazines, newspapers, or journals. Word limit: 120-150 words.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Format of Article",
                                        "content": "Title (catchy, relevant)\nBy line (writer's name)\nIntroduction: introduce topic and context\nBody: 2-3 paragraphs with arguments, examples, data\nConclusion: summary and way forward",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Tips",
                                        "content": "Use simple, clear language. Maintain logical flow. Include relevant examples or data. Address counter-arguments. End with positive note or call to action.",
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
            "name": "Literature - Hornbill",
            "chapters": [
                {
                    "code": "CH_3",
                    "name": "Hornbill Prose",
                    "topics": [
                        {
                            "code": "T_3_1",
                            "name": "The Portrait of a Lady",
                            "periods": 12,
                            "learning_objectives": [
                                "Summarise the chapter",
                                "Analyse characters (narrator, grandmother)",
                                "Discuss themes (relationship, change, religion)",
                                "Answer extract-based and long-answer questions",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "The Portrait of a Lady - Summary",
                                        "content": "By Khushwant Singh. The narrator recalls his grandmother - old, short, fat, slightly bent, with wrinkled face, always in white, counting rosary beads. She accompanied him to village school, fed dogs, prayed in temple. When he went to city school, their relationship changed - she could not help with English/science, disliked music lessons. When he went to university, she got her own room with spinning wheel and prayers. When he went abroad, she prayed silently. On his return, she celebrated with songs and drum. Next morning she fell ill, prayed, and passed away peacefully.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Character Analysis",
                                        "content": "Grandmother: deeply religious, loving, adaptable, strong-minded. Narrator: observant, affectionate, reflects on changing relationships across life stages.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Themes",
                                        "content": "Grandparent-grandchild relationship, impact of education/urbanisation on traditions, acceptance of change, spiritual devotion, cycle of life and death.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_3_2",
                            "name": "We're Not Afraid to Die...if We Can All Be Together",
                            "periods": 12,
                            "learning_objectives": [
                                "Summarise the chapter",
                                "Analyse themes (courage, family, optimism)",
                                "Understand nautical terms and sea voyage context",
                                "Answer character-based questions",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "We're Not Afraid to Die - Summary",
                                        "content": "A family (narrator, wife Mary, son Jonathan, daughter Suzanne) sets sail from Plymouth on wavewalker, a 23-meter wooden boat, to duplicate Captain Cook's round-the-world voyage. In southern Indian Ocean, they face massive waves. On January 2, a huge wave hits, injuring Sue and damaging the boat. They pump water, send Mayday, repair with spare parts. Children show remarkable courage - Jonathan says 'we're not afraid to die if we can all be together.' They reach Ile Amsterdam, a French volcanic island, after days of struggle.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Themes",
                                        "content": "Courage and optimism in adversity, family bonding, human resilience, teamwork, faith and hope.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_3_3",
                            "name": "Discovering Tut: the Saga Continues",
                            "periods": 10,
                            "learning_objectives": [
                                "Summarise the chapter",
                                "Understand King Tut's life and mystery",
                                "Explain CT scan and forensic investigation",
                                "Discuss themes (history, science, mystery)",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Discovering Tut - Summary",
                                        "content": "By A.R. Williams. King Tut (Tutankhamun) was the last heir of a powerful Egyptian dynasty, died as a teenager. His tomb was discovered in 1922 by Howard Carter. In 2005, his mummy was CT-scanned to determine cause of death and age. The scan revealed no evidence of foul play. His life and death remain subjects of fascination, linking ancient history with modern forensic science.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Themes",
                                        "content": "Intersection of history and science, mystery of Tut's death, technological advances in archaeology, legacy of ancient Egypt.",
                                    },
                                ],
                            },
                        },
                    ],
                },
                {
                    "code": "CH_4",
                    "name": "Hornbill Poetry",
                    "topics": [
                        {
                            "code": "T_4_1",
                            "name": "A Photograph",
                            "periods": 8,
                            "learning_objectives": [
                                "Summarise the poem",
                                "Analyse themes (memory, loss, time)",
                                "Explain poetic devices",
                                "Answer extract-based questions",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "A Photograph - Summary",
                                        "content": "By Shirley Toulson. The poet looks at an old photograph of her mother as a young girl with cousins at a beach. Her mother laughed at the memory. Years later, her mother passed away. The photograph now brings silence - the poet cannot share her grief. The poem captures how time changes everything and how memory preserves what is lost.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Themes and Devices",
                                        "content": "Themes: passage of time, mortality, memory, loss, silence. Devices: imagery (photograph, sea), metaphor ('terribly transient feet'), contrast (past laughter vs present silence), alliteration.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_4_2",
                            "name": "The Laburnum Top",
                            "periods": 8,
                            "learning_objectives": [
                                "Summarise the poem",
                                "Analyse imagery and symbolism",
                                "Explain transformation of the tree",
                                "Answer theme-based questions",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "The Laburnum Top - Summary",
                                        "content": "By Ted Hughes. A laburnum tree stands silent and still on a September afternoon. A goldfinch arrives suddenly, chirping, enters the thick foliage, feeds her young, and flies away. The tree returns to silence. The bird's brief visit brings life to the tree momentarily.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Themes and Devices",
                                        "content": "Themes: transience of life, relationship between bird and tree, stillness vs movement, camouflage. Devices: imagery (yellow leaves, goldfinch), simile (sleek as a lizard), onomatopoeia (chirruping, trillings), symbolism.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_4_3",
                            "name": "The Voice of the Rain",
                            "periods": 8,
                            "learning_objectives": [
                                "Summarise the poem",
                                "Understand the rain's speech (personification)",
                                "Explain scientific basis of rain cycle",
                                "Discuss themes (nature, poetry, life)",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "The Voice of the Rain - Summary",
                                        "content": "By Walt Whitman. The poet asks the rain 'who are you?' The rain answers: it rises as invisible vapour from sea/land, forms clouds, falls back to earth to wash drought, dust, and cleanse. It gives life to plants, returns to origin. The poem compares rain to a song that returns to its source after fulfilling its purpose.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Themes and Devices",
                                        "content": "Themes: cyclical nature of life, nature's selfless service, poetry and rain parallel, eternity. Devices: personification (rain speaks), metaphor (rain as poem/song), imagery (vapour, clouds, drought).",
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
            "name": "Literature - Snapshots",
            "chapters": [
                {
                    "code": "CH_5",
                    "name": "Snapshots Prose",
                    "topics": [
                        {
                            "code": "T_5_1",
                            "name": "The Summer of the Beautiful White Horse",
                            "periods": 10,
                            "learning_objectives": [
                                "Summarise the story",
                                "Analyse characters (Aram, Mourad, Uncle Khosrove)",
                                "Discuss themes (honesty, poverty, pride, trust)",
                                "Answer extract and long-answer questions",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "The Summer of the Beautiful White Horse - Summary",
                                        "content": "By William Saroyan. Aram (9-year-old Armenian boy) is amazed when his cousin Mourad arrives on a beautiful white horse. Their tribe is poor but known for honesty. Mourad has been riding the horse secretly for weeks. Aram wants to ride too. They learn the horse belongs to John Byro, an Assyrian farmer. Mourad returns it after two weeks. Byro notices the horse is better-trained but doesn't accuse them, trusting their family's honesty. The story celebrates innocence, trust, and honour despite poverty.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Themes",
                                        "content": "Honesty and integrity, poverty with dignity, childhood innocence, trust between communities, the joy of horse riding.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_5_2",
                            "name": "The Address",
                            "periods": 10,
                            "learning_objectives": [
                                "Summarise the story",
                                "Analyse themes (war, memory, loss, belonging)",
                                "Discuss narrator's emotional journey",
                                "Answer character-based questions",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "The Address - Summary",
                                        "content": "By Marga Minco. After war, the narrator returns to her city and visits Mrs. Dorling at address 46 Marconi Street, where her mother had left valuables during wartime. Mrs. Dorling refuses to recognise her and wears her mother's green knitted cardigan. The narrator sees her family's possessions used by strangers. She realises the past cannot be reclaimed, leaves without claiming anything, and decides to forget the address.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Themes",
                                        "content": "Impact of war on civilians, loss of possessions and home, memory vs reality, difficulty of moving on, estrangement caused by war.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_5_3",
                            "name": "Ranga's Marriage",
                            "periods": 10,
                            "learning_objectives": [
                                "Summarise the story",
                                "Analyse themes (tradition vs modernity, arranged marriage)",
                                "Understand village setting and narrator's style",
                                "Answer character and plot-based questions",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Ranga's Marriage - Summary",
                                        "content": "By Masti Venkatesha Iyengar. Ranga, educated in Bangalore, returns to his village Hosahalli. The narrator (villager) plans to arrange his marriage. Ranga says he will marry a mature girl he admires, not an early marriage. The narrator arranges a meeting with Ratna through the astrologer Shastri. Ranga falls for Ratna and marries her. Years later, he has a son named Shyama after the narrator. The story humorously portrays arranged marriage and village life.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Themes",
                                        "content": "Tradition vs modernity, arranged marriage, influence of English education, village community, narrator's affectionate storytelling.",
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

ENGLISH_CORE_QUESTIONS = [
    # Reading Comprehension
    {
        "subject_code": "ENGLISH_CORE", "chapter_code": "CH_1", "topic_code": "T_1_1",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 2, "estimated_minutes": 5,
        "stem": "What is the main purpose of reading comprehension questions in English exams?",
        "correct_answer": {"value": "To test the student's ability to understand, interpret, and analyse an unseen passage through factual, inferential, and vocabulary-based questions.", "format": "text"},
        "explanation": "Reading comprehension assesses how well a student can grasp the meaning of an unfamiliar text.",
    },
    {
        "subject_code": "ENGLISH_CORE", "chapter_code": "CH_1", "topic_code": "T_1_2",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 3, "estimated_minutes": 8,
        "stem": "What are the key components of note-making format?",
        "correct_answer": {"value": "Title, main headings (numbered), sub-headings (lettered), indented points, key to abbreviations, and summary (80-100 words).", "format": "text"},
        "explanation": "Note-making follows a hierarchical structure with abbreviations and a summary.",
    },
    # Creative Writing Skills
    {
        "subject_code": "ENGLISH_CORE", "chapter_code": "CH_2", "topic_code": "T_2_1",
        "type": "LONG_ANSWER", "difficulty": "BASIC", "marks": 5, "estimated_minutes": 10,
        "stem": "Draft a notice for your school's annual sports day to be held on 15th November 2026.",
        "correct_answer": {"value": "Format: School name, NOTICE, Date, Heading 'Annual Sports Day', Body: event details (date, time, venue, participation), Signature. Word limit 40-50 words.", "format": "text"},
        "explanation": "A notice informs students about an event with essential details in a standard format.",
    },
    {
        "subject_code": "ENGLISH_CORE", "chapter_code": "CH_2", "topic_code": "T_2_3",
        "type": "LONG_ANSWER", "difficulty": "BASIC", "marks": 5, "estimated_minutes": 15,
        "stem": "Write a letter to the editor about the problem of increasing plastic waste in your city.",
        "correct_answer": {"value": "Formal letter format: Sender's address, date, receiver's address, subject, salutation, body (3-4 paragraphs describing problem, effects, suggestions, request), complimentary close, signature.", "format": "text"},
        "explanation": "Letter to editor follows formal letter format with clear subject line and structured body.",
    },
    # Literature - Hornbill Prose
    {
        "subject_code": "ENGLISH_CORE", "chapter_code": "CH_3", "topic_code": "T_3_1",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 2, "estimated_minutes": 5,
        "stem": "Who is the narrator in 'The Portrait of a Lady'?",
        "correct_answer": {"value": "The narrator is Khushwant Singh (the author himself).", "format": "text"},
        "explanation": "The story is autobiographical, narrated by Khushwant Singh about his grandmother.",
    },
    {
        "subject_code": "ENGLISH_CORE", "chapter_code": "CH_3", "topic_code": "T_3_2",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 3, "estimated_minutes": 6,
        "stem": "Why does Jonathan say 'we're not afraid to die if we can all be together'?",
        "correct_answer": {"value": "During the storm, when the boat was badly damaged, Jonathan said this to reassure his parents that family togetherness matters more than fear of death.", "format": "text"},
        "explanation": "Jonathan's words show courage, optimism, and the strength of family bonds in crisis.",
    },
    {
        "subject_code": "ENGLISH_CORE", "chapter_code": "CH_3", "topic_code": "T_3_3",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 2, "estimated_minutes": 5,
        "stem": "Why was King Tut's body CT-scanned?",
        "correct_answer": {"value": "To determine the cause of death, age at death, and check for any evidence of foul play using modern forensic technology.", "format": "text"},
        "explanation": "CT scan was done in 2005 to solve the mystery of Tut's death.",
    },
    # Literature - Hornbill Poetry
    {
        "subject_code": "ENGLISH_CORE", "chapter_code": "CH_4", "topic_code": "T_4_1",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 2, "estimated_minutes": 5,
        "stem": "What does the photograph in Shirley Toulson's poem show?",
        "correct_answer": {"value": "The photograph shows the poet's mother as a young girl with her cousins at a beach, holding hands and smiling.", "format": "text"},
        "explanation": "The photograph captures a moment from the poet's mother's childhood.",
    },
    {
        "subject_code": "ENGLISH_CORE", "chapter_code": "CH_4", "topic_code": "T_4_3",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 3, "estimated_minutes": 6,
        "stem": "How does the rain describe itself in Walt Whitman's poem?",
        "correct_answer": {"value": "The rain calls itself the 'poem of earth', rising as vapour from land and sea, forming clouds, and falling back to wash and quench the earth in a cycle.", "format": "text"},
        "explanation": "The rain personifies itself and describes its eternal cycle of giving life to the earth.",
    },
    # Literature - Snapshots Prose
    {
        "subject_code": "ENGLISH_CORE", "chapter_code": "CH_5", "topic_code": "T_5_1",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 3, "estimated_minutes": 6,
        "stem": "What does 'The Summer of the Beautiful White Horse' reveal about the Garoghlanian tribe?",
        "correct_answer": {"value": "The tribe is poor but famous for honesty. Despite being poor, they would never steal or take unfair advantage of anyone.", "format": "text"},
        "explanation": "Honesty and integrity are defining traits of the Garoghlanian tribe despite their poverty.",
    },
    {
        "subject_code": "ENGLISH_CORE", "chapter_code": "CH_5", "topic_code": "T_5_2",
        "type": "SHORT_ANSWER", "difficulty": "BASIC", "marks": 3, "estimated_minutes": 6,
        "stem": "Why does the narrator decide not to claim her belongings from Mrs. Dorling?",
        "correct_answer": {"value": "Seeing her mother's possessions used by strangers in a strange house makes her realise that the past cannot be reclaimed; she decides to let go and move on.", "format": "text"},
        "explanation": "The narrator realises that physical objects do not restore lost connections and decides to forget the address.",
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
                        {
                            "code": "T_1_1",
                            "name": "Basic Computer Organisation",
                            "periods": 10,
                            "learning_objectives": [
                                "Explain basic organisation of a computer (input, CPU, output, memory)",
                                "Describe components of CPU (ALU, CU, registers)",
                                "Distinguish between primary and secondary memory",
                                "Explain boot process",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Basic Computer Organisation",
                                        "content": "A computer takes input, processes it, produces output, and stores data. The fundamental units are: Input Unit, CPU (Central Processing Unit), Output Unit, and Memory Unit. Data flows: Input → CPU → Output, with storage at various stages.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Input Unit",
                                        "content": "Accepts data and instructions from the user and converts them into a form the computer can understand. Examples: keyboard, mouse, scanner, microphone, joystick, barcode reader.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "CPU - Central Processing Unit",
                                        "content": "The brain of the computer. Consists of: ALU (Arithmetic Logic Unit) performs arithmetic and logical operations; CU (Control Unit) coordinates activities and sends control signals; Registers are small, fast storage locations inside CPU for temporary data.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Output Unit",
                                        "content": "Converts processed results from binary into human-readable form and presents them to the user. Examples: monitor, printer, speaker, projector.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Memory Unit",
                                        "content": "Primary memory (RAM, ROM): directly accessible by CPU, volatile (RAM) or non-volatile (ROM), fast but limited capacity. Secondary memory (hard disk, SSD, USB, optical): permanent storage, larger capacity, slower than primary.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Primary vs Secondary Memory",
                                        "table": {
                                            "headers": ["Aspect", "Primary Memory", "Secondary Memory"],
                                            "rows": [
                                                ["Speed", "Very fast", "Slower"],
                                                ["Capacity", "Limited (GBs)", "Large (TBs)"],
                                                ["Volatility", "RAM volatile, ROM non-volatile", "Non-volatile"],
                                                ["CPU access", "Direct", "Indirect via I/O"],
                                                ["Examples", "RAM, ROM, Cache", "Hard disk, SSD, DVD, USB"],
                                            ],
                                        },
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Boot Process",
                                        "content": "When computer is switched on, BIOS/UEFI performs POST (Power-On Self-Test), loads the operating system from secondary storage into RAM, and transfers control to the OS. This process is called booting.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_1_2",
                            "name": "Types of Software",
                            "periods": 8,
                            "learning_objectives": [
                                "Distinguish between system software and application software",
                                "Explain operating system functions",
                                "Identify types of application software",
                                "Understand utility software",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "System Software",
                                        "content": "System software manages computer hardware and provides platform for running application software. Examples: operating systems (Windows, Linux, macOS, Android), device drivers, language processors (compiler, interpreter, assembler).",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Operating System Functions",
                                        "content": "Process management, memory management, file management, device management, security, user interface (GUI/CLI), error detection and handling.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Application Software",
                                        "content": "Designed for specific user tasks. Examples: word processors (MS Word), spreadsheets (Excel), presentation software (PowerPoint), database management (MySQL), web browsers, media players.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Utility Software",
                                        "content": "Performs maintenance tasks. Examples: antivirus, file compression tools, disk defragmenter, backup software, file manager.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "System vs Application Software",
                                        "table": {
                                            "headers": ["Aspect", "System Software", "Application Software"],
                                            "rows": [
                                                ["Purpose", "Manage hardware, run applications", "Perform specific user tasks"],
                                                ["Examples", "OS, compilers, drivers", "Word processor, browser, games"],
                                                ["Execution", "Runs in background", "Runs when user needs"],
                                                ["Language", "Low-level/assembly", "High-level languages"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                    ],
                },
                {
                    "code": "CH_2",
                    "name": "Data Representation",
                    "topics": [
                        {
                            "code": "T_2_1",
                            "name": "Number Systems",
                            "periods": 10,
                            "learning_objectives": [
                                "Explain number systems: decimal, binary, octal, hexadecimal",
                                "Convert between number systems",
                                "Perform binary arithmetic (addition, subtraction)",
                                "Understand 1's and 2's complement",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Number Systems",
                                        "content": "Decimal (base 10): digits 0-9. Binary (base 2): digits 0,1. Octal (base 8): digits 0-7. Hexadecimal (base 16): digits 0-9, A-F (A=10 to F=15). Computers use binary internally.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Conversions",
                                        "content": "Decimal to binary: divide by 2 repeatedly, write remainders in reverse. Binary to decimal: multiply each bit by 2^position and sum. Decimal to hex/octal: divide by 16/8 repeatedly. Binary to hex: group 4 bits; binary to octal: group 3 bits.",
                                    },
                                    {
                                        "type": "WORKED_EXAMPLE",
                                        "title": "Decimal to Binary",
                                        "content": "Convert 13 to binary: 13÷2=6 rem 1, 6÷2=3 rem 0, 3÷2=1 rem 1, 1÷2=0 rem 1. Reading remainders bottom-up: 1101.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Binary Arithmetic",
                                        "content": "Binary addition: 0+0=0, 0+1=1, 1+0=1, 1+1=10 (0 carry 1). Binary subtraction: 0-0=0, 1-0=1, 1-1=0, 0-1=1 (borrow 1).",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "1's and 2's Complement",
                                        "content": "1's complement: flip all bits (0→1, 1→0). 2's complement: 1's complement + 1. Used for representing negative numbers and subtraction in binary.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_2_2",
                            "name": "Encoding Schemes",
                            "periods": 8,
                            "learning_objectives": [
                                "Explain ASCII, ISCII, Unicode encoding",
                                "Understand how characters are represented in computers",
                                "Compare encoding schemes",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Character Encoding",
                                        "content": "Computers store characters as numbers. Encoding schemes map characters to unique numeric codes so text can be stored, transmitted, and displayed consistently across systems.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "ASCII",
                                        "content": "American Standard Code for Information Interchange. 7-bit code representing 128 characters (English letters, digits, punctuation, control characters). Example: 'A' = 65, 'a' = 97.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "ISCII",
                                        "content": "Indian Script Code for Information Interchange. 8-bit code for Indian languages (Devanagari, Bengali, Tamil, etc.) along with English.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Unicode",
                                        "content": "Universal encoding standard supporting characters from all world languages. Uses 16-bit or more. UTF-8, UTF-16, UTF-32 are common formats. Supports over 140,000 characters.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Encoding Comparison",
                                        "table": {
                                            "headers": ["Encoding", "Bits", "Characters Supported", "Usage"],
                                            "rows": [
                                                ["ASCII", "7", "128 (English)", "Legacy systems"],
                                                ["ISCII", "8", "Indian scripts + English", "Indian computing"],
                                                ["Unicode", "16+", "All world languages", "Modern web, software"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                    ],
                },
                {
                    "code": "CH_3",
                    "name": "Boolean Algebra",
                    "topics": [
                        {
                            "code": "T_3_1",
                            "name": "Logic Gates",
                            "periods": 10,
                            "learning_objectives": [
                                "Explain basic logic gates (AND, OR, NOT, NAND, NOR, XOR, XNOR)",
                                "Draw truth tables for each gate",
                                "Identify gate symbols",
                                "Understand universal gates (NAND, NOR)",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Logic Gates",
                                        "content": "Logic gates are electronic circuits that perform logical operations on one or more binary inputs to produce one binary output. They are the building blocks of digital circuits.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Basic Gates",
                                        "content": "AND gate: output is 1 only if all inputs are 1. OR gate: output is 1 if any input is 1. NOT gate: output is inverse of input (single input).",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Universal Gates",
                                        "content": "NAND (NOT-AND) and NOR (NOT-OR) are universal gates - any logic function can be implemented using only NAND gates or only NOR gates.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "XOR and XNOR",
                                        "content": "XOR (exclusive OR): output is 1 if inputs are different. XNOR (exclusive NOR): output is 1 if inputs are same.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Truth Tables",
                                        "table": {
                                            "headers": ["Gate", "A", "B", "Output"],
                                            "rows": [
                                                ["AND", "0", "0", "0"],
                                                ["AND", "0", "1", "0"],
                                                ["AND", "1", "0", "0"],
                                                ["AND", "1", "1", "1"],
                                                ["OR", "0", "0", "0"],
                                                ["OR", "0", "1", "1"],
                                                ["OR", "1", "0", "1"],
                                                ["OR", "1", "1", "1"],
                                                ["NOT", "0", "-", "1"],
                                                ["NOT", "1", "-", "0"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_3_2",
                            "name": "Boolean Expressions",
                            "periods": 8,
                            "learning_objectives": [
                                "Write Boolean expressions from logic circuits",
                                "Simplify expressions using Boolean laws",
                                "Use Karnaugh maps for simplification",
                                "Understand De Morgan's theorems",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Boolean Algebra",
                                        "content": "Boolean algebra deals with binary variables (0,1) and logical operations (AND, OR, NOT). It is used to simplify and analyse digital circuits.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Boolean Laws",
                                        "content": "Identity: A+0=A, A·1=A. Null: A+1=1, A·0=0. Idempotent: A+A=A, A·A=A. Complement: A+A'=1, A·A'=0. Commutative: A+B=B+A, A·B=B·A. Associative: (A+B)+C=A+(B+C). Distributive: A·(B+C)=A·B+A·C.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "De Morgan's Theorems",
                                        "content": "(A+B)' = A'·B' and (A·B)' = A'+B'. The complement of a sum equals product of complements; complement of product equals sum of complements.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Karnaugh Map (K-map)",
                                        "content": "A graphical method for simplifying Boolean expressions. Adjacent cells differ by only one variable. Groups of 2, 4, 8 cells are formed to eliminate variables.",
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
            "name": "Computational Thinking and Programming",
            "chapters": [
                {
                    "code": "CH_4",
                    "name": "Introduction to Python",
                    "topics": [
                        {
                            "code": "T_4_1",
                            "name": "Python Basics",
                            "periods": 12,
                            "learning_objectives": [
                                "Write and execute basic Python programs",
                                "Use input(), print(), comments",
                                "Understand variables and data types",
                                "Use operators and expressions",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Python Basics",
                                        "content": "Python is a high-level, interpreted programming language known for simple, readable syntax. Programs are saved with .py extension and executed using the Python interpreter.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Input and Output",
                                        "content": "print() displays output on screen. input() accepts user input as string. Comments start with #. Indentation defines code blocks in Python.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Variables and Data Types",
                                        "content": "Variables store data values. Python is dynamically typed. Common types: int (integers), float (decimal numbers), str (text), bool (True/False). Type conversion: int(), float(), str().",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Operators",
                                        "content": "Arithmetic: +, -, *, /, //, %, **. Comparison: ==, !=, >, <, >=, <=. Logical: and, or, not. Assignment: =, +=, -=, etc.",
                                    },
                                    {
                                        "type": "WORKED_EXAMPLE",
                                        "title": "Python Program Example",
                                        "content": "# Program to add two numbers\na = int(input('Enter first number: '))\nb = int(input('Enter second number: '))\nprint('Sum:', a + b)",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_4_2",
                            "name": "Data Types",
                            "periods": 10,
                            "learning_objectives": [
                                "Use lists, tuples, dictionaries, sets",
                                "Perform operations on built-in data types",
                                "Understand mutability vs immutability",
                                "Use strings and string methods",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Lists",
                                        "content": "Ordered, mutable collections. Created with []. Methods: append(), insert(), remove(), pop(), sort(), reverse(). Example: [1, 2, 3].",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Tuples",
                                        "content": "Ordered, immutable collections. Created with (). Cannot be modified after creation. Example: (1, 2, 3).",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Dictionaries",
                                        "content": "Key-value pairs, mutable. Created with {}. Accessed by key. Methods: keys(), values(), items(), get(). Example: {'name': 'Alice', 'age': 20}.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Sets",
                                        "content": "Unordered collections of unique elements. Created with {}. Methods: add(), remove(), union(), intersection(). Example: {1, 2, 3}.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Strings",
                                        "content": "Immutable sequences of characters. Created with '' or \"\". Methods: upper(), lower(), strip(), split(), replace(), find(), len(). Indexing starts at 0.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Mutable vs Immutable",
                                        "table": {
                                            "headers": ["Mutable", "Immutable"],
                                            "rows": [
                                                ["List, Dictionary, Set", "String, Tuple, int, float, bool"],
                                                ["Can be changed after creation", "Cannot be changed after creation"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_4_3",
                            "name": "Operators",
                            "periods": 8,
                            "learning_objectives": [
                                "Use arithmetic, comparison, logical, assignment operators",
                                "Understand operator precedence",
                                "Use membership and identity operators",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Python Operators",
                                        "content": "Arithmetic operators perform mathematical operations. Comparison operators compare values and return bool. Logical operators combine conditions. Assignment operators assign values. Membership operators (in, not in) test sequence membership. Identity operators (is, is not) compare object identity.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Operator Precedence",
                                        "content": "Parentheses () first, then exponentiation **, then unary +/-, then * / // %, then + -, then comparisons, then not, then and, then or, then assignment.",
                                    },
                                    {
                                        "type": "WORKED_EXAMPLE",
                                        "title": "Operator Example",
                                        "content": "a = 10, b = 3\na + b = 13, a - b = 7, a * b = 30, a / b = 3.333, a // b = 3, a % b = 1, a ** b = 1000",
                                    },
                                ],
                            },
                        },
                    ],
                },
                {
                    "code": "CH_5",
                    "name": "Control Flow",
                    "topics": [
                        {
                            "code": "T_5_1",
                            "name": "Conditional Statements",
                            "periods": 10,
                            "learning_objectives": [
                                "Use if, if-else, if-elif-else statements",
                                "Use nested if statements",
                                "Write programs with conditional logic",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Conditional Statements",
                                        "content": "if statement executes a block if condition is True. if-else provides alternative block. if-elif-else checks multiple conditions in order. Nested if places if inside another if.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Syntax",
                                        "content": "if condition:\n    block\nif condition:\n    block1\nelse:\n    block2\nif condition1:\n    block1\nelif condition2:\n    block2\nelse:\n    block3",
                                    },
                                    {
                                        "type": "WORKED_EXAMPLE",
                                        "title": "Grade Calculator",
                                        "content": "score = int(input('Enter score: '))\nif score >= 90:\n    print('A')\nelif score >= 80:\n    print('B')\nelif score >= 70:\n    print('C')\nelse:\n    print('D')",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_5_2",
                            "name": "Loops",
                            "periods": 12,
                            "learning_objectives": [
                                "Use for loops to iterate over sequences",
                                "Use while loops for conditional repetition",
                                "Use break, continue, pass statements",
                                "Use range() function",
                                "Use nested loops",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "for Loop",
                                        "content": "Iterates over a sequence (list, tuple, string, range). Syntax: for item in sequence: block. range(start, stop, step) generates number sequences.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "while Loop",
                                        "content": "Repeats while condition is True. Syntax: while condition: block. Must ensure condition becomes False to avoid infinite loop.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Loop Control Statements",
                                        "content": "break: exits the loop immediately. continue: skips to next iteration. pass: does nothing (placeholder).",
                                    },
                                    {
                                        "type": "WORKED_EXAMPLE",
                                        "title": "Loop Examples",
                                        "content": "for i in range(1, 6): print(i)  # prints 1 2 3 4 5\ni = 1\nwhile i <= 5:\n    print(i)\n    i += 1",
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
            "name": "Data Management",
            "chapters": [
                {
                    "code": "CH_6",
                    "name": "Data Management",
                    "topics": [
                        {
                            "code": "T_6_1",
                            "name": "Database Concepts",
                            "periods": 10,
                            "learning_objectives": [
                                "Explain database, DBMS, RDBMS",
                                "Understand tables, records, fields",
                                "Explain primary key, foreign key",
                                "Understand data models (relational)",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Database and DBMS",
                                        "content": "Database is an organised collection of related data. DBMS (Database Management System) is software to create, manage, and access databases. RDBMS (Relational DBMS) stores data in tables with relationships. Examples: MySQL, PostgreSQL, SQLite.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Table, Record, Field",
                                        "content": "Table: collection of related data in rows and columns. Record (row/tuple): single entry in a table. Field (column/attribute): specific piece of information about each record.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Keys",
                                        "content": "Primary key: uniquely identifies each record in a table (cannot be null, unique). Foreign key: field in one table that refers to primary key in another table, establishing relationship.",
                                    },
                                    {
                                        "type": "TABLE",
                                        "title": "Database vs File System",
                                        "table": {
                                            "headers": ["Aspect", "File System", "Database"],
                                            "rows": [
                                                ["Data redundancy", "High", "Low (controlled)"],
                                                ["Data consistency", "Difficult", "Easy"],
                                                ["Data sharing", "Limited", "Easy"],
                                                ["Security", "Low", "High"],
                                            ],
                                        },
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_6_2",
                            "name": "SQL Basics",
                            "periods": 12,
                            "learning_objectives": [
                                "Write SQL queries: SELECT, INSERT, UPDATE, DELETE",
                                "Use WHERE, ORDER BY, GROUP BY, HAVING",
                                "Use aggregate functions (COUNT, SUM, AVG, MAX, MIN)",
                                "Create and drop tables",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "SQL Basics",
                                        "content": "SQL (Structured Query Language) is used to manage relational databases. DDL (CREATE, ALTER, DROP) defines structure. DML (SELECT, INSERT, UPDATE, DELETE) manipulates data. DQL (SELECT) queries data.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Common SQL Commands",
                                        "content": "SELECT: retrieves data. INSERT: adds records. UPDATE: modifies records. DELETE: removes records. CREATE TABLE: defines new table. DROP TABLE: removes table.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "SELECT with Clauses",
                                        "content": "WHERE filters rows. ORDER BY sorts results. GROUP BY groups rows for aggregates. HAVING filters groups. LIMIT restricts number of rows returned.",
                                    },
                                    {
                                        "type": "WORKED_EXAMPLE",
                                        "title": "SQL Examples",
                                        "content": "SELECT * FROM students WHERE marks > 80;\nINSERT INTO students (name, marks) VALUES ('Rahul', 85);\nUPDATE students SET marks = 90 WHERE name = 'Rahul';\nDELETE FROM students WHERE marks < 40;\nSELECT COUNT(*), AVG(marks) FROM students GROUP BY class;",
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
            "name": "Society, Law and Ethics",
            "chapters": [
                {
                    "code": "CH_7",
                    "name": "Society, Law and Ethics",
                    "topics": [
                        {
                            "code": "T_7_1",
                            "name": "Digital Footprints",
                            "periods": 8,
                            "learning_objectives": [
                                "Define digital footprint",
                                "Explain active vs passive digital footprints",
                                "Understand implications of digital footprints",
                                "Learn to manage digital identity",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Digital Footprint",
                                        "content": "A digital footprint is the trail of data created while using the internet - websites visited, emails sent, social media posts, online purchases, search history. It can be tracked and stored.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Active vs Passive Footprints",
                                        "content": "Active: intentionally shared (social media posts, comments, forms filled). Passive: collected without direct action (IP logs, cookies, browsing history, location data).",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Implications",
                                        "content": "Digital footprints can affect college admissions, job prospects, personal reputation, privacy. They are often permanent and difficult to erase completely.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Managing Digital Identity",
                                        "content": "Think before posting, use privacy settings, avoid sharing sensitive information, use strong passwords, enable two-factor authentication, regularly review online presence.",
                                    },
                                ],
                            },
                        },
                        {
                            "code": "T_7_2",
                            "name": "Cyber Safety",
                            "periods": 8,
                            "learning_objectives": [
                                "Identify cyber threats (malware, phishing, hacking, cyberbullying)",
                                "Practise safe online behaviour",
                                "Understand IT Act and cyber laws",
                                "Know how to report cyber crimes",
                            ],
                            "lesson_content": {
                                "blocks": [
                                    {
                                        "type": "TEXT",
                                        "title": "Cyber Threats",
                                        "content": "Malware: malicious software (virus, worm, trojan, ransomware). Phishing: fraudulent attempts to steal sensitive data. Hacking: unauthorised access to systems. Cyberbullying: online harassment. Identity theft: stealing personal information.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "Safety Practices",
                                        "content": "Use strong, unique passwords. Don't click suspicious links or attachments. Keep software updated. Use antivirus. Don't share personal information with strangers. Secure Wi-Fi networks. Log out of accounts.",
                                    },
                                    {
                                        "type": "TEXT",
                                        "title": "IT Act and Reporting",
                                        "content": "India's Information Technology Act, 2000 addresses cyber crimes. Report cyber crimes to local police cyber cell or National Cyber Crime Reporting Portal (cybercrime.gov.in).",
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

COMPUTER_SCIENCE_QUESTIONS = [
    # Chapter 1 - Computer Organisation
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
        "subject_code": "COMPUTER_SCIENCE", "chapter_code": "CH_1", "topic_code": "T_1_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Which part of CPU performs arithmetic and logical operations?",
        "options": [
            {"id": "a", "text": "Control Unit", "is_correct": False},
            {"id": "b", "text": "ALU", "is_correct": True},
            {"id": "c", "text": "Registers", "is_correct": False},
            {"id": "d", "text": "Cache", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "ALU (Arithmetic Logic Unit) performs all arithmetic and logical operations in the CPU.",
    },
    {
        "subject_code": "COMPUTER_SCIENCE", "chapter_code": "CH_1", "topic_code": "T_1_2",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Which of the following is system software?",
        "options": [
            {"id": "a", "text": "MS Word", "is_correct": False},
            {"id": "b", "text": "Linux", "is_correct": True},
            {"id": "c", "text": "Chrome", "is_correct": False},
            {"id": "d", "text": "Photoshop", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "Linux is an operating system, which is system software. Others are application software.",
    },
    # Chapter 2 - Data Representation
    {
        "subject_code": "COMPUTER_SCIENCE", "chapter_code": "CH_2", "topic_code": "T_2_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "The binary equivalent of decimal 10 is:",
        "options": [
            {"id": "a", "text": "1010", "is_correct": True},
            {"id": "b", "text": "1001", "is_correct": False},
            {"id": "c", "text": "1100", "is_correct": False},
            {"id": "d", "text": "0101", "is_correct": False},
        ],
        "correct_answer": {"value": "a", "format": "text"},
        "explanation": "10 = 8 + 2 = 1×2³ + 0×2² + 1×2¹ + 0×2⁰ = 1010 in binary.",
    },
    {
        "subject_code": "COMPUTER_SCIENCE", "chapter_code": "CH_2", "topic_code": "T_2_1",
        "type": "NUMERICAL", "difficulty": "BASIC", "marks": 2, "estimated_minutes": 4,
        "stem": "Convert decimal 25 to binary.",
        "correct_answer": {"value": "25 ÷ 2 = 12 rem 1, 12 ÷ 2 = 6 rem 0, 6 ÷ 2 = 3 rem 0, 3 ÷ 2 = 1 rem 1, 1 ÷ 2 = 0 rem 1. Reading bottom-up: 11001.", "format": "text"},
        "explanation": "Repeated division by 2, reading remainders in reverse order.",
    },
    {
        "subject_code": "COMPUTER_SCIENCE", "chapter_code": "CH_2", "topic_code": "T_2_2",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Unicode supports characters from:",
        "options": [
            {"id": "a", "text": "Only English", "is_correct": False},
            {"id": "b", "text": "All world languages", "is_correct": True},
            {"id": "c", "text": "Only Indian languages", "is_correct": False},
            {"id": "d", "text": "Only European languages", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "Unicode is a universal character encoding standard supporting all world languages.",
    },
    # Chapter 3 - Boolean Algebra
    {
        "subject_code": "COMPUTER_SCIENCE", "chapter_code": "CH_3", "topic_code": "T_3_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Which gate is known as a universal gate?",
        "options": [
            {"id": "a", "text": "AND", "is_correct": False},
            {"id": "b", "text": "OR", "is_correct": False},
            {"id": "c", "text": "NAND", "is_correct": True},
            {"id": "d", "text": "XOR", "is_correct": False},
        ],
        "correct_answer": {"value": "c", "format": "text"},
        "explanation": "NAND and NOR are universal gates - any logic function can be built using only them.",
    },
    {
        "subject_code": "COMPUTER_SCIENCE", "chapter_code": "CH_3", "topic_code": "T_3_1",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "The output of XOR gate is 1 when:",
        "options": [
            {"id": "a", "text": "Both inputs are same", "is_correct": False},
            {"id": "b", "text": "Inputs are different", "is_correct": True},
            {"id": "c", "text": "Both inputs are 0", "is_correct": False},
            {"id": "d", "text": "Both inputs are 1", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "XOR (exclusive OR) outputs 1 only when inputs differ.",
    },
    # Chapter 4 - Python
    {
        "subject_code": "COMPUTER_SCIENCE", "chapter_code": "CH_4", "topic_code": "T_4_1",
        "type": "CODE_WRITE", "difficulty": "BASIC", "marks": 3, "estimated_minutes": 10,
        "stem": "Write a Python program to accept two numbers from user and print their sum.",
        "correct_answer": {"value": "a = int(input('Enter first number: '))\nb = int(input('Enter second number: '))\nprint('Sum:', a + b)", "format": "code"},
        "explanation": "Use input() to accept values, convert to int, add, and print result.",
    },
    {
        "subject_code": "COMPUTER_SCIENCE", "chapter_code": "CH_4", "topic_code": "T_4_2",
        "type": "MCQ", "difficulty": "BASIC", "marks": 1, "estimated_minutes": 1,
        "stem": "Which of the following is immutable in Python?",
        "options": [
            {"id": "a", "text": "List", "is_correct": False},
            {"id": "b", "text": "Dictionary", "is_correct": False},
            {"id": "c", "text": "Tuple", "is_correct": True},
            {"id": "d", "text": "Set", "is_correct": False},
        ],
        "correct_answer": {"value": "c", "format": "text"},
        "explanation": "Tuples cannot be modified after creation; lists, dictionaries, and sets are mutable.",
    },
    {
        "subject_code": "COMPUTER_SCIENCE", "chapter_code": "CH_4", "topic_code": "T_5_1",
        "type": "CODE_OUTPUT", "difficulty": "BASIC", "marks": 2, "estimated_minutes": 5,
        "stem": "What is the output? x = 10\nif x > 5:\n    print('Greater')\nelse:\n    print('Smaller')",
        "correct_answer": {"value": "Greater", "format": "code"},
        "explanation": "10 > 5 is True, so 'Greater' is printed.",
    },
    {
        "subject_code": "COMPUTER_SCIENCE", "chapter_code": "CH_4", "topic_code": "T_5_2",
        "type": "CODE_OUTPUT", "difficulty": "BASIC", "marks": 2, "estimated_minutes": 5,
        "stem": "What is the output? for i in range(3):\n    print(i)",
        "correct_answer": {"value": "0\n1\n2", "format": "code"},
        "explanation": "range(3) generates 0, 1, 2 - three numbers starting from 0 up to (but not including) 3.",
    },
    # Chapter 6 - Data Management
    {
        "subject_code": "COMPUTER_SCIENCE", "chapter_code": "CH_6", "topic_code": "T_6_2",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Which SQL command is used to retrieve data from a table?",
        "options": [
            {"id": "a", "text": "INSERT", "is_correct": False},
            {"id": "b", "text": "SELECT", "is_correct": True},
            {"id": "c", "text": "UPDATE", "is_correct": False},
            {"id": "d", "text": "DELETE", "is_correct": False},
        ],
        "correct_answer": {"value": "b", "format": "text"},
        "explanation": "SELECT is used to query and retrieve data from database tables.",
    },
    # Chapter 7 - Society, Law and Ethics
    {
        "subject_code": "COMPUTER_SCIENCE", "chapter_code": "CH_7", "topic_code": "T_7_2",
        "type": "MCQ", "difficulty": "FOUNDATIONAL", "marks": 1, "estimated_minutes": 1,
        "stem": "Which of the following is a cyber threat?",
        "options": [
            {"id": "a", "text": "Phishing", "is_correct": True},
            {"id": "b", "text": "Antivirus", "is_correct": False},
            {"id": "c", "text": "Firewall", "is_correct": False},
            {"id": "d", "text": "Encryption", "is_correct": False},
        ],
        "correct_answer": {"value": "a", "format": "text"},
        "explanation": "Phishing is a fraudulent attempt to obtain sensitive information by disguising as trustworthy.",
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
