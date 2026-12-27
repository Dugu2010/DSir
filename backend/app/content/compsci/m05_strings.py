"""Module 5 — Strings."""

MODULE = {
    "slug": "strings",
    "title": "Strings",
    "description": (
        "Creating and traversing strings, indexing and slicing, operators, "
        "methods such as upper(), split() and replace(), and string immutability."
    ),
    "objectives": [
        "Create strings and access characters by index and slice",
        "Use string operators and membership tests",
        "Apply common string methods correctly",
        "Traverse a string with loops and explain immutability",
    ],
    "estimated_duration_minutes": 140,
    "lessons": [
        {
            "slug": "string-operations-and-methods",
            "title": "String Operations, Slicing and Methods",
            "description": (
                "Indexing from both ends, slicing with steps, operators, methods "
                "and a worked word-count program."
            ),
            "difficulty": "beginner",
            "minutes": 50,
            "tags": ["python", "strings", "slicing", "methods"],
            "objectives": [
                "Use positive and negative indexing and slicing",
                "Apply concatenation, repetition, in and not in",
                "Use common string methods with examples",
                "Traverse strings and replace characters using new strings",
            ],
            "content": r'''# String Operations, Slicing and Methods

A **string** is a sequence of characters enclosed in single, double or triple quotes. Strings in Python are **immutable**: once created, the characters in a string cannot be changed in place.

```python
s = "Computer Science"
t = 'hello'
u = """This can span
lines"""
```

## Indexing and slicing

Every character has an **index**. The first is 0; the last can also be reached as -1.

```text
Text:   C o m p u t e r   S c i e n c e
Index:  0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15
        -16 ...                            -1
```

```python
s = "Computer Science"
print(s[0])       # C
print(s[-1])      # e
print(s[0:8])     # Computer   (index 0 to 7; stop 8 is excluded)
print(s[9:])      # Science
print(s[:8])      # Computer
print(s[::2])     # Cmue cec  -> characters at even positions
print(s[::-1])    # reverse: ecneicS retupmoC
```

The slice `s[start:stop:step]` starts at `start`, stops **before** `stop`, and moves by `step`.

## Operators

| Operator | Meaning | Example | Result |
|---|---|---|---|
| `+` | Concatenation | `"Py" + "thon"` | `"Python"` |
| `*` | Repetition | `"ab" * 3` | `"ababab"` |
| `in` | Membership | `"Sci" in "Science"` | `True` |
| `not in` | Non-membership | `"x" not in "Science"` | `True` |
| comparison | Lexicographic | `"apple" < "banana"` | `True` |

## Common methods

| Method | What it returns | Example | Result |
|---|---|---|---|
| `len(s)` | Number of characters | `len("hello")` | `5` |
| `upper()` | Copy in capitals | `"hi".upper()` | `"HI"` |
| `lower()` | Copy in small letters | `"Hi".lower()` | `"hi"` |
| `strip()` | Copy without outer spaces | `" hi ".strip()` | `"hi"` |
| `replace(a, b)` | Copy with a replaced by b | `"car".replace("c", "b")` | `"bar"` |
| `find(x)` | First index, or -1 | `"banana".find("na")` | `2` |
| `count(x)` | Number of occurrences | `"banana".count("na")` | `2` |
| `split()` | List of words | `"a b c".split()` | `["a", "b", "c"]` |
| `join(list)` | String joining items | `"-".join(["x","y"])` | `"x-y"` |
| `startswith(x)` / `endswith(x)` | True or False | `"hello".startswith("he")` | `True` |
| `isalpha()` / `isdigit()` / `isalnum()` | Checks type of characters | `"123".isdigit()` | `True` |

`find()` returns -1 when the substring is missing, whereas `index()` raises an error.

## Immutability and rebuilding strings

```python
s = "hello"
# s[0] = "H"    -> TypeError: strings do not support item assignment
s = "H" + s[1:]
print(s)          # Hello
```

To change a string, build a new one. `replace()` also returns a new string; it does not modify the original.

## Traversing a string

```python
s = "mouse"
for ch in s:
    print(ch, end="*")
# m*o*u*s*e*

vowels = 0
for ch in s:
    if ch in "aeiou":
        vowels += 1
print(vowels)     # 3
```

## Worked program: count words and characters

```python
line = "the quick brown fox"
words = line.split()
print(len(words))                 # 4
print(len(line))                  # 19 (spaces included)
print("-".join(words))            # the-quick-brown-fox
print(line.title())               # The Quick Brown Fox
```

## Common mistakes

- Writing `s[0] = 'H'`. Strings are immutable; concatenate or use slicing.
- Using `s.find(x) == 0` and treating -1 as "not found at zero". Test `== -1` for missing.
- Forgetting that slicing stops before the end index: `s[0:8]` gives 8 characters, not 9.
- Assuming `split()` needs an argument; with no argument it splits on whitespace.

## Quick revision

Strings: sequences of characters, immutable. Index from 0 and -1. Slice `[start:stop:step]`, stop excluded. Operators: +, *, in, comparisons. Methods: upper, lower, strip, replace, find, count, split, join, startswith, isdigit. Traverse with for; build new strings instead of editing.
''',
            "resources": [
                {
                    "title": "NCERT — Computer Science, Class XI (Strings)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "Python 3 documentation — string methods",
                    "url": "https://docs.python.org/3/library/stdtypes.html#string-methods",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "String lengths and slicing result",
                    "description": "Use len() on two strings and subtract.",
                    "instructions": (
                        "What is the value of `len(\"Computer Science\") - "
                        "len(\"Science\")` in Python?"
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "cs",
                    "starter": "len(\"Computer Science\") = 16\nlen(\"Science\") = 7\nDifference = ?\n",
                    "solution": "len(\"Computer Science\") = 16 (8 letters + 1 space + 7 letters); 16 - 7 = 9",
                    "tests": "",
                    "answer_spec": {
                        "value": 9,
                        "tolerance": 0,
                        "unit": "",
                        "label": "Difference in lengths",
                        "decimals": 0,
                    },
                    "hints": ["Count the space in 'Computer Science' as one character."],
                    "points": 5,
                    "minutes": 3,
                    "tags": ["strings", "len"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 5 Assessment — Strings",
        "description": "Indexing, slicing, operators, methods and immutability.",
        "passing_score": 70,
        "questions": [
            {
                "content": "What is the output of `\"Python\"[-1]`?",
                "options": [
                    ("n", True),
                    ("P", False),
                    ("o", False),
                    ("Error", False),
                ],
                "explanation": "Index -1 gives the last character, which is 'n'.",
            },
            {
                "content": "What does `\"Computer\"[0:4]` return?",
                "options": [
                    ("Comp", True),
                    ("Compu", False),
                    ("ompu", False),
                    ("Computer", False),
                ],
                "explanation": "The slice takes indexes 0, 1, 2 and 3 and stops before 4: 'Comp'.",
            },
            {
                "content": "What does `\"banana\".count(\"na\")` return?",
                "options": [
                    ("2", True),
                    ("3", False),
                    ("1", False),
                    ("0", False),
                ],
                "explanation": "'na' occurs at positions 2 and 4, so the count is 2.",
            },
            {
                "content": "What does `\"a b c\".split()` return?",
                "options": [
                    ("['a', 'b', 'c']", True),
                    ("'abc'", False),
                    ("'a-b-c'", False),
                    ("3", False),
                ],
                "explanation": "split() with no argument breaks the string at whitespace and returns a list of words.",
            },
            {
                "content": "Which statement about Python strings is correct?",
                "options": [
                    ("They are immutable, so individual characters cannot be reassigned", True),
                    ("They can be changed character by character using index assignment", False),
                    ("They can hold only letters", False),
                    ("They are written inside curly braces", False),
                ],
                "explanation": "String characters cannot be changed in place; operations return new strings.",
            },
            {
                "content": "What does `\"hello\".find(\"z\")` return?",
                "options": [
                    ("-1", True),
                    ("0", False),
                    ("None", False),
                    ("Error", False),
                ],
                "explanation": "find() returns -1 when the substring is not present.",
            },
        ],
    },
    "projects": [],
}
