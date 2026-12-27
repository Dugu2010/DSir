"""CBSE Class 11 Economics — complete authored course.

The sequence follows the CBSE Senior Secondary Economics (Code 030) 2026-27
syllabus: Statistics for Economics (Part A) and Introductory Microeconomics
(Part B). All explanations, examples and practice sets are original DSir
material.
"""

from . import (
    m01_introduction,
    m02_collection_presentation,
    m03_central_tendency,
    m04_correlation,
    m05_index_numbers,
    m06_consumer_equilibrium_demand,
    m07_producer_behaviour_supply,
    m08_perfect_competition,
)

ECONOMICS_MODULES = [
    m01_introduction.MODULE,
    m02_collection_presentation.MODULE,
    m03_central_tendency.MODULE,
    m04_correlation.MODULE,
    m05_index_numbers.MODULE,
    m06_consumer_equilibrium_demand.MODULE,
    m07_producer_behaviour_supply.MODULE,
    m08_perfect_competition.MODULE,
]

ECONOMICS_PROJECTS = [
    project for module in ECONOMICS_MODULES for project in module.get("projects", [])
]

ECONOMICS_COURSE_META = {
    "slug": "cbse-class-11-economics",
    "title": "CBSE Class 11 Economics — Full Course",
    "description": (
        "The complete CBSE Class 11 Economics (Code 030) syllabus: statistics "
        "for economics, measures of central tendency, correlation, index numbers, "
        "and introductory microeconomics with demand, supply, elasticity and "
        "perfect competition."
    ),
    "long_description": (
        "This course follows the CBSE Senior Secondary Economics syllabus and the "
        "NCERT Class XI Economics textbook. Part A, Statistics for Economics, "
        "teaches how data is collected, organised and presented, how averages, "
        "correlation and index numbers are computed and interpreted, and how to "
        "read economic information critically. Part B, Introductory "
        "Microeconomics, builds from the central problems of an economy and the "
        "production possibility frontier to consumer equilibrium, demand and "
        "elasticity, costs and supply, and price determination under perfect "
        "competition. Every module includes formulas, worked numericals, tables "
        "and exam-style multiple-choice practice with explanations."
    ),
    "difficulty": "beginner",
    "estimated_duration_minutes": 4200,
    "learning_objectives": [
        "Explain the central problems of an economy and the production possibility frontier",
        "Collect and present statistical data using tables and diagrams",
        "Compute and interpret mean, median and mode",
        "Measure correlation by Karl Pearson and Spearman rank methods",
        "Construct and interpret index numbers",
        "Explain consumer equilibrium and derive demand, including elasticity",
        "Explain production, cost, revenue, supply and elasticity of supply",
        "Analyse market equilibrium under perfect competition and simple price controls",
    ],
    "prerequisites": [
        "Class 10 mathematics: percentages, averages, ratios and coordinate graphs",
        "No prior economics study required",
    ],
    "skill_tags": [
        "Economics", "Statistics", "Microeconomics", "Demand", "Supply",
        "CBSE Class 11", "Commerce",
    ],
    "sources": (
        "Original DSir material aligned to the CBSE Senior Secondary Economics "
        "(Code 030) 2026-27 syllabus "
        "(https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/Economics_SecP2_2026-27.pdf) "
        "and the NCERT Class XI Economics textbooks, Indian Economic Development "
        "and Statistics for Economics (https://ncert.nic.in/textbook.php). "
        "Statistics references follow the National Statistical Office "
        "(https://www.mospi.gov.in/). These organisations do not endorse DSir; "
        "linked material remains the property of its authors."
    ),
    "language": "english",
}
