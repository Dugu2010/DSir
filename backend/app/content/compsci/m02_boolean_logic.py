"""Module 2 — Boolean Logic and Logic Gates."""

MODULE = {
    "slug": "boolean-logic-and-gates",
    "title": "Boolean Logic and Logic Gates",
    "description": (
        "Boolean variables, NOT, OR and AND gates, their truth tables, NOR, NAND "
        "and XOR, De Morgan's laws and simple logic circuits."
    ),
    "objectives": [
        "Define Boolean algebra and construct truth tables",
        "Explain NOT, OR and AND gates with symbols and truth tables",
        "Describe NOR, NAND and XOR gates",
        "Apply De Morgan's laws and build simple circuits",
    ],
    "estimated_duration_minutes": 130,
    "lessons": [
        {
            "slug": "boolean-gates-truth-tables-and-circuits",
            "title": "Boolean Gates, Truth Tables and Circuits",
            "description": (
                "The six common gates, truth tables for two and three inputs, De "
                "Morgan's laws and a worked logic circuit."
            ),
            "difficulty": "beginner",
            "minutes": 50,
            "tags": ["boolean", "logic-gates", "truth-table", "de-morgan"],
            "objectives": [
                "Write truth tables for NOT, OR, AND, NOR, NAND and XOR",
                "Apply De Morgan's laws",
                "Read a simple logic circuit and find its output expression",
            ],
            "content": r'''# Boolean Gates, Truth Tables and Circuits

**Boolean algebra** deals with variables that take only two values: **0** (False, low, off) and **1** (True, high, on). Digital circuits are built from **logic gates**, each implementing a Boolean operation.

## Basic gates

**NOT gate (inverter):** one input, one output; output is the opposite of input.

| A | NOT A |
|---|---|
| 0 | 1 |
| 1 | 0 |

**OR gate:** output is 1 if **at least one** input is 1. Boolean form: Y = A + B.

| A | B | A OR B |
|---|---|---|
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 1 |

**AND gate:** output is 1 only if **all** inputs are 1. Boolean form: Y = A · B.

| A | B | A AND B |
|---|---|---|
| 0 | 0 | 0 |
| 0 | 1 | 0 |
| 1 | 0 | 0 |
| 1 | 1 | 1 |

## Derived gates

- **NOR** = NOT + OR (Y = A + B with a bar over the whole expression, i.e. the complement of A OR B).
- **NAND** = NOT + AND (complement of A AND B). NAND and NOR are called **universal gates** because any other gate can be built from them.
- **XOR (exclusive OR):** output is 1 when the inputs are **different**. Y = A·B' + A'·B. It is used in adders and parity checkers.

| A | B | XOR |
|---|---|---|
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

## Truth tables with three variables

For **n** inputs, a truth table has **2^n** rows. Three inputs (A, B, C) need 2³ = **8** rows. List the input combinations systematically: 000, 001, 010, 011, 100, 101, 110, 111.

**Worked example:** Y = A · (B OR C).

| A | B | C | B OR C | Y = A·(B OR C) |
|---|---|---|---|---|
| 0 | 0 | 0 | 0 | 0 |
| 0 | 0 | 1 | 1 | 0 |
| 0 | 1 | 0 | 1 | 0 |
| 0 | 1 | 1 | 1 | 0 |
| 1 | 0 | 0 | 0 | 0 |
| 1 | 0 | 1 | 1 | 1 |
| 1 | 1 | 0 | 1 | 1 |
| 1 | 1 | 1 | 1 | 1 |

Y is 1 only when A is 1 and at least one of B or C is 1.

## De Morgan's laws

1. **NOT (A OR B) = (NOT A) AND (NOT B)**
2. **NOT (A AND B) = (NOT A) OR (NOT B)**

Check law 1 for A = 0, B = 1: A OR B = 1, NOT(A OR B) = 0. On the right, NOT A = 1 and NOT B = 0, so AND gives 0. Both sides agree.

In words: break the bar and change the sign (OR becomes AND, AND becomes OR).

## Reading a logic circuit

Suppose A and B go into an AND gate, and the result goes into an OR gate with C. The output is:

```text
Y = (A AND B) OR C = A·B + C
```

To find the truth table, compute A·B for each row, then OR with C. Circuits are read from inputs to outputs; brackets in the expression show the order of operations.

## Common mistakes

- Writing an OR gate as giving 1 only when both inputs are 1. That is the AND gate.
- Confusing XOR with OR: for inputs 1, 1, OR gives 1 but XOR gives 0.
- Drawing a 3-variable table with 6 rows. It must have 8 rows.
- Applying De Morgan's law without changing the operator (OR to AND).

## Quick revision

NOT: invert. OR (+): 1 if any input 1. AND (·): 1 if all inputs 1. NOR and NAND are universal. XOR: 1 if inputs differ. Truth table for n inputs: 2^n rows. De Morgan: break the bar, change the sign. Circuit output: build the expression gate by gate.
''',
            "resources": [
                {
                    "title": "NCERT — Computer Science, Class XI (Boolean Logic)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "CBSE Senior Secondary Computer Science (083) 2026-27 syllabus",
                    "url": "https://cbseacademic.nic.in/web_material/CurriculumMain27/SecPart2/Computer_Science_SecP2_2026-27.pdf",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Rows in a three-variable truth table",
                    "description": "Use the 2^n rule for truth table rows.",
                    "instructions": (
                        "How many rows are needed in a truth table with three input "
                        "variables A, B and C? Answer with the number of rows."
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "cs",
                    "starter": "Number of inputs n = 3\nRows = 2^n = ?\n",
                    "solution": "Rows = 2^3 = 8",
                    "tests": "",
                    "answer_spec": {
                        "value": 8,
                        "tolerance": 0,
                        "unit": "rows",
                        "label": "Truth table rows",
                        "decimals": 0,
                    },
                    "hints": ["Each input doubles the number of rows."],
                    "points": 5,
                    "minutes": 3,
                    "tags": ["truth-table", "boolean"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 2 Assessment — Boolean Logic",
        "description": "Gates, truth tables, De Morgan's laws and circuits.",
        "passing_score": 70,
        "questions": [
            {
                "content": "The output of an AND gate is 1 when:",
                "options": [
                    ("All inputs are 1", True),
                    ("At least one input is 1", False),
                    ("All inputs are 0", False),
                    ("The inputs are different", False),
                ],
                "explanation": "AND gives 1 only when every input is 1.",
            },
            {
                "content": "For inputs A = 1 and B = 1, the XOR gate gives:",
                "options": [
                    ("0", True),
                    ("1", False),
                    ("10", False),
                    ("Undefined", False),
                ],
                "explanation": "XOR gives 1 only when inputs are different; equal inputs give 0.",
            },
            {
                "content": "Which gates are called universal gates?",
                "options": [
                    ("NAND and NOR", True),
                    ("AND and OR", False),
                    ("NOT and XOR", False),
                    ("Only XOR", False),
                ],
                "explanation": "Any logic gate can be built using only NAND gates or only NOR gates.",
            },
            {
                "content": "A truth table with four input variables has how many rows?",
                "options": [
                    ("16", True),
                    ("8", False),
                    ("4", False),
                    ("32", False),
                ],
                "explanation": "2^4 = 16 rows.",
            },
            {
                "content": "By De Morgan's law, NOT (A AND B) equals:",
                "options": [
                    ("(NOT A) OR (NOT B)", True),
                    ("(NOT A) AND (NOT B)", False),
                    ("A OR B", False),
                    ("NOT (A OR B)", False),
                ],
                "explanation": "Break the bar and change AND to OR.",
            },
            {
                "content": "If A and B go into an AND gate and the output is OR-ed with C, the final output is:",
                "options": [
                    ("(A AND B) OR C", True),
                    ("A AND (B OR C)", False),
                    ("(A OR B) AND C", False),
                    ("A OR B OR C", False),
                ],
                "explanation": "The AND gate operates first on A and B, and its result is OR-ed with C.",
            },
        ],
    },
    "projects": [],
}
