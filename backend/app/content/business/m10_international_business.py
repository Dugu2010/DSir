"""Module 10 — International Business."""

MODULE = {
    "slug": "international-business",
    "title": "International Business",
    "description": (
        "Why countries trade, how exports and imports are carried out step by "
        "step, how India promotes exports, and what the WTO does."
    ),
    "objectives": [
        "Distinguish international trade from internal trade and list its benefits and risks",
        "Outline export and import procedures",
        "Describe export promotion measures and special economic zones",
        "Explain the role of the WTO, IMF and World Bank",
    ],
    "estimated_duration_minutes": 120,
    "lessons": [
        {
            "slug": "international-business-and-export-import-procedure",
            "title": "International Business, Trade Procedures and the WTO",
            "description": (
                "From an export enquiry to customs clearance, with a worked reading "
                "of incoterms, export promotion and world institutions."
            ),
            "difficulty": "intermediate",
            "minutes": 45,
            "tags": ["international-trade", "exports", "imports", "wto"],
            "objectives": [
                "Compare internal and international trade",
                "Sequence the steps in export and import procedures",
                "Explain export promotion measures",
                "State the roles of WTO, IMF and World Bank",
            ],
            "content": r'''# International Business, Trade Procedures and the WTO

**International business** involves trade or investment across national borders. **Foreign trade** includes exports (selling goods abroad), imports (buying from abroad) and entrepôt trade (importing goods and re-exporting them).

## Internal trade versus international trade

| Basis | Internal trade | International trade |
|---|---|---|
| Scope | Within one country | Between countries |
| Currency | Domestic currency | Foreign currencies, with exchange-rate risk |
| Regulations | One set of laws | Different laws, customs duties and standards |
| Documents | Simple invoice | Bill of lading, certificate of origin, letter of credit and more |
| Mobility of factors | Usually free | Restricted by laws |

## Benefits and risks

**Benefits:** a country can sell surplus goods, obtain goods it cannot produce, use comparative advantage, earn foreign exchange, create jobs, and bring in technology. Consumers get more choice.

**Risks:** exchange-rate changes, political instability, trade barriers and dependence on foreign markets.

## Export procedure: main steps

1. **Enquiry and quotation:** the foreign buyer asks for prices; the exporter sends a quotation.
2. **Indent and order confirmation:** the buyer places an order, called an indent, and the exporter confirms it.
3. **Letter of credit:** the buyer's bank guarantees payment; the exporter checks the credit before shipping.
4. **Packing and marking:** goods are packed to suit sea or air transport and marked as required.
5. **Bill of lading:** the shipping company issues a document of title to the goods.
6. **Insurance policy:** marine insurance covers loss during transit.
7. **Customs clearance:** shipping bills and export documents are filed; the customs officer clears the goods.
8. **Receipt of payment:** the exporter submits documents to the bank and receives payment.

## Import procedure: main steps

1. **Trade enquiry and obtaining an import licence** if the goods need one.
2. **Obtaining foreign exchange** through an authorised dealer bank.
3. **Placing an indent** with the foreign supplier.
4. **Arranging a letter of credit** in favour of the supplier.
5. **Receipt of shipping documents** such as the bill of lading and invoice.
6. **Customs clearance:** the importer files a bill of entry and pays customs duty.
7. **Payment and warehousing** if goods are cleared later from a bonded warehouse.

## Export promotion measures in India

- **Special Economic Zones (SEZs)** and export processing zones give tax and operational benefits to units producing for export.
- **Export Finance:** the Export-Import Bank of India (EXIM Bank) provides credit.
- **Export Credit Insurance:** the Export Credit Guarantee Corporation (ECGC) covers risks of non-payment and political events.
- **Export Promotion Councils, the Indian Trade Promotion Organisation (ITPO)** and trade fairs help market products abroad.
- **Market Access Initiative** and duty-free import schemes support inputs for exports.

## World trade institutions

- **WTO (World Trade Organization):** established in **1995** as the successor to GATT. It sets rules for international trade, settles disputes and runs negotiations on reducing tariffs and other barriers.
- **IMF (International Monetary Fund):** works for monetary stability and lends to countries with balance-of-payments problems.
- **World Bank:** provides long-term loans for development, such as roads, schools and irrigation.

## Common mistakes

- Saying the WTO was set up in 1948. GATT started in 1947-48; the WTO was created in 1995.
- Treating an indent as a payment. An indent is an order placed by the importer.
- Ignoring exchange-rate risk. International trade involves currency conversion, which can change the final amount received.

## Quick revision

International trade = exports, imports and entrepôt. Export steps: enquiry, quotation, indent, letter of credit, packing, bill of lading, insurance, customs, payment. Export promotion: SEZs, EXIM Bank, ECGC, councils. WTO: 1995, trade rules and disputes. IMF: monetary stability. World Bank: development loans.
''',
            "resources": [
                {
                    "title": "NCERT — Business Studies, Class XI (International Business)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "World Trade Organization — official site",
                    "url": "https://www.wto.org/",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Year the WTO was established",
                    "description": "Recall the year the WTO replaced GATT.",
                    "instructions": "In which year was the World Trade Organization established? Answer with the year.",
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "business",
                    "starter": "WTO established in ____.\n",
                    "solution": "The WTO was established in 1995 as the successor to GATT.",
                    "tests": "",
                    "answer_spec": {
                        "value": 1995,
                        "tolerance": 0,
                        "unit": "year",
                        "label": "Year of WTO establishment",
                        "decimals": 0,
                    },
                    "hints": ["It is the successor to GATT, created at the end of the Uruguay Round."],
                    "points": 5,
                    "minutes": 3,
                    "tags": ["wto", "international-trade"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 10 Assessment — International Business",
        "description": "Foreign trade, export and import procedures, export promotion and world institutions.",
        "passing_score": 70,
        "questions": [
            {
                "content": "A document issued by the buyer's bank that guarantees payment to the exporter is a:",
                "options": [
                    ("Letter of credit", True),
                    ("Bill of lading", False),
                    ("Indent", False),
                    ("Certificate of origin", False),
                ],
                "explanation": "A letter of credit assures the exporter that payment will be made when the required documents are presented.",
            },
            {
                "content": "The document issued by a shipping company that serves as a title to goods is the:",
                "options": [
                    ("Bill of lading", True),
                    ("Bill of entry", False),
                    ("Quotation", False),
                    ("Shipping bill", False),
                ],
                "explanation": "A bill of lading is issued by the carrier and acts as document of title to the goods.",
            },
            {
                "content": "During import clearance, the importer files a:",
                "options": [
                    ("Bill of entry and pays customs duty", True),
                    ("Bill of lading only", False),
                    ("Shipping bill only", False),
                    ("Letter of enquiry", False),
                ],
                "explanation": "The bill of entry is the customs document for imported goods; duty is paid before clearance.",
            },
            {
                "content": "Which organisation insures exporters against the risk of non-payment by foreign buyers?",
                "options": [
                    ("ECGC", True),
                    ("EXIM Bank", False),
                    ("SEBI", False),
                    ("RBI", False),
                ],
                "explanation": "The Export Credit Guarantee Corporation provides export credit insurance.",
            },
            {
                "content": "The main function of the WTO is to:",
                "options": [
                    ("Set rules for world trade and settle trade disputes", True),
                    ("Provide short-term loans to fix balance-of-payments problems", False),
                    ("Give long-term loans for school and road projects", False),
                    ("Fix exchange rates for every currency", False),
                ],
                "explanation": "The WTO administers trade agreements and resolves disputes among members.",
            },
            {
                "content": "Entrepôt trade means:",
                "options": [
                    ("Importing goods and re-exporting them", True),
                    ("Only buying from abroad", False),
                    ("Only selling to another state within India", False),
                    ("Exchange of gifts between countries", False),
                ],
                "explanation": "Entrepôt trade imports goods for the purpose of re-exporting them, often without processing.",
            },
        ],
    },
    "projects": [
        {
            "title": "Project — Small Business Feasibility and Marketing Plan",
            "description": (
                "Take a small local business idea and build the full CBSE project "
                "file: the market need, the form of organisation, the sources of "
                "finance, the responsibilities towards society and the marketing "
                "and growth plan."
            ),
            "requirements": (
                "1. Choose a real or realistic small business idea and describe its "
                "product or service, customer and location.\n"
                "2. Survey at least ten potential customers and present the findings "
                "in a table or bar chart.\n"
                "3. Recommend the form of organisation with reasons.\n"
                "4. Estimate the funds needed and select sources for fixed and "
                "working capital with reasons.\n"
                "5. Identify social responsibilities towards workers, consumers and "
                "the environment, and list two ethical practices.\n"
                "6. Outline the marketing plan: price, promotion and distribution.\n"
                "7. Conclude with the main risks and a brief plan to manage them."
            ),
            "difficulty": "medium",
            "is_capstone": True,
            "estimated_duration_hours": 12,
            "skill_tags": ["business-plan", "market-survey", "finance", "ethics", "project"],
            "starter_files": {
                "README.md": (
                    "CBSE project workbook for Business Studies. Keep the survey raw "
                    "data, the cost sheet and the final report together."
                ),
                "survey_responses.csv": "respondent,age_group,would_buy,price_expected,comments\n",
            },
            "rubric": [
                {"criterion": "Clear business idea with customer and market need", "points": 15},
                {"criterion": "Survey evidence presented clearly", "points": 15},
                {"criterion": "Form of organisation justified", "points": 15},
                {"criterion": "Sources of finance chosen and justified", "points": 20},
                {"criterion": "Social responsibility and ethics identified", "points": 15},
                {"criterion": "Marketing plan and risk plan coherent", "points": 20},
            ],
        }
    ],
}
