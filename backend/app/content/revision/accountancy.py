"""CBSE Class 11 Accountancy — one revision sheet per module."""

from ._build import F, P, sheet

COURSE_SLUG = "cbse-class-11-accountancy"

SHEETS = [
    sheet(
        "introduction-to-accounting",
        "Introduction to Accounting — Revision Sheet",
        "Meaning, users, basic terms and the accounting equation.",
        [
            ("Key terms", [
                P("Book-keeping: recording business transactions in a systematic way. Accounting: recording, classifying, summarising, interpreting and communicating results."),
                P("Objectives: keep systematic records, find profit or loss, show financial position, aid decisions, check errors and fraud."),
                P("Internal users: owners, management. External users: investors, banks, creditors, government, tax authorities, researchers."),
                P("Qualitative features: reliability, relevance, understandability, comparability."),
                P("Advantages: replaces memory, gives evidence in court, aids tax and loan decisions. Limitations: ignores qualitative facts, uses historical cost, affected by personal judgement."),
            ]),
            ("Basic accounting terms", [
                P("Asset = what the business owns (cash, stock, machinery, debtors). Liability = what it owes (creditors, bank loan). Capital = owner's claim in the business."),
                P("Drawings: cash or goods taken by the owner for personal use. Revenue: income from sale of goods or services. Expense: cost used up to earn revenue."),
                P("Stock: goods left unsold at year end. Debtor: customer who owes money to the firm. Creditor: supplier the firm owes money to."),
                P("Bad debt: amount a debtor fails to pay. Expenditure: spending to buy assets or pay expenses."),
            ]),
            ("The accounting equation", [
                F("Assets = Liabilities + Capital\n\nCapital = Assets − Liabilities"),
                F("Expanded equation:\nAssets = Liabilities + Capital + Revenue − Expenses − Drawings"),
                P("Every transaction changes at least two items and the equation always stays in balance."),
                P("Example: start business with cash ₹1,00,000 → Cash +₹1,00,000, Capital +₹1,00,000."),
                P("Example: bought goods on credit ₹10,000 → Stock +₹10,000, Creditors +₹10,000."),
            ]),
        ],
        ["accounting-equation", "basic-terms"],
    ),
    sheet(
        "theory-base-of-accounting",
        "Theory Base of Accounting — Revision Sheet",
        "Accounting concepts, bases and GST.",
        [
            ("Accounting concepts (GAAP)", [
                P("Business entity: business is separate from the owner."),
                P("Money measurement: only money-value transactions are recorded."),
                P("Going concern: business will continue for the foreseeable future."),
                P("Accounting period: life is split into fixed periods (usually one year)."),
                P("Cost concept: assets are recorded at purchase cost."),
                P("Dual aspect: every transaction has a debit and a credit of equal amount."),
                P("Revenue recognition: revenue is recorded when earned, not when cash is received."),
                P("Matching: expenses of a period are matched with revenue of the same period."),
                P("Full disclosure, consistency, conservatism (prudence, do not overstate profit), materiality, objectivity and timeliness."),
                P("GST: one indirect tax on goods and services. Intra-state → CGST + SGST; inter-state → IGST."),
            ]),
            ("Bases and systems of accounting", [
                F("Accrual basis:  Profit = Revenue earned − Expenses incurred\nCash basis:     Profit = Cash receipts − Cash payments"),
                P("Accrual records receivable and payable items; it is more accurate and required by the Companies Act."),
                P("Cash basis records only actual cash received and paid; it is simple but hides dues."),
                P("Double entry system: every transaction is recorded twice with equal debits and credits."),
            ]),
        ],
        ["gaap", "gst"],
    ),
    sheet(
        "recording-transactions-journal",
        "Recording of Transactions — I (Journal) — Revision Sheet",
        "Journal format, rules of debit and credit and source documents.",
        [
            ("Journal and source documents", [
                P("Journal: the book of original entry where transactions are first recorded with a narration."),
                P("Source documents: cash memo, invoice/bill, receipt, pay-in-slip, cheque, debit and credit note."),
                P("Voucher: a document prepared from a source document to record a transaction in the books."),
                P("Compound journal entry: one entry combining two or more transactions of the same date or affecting several accounts."),
                P("Opening entry: first entry of a new year for existing assets, liabilities and capital."),
            ]),
            ("Journal format", [
                F("Journal\n\nDate | Particulars                        | L.F. | Debit (₹) | Credit (₹)\n-----|--------------------------------------|------|-----------|----------\n     | On date: Account to be debited ... Dr |      |   xxxxx   |\n     |        To Account to be credited      |      |           |  xxxxx\n     | (Narration in brackets)               |      |           |"),
                P("Particulars of the debit account are written first with the suffix 'Dr', then 'To' and the credit account."),
                P("A narration follows in brackets. L.F. = ledger folio, the page of the ledger account."),
                P("Total of the debit column must equal total of the credit column."),
            ]),
            ("Rules of debit and credit", [
                F("Modern (accounting equation) rules:\nDebit:  increase in Assets, Expenses, Drawings; decrease in Liabilities, Capital, Revenue\nCredit: increase in Liabilities, Capital, Revenue; decrease in Assets, Expenses, Drawings"),
                F("Traditional rules:\nPersonal account : Debit the receiver, credit the giver\nReal account     : Debit what comes in, credit what goes out\nNominal account  : Debit expenses and losses, credit incomes and gains"),
                P("Goods withdrawn by owner: Drawings A/c Dr, To Purchases A/c (at cost)."),
                P("Cash discount is received on payment; trade discount is a deduction in the invoice price and never recorded separately."),
            ]),
        ],
        ["journal", "debit-credit"],
    ),
    sheet(
        "recording-transactions-ledger-books",
        "Recording of Transactions — II (Ledger and Books) — Revision Sheet",
        "Ledger format, posting, cash book and special purpose books.",
        [
            ("Ledger", [
                P("Ledger: the book of final entry; it holds one account per person, asset, liability, expense or income."),
                P("Posting: transferring entries from the journal to the ledger. 'By' and 'To' show credit and debit origins."),
                P("Balancing: difference between the two sides written as balance c/d (carried down) and b/d (brought down)."),
                F("Ledger account format\n\nDr.                     Account Name                          Cr.\nDate | Particulars | J.F. | Amount (₹) || Date | Particulars | J.F. | Amount (₹)\n     | To ...      |      |            ||      | By ...      |      |\n     |             |      |            ||      | Balance c/d |      |\n     |             |      |            ||      | By Balance b/d |    |"),
                P("Debit balance = asset, expense, drawings. Credit balance = liability, capital, income."),
            ]),
            ("Cash book", [
                P("Single column: cash receipts and payments only. Double column: cash and discount columns. Triple column: cash, bank and discount."),
                P("Contra entry: a transaction affecting both cash and bank columns (e.g. cash deposited into bank), marked with 'C' on both sides."),
                P("Cash book always shows a debit (or nil) balance; it can never show a credit balance."),
                P("Petty cash book: small expenses; uses the imprest system — fixed float is given to the petty cashier."),
            ]),
            ("Special purpose books", [
                P("Purchases journal: only credit purchases of goods. Sales journal: only credit sales of goods. Purchases return and sales return books record returns."),
                P("Bills receivable and bills payable books record bills drawn and accepted."),
                P("Journal proper: all other entries — opening, closing, adjusting, rectifying and transfer entries."),
                P("Trade discount is deducted in the invoice; cash discount goes into the discount columns of the cash book."),
            ]),
        ],
        ["ledger", "cash-book"],
    ),
    sheet(
        "bank-reconciliation-statement",
        "Bank Reconciliation Statement — Revision Sheet",
        "Causes of difference and the BRS formula.",
        [
            ("Meaning and causes of difference", [
                P("BRS: a statement that explains why the cash book bank balance differs from the pass book (bank statement) balance on a date."),
                P("Timing differences: cheques issued but not yet presented for payment; cheques deposited but not yet collected and credited by the bank."),
                P("Bank-side items: bank charges, interest on overdraft, bank commission debited by the bank (reduce pass book balance)."),
                P("Direct credits by bank: interest allowed, dividend or rent collected by bank on behalf of the customer (increase pass book balance)."),
                P("Direct payments by bank: insurance premium or telephone bill paid as per standing instructions."),
                P("Dishonoured cheques: a deposited cheque returned unpaid — deducted by the bank, not yet in the cash book."),
                P("Errors: wrong debits or credits, wrong totalling, or a transaction recorded twice by the customer or the bank."),
            ]),
            ("Working formula", [
                F("Balance as per cash book (debit / favourable)\n+ Cheques issued but not presented\n+ Interest / dividend collected by bank\n− Cheques deposited but not credited\n− Bank charges, commissions, direct payments by bank\n= Balance as per pass book"),
                F("Overdraft (credit balance in cash book):\nStart from overdraft as per cash book and reverse the signs:\n+ Cheques deposited but not credited\n− Cheques issued but not presented\n= Overdraft as per pass book"),
                P("Cheques issued but not presented and cheques deposited but not credited are the two most common timing differences."),
                P("An overdraft as per cash book means the bank has given more than the customer's deposit; it is a credit balance in the bank column."),
            ]),
        ],
        ["brs", "timing-differences"],
    ),
    sheet(
        "trial-balance-and-rectification",
        "Trial Balance and Rectification of Errors — Revision Sheet",
        "Trial balance format, types of errors and the suspense account.",
        [
            ("Trial balance", [
                P("Trial balance: a statement of all ledger account balances on a date to check the arithmetical accuracy of the books."),
                P("Objectives: check debit = credit, help prepare final accounts, help locate errors."),
                F("Trial Balance as at 31 March 20XX\n\nS. No. | Particulars (Account head) | L.F. | Debit (₹) | Credit (₹)\nTotal Debit = Total Credit"),
                P("Methods: totals method (sum of debit and credit columns of the ledger) and balances method (sum of debit and credit balances)."),
                P("Extract balances from the ledger: assets and expenses are debit balances; liabilities, capital and incomes are credit balances."),
            ]),
            ("Errors", [
                P("Errors of omission: a transaction is not recorded at all — trial balance still agrees."),
                P("Errors of commission: wrong amount, wrong account name of the same class, or wrong posting side."),
                P("Errors of principle: capital expenditure recorded as revenue expenditure or the reverse (e.g. machine repair debited to Machinery)."),
                P("Compensating errors: two or more errors cancel each other's effect."),
                P("Errors that do NOT affect the trial balance: omission, commission, principle, compensating errors, wrong casting of one account."),
                P("Errors that DO affect the trial balance: wrong casting of the trial balance, single-sided posting, wrong balance b/d."),
            ]),
            ("Rectification and suspense account", [
                F("Suspense Account: opened with the difference in the trial balance\nDebit-heavy trial balance → difference is placed on the credit side of suspense\nCredit-heavy trial balance → difference is placed on the debit side of suspense"),
                P("One-sided error: a single entry in the suspense account rectifies it; suspense is closed when all such errors are corrected."),
                P("Two-sided error: correct both sides — no suspense account needed."),
                P("Effect on profit: errors affecting nominal accounts change the profit; errors on real or personal accounts do not."),
            ]),
        ],
        ["trial-balance", "suspense-account"],
    ),
    sheet(
        "depreciation",
        "Depreciation — Revision Sheet",
        "Meaning, causes and methods with formulas.",
        [
            ("Meaning and causes", [
                P("Depreciation: the systematic allocation of the cost of a fixed asset over its useful life."),
                P("Causes: wear and tear, passage of time, obsolescence, depletion, accidents."),
                P("Objectives: show true profit, present a true financial position, accumulate funds for replacement."),
                P("Depreciation is a non-cash expense charged to the Profit and Loss Account."),
                P("Depletion = fall in value of natural resources; amortisation = writing off intangibles like patents."),
            ]),
            ("Methods and formulas", [
                F("Straight Line Method (SLM / fixed instalment):\nAnnual Depreciation = (Cost − Scrap Value) / Useful Life (years)\nRate (%) = (Annual Depreciation / Original Cost) × 100"),
                F("Written Down Value Method (WDV / diminishing balance):\nDepreciation = Opening Book Value × Rate / 100\nRate = [1 − (Scrap Value / Cost)^(1/n)] × 100"),
                F("For an asset bought or sold during the year:\nDepreciation = Annual Depreciation × Months used / 12"),
                P("SLM: equal charge every year; WDV: higher charge in the early years. WDV is accepted by the Income Tax Act."),
                P("Under WDV the book value never becomes zero; scrap value is not subtracted before charging depreciation."),
                P("Example: cost ₹50,000, scrap ₹5,000, life 5 years → SLM = (50,000 − 5,000) / 5 = ₹9,000 per year."),
            ]),
            ("Accounting treatment", [
                P("Method 1: charge depreciation to the asset account — Asset A/c Dr, To Depreciation A/c; then Depreciation A/c Dr, To Profit and Loss A/c."),
                P("Method 2: create a Provision for Depreciation Account — asset stays at original cost; the provision accumulates."),
                P("On sale: Bank A/c Dr (sale price), Provision for Depreciation A/c Dr, To Asset A/c (cost); the balance is profit or loss on sale."),
                P("Profit on sale = Sale price − Book value on the date of sale. Loss on sale = Book value − Sale price."),
            ]),
        ],
        ["slm", "wdv"],
    ),
    sheet(
        "provisions-and-reserves",
        "Provisions and Reserves — Revision Sheet",
        "Provision vs reserve, types of reserves and doubtful debts.",
        [
            ("Provision vs reserve", [
                P("Provision: an amount set aside for a known liability whose amount cannot be measured exactly (e.g. provision for doubtful debts, tax, repairs)."),
                P("Reserve: an appropriation of profit to strengthen the business (e.g. general reserve, dividend equalisation reserve)."),
                P("Provision is a charge on profit — created even if there is a loss. Reserve is an appropriation of profit — created only when there is profit."),
                P("Provision is shown as a deduction from the asset or as a liability. Reserve is shown on the liabilities side or deducted from the asset if it is a reserve fund investment."),
                P("Reserve cannot be used for dividend distribution to hide losses; provision is for a specific known purpose."),
            ]),
            ("Types of reserves", [
                P("Revenue reserve: created out of revenue profit — general reserve (free for any use) and specific reserve (dividend equalisation, debenture redemption)."),
                P("Capital reserve: created out of capital profit (profit on sale of fixed assets, premium on issue of shares, profit prior to incorporation); not available for dividend."),
                P("Secret reserve: hidden reserve — not disclosed in the balance sheet; created by overstating liabilities or undervaluing assets."),
                P("Reserve Fund: a reserve invested outside the business (e.g. in government securities)."),
            ]),
            ("Doubtful debts and provisions", [
                F("New Provision = (Sundry Debtors − Further Bad Debts) × Rate / 100\n\nAmount charged to P&L A/c = New Provision + Bad Debts − Old Provision"),
                P("Further bad debts are deducted from debtors first, then the provision is calculated on the reduced figure."),
                P("Provision for discount on debtors = (Good debtors × rate); good debtors = debtors − further bad debts − new provision."),
                P("Example: debtors ₹1,00,000, further bad debts ₹5,000, provision 5% → new provision = ₹4,750."),
            ]),
        ],
        ["reserves", "provision-doubtful-debts"],
    ),
    sheet(
        "financial-statements-of-sole-proprietor",
        "Financial Statements of Sole Proprietorship — I — Revision Sheet",
        "Trading account, profit and loss account, balance sheet and key formulas.",
        [
            ("Key formulas", [
                F("Net Sales = Total Sales − Sales Returns\nNet Purchases = Purchases − Purchase Returns\nCost of Goods Sold = Opening Stock + Net Purchases + Direct Expenses − Closing Stock\nGross Profit = Net Sales − Cost of Goods Sold"),
                F("Net Profit = Gross Profit + Other Incomes − Indirect Expenses\nOperating Profit = Net Profit + Non-operating Expenses − Non-operating Incomes\nClosing Capital = Opening Capital + Additional Capital + Net Profit − Drawings"),
                P("Direct expenses: wages, carriage inwards, freight, factory rent, power and fuel, octroi."),
                P("Indirect expenses: office and administrative, selling and distribution, financial expenses."),
            ]),
            ("Trading and Profit & Loss Account", [
                F("Trading Account (for the year ended ...)\nDr. Particulars                       | ₹        || Cr. Particulars                    | ₹\nOpening Stock                          |          || Sales                              |\nPurchases − Returns                    |          || Less: Returns                      |\n+ Direct expenses (wages, carriage in) |          || Closing Stock                      |\nGross Profit c/d                       |          || Gross Loss c/d (if any)            |"),
                F("Profit and Loss Account\nDr. Gross Loss b/d, Indirect Expenses | ₹  || Cr. Gross Profit b/d, Other Incomes | ₹\nNet Profit transferred to Capital A/c  |    || Net Loss transferred to Capital A/c |"),
                P("Trading account finds gross profit or gross loss; the Profit and Loss account finds net profit or net loss."),
                P("Items shown only in the balance sheet: capital, drawings, fixed assets, debtors, creditors, outstanding expenses, prepaid expenses."),
            ]),
            ("Balance Sheet", [
                F("Balance Sheet as at ...\nLiabilities            | ₹     || Assets                 | ₹\nCapital                |       || Fixed assets           |\n+ Net Profit           |       || Less: Depreciation     |\n− Drawings             |       || Investments            |\nLong-term loans        |       || Current assets: stock, debtors, cash, prepaid expenses |\nCreditors, outstanding expenses | ||"),
                P("Balance sheet shows financial position on a particular date; it is not an account."),
                P("Balance Sheet equation: Total Assets = Total Liabilities + Capital. Both sides must tally."),
                P("Marshalling: liquidity order (most liquid first) or permanence order (most permanent first)."),
            ]),
        ],
        ["trading-account", "balance-sheet"],
    ),
    sheet(
        "adjustments-in-financial-statements",
        "Financial Statements — II: Adjustments — Revision Sheet",
        "Closing stock, outstanding and prepaid items and provisions.",
        [
            ("Common adjustments (double effect)", [
                P("Closing stock: credit Trading A/c (or deduct from cost of goods sold) and show as a current asset in the balance sheet."),
                P("Outstanding expenses: add to the expense in the P&L A/c and show as a current liability."),
                P("Prepaid (unexpired) expenses: deduct from the expense and show as a current asset."),
                P("Accrued income: add to the income and show as a current asset."),
                P("Unearned (income received in advance): deduct from income and show as a current liability."),
                P("Depreciation: debit P&L A/c and deduct from the asset in the balance sheet."),
            ]),
            ("Provisions and capital items", [
                F("Interest on Capital = Capital × Rate / 100\nInterest on Drawings = Drawings × Rate / 100 (for the average period drawn)\nManager's Commission on profit after charging such commission = Profit × Rate / (100 + Rate)"),
                P("Bad debts: debit P&L A/c and deduct from debtors. Further bad debts are deducted from debtors first."),
                P("Provision for doubtful debts: new provision + bad debts − old provision is charged to P&L A/c; debtors are reduced by further bad debts and the new provision."),
                P("Interest on capital is debited to P&L A/c and added to capital. Interest on drawings is credited to P&L A/c and added to drawings."),
                P("Goods withdrawn for personal use: deduct from purchases/stock and add to drawings at cost."),
                P("Manager's commission on net profit before charging it = Profit × Rate / 100. After charging it = Profit × Rate / (100 + Rate)."),
            ]),
        ],
        ["adjustments", "closing-stock"],
    ),
    sheet(
        "computerised-accounting-system",
        "Computerised Accounting System — Revision Sheet",
        "Components, coding, groups and reports.",
        [
            ("Basics", [
                P("CAS: an accounting information system that records, processes, stores and reports transactions using a computer."),
                P("Components: data, people, hardware, software, procedures and reports."),
                P("Advantages: speed, accuracy, instant reports, reliable backups, lower cost per transaction. Limitations: training cost, system failure risk, data corruption, virus and security risk."),
                P("AIS vs MIS: an accounting information system provides accounting data; management information systems convert data into decision-useful reports."),
            ]),
            ("Coding and grouping", [
                F("Code of accounts (hierarchy):\nGroup code → Sub-group code → Ledger account code\nExample: 1000 Assets → 1100 Current Assets → 1110 Cash"),
                P("Grouping of accounts: creating account groups and placing ledger accounts under the right group."),
                P("Codification: giving codes to accounts. Methods: sequential, block, mnemonic and hierarchical codes."),
                P("The chart of accounts is the list of all account groups and ledgers with their codes."),
                P("Data validation: rules that reject wrong entries — value check, range check, validity check, matching check."),
            ]),
            ("Reports and security", [
                P("Standard reports: trial balance, profit and loss account, balance sheet, cash book, bank reconciliation, ratio analysis, ageing of debtors and creditors."),
                P("Spreadsheet: easy calculations with formulas but limited data security and multi-user control. DBMS: better for large data, concurrent users and integrity."),
                P("Security features: user rights and access permissions, passwords, audit trail, backups, data encryption."),
            ]),
        ],
        ["cas", "coding"],
    ),
    sheet(
        "project-work-and-exam-preparation",
        "Project Work and Exam Preparation — Revision Sheet",
        "Project report structure, viva and exam strategy.",
        [
            ("Project report", [
                P("Structure: cover page, certificate, acknowledgement, index, introduction, objectives, scope, methodology, analysis and findings, conclusion, bibliography."),
                P("Choose one small business or real firm; state the objective in one sentence and show the accounting treatment or format used."),
                P("Use labelled tables, neat formats (journal, ledger, trial balance, final accounts) and show the working for each calculation."),
                P("Findings must follow from the data; the conclusion answers the objective. Keep a short bibliography."),
                P("Action plan for the practical project: select the firm, collect data, journalise, post, balance, prepare final accounts, analyse, present."),
            ]),
            ("Viva and exam strategy", [
                P("Viva: know why each transaction was recorded the way it was — which account is debited and why."),
                P("Common viva questions: meaning of accounting, dual aspect, rules of debit and credit, purpose of the trial balance, difference between SLM and WDV."),
                P("In the exam, start with the question that carries known formats (journal, ledger, final accounts) and write headings for each. Show workings."),
                P("Time plan: reading time to choose questions; keep 10 minutes at the end to check the trial balance totals and balance sheet tally."),
                P("Write formulas with their terms; underline final answers; show units (₹) clearly."),
                P("Common mistakes: wrong side of an account, forgetting narration, omitting adjustments, not balancing, not transferring net profit."),
            ]),
        ],
        ["project", "exam-tips"],
    ),
]
