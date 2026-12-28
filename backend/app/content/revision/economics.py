"""CBSE Class 11 Economics — one revision sheet per module."""

from ._build import F, P, sheet

COURSE_SLUG = "cbse-class-11-economics"

SHEETS = [
    sheet(
        "introduction-to-economics",
        "Introduction: Central Problems and the PPF — Revision Sheet",
        "Scarcity, choice, opportunity cost and the production possibility frontier.",
        [
            ("Key terms", [
                P("Economics: the study of how society uses scarce resources to produce goods and services and how they are distributed."),
                P("Scarcity: demand for a good is more than the resources available to produce it. Choice: selecting one use among many."),
                P("Central problems: what to produce, how to produce, for whom to produce (and the problem of growth and full use of resources)."),
                P("Opportunity cost: the value of the next best alternative given up."),
                P("Marginal opportunity cost: additional units of one good sacrificed to produce one more unit of the other good."),
                P("Microeconomics: studies individual units (consumer, firm). Macroeconomics: studies aggregates (national income, inflation, unemployment)."),
                P("Positive economics: answers 'what is' (facts). Normative economics: answers 'what ought to be' (value judgements)."),
                P("Market economy: producers and consumers decide through prices. Centrally planned economy: the government decides. Mixed economy: both decide."),
            ]),
            ("Production possibility frontier (PPF)", [
                P("PPF: a curve showing all combinations of two goods that an economy can produce with its given resources and technology."),
                P("Graph in words: PPF slopes downward from left to right and is concave to the origin."),
                P("Points on the curve show full and efficient use of resources. Points inside show inefficient use (unemployment). Points outside are unattainable with current resources."),
                P("A rightward shift of the PPF means economic growth — more resources or better technology. A leftward shift means destruction of resources."),
                F("Marginal Opportunity Cost = ΔY / ΔX\n(units of Good Y given up to produce one additional unit of Good X)"),
                P("PPF is concave because resources are not equally efficient in the production of both goods."),
            ]),
        ],
        ["ppf", "opportunity-cost"],
    ),
    sheet(
        "collection-organisation-presentation-of-data",
        "Collection, Organisation and Presentation of Data — Revision Sheet",
        "Primary and secondary data, frequency tables and diagrams.",
        [
            ("Collection of data", [
                P("Primary data: collected first-hand by the investigator. Secondary data: already collected by someone else (books, reports, census)."),
                P("Methods of primary collection: direct personal investigation, indirect oral investigation, local correspondents, questionnaires by post or email, enumerators' method."),
                P("Census method: every unit is studied. Sample method: a representative part is studied."),
                P("Sampling error: the difference between the sample estimate and the true value. Non-sampling error: mistakes in data collection and recording."),
            ]),
            ("Organisation of data", [
                P("Frequency distribution: a table showing the number of observations in each class."),
                P("Types: raw, individual series, discrete series, continuous (grouped) series."),
                P("Class interval: lower limit (L) and upper limit (U). Exclusive series (0–10, 10–20...) has no gaps."),
                F("Class mark (mid-point) = (Lower limit + Upper limit) / 2\nClass width (h) = Upper limit − Lower limit\nRelative frequency = Frequency / Total frequency"),
                F("Pie chart angle = (Component / Total) × 360°"),
                P("Tally marks of four vertical lines and one cross make counting easy."),
            ]),
            ("Presentation of data", [
                P("Tabulation: systematic arrangement in rows and columns with a title, head note, stubs, captions, body and foot note."),
                P("Bar diagrams: simple, multiple or component bars. Histogram: rectangles on a continuous frequency table."),
                P("Frequency polygon: join mid-points of class marks. Frequency curve: a smoothed polygon."),
                P("Ogives: cumulative frequency curves — 'less than' rises to the right, 'more than' falls to the left. Their meeting point gives the median."),
                P("Arithmetic line graph: shows a variable over time; the slope shows the rate of change."),
            ]),
        ],
        ["frequency-table", "diagrams"],
    ),
    sheet(
        "measures-of-central-tendency",
        "Measures of Central Tendency — Revision Sheet",
        "Mean, median and mode with formulas.",
        [
            ("Arithmetic mean", [
                F("Direct method (raw data):   Mean = ΣX / N\nWeighted mean:               Mean = ΣwX / Σw"),
                F("Assumed mean method (grouped):\nMean = A + Σfd / N        where d = X − A, f = frequency"),
                F("Step-deviation method:\nMean = A + (Σfu / N) × h  where u = (X − A) / h, h = class width"),
                P("Example: values 10, 20, 30 → mean = 60 / 3 = 20."),
                P("The mean uses every value, but it is affected by extreme values."),
            ]),
            ("Median", [
                F("Raw data: Median position = (N + 1) / 2 (th) item"),
                F("Grouped (continuous) series:\nMedian = L + ((N/2 − cf) / f) × h\nL = lower limit of median class; cf = cumulative frequency before it;\nf = frequency of median class; h = class width"),
                P("Median class: the class whose cumulative frequency is at least N/2."),
                P("The median is unaffected by extreme values; it is the best average for open-end classes and qualitative data."),
            ]),
            ("Mode and empirical relation", [
                P("Mode: the value that occurs most often. A distribution can have more than one mode or no mode."),
                F("Grouped series:\nMode = L + ((f1 − f0) / (2f1 − f0 − f2)) × h\nL = lower limit of modal class; f1 = frequency of modal class;\nf0 = frequency of class before; f2 = frequency of class after"),
                F("Empirical relation:  Mode = 3 Median − 2 Mean"),
                P("Quartiles: Q1 is the position (N+1)/4 and Q3 is 3(N+1)/4. Q3 − Q1 is the interquartile range; semi-interquartile range = (Q3 − Q1)/2."),
                P("Which average? Mean for normal data, median for extreme values, mode for fashion or frequency."),
            ]),
        ],
        ["mean", "median", "mode"],
    ),
    sheet(
        "correlation",
        "Correlation — Revision Sheet",
        "Scatter diagrams, Karl Pearson's coefficient and Spearman's rank correlation.",
        [
            ("Basics", [
                P("Correlation: the degree of relationship between two variables."),
                P("Positive correlation: both variables move in the same direction. Negative: they move in opposite directions. Zero: no relation."),
                P("Linear vs non-linear; simple, multiple and partial correlation."),
                P("Scatter diagram: points in a narrow upward band show a strong positive relationship; downward band, negative; a random cloud, no relation."),
            ]),
            ("Karl Pearson's coefficient", [
                F("r = Σxy / (√Σx² · √Σy²)      where x = X − X̄, y = Y − Ȳ\n\nSteps: (1) take deviations from actual mean (or assumed mean in: r = Σdxdy / (N·σx·σy)) (2) square them (3) multiply and sum."),
                P("r lies between −1 and +1. −1 is a perfect negative, +1 a perfect positive, 0 means no linear relation."),
                P("r is independent of the units of measurement and of the change of origin and scale."),
                P("r measures only linear relationships; it does not prove cause and effect."),
            ]),
            ("Spearman's rank correlation", [
                F("No tied ranks:  ρ = 1 − (6 ΣD²) / (n (n² − 1))\nD = rank of X − rank of Y"),
                F("Tied ranks:  ρ = 1 − [ 6 (ΣD² + T) ] / (n (n² − 1))\nwhere T = Σ (m³ − m) / 12 and m = number of tied observations in a group"),
                P("Rank the largest value as 1. When values are equal, give each the average of the ranks they would have taken."),
                P("Spearman's ρ is used for qualitative data or data that cannot be measured precisely."),
                P("Properties: ρ lies between −1 and +1; it is unaffected by a change of origin or scale."),
            ]),
        ],
        ["karl-pearson", "spearman"],
    ),
    sheet(
        "index-numbers",
        "Index Numbers — Revision Sheet",
        "Weighted and unweighted index numbers, CPI and inflation.",
        [
            ("Basics", [
                P("Index number: a statistical measure that shows the change in a variable (price, quantity) over time compared with a base period."),
                P("Base year: the reference year, taken as 100. Current year: the year compared with the base."),
                P("Uses: measure inflation and price trends, guide policy and wages, deflate values to real terms."),
                P("Limitations: depend on the base, the choice of goods and weights; a single number cannot capture quality."),
            ]),
            ("Formulas", [
                F("Simple aggregative price index:\nP01 = (ΣP1 / ΣP0) × 100"),
                F("Laspeyres price index (base year quantities as weights):\nP01 = (ΣP1Q0 / ΣP0Q0) × 100"),
                F("Paasche price index (current year quantities as weights):\nP01 = (ΣP1Q1 / ΣP0Q1) × 100"),
                F("Dorbish–Bowley: (Laspeyres + Paasche) / 2\nFisher's ideal index: P01 = √(Laspeyres × Paasche)\nMarshall–Edgeworth: (ΣP1(Q0+Q1) / ΣP0(Q0+Q1)) × 100"),
                P("Fisher's index is taken as ideal: it considers both base and current year weights, and satisfies the time reversal and factor reversal tests."),
            ]),
            ("Consumer Price Index and inflation", [
                P("CPI: measures the cost of a fixed basket of goods and services bought by a typical consumer, compared with the base year."),
                F("Inflation rate = [(Price index current − Price index previous) / Price index previous] × 100"),
                P("CPI is used for dearness allowance and wage revision; WPI measures wholesale price changes."),
                P("Weighted index numbers give each item a weight (price × quantity) because not all goods are equally important."),
            ]),
        ],
        ["laspeyres", "cpi"],
    ),
    sheet(
        "consumer-equilibrium-and-demand",
        "Consumer's Equilibrium and Demand — Revision Sheet",
        "Utility, indifference curves, demand and elasticity.",
        [
            ("Utility analysis", [
                F("Marginal Utility (MU) = ΔTU / ΔQ\nTotal Utility (TU) = Σ MU\nEquilibrium (one good):  MUx = Price × MU of money\nEquilibrium (two goods): MUx / Px = MUy / Py = Mum"),
                P("Law of diminishing marginal utility: as consumption of a good increases, the marginal utility from each extra unit falls."),
                P("Law of equi-marginal utility: spend income so that the marginal utility per rupee is the same for every good."),
                P("Total utility is maximum when marginal utility is zero; after that, TU falls."),
            ]),
            ("Indifference curve and budget line", [
                P("Indifference curve: shows combinations of two goods giving the same satisfaction."),
                P("Graph in words: an indifference curve slopes downward and is convex to the origin, because MRS falls."),
                P("Properties: two curves never cross; higher curves mean higher satisfaction; a curve does not touch either axis."),
                F("Marginal Rate of Substitution (MRS) = ΔY / ΔX\nBudget line:  Px · Qx + Py · Qy = M    (slope = −Px / Py)"),
                P("Consumer's equilibrium: the budget line touches an indifference curve. Condition: MRS = Px / Py."),
            ]),
            ("Demand and elasticity", [
                P("Law of demand: other things equal, when price rises quantity demanded falls, and vice versa. The demand curve slopes downward."),
                P("Reasons: law of diminishing MU, income effect, substitution effect. Exceptions: Giffen goods, status (Veblen) goods, necessary goods."),
                P("Movement along the demand curve is a change in quantity demanded. A shift of the curve is a change in demand (income, tastes, price of related goods, population)."),
                P("Substitute goods (tea and coffee) have positive cross-price elasticity. Complementary goods (car and petrol) have negative cross-price elasticity."),
                F("Elasticity of demand (percentage method):  Ed = (ΔQ / ΔP) × (P / Q)\nPoint (geometric) method: Ed = lower segment / upper segment"),
                P("Degrees: perfectly elastic (Ed = ∞), perfectly inelastic (Ed = 0), unitary, more elastic (>1), less elastic (<1)."),
                P("Total expenditure method: expenditure rises with a price fall when Ed > 1; stays the same when Ed = 1; falls when Ed < 1."),
                P("Factors affecting elasticity: nature of the good (necessity vs luxury), substitutes, income share, time, habits."),
            ]),
        ],
        ["elasticity", "consumer-equilibrium"],
    ),
    sheet(
        "producer-behaviour-and-supply",
        "Producer Behaviour, Costs and Supply — Revision Sheet",
        "Production, cost, revenue and elasticity of supply.",
        [
            ("Production", [
                F("Average Product (AP) = Total Product / Units of labour\nMarginal Product (MP) = ΔTP / ΔL   (MP = TPn − TPn−1)"),
                P("Law of variable proportions (diminishing returns): with one input increased and others fixed, TP first rises at an increasing rate, then at a decreasing rate, then falls."),
                P("Stages: stage I — AP rises; stage II — AP and MP fall but MP > 0; stage III — MP is negative. A rational producer operates in stage II."),
                P("When MP > AP, AP rises. When MP = AP, AP is at its maximum. When MP < AP, AP falls."),
                P("Returns to scale: increasing, constant and decreasing returns when all inputs are increased in the same proportion."),
            ]),
            ("Costs", [
                F("TC = TFC + TVC\nAC = TC / Q     AFC = TFC / Q     AVC = TVC / Q\nMC = ΔTC / ΔQ = TCn − TCn−1"),
                P("Fixed cost: does not change with output (rent, salary). Variable cost: changes with output (raw material, wages)."),
                P("AC curve is U-shaped because AFC falls continuously while AVC first falls and then rises."),
                P("Relationship: when MC < AC, AC falls; when MC = AC, AC is at its minimum; when MC > AC, AC rises. MC cuts AVC and AC at their minimum points."),
                P("In the short run VC can be zero when output is zero; fixed cost is always positive."),
            ]),
            ("Revenue and supply", [
                F("TR = P × Q     AR = TR / Q = P     MR = ΔTR / ΔQ\nUnder perfect competition: P = AR = MR (a horizontal line)"),
                F("Elasticity of supply (percentage method):  Es = (ΔQ / ΔP) × (P / Q)"),
                P("Law of supply: other things equal, when price rises quantity supplied rises. The supply curve slopes upward."),
                P("Reasons: profit motive, new firms entering, higher price covering higher costs."),
                P("Movement along the supply curve is a change in quantity supplied; a shift is a change in supply (technology, input prices, taxes, number of firms)."),
                P("Elasticity of supply with a fixed time is low. Es > 1 (elastic), Es = 1, Es < 1 (inelastic), Es = 0 (perfectly inelastic)."),
            ]),
        ],
        ["costs", "elasticity-of-supply"],
    ),
    sheet(
        "perfect-competition-and-market-equilibrium",
        "Perfect Competition and Market Equilibrium — Revision Sheet",
        "Market forms, equilibrium price and government intervention.",
        [
            ("Market forms", [
                P("Perfect competition: many buyers and sellers, homogeneous product, free entry and exit, perfect knowledge, perfect mobility, no transport cost."),
                P("Under perfect competition a firm is a price taker: P = AR = MR; the firm's demand curve is horizontal."),
                P("Monopoly: one seller, no close substitute, strong barriers to entry; the firm is a price maker and faces a downward-sloping demand curve."),
                P("Monopolistic competition: many sellers of differentiated products, free entry, selling costs and brand advertising."),
                P("Oligopoly: a few large sellers, interdependence, price rigidity, price leadership and non-price competition."),
            ]),
            ("Market equilibrium", [
                F("Equilibrium: Quantity demanded = Quantity supplied  (Qd = Qs)\nEquilibrium price = the price at which the two are equal"),
                P("Graph in words: the demand curve slopes down and the supply curve slopes up; they cross at the equilibrium price and quantity."),
                P("At a price above equilibrium there is excess supply (surplus) and price falls. At a price below equilibrium there is excess demand (shortage) and price rises."),
                P("An increase in demand shifts the demand curve right — equilibrium price and quantity both rise. A decrease shifts it left — both fall."),
                P("An increase in supply shifts the supply curve right — price falls and quantity rises. A decrease shifts it left — price rises and quantity falls."),
                P("Simultaneous shifts: if demand and supply both rise, quantity rises; the price change depends on which shift is larger."),
            ]),
            ("Government intervention", [
                P("Price ceiling (maximum price): fixed below the equilibrium price to protect consumers (e.g. price of essential goods). Creates shortages, queues and black markets."),
                P("Price floor (minimum price): fixed above the equilibrium price to protect producers (e.g. minimum support price for farmers). Creates surplus stock."),
                P("Effects of a price ceiling: excess demand, rationing, reduced supply, malpractices."),
                P("Effects of a price floor: excess supply, need for the government to buy the surplus, price rigidity."),
                P("Support price and buffer stock: the government buys surplus at the support price and stores it for buffer stock."),
            ]),
        ],
        ["market-equilibrium", "price-control"],
    ),
]
