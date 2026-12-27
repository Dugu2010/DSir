"""CBSE Class 11 Computer Science — complete authored course.

The sequence follows the CBSE Senior Secondary Computer Science (Code 083)
2026-27 syllabus: Computer Systems and Organisation, Computational Thinking and
Programming in Python, and Society, Law and Ethics. All explanations, programs,
outputs and practice sets are original DSir material.
"""

from . import (
    m01_computer_systems,
    m02_boolean_logic,
    m03_python_basics,
    m04_control_flow,
    m05_strings,
    m06_lists_tuples,
    m07_dictionaries_modules,
    m08_society_law_ethics,
)

COMPSCI_MODULES = [
    m01_computer_systems.MODULE,
    m02_boolean_logic.MODULE,
    m03_python_basics.MODULE,
    m04_control_flow.MODULE,
    m05_strings.MODULE,
    m06_lists_tuples.MODULE,
    m07_dictionaries_modules.MODULE,
    m08_society_law_ethics.MODULE,
]

COMPSCI_PROJECTS = [
    project for module in COMPSCI_MODULES for project in module.get("projects", [])
]

COMPSCI_COURSE_META = {
    "slug": "cbse-class-11-computer-science",
    "title": "CBSE Class 11 Computer Science — Full Course",
    "description": (
        "The complete CBSE Class 11 Computer Science (Code 083) syllabus: computer "
        "systems and number systems, Boolean logic, Python fundamentals, control "
        "flow, strings, lists, tuples, dictionaries, modules, and society, law "
        "and ethics, with programs, dry runs and practice."
    ),
    "long_description": (
        "This course follows the CBSE Senior Secondary Computer Science syllabus "
        "and the NCERT Class XI Computer Science textbook. Unit 1 covers computer "
        "hardware and software, memory units, number system conversions and "
        "Boolean logic. Unit 2 builds computational thinking and Python "
        "programming from variables and operators to control flow, strings, "
        "lists, tuples, dictionaries and useful modules such as math, random and "
        "statistics. Unit 3 covers digital footprints, cyber safety, "
        "intellectual property, e-waste and the IT Act. Every module includes "
        "explained code, expected outputs, dry runs, common errors and exam-style "
        "practice with explanations."
    ),
    "difficulty": "beginner",
    "estimated_duration_minutes": 4500,
    "learning_objectives": [
        "Describe computer hardware, memory units and types of software",
        "Convert numbers between binary, octal, decimal and hexadecimal systems",
        "Construct truth tables and simple logic circuits",
        "Write Python programs using variables, operators and expressions",
        "Use conditional and iterative control flow, algorithms and flowcharts",
        "Manipulate strings, lists, tuples and dictionaries",
        "Use the math, random and statistics modules",
        "Explain cyber safety, intellectual property, e-waste and the IT Act",
    ],
    "prerequisites": [
        "Class 10 mathematics: basic arithmetic and number sense",
        "No prior programming experience required",
    ],
    "skill_tags": [
        "Computer Science", "Python", "Programming", "Boolean Logic",
        "Number Systems", "Cyber Safety", "CBSE Class 11",
    ],
    "sources": (
        "Original DSir material aligned to the CBSE Senior Secondary Computer "
        "Science (Code 083) 2026-27 syllabus "
        "(https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/Computer_Science_SecP2_2026-27.pdf) "
        "and the NCERT Class XI Computer Science textbook (https://ncert.nic.in/textbook.php). "
        "Python behaviour checked against the Python 3 documentation "
        "(https://docs.python.org/3/). Legal references follow the Information "
        "Technology Act, 2000 (https://www.meity.gov.in/). These organisations "
        "do not endorse DSir; linked material remains the property of its authors."
    ),
    "language": "english",
}
