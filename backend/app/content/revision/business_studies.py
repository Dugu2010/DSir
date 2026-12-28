"""CBSE Class 11 Business Studies — one revision sheet per module."""

from ._build import F, P, sheet

COURSE_SLUG = "cbse-class-11-business-studies"

SHEETS = [
    sheet(
        "nature-and-purpose-of-business",
        "Nature and Purpose of Business — Revision Sheet",
        "Characteristics, objectives, business risk and types of industries.",
        [
            ("Key terms", [
                P("Business: an economic activity that involves the production or exchange of goods and services for profit."),
                P("Characteristics: economic activity, production or procurement for sale, sale or exchange, regular dealings, profit earning, uncertainty of return, risk."),
                P("Business risk: the chance of loss due to uncertain future events — natural, human, economic and other causes. Risk is unavoidable but can be shifted (insurance)."),
                P("Business vs profession: business needs no compulsory qualification or code of conduct; a profession needs specialised knowledge and a professional body."),
                P("Business vs employment: an employee gets fixed wages and no share in profit; a business owner bears risk and earns profit."),
            ]),
            ("Objectives and role", [
                P("Economic objectives: profit earning, market share, innovation, productivity, quality."),
                P("Social objectives: supply of good quality goods, employment, fair wages, environmental care, community service."),
                P("Human objectives: fair treatment, job satisfaction, growth of employees."),
                P("National objectives: social justice, export promotion, import substitution, development of backward regions."),
                P("Role of business in the economy: generates employment, produces goods and services, contributes to GDP and taxes, raises the standard of living."),
            ]),
            ("Types of business activities", [
                P("Industry: primary (extractive: mining, farming), secondary (manufacturing), tertiary (services)."),
                P("Commerce: trade (internal and external) and auxiliaries to trade (banking, insurance, transport, warehousing, advertising, packaging)."),
                P("Primary industries extract natural resources; secondary industries convert raw material into finished goods; tertiary industries provide support services."),
                P("Trade = buying and selling of goods; auxiliaries support trade without taking title to goods."),
            ]),
        ],
        ["business-risk", "objectives"],
    ),
    sheet(
        "forms-of-business-organisation",
        "Forms of Business Organisation — Revision Sheet",
        "Sole proprietorship, partnership, cooperative society and company.",
        [
            ("Sole proprietorship and partnership", [
                P("Sole proprietorship: formed easily, small capital, sole risk and profit, unlimited liability, no separate legal status."),
                P("Partnership: two or more persons agree to share profits of a business; governed by the Indian Partnership Act, 1932."),
                P("Partnership deed: written agreement covering capital, profit-sharing ratio, salaries, interest, duties and dispute settlement. Registration is optional but advised."),
                P("Types of partners: active, sleeping, secret, nominal, partner by estoppel, partner by holding out."),
                P("Partnership merits: more capital, shared risk, pooled skills. Limitations: unlimited liability, conflict, no continuity, lack of public confidence."),
            ]),
            ("Cooperative society and HUF", [
                P("Cooperative society: voluntary association, minimum 10 adult members, one member one vote, service motive, limited liability, governed by the Cooperative Societies Act, 1912."),
                P("Types: consumer, producer, marketing, credit, housing and farming cooperatives."),
                P("Merits: equality, limited liability, economy. Limitations: limited capital, poor management, red tape, lack of secrecy."),
                P("Hindu Undivided Family: governed by Hindu law, Karta manages, members have no right to demand partition; not suitable for non-Hindus."),
            ]),
            ("Company", [
                P("Company: an artificial person, separate legal entity, perpetual succession, common seal, limited liability, transfer of shares."),
                P("Private company: 2 to 200 members, 'Private Limited', no minimum public subscription. Public company: minimum 7 members, no upper limit, 'Limited'."),
                P("Formation: promotion (idea, feasibility, financing) → incorporation (documents, name approval, certificate of incorporation) → capital subscription (only for a public company)."),
                P("Memorandum of Association (MOA): the charter of the company, defines its scope and relation with the outside world."),
                P("Articles of Association (AOA): internal rules and regulations of the company; cannot go against the MOA."),
                P("Merits: large capital, limited liability, continuity, professional management. Limitations: legal formalities, loss of secrecy, delay, oligarchic control."),
                P("Choosing a form depends on cost, liability, control, capital needs, taxation and continuity."),
            ]),
        ],
        ["company", "partnership"],
    ),
    sheet(
        "public-private-and-global-enterprises",
        "Public, Private and Global Enterprises — Revision Sheet",
        "Public sector forms, disinvestment, MNCs and joint ventures.",
        [
            ("Public sector", [
                P("Public sector: government-owned and managed enterprises. Rationale: planned development, infrastructure, employment, regional balance, public welfare."),
                P("Departmental undertaking: oldest form, part of a ministry, financed from the budget, no separate legal entity."),
                P("Statutory (public) corporation: created by a special Act of Parliament; separate legal entity, business-like autonomy."),
                P("Government company: at least 51% of paid-up capital held by government; separate legal entity; governed by the Companies Act, 2013."),
                P("Disinvestment: selling part of the government's stake in a public enterprise to private investors."),
            ]),
            ("Changing role and global enterprises", [
                P("Changing role of the public sector: from total control to a market-oriented role; focus on infrastructure, social welfare and strategic sectors."),
                P("Global enterprise (MNC): operates in more than one country; huge capital, advanced technology, professional management, foreign collaboration."),
                P("Merits of MNCs: employment, technology transfer, capital, exports. Limitations: domestic firms are hurt, natural resources are depleted, unfair pricing and restricted competition."),
                P("Joint venture: two or more firms from different countries start a new business together sharing risk and reward."),
                P("Public-Private Partnership (PPP): partnership between government and private firms for infrastructure and public services."),
                P("CPSU / central public sector units: controlled by the central government; e.g. AIIMS, ISRO (departmental), LIC (statutory), SAIL, BHEL (government company)."),
            ]),
        ],
        ["public-sector", "mnc"],
    ),
    sheet(
        "business-services",
        "Business Services — Revision Sheet",
        "Banking, insurance, warehousing and communication services.",
        [
            ("Nature of services", [
                P("Service: an intangible activity that provides satisfaction. Characteristics: intangibility, inconsistency, inseparability of production and consumption, involvement of customer, perishability."),
                P("Business services: banking, insurance, transportation, warehousing, communication and advertising."),
                P("Difference from goods: a service cannot be stored or owned; it is consumed as it is produced."),
            ]),
            ("Banking", [
                P("Bank: accepts deposits from the public and gives loans and advances."),
                P("Types of accounts: savings, current, fixed deposit, recurring deposit."),
                P("Functions: primary (accepting deposits, giving loans) and secondary (agency, general utility — transfer of funds, standing instructions, collection, safe custody)."),
                P("e-Banking: ATM, net banking, mobile banking, debit and credit cards, UPI, NEFT, RTGS, IMPS."),
                P("Merits of e-banking: convenience, 24×7, lower cost, safety. Limitations: security risk, digital divide, technical problems."),
            ]),
            ("Insurance and other services", [
                P("Insurance: a contract to pay a sum on the happening of an event; it spreads risk and provides certainty."),
                P("Principles of insurance: insurable interest, utmost good faith, indemnity, contribution, subrogation, cause proxima (nearest cause)."),
                P("Types: life insurance (protection plus investment), fire insurance, marine insurance."),
                P("Transportation: moves goods and people; reduces cost, widens markets, saves time."),
                P("Warehousing: storage of goods; types — bonded, government, private, public, cooperative."),
                P("Functions of warehousing: consolidation, breakup, storage, value-added services, price stabilisation. Communication: postal, courier and telecom; advertising spreads information."),
            ]),
        ],
        ["banking", "insurance"],
    ),
    sheet(
        "emerging-modes-of-business",
        "Emerging Modes of Business — Revision Sheet",
        "e-Business, e-commerce, payments and outsourcing.",
        [
            ("e-Business and e-Commerce", [
                P("e-Business: carrying out business activities using computer networks, especially the internet."),
                P("e-Business vs e-Commerce: e-commerce is buying and selling online; e-business covers a wider range — manufacturing, finance, customer service, HR."),
                P("Benefits: wider market, lower cost, 24×7 service, faster response. Limitations: security risk, legal and technical issues, digital divide, cost of set-up."),
                P("Types of e-commerce: B2B (business to business), B2C (business to consumer), C2C (consumer to consumer), B2E (business to employee)."),
                P("Online transactions: registration, placing the order, payment and delivery. Payment mechanisms: credit or debit card, net banking, payment gateway, e-wallet, UPI, cash on delivery."),
            ]),
            ("Security and outsourcing", [
                P("Privacy: the right to control personal information. Confidential information must not be shared without consent."),
                P("Security measures: access control, encryption, digital signature, firewalls, antivirus software, passwords."),
                P("Encryption: converting readable data into code; decryption turns it back. Digital signature: an electronic file attached to a message that verifies the sender's identity."),
                P("Risks in e-business: interception of data, data theft, virus attacks, identity theft, denial of service, hacking and spamming."),
                P("Outsourcing: contracting out non-core activities to an outside agency; advantages: focus on core work, cost saving, expertise; concerns: loss of control, confidentiality."),
            ]),
        ],
        ["e-business", "online-payments"],
    ),
    sheet(
        "social-responsibility-and-business-ethics",
        "Social Responsibility and Business Ethics — Revision Sheet",
        "Arguments, types of social responsibility, CSR and ethics.",
        [
            ("Social responsibility", [
                P("Social responsibility: the obligation of business to act in ways that protect and improve society's welfare."),
                P("Arguments for: public expectation, sustainability, better image, government regulation avoided, employees' morale, long-run interest of the business."),
                P("Arguments against: profit maximisation is the only goal, business lacks social skills, owners are not the public, business cannot solve all problems."),
                P("Kinds of responsibility: economic (produce goods for profit), legal (follow laws), ethical (do what is right even if not required by law), discretionary (contribute voluntarily)."),
                P("Responsibility towards owners, workers, consumers, government, suppliers and the community."),
                P("Environment protection: reduce pollution, conserve resources, waste management, green cover, eco-friendly products."),
            ]),
            ("CSR and business ethics", [
                P("CSR in India: Section 135 of the Companies Act, 2013 applies to companies with net worth ≥ ₹500 crore, turnover ≥ ₹1,000 crore or net profit ≥ ₹5 crore — spend at least 2% of average net profit of the last 3 years on CSR."),
                P("Business ethics: moral principles and standards that guide business behaviour."),
                P("Elements of business ethics: top management commitment, published code of conduct, ethics committee, ethics training, two-way communication, employee selection."),
                P("Ethics vs law: law is a minimum standard enforced by the state; ethics goes further and is guided by conscience and values."),
                P("Fair: fair practices towards customers, honesty in advertising, fair wages, avoiding bribery and price-fixing."),
            ]),
        ],
        ["csr", "business-ethics"],
    ),
    sheet(
        "sources-of-business-finance",
        "Sources of Business Finance — Revision Sheet",
        "Equity, preference shares, debentures, loans and international sources.",
        [
            ("Key terms", [
                P("Finance: money needed to start, run and expand a business."),
                P("Fixed capital: funds for long-term assets like land, machinery and buildings."),
                P("Working capital: funds for day-to-day operations — stock, debtors, cash."),
                P("Equity shares: owners' capital, no fixed dividend, voting rights, residual claim, permanent."),
                P("Preference shares: fixed rate of dividend, preference in dividend and repayment, no voting right; types: cumulative, non-cumulative, participating, redeemable, convertible."),
            ]),
            ("Loans and other sources", [
                P("Debentures: long-term debt instrument with a fixed rate of interest; issued by public and private companies; can be secured or unsecured."),
                P("Retained earnings: ploughing back profit into the business — no new cost or floatation cost."),
                P("Public deposits: deposits accepted by a company from the public for up to 3 years."),
                P("Trade credit: credit given by suppliers; convenient but may be costly if interest is charged."),
                P("Bank and financial institution loans: term loans, overdrafts, cash credit — need security and assets as collateral."),
                P("Commercial paper: unsecured short-term promissory note issued by large firms with high credit rating."),
                P("Factoring: selling receivables (debts) to a factor at a discount."),
            ]),
            ("International sources and choice", [
                P("International sources: GDR (Global Depository Receipt), ADR (American Depository Receipt), FCCB (Foreign Currency Convertible Bond), foreign direct investment."),
                P("GDR: issued to foreign investors, denominated in foreign currency, shares held by a depository. ADR: US market. FCCB: convertible debentures in foreign currency."),
                P("Factors for choosing a source: cost, liability, control, dilution of ownership, term, flexibility, tax benefits."),
                P("Merits of international finance: large capital, foreign currency, technology and management. Limitations: exchange risk, control by foreign investors, legal restrictions."),
            ]),
        ],
        ["equity", "debentures"],
    ),
    sheet(
        "msme-and-entrepreneurship",
        "MSMEs and Business Entrepreneurship — Revision Sheet",
        "MSME classification, role of small business and entrepreneurship.",
        [
            ("MSME", [
                P("MSME: micro, small and medium enterprises — defined by the MSMED Act, 2006 and revised by the Atmanirbhar Bharat package (2020)."),
                F("Classification (investment in plant and machinery | annual turnover):\nMicro  : up to ₹1 crore   | up to ₹5 crore\nSmall  : up to ₹10 crore  | up to ₹50 crore\nMedium : up to ₹50 crore  | up to ₹250 crore"),
                P("Role of small business: employment generation, rural development, balanced regional growth, exports, contribution to GDP, flexibility."),
                P("Problems of small business: shortage of capital, raw material, skilled labour, marketing and technology; late payments and competition."),
                P("Government support: MSME loans, subsidised interest, Credit Guarantee Scheme, Cluster Development Programme, Prime Minister's Employment Generation Programme."),
            ]),
            ("Entrepreneurship", [
                P("Entrepreneur: a person who sets up a business, takes the risk and organises the factors of production."),
                P("Characteristics: initiative, risk taking, innovation, decision making, planning, organising, vision."),
                P("Types of entrepreneurs: innovative, imitative, fabian, drone, business entrepreneur, trading, industrial, corporate, agricultural, technical, social and women entrepreneurs."),
                P("Process: identify an idea → test feasibility (market, technical, financial) → prepare a business plan → arrange resources → launch and manage."),
                P("Start-up: a new business in its early stage solving a problem with a scalable model. Benefits: innovation, jobs, wealth creation."),
                P("Intrapreneur: an employee who works like an entrepreneur inside a company; brings innovation without bearing the full risk."),
            ]),
        ],
        ["msme", "entrepreneurship"],
    ),
    sheet(
        "internal-trade",
        "Internal Trade — Revision Sheet",
        "Wholesale and retail trade, types of retailers and GST.",
        [
            ("Internal trade and wholesale", [
                P("Internal trade: buying and selling of goods within the country. Wholesale trade: bulk buying from producers and selling to retailers."),
                P("Services of a wholesaler: buys in bulk, stores goods, grades and packs, bears risk, transports, advices retailers, gives credit, market information."),
                P("Limitations of wholesale trade: needs huge capital, limited consumer contact, may take undue advantage of consumers."),
                P("Retail trade: selling goods in small quantities to ultimate consumers."),
            ]),
            ("Types of retailers", [
                P("Fixed shop retailers: general stores, departmental stores, multiple shops (chain stores), malls, franchisees."),
                P("Non-fixed (itinerant) retailers: hawkers, peddlers, street traders, cheap jacks, market traders."),
                P("Departmental stores: many departments under one roof; merits — wide choice, one roof, facilities; limitations — high cost, poor supervision, loss of personal touch."),
                P("Multiple shops: same product, same price, one owner; merits — diffusion of risk, no middlemen, economies; limitations — limited product line, high initial cost."),
                P("Franchise: the franchiser grants the right to sell goods under its brand to the franchisee for a fee."),
                P("Consumer cooperative store: owned and managed by consumers, provides goods at reasonable price and no profiteering."),
            ]),
            ("GST and trade", [
                P("GST (Goods and Services Tax): one tax on goods and services across India; it has replaced many indirect taxes."),
                P("Types: CGST (central share), SGST (state share), IGST (inter-state), UTGST (union territory)."),
                F("Intra-state sale: CGST = SGST = GST rate / 2\nInter-state sale: IGST = full GST rate\nFinal price to consumer = MRP + GST"),
                P("GST slabs: 0%, 5%, 12%, 18% and 28%."),
                P("Role of commerce and industry: provision of good quality goods, employment, efficient use of resources, contribution to GDP."),
            ]),
        ],
        ["gst", "retail-trade"],
    ),
    sheet(
        "international-business",
        "International Business — Revision Sheet",
        "Exports, imports, documents and foreign trade promotion.",
        [
            ("Basics", [
                P("International business: trade and investment between countries."),
                P("Advantages: economies of scale, new markets, technology transfer, foreign exchange earnings. Limitations: increased competition, risk, political interference."),
                P("Export trade: selling goods to other countries. Import trade: buying from other countries. Entrepot trade: importing goods and re-exporting them after value addition."),
                P("Balance of trade = value of exports − value of imports. Balance of payments: a wider record of all receipts and payments between countries."),
            ]),
            ("Documents and intermediaries", [
                P("Export documents: indent, letter of credit, shipping bill, bill of lading, mate's receipt, air waybill, bill of exchange, certificate of origin."),
                P("Letter of credit: the buyer's bank guarantees payment to the exporter on satisfying its conditions."),
                P("Bill of lading: acknowledgement of goods received for shipment; a document of title to goods."),
                P("Bill of exchange: a written order from one person to another to pay a specified sum on a fixed date."),
                P("Intermediaries: export house, trading house, star trading house, ECGC (credit insurance), EXIM Bank."),
            ]),
            ("Promotion and organisations", [
                P("Export promotion measures: Export Processing Zones (EPZ), Special Economic Zones (SEZ), Software Technology Parks (STP), 100% export-oriented units, duty drawback, export finance."),
                P("Foreign trade policy: trade policy of the government covering import and export rules, tariffs and incentives."),
                P("Organisations: WTO (World Trade Organisation), UNCTAD, IMF, World Bank — promote and regulate international trade and finance."),
                P("Globalisation: integration of economies through trade, investment and technology; drivers: liberalisation, technology, WTO."),
                P("Outsourcing and globalisation: lower cost, access to talent; risks: dependence on foreign markets, job loss at home."),
            ]),
        ],
        ["export-import", "trade-documents"],
    ),
]
