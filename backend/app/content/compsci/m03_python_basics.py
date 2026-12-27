"""Module 3 — Python Basics: Variables, Data Types, Operators and Errors."""

MODULE = {
    "slug": "python-basics",
    "title": "Python Basics: Variables, Data Types and Operators",
    "description": (
        "How a Python program runs, variables and assignment, numbers, strings "
        "and booleans, operators and expressions, type conversion, input and "
        "output, and the three kinds of errors."
    ),
    "objectives": [
        "Write and run simple Python programs with input and print",
        "Use variables, data types and type conversion correctly",
        "Evaluate expressions using operator precedence",
        "Identify syntax, logical and runtime errors",
    ],
    "estimated_duration_minutes": 150,
    "lessons": [
        {
            "slug": "python-syntax-datatypes-operators",
            "title": "Python Syntax, Data Types, Operators and Errors",
            "description": (
                "A hands-on first program, variables and types, arithmetic and "
                "logical operators, precedence, conversion and error types, with "
                "interactive-mode dry runs."
            ),
            "difficulty": "beginner",
            "minutes": 55,
            "tags": ["python", "variables", "operators", "errors"],
            "objectives": [
                "Explain how Python code is executed",
                "Use variables and the basic data types",
                "Evaluate expressions using operators and precedence",
                "Distinguish syntax, logical and runtime errors",
            ],
            "content": r'''# Python Syntax, Data Types, Operators and Errors

**Python** is a high-level, interpreted, general-purpose language. You write statements in a file with a `.py` extension and run it with the Python interpreter, or type lines directly in **interactive mode** (the `>>>` prompt). Python is called **interpreted** because it executes code statement by statement; it is also **dynamically typed**, so a variable can hold different types of values at different times.

## First program

```python
name = input("Enter your name: ")
print("Hello,", name)
```

If the user enters `Aarav`, the output is:

```text
Hello, Aarav
```

**print()** displays values, and **input()** always returns a **string**. To read a number, convert it:

```python
age = int(input("Age: "))
print("Next year you will be", age + 1)
```

## Variables and data types

A **variable** is a name bound to a value. Names may contain letters, digits and underscores, must not start with a digit, and are case-sensitive.

```python
marks = 87          # int
price = 99.5        # float
school = "DSir"     # str
passed = True       # bool
```

Common types: **int** (whole numbers), **float** (numbers with a decimal point), **str** (text in quotes), **bool** (`True`/`False`). The built-in `type(x)` tells you the type.

## Operators and expressions

**Arithmetic:** `+`, `-`, `*`, `/` (always float), `//` (floor division), `%` (remainder), `**` (power).

```python
print(7 / 2)    # 3.5
print(7 // 2)   # 3
print(7 % 2)    # 1
print(2 ** 3)   # 8
```

**Relational:** `==`, `!=`, `<`, `>`, `<=`, `>=` give `True` or `False`. Note `=` is assignment, `==` is comparison.

**Logical:** `and`, `or`, `not`. Example: `age >= 13 and age <= 19` is True for a teenager.

**Augmented assignment:** `x += 5` means `x = x + 5`.

## Precedence

Operators are evaluated in this order: brackets, then `**`, then `*`, `/`, `//`, `%`, then `+`, `-`, then comparisons, then `not`, then `and`, then `or`.

```python
print(2 + 3 * 4)      # 14, because * happens before +
print((2 + 3) * 4)    # 20, brackets first
print(10 - 4 - 3)     # 3, left to right for equal precedence
```

## Type conversion

```python
a = int("25")        # 25
b = float(7)         # 7.0
c = str(90)          # "90"
d = int(3.9)         # 3, truncates the decimal part
```

`"5" + "3"` gives the string `"53"`, not 8; convert before adding. `"5" * 3` repeats the string: `"555"`.

## Three kinds of errors

- **Syntax error:** the code breaks Python's grammar and does not run, for example `print("hello` (missing bracket).
- **Runtime error:** the program starts but fails while running, for example `10 / 0` gives ZeroDivisionError, or `int("abc")` gives ValueError.
- **Logical error:** the program runs but gives a wrong answer, for example using `+` instead of `*` in an average: `a + b / 2` instead of `(a + b) / 2`. Logic errors are the hardest to find because Python reports nothing.

## Common mistakes

- Forgetting that `input()` returns a string and comparing it with a number.
- Using `=` where `==` is needed in a condition.
- Expecting `7 / 2` to give 3. It gives 3.5; use `//` for 3.
- Assuming Python will catch logical errors; it cannot.

## Quick revision

Python: interpreted, dynamically typed. `print()` output; `input()` returns str; convert with int()/float(). Types: int, float, str, bool. Operators: + - * / // % **, comparisons, and/or/not. Precedence: brackets, **, * / // %, + -, comparisons, not, and, or. Errors: syntax (grammar), runtime (crash while running), logical (wrong result).
''',
            "resources": [
                {
                    "title": "NCERT — Computer Science, Class XI (Getting Started with Python)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "Python 3 documentation — built-in types and operators",
                    "url": "https://docs.python.org/3/tutorial/introduction.html",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Output of an expression with precedence",
                    "description": "Work out 2 + 3 * 4 using operator precedence.",
                    "instructions": "What value does Python print for `print(2 + 3 * 4)`?",
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "cs",
                    "starter": "2 + 3 * 4\n* is evaluated before +\noutput = ?\n",
                    "solution": "3 * 4 = 12, then 2 + 12 = 14. Output: 14",
                    "tests": "",
                    "answer_spec": {
                        "value": 14,
                        "tolerance": 0,
                        "unit": "",
                        "label": "Printed value",
                        "decimals": 0,
                    },
                    "hints": ["Multiplication has higher precedence than addition."],
                    "points": 5,
                    "minutes": 3,
                    "tags": ["python", "precedence"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 3 Assessment — Python Basics",
        "description": "Variables, data types, operators, precedence, conversion and errors.",
        "passing_score": 70,
        "questions": [
            {
                "content": "What is the output of `print(7 // 2)`?",
                "options": [
                    ("3", True),
                    ("3.5", False),
                    ("1", False),
                    ("4", False),
                ],
                "explanation": "// is floor division, so 7 // 2 gives 3; / would give 3.5.",
            },
            {
                "content": "What is the output of `print(\"5\" + \"3\")`?",
                "options": [
                    ("53", True),
                    ("8", False),
                    ("53.0", False),
                    ("Error", False),
                ],
                "explanation": "Both operands are strings, so + joins them: '53'.",
            },
            {
                "content": "The return type of the input() function in Python is:",
                "options": [
                    ("str", True),
                    ("int", False),
                    ("float", False),
                    ("bool", False),
                ],
                "explanation": "input() always returns a string; convert it with int() or float() when needed.",
            },
            {
                "content": "A program runs without any error message but shows a wrong result. This is:",
                "options": [
                    ("A logical error", True),
                    ("A syntax error", False),
                    ("A runtime error", False),
                    ("A compilation error", False),
                ],
                "explanation": "Logical errors produce wrong output without any error message from Python.",
            },
            {
                "content": "What does `print(2 ** 3)` display?",
                "options": [
                    ("8", True),
                    ("6", False),
                    ("23", False),
                    ("9", False),
                ],
                "explanation": "** is the power operator: 2 raised to 3 is 8.",
            },
            {
                "content": "Which of these is a valid variable name in Python?",
                "options": [
                    ("total_marks", True),
                    ("2nd_marks", False),
                    ("total-marks", False),
                    ("for", False),
                ],
                "explanation": "Names cannot start with a digit, cannot contain a hyphen, and cannot be keywords such as 'for'.",
            },
        ],
    },
    "projects": [],
}
