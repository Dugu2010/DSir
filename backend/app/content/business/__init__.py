"""CBSE Class 11 Business Studies — complete authored course.

The sequence follows the CBSE Senior Secondary Business Studies (Code 054)
syllabus for 2026-27 and the NCERT Class XI textbook. Prose, examples, practice
questions and the project brief are original DSir material.
"""

from . import (
    m01_nature_of_business,
    m02_forms_of_business,
    m03_public_private_global,
    m04_business_services,
    m05_emerging_modes,
    m06_social_responsibility,
    m07_sources_of_finance,
    m08_small_business,
    m09_internal_trade,
    m10_international_business,
)

BUSINESS_MODULES = [
    m01_nature_of_business.MODULE,
    m02_forms_of_business.MODULE,
    m03_public_private_global.MODULE,
    m04_business_services.MODULE,
    m05_emerging_modes.MODULE,
    m06_social_responsibility.MODULE,
    m07_sources_of_finance.MODULE,
    m08_small_business.MODULE,
    m09_internal_trade.MODULE,
    m10_international_business.MODULE,
]

BUSINESS_PROJECTS = [
    project for module in BUSINESS_MODULES for project in module.get("projects", [])
]

BUSINESS_COURSE_META = {
    "slug": "cbse-class-11-business-studies",
    "title": "CBSE Class 11 Business Studies — Full Course",
    "description": (
        "The complete CBSE Class 11 Business Studies (Code 054) syllabus: how "
        "businesses are owned, financed and managed, business services, e-business, "
        "social responsibility, MSMEs, internal trade and international business, "
        "with case-based practice and a project."
    ),
    "long_description": (
        "This course follows the CBSE Senior Secondary Business Studies syllabus "
        "and the NCERT Class XI textbook unit by unit. Part A covers the foundations "
        "of business: nature and purpose, forms of organisation, public, private and "
        "global enterprises, business services, emerging modes of business, and "
        "social responsibility and ethics. Part B covers finance and trade: sources "
        "of business finance, MSMEs and entrepreneurship, internal trade and "
        "international business. Each module teaches the concepts, compares forms and "
        "alternatives in tables, applies them to Indian business situations, and ends "
        "with exam-style multiple-choice practice with explained answers. The course "
        "closes with a CBSE-style project brief."
    ),
    "difficulty": "beginner",
    "estimated_duration_minutes": 4200,
    "learning_objectives": [
        "Explain the nature, purpose and classification of business activity",
        "Compare sole proprietorship, partnership, cooperative society, HUF and company",
        "Distinguish public, private and global enterprises and public-private partnership",
        "Describe banking, insurance, transport, warehousing and communication services",
        "Evaluate e-business models, online payments and outsourcing",
        "Justify social responsibility, business ethics and environmental protection",
        "Choose suitable sources of finance for a business situation",
        "Explain the role of MSMEs, entrepreneurship and intellectual property rights",
        "Describe retail and wholesale trade, GST and modern retail formats",
        "Explain export and import procedures and world trade organisations",
    ],
    "prerequisites": [
        "No prior commerce study required",
        "Curiosity about how real businesses work in India",
    ],
    "skill_tags": [
        "Business Studies", "Commerce", "Business Organisation", "Finance",
        "Entrepreneurship", "Trade", "CBSE Class 11",
    ],
    "sources": (
        "Original DSir material aligned to the CBSE Senior Secondary Business Studies "
        "(Code 054) 2026-27 syllabus "
        "(https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/BusinessStudies_SecP2_2026-27.pdf) "
        "and the NCERT Class XI Business Studies textbook (https://ncert.nic.in/textbook.php). "
        "Government policy references from MSME (https://msme.gov.in/) and CBIC "
        "(https://cbic-gst.gov.in/). These organisations do not endorse DSir; linked "
        "material remains the property of its authors."
    ),
    "language": "english",
}
