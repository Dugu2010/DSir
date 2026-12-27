"""Module 9 — Internal Trade."""

MODULE = {
    "slug": "internal-trade",
    "title": "Internal Trade",
    "description": (
        "Wholesale and retail trade, types of retail stores, the services they "
        "provide, modern retail trends and the basics of GST."
    ),
    "objectives": [
        "Distinguish wholesale and retail trade and state their services",
        "Describe types of fixed and itinerant retailers",
        "Explain recent trends in retail trade",
        "Explain the structure of GST in India",
    ],
    "estimated_duration_minutes": 110,
    "lessons": [
        {
            "slug": "internal-trade-wholesale-retail-gst",
            "title": "Internal Trade: Wholesale, Retail and GST",
            "description": (
                "How goods travel from the producer to the consumer inside India, "
                "who performs what function, and how GST replaced a web of old taxes."
            ),
            "difficulty": "beginner",
            "minutes": 45,
            "tags": ["internal-trade", "retail", "wholesale", "gst"],
            "objectives": [
                "Distinguish internal trade from international trade",
                "Explain the services of wholesalers and retailers",
                "Classify types of retailers with examples",
                "Explain CGST, SGST and IGST",
            ],
            "content": r'''# Internal Trade: Wholesale, Retail and GST

**Internal trade** (domestic trade) is buying and selling of goods and services inside one country. Payment is in the domestic currency, and Indian tax and contract laws apply.

## Wholesale trade

A **wholesaler** buys in bulk from producers and sells in smaller lots to retailers. Services to producers: market information, ready finance by paying cash, warehousing, risk bearing and distribution. Services to retailers: availability of goods, credit, price stability, and help in marketing.

So a wholesaler links producer and retailer, and reduces the number of contacts needed to move goods.

## Retail trade

A **retailer** sells to the final consumer. Services to consumers: availability of goods near home, variety, credit, after-sales service and advice. Services to producers and wholesalers: selling goods, market feedback and risk sharing.

### Types of retailers

**Itinerant retailers** move from place to place: hawkers and peddlers, market traders, street vendors.

**Fixed-shop retailers:**

| Type | Main feature |
|---|---|
| General store | Sells a wide range of daily items in a local area |
| Departmental store | Many departments under one roof, each with its own manager, e.g. a large lifestyle store |
| Chain store (multiple shop) | Same owner, same products, many branches, central buying |
| Cooperative store | Owned by members, one member one vote, service motive |
| Supermarket | Self-service store selling groceries and household goods |
| Vending machine | Automatic machine selling small items, e.g. drinks |
| Mail order house | Sells through catalogues and delivers by post or courier |

**Recent trends:** malls and organised retail, e-tailing, modern supply chains, franchises, and brand-owned single-brand stores. Consumers get more choice and convenient hours, while small retailers face strong competition.

## Goods and Services Tax (GST)

GST is a destination-based indirect tax on the supply of goods and services, introduced in India from **1 July 2017**, which replaced many old indirect taxes such as excise duty, service tax and VAT.

- **CGST (Central GST)** and **SGST (State GST)** apply to a sale **within** a state. Each is charged at half the total rate: a sale of goods taxable at 18 per cent attracts 9 per cent CGST and 9 per cent SGST.
- **IGST (Integrated GST)** applies to inter-state sales and imports. It is collected by the Centre and shared with the destination state.
- Input tax credit lets a business deduct the GST paid on purchases from the GST on sales, so tax is charged on value added.

GST is described as **"one nation, one tax"** because the same tax rate applies on the same supply across states.

## Worked example

A trader in Maharashtra sells goods worth ₹50,000 to a customer in the same state. The rate is 18 per cent.

```text
CGST @ 9% = 4,500
SGST @ 9% = 4,500
Total invoice value = 50,000 + 4,500 + 4,500 = ₹59,000
```

If the buyer were in Gujarat, IGST at 18 per cent (₹9,000) would replace CGST and SGST.

## Common mistakes

- Saying a wholesaler sells to consumers. A wholesaler sells to retailers and other businesses.
- Charging CGST and SGST on an inter-state sale. Inter-state supplies attract IGST.
- Treating GST as a tax on profit. GST is on the value of supply, not on profit.

## Quick revision

Internal trade: within a country. Wholesaler: bulk to retailers. Retailer: final consumer; fixed vs itinerant. Departmental store has separate departments; chain store has common ownership. GST from 1 July 2017: CGST + SGST intra-state, IGST inter-state, input tax credit.
''',
            "resources": [
                {
                    "title": "NCERT — Business Studies, Class XI (Internal Trade)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "Central Board of Indirect Taxes and Customs — GST",
                    "url": "https://cbic-gst.gov.in/",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "GST on an intra-state sale",
                    "description": "Apply CGST and SGST rates to an invoice value.",
                    "instructions": (
                        "A trader sells goods worth ₹50,000 within the same state. GST "
                        "is charged at 18% in total. Compute the total GST amount in "
                        "rupees."
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "business",
                    "starter": "Taxable value = 50,000\nGST rate = 18%\nGST = ?\n",
                    "solution": "GST = 50,000 × 18% = ₹9,000 (CGST ₹4,500 + SGST ₹4,500)",
                    "tests": "",
                    "answer_spec": {
                        "value": 9000,
                        "tolerance": 0,
                        "unit": "₹",
                        "label": "Total GST",
                        "decimals": 0,
                    },
                    "hints": ["GST is charged on the taxable value of supply."],
                    "points": 5,
                    "minutes": 4,
                    "tags": ["gst", "internal-trade"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 9 Assessment — Internal Trade",
        "description": "Wholesale and retail trade, retail formats, recent trends and GST.",
        "passing_score": 70,
        "questions": [
            {
                "content": "Who buys goods in bulk from producers and sells them to retailers?",
                "options": [
                    ("Wholesaler", True),
                    ("Final consumer", False),
                    ("Hawker", False),
                    ("Vending machine operator", False),
                ],
                "explanation": "The wholesaler links producers and retailers by buying in bulk and selling in smaller lots.",
            },
            {
                "content": "A large store divided into separate departments, each managed by its own manager, is a:",
                "options": [
                    ("Departmental store", True),
                    ("Chain store", False),
                    ("Cooperative store", False),
                    ("Mail order house", False),
                ],
                "explanation": "A departmental store has several departments under one roof, each with its own manager.",
            },
            {
                "content": "In a chain store (multiple shop), the branches:",
                "options": [
                    ("Have the same owner and sell the same goods under central buying", True),
                    ("Are owned by different independent owners", False),
                    ("Sell only to members who hold shares", False),
                    ("Are run without any common control", False),
                ],
                "explanation": "Multiple shops share one owner, one brand and central buying, which lowers cost.",
            },
            {
                "content": "A seller supplies goods from Delhi to a buyer in Jaipur and to a buyer in Delhi. Which tax applies to the Jaipur supply?",
                "options": [
                    ("IGST", True),
                    ("CGST and SGST", False),
                    ("SGST only", False),
                    ("CGST only", False),
                ],
                "explanation": "Inter-state supplies attract Integrated GST, which the Centre shares with the destination state.",
            },
            {
                "content": "Which tax was introduced in India on 1 July 2017 to replace many indirect taxes?",
                "options": [
                    ("Goods and Services Tax", True),
                    ("Value Added Tax only", False),
                    ("Income tax", False),
                    ("Customs duty only", False),
                ],
                "explanation": "GST came into force on 1 July 2017 and replaced excise duty, service tax, VAT and others.",
            },
            {
                "content": "Hawkers, street vendors and market traders are examples of:",
                "options": [
                    ("Itinerant retailers", True),
                    ("Fixed-shop retailers", False),
                    ("Wholesalers", False),
                    ("Cooperative stores", False),
                ],
                "explanation": "Itinerant retailers do not have a fixed shop and move from place to place.",
            },
        ],
    },
    "projects": [],
}
