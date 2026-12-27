"""Module 7 — Dictionaries and Python Modules."""

MODULE = {
    "slug": "dictionaries-and-modules",
    "title": "Dictionaries and Python Modules",
    "description": (
        "Key-value pairs, dictionary methods and traversal, then using the math, "
        "random and statistics modules correctly."
    ),
    "objectives": [
        "Create dictionaries and access values safely",
        "Modify dictionaries and traverse keys, values and items",
        "Use functions from the math, random and statistics modules",
        "Write a small program that combines a dictionary with a module",
    ],
    "estimated_duration_minutes": 140,
    "lessons": [
        {
            "slug": "dictionaries-and-standard-modules",
            "title": "Dictionaries and the math, random and statistics Modules",
            "description": (
                "Hash-based key-value storage, methods with examples, and the "
                "module functions most asked in the CBSE paper."
            ),
            "difficulty": "intermediate",
            "minutes": 55,
            "tags": ["python", "dictionary", "modules", "math", "random", "statistics"],
            "objectives": [
                "Create and access dictionary items",
                "Use get, update, pop, keys, values and items",
                "Import and use math, random and statistics functions",
                "Avoid common dictionary and module errors",
            ],
            "content": r'''# Dictionaries and the math, random and statistics Modules

## Dictionaries

A **dictionary** stores data as **key: value** pairs inside curly braces. Instead of an index number, each value is reached through its key. Keys must be **immutable** (strings, numbers, tuples), and keys in one dictionary must be **unique**.

```python
marks = {"Aarav": 82, "Diya": 91, "Kabir": 76}
print(marks["Diya"])       # 91
```

### Accessing safely

Using `marks["Riya"]` for a missing key raises a **KeyError**. The `get()` method returns `None` or a default value instead.

```python
print(marks.get("Riya"))            # None
print(marks.get("Riya", 0))         # 0
print("Aarav" in marks)             # True
```

### Adding, changing and deleting

```python
marks["Riya"] = 88        # add a new pair
marks["Aarav"] = 85       # update an existing key
marks.update({"Diya": 93, "Kabir": 80})
marks.pop("Kabir")        # removes and returns 80
del marks["Riya"]         # removes the pair
```

### Methods

| Method | Returns |
|---|---|
| `keys()` | All keys |
| `values()` | All values |
| `items()` | All key-value pairs as tuples |
| `get(k, default)` | Value for k, or default if missing |
| `update(d2)` | Adds or updates pairs from d2 |
| `pop(k)` | Removes k and returns its value |
| `popitem()` | Removes and returns the last inserted pair |
| `clear()` | Empties the dictionary |
| `len(d)` | Number of pairs |

```python
d = {"a": 1, "b": 2, "c": 3}
print(len(d))           # 3
print(list(d.keys()))   # ['a', 'b', 'c']
print(sum(d.values()))  # 6
```

### Traversing a dictionary

```python
for name, score in marks.items():
    print(name, "scored", score)
```

By default `for k in marks:` gives the **keys**. To sort by key: `for name in sorted(marks):`. Dictionaries keep **insertion order** in modern Python.

### Nested dictionaries

```python
school = {"class11": {"Aarav": 82, "Diya": 91}, "class12": {"Kabir": 76}}
print(school["class11"]["Diya"])    # 91
```

## Modules

A **module** is a file of ready-made functions and values. Import it and use functions with the module name.

### math

```python
import math
print(math.sqrt(16))     # 4.0
print(math.ceil(4.2))    # 5
print(math.floor(4.8))   # 4
print(math.pow(2, 3))    # 8.0
print(math.pi)           # 3.141592653589793
```

### random

```python
import random
print(random.random())          # a float from 0.0 up to, but not including, 1.0
print(random.randint(1, 6))     # an integer from 1 to 6, both inclusive
print(random.choice(["red", "blue"]))   # one item from the sequence
```

The exact value of `random.random()` differs on each run, so questions ask for its **range**, not its value.

### statistics

```python
import statistics
data = [3, 7, 5]
print(statistics.mean(data))    # 5
print(statistics.median(data))  # 5
print(statistics.mode([1, 2, 2, 3]))   # 2
```

`from math import sqrt, pi` imports only the named functions, so you can write `sqrt(16)` without the `math.` prefix.

## Worked program: class averages with a dictionary and statistics

```python
import statistics

scores = {"Aarav": 82, "Diya": 91, "Kabir": 76, "Riya": 88}
marks = list(scores.values())
print("Class average:", statistics.mean(marks))      # 84.25
print("Median:", statistics.median(marks))           # 85.0
print("Highest:", max(scores, key=scores.get))       # Diya
```

## Common mistakes

- Using `d[key]` for a key that may be absent; use `get()`.
- Using a list as a dictionary key. Lists are mutable, so keys cannot be lists.
- Printing `d.items()` and assuming it is a list; wrap it with `list()` to display as a list of tuples.
- Calling `random.choice(6)`; it needs a sequence such as `range(6)` or a list.
- Forgetting to import the module before calling `math.sqrt()`.

## Quick revision

Dictionary: key-value pairs, curly braces, unique immutable keys, insertion order. Access: d[k], get(k, default), in. Modify: assign, update, pop, del. Views: keys, values, items. Modules: math (sqrt, ceil, floor, pow, pi), random (random 0-1, randint inclusive, choice), statistics (mean, median, mode). Import with import or from...import.
''',
            "resources": [
                {
                    "title": "NCERT — Computer Science, Class XI (Dictionaries)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "Python 3 documentation — math, random and statistics modules",
                    "url": "https://docs.python.org/3/library/math.html",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Sum of dictionary values",
                    "description": "Use values() and sum().",
                    "instructions": (
                        "For d = {'a': 3, 'b': 7, 'c': 5}, what is the value of "
                        "`sum(d.values())`?"
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "cs",
                    "starter": "d = {'a': 3, 'b': 7, 'c': 5}\nsum of values = 3 + 7 + 5 = ?\n",
                    "solution": "d.values() gives 3, 7, 5; their sum is 3 + 7 + 5 = 15",
                    "tests": "",
                    "answer_spec": {
                        "value": 15,
                        "tolerance": 0,
                        "unit": "",
                        "label": "Sum of values",
                        "decimals": 0,
                    },
                    "hints": ["Add the numbers stored against the three keys."],
                    "points": 5,
                    "minutes": 3,
                    "tags": ["dictionary", "modules"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 7 Assessment — Dictionaries and Modules",
        "description": "Dictionary access, methods, traversal and standard modules.",
        "passing_score": 70,
        "questions": [
            {
                "content": "Which of these can be a dictionary key in Python?",
                "options": [
                    ("A tuple of numbers", True),
                    ("A list of numbers", False),
                    ("A dictionary", False),
                    ("A set", False),
                ],
                "explanation": "Keys must be immutable; tuples qualify, while lists, dictionaries and sets do not.",
            },
            {
                "content": "For d = {'a': 1}, what does `d.get('b')` return?",
                "options": [
                    ("None", True),
                    ("KeyError", False),
                    ("0", False),
                    ("False", False),
                ],
                "explanation": "get() returns None for a missing key instead of raising KeyError.",
            },
            {
                "content": "What does `list(d.items())` give for d = {'a': 1, 'b': 2}?",
                "options": [
                    ("[('a', 1), ('b', 2)]", True),
                    ("['a', 'b']", False),
                    ("[1, 2]", False),
                    ("{'a': 1, 'b': 2}", False),
                ],
                "explanation": "items() gives key-value pairs as tuples; list() collects them in a list.",
            },
            {
                "content": "What does `math.floor(4.8)` return?",
                "options": [
                    ("4", True),
                    ("5", False),
                    ("4.8", False),
                    ("0", False),
                ],
                "explanation": "floor() gives the greatest integer not greater than the number, so 4.8 becomes 4.",
            },
            {
                "content": "The function `random.randint(1, 6)` returns:",
                "options": [
                    ("An integer from 1 to 6, including both 1 and 6", True),
                    ("A float from 1.0 to 6.0", False),
                    ("An integer from 1 to 5 only", False),
                    ("Always 6", False),
                ],
                "explanation": "randint(a, b) includes both endpoints.",
            },
            {
                "content": "What does `statistics.mean([3, 7, 5])` return?",
                "options": [
                    ("5", True),
                    ("7", False),
                    ("4", False),
                    ("15", False),
                ],
                "explanation": "(3 + 7 + 5) / 3 = 15 / 3 = 5.",
            },
        ],
    },
    "projects": [],
}
