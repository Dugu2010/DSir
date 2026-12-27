"""Module 4 — Algorithms, Flowcharts and Control Flow."""

MODULE = {
    "slug": "control-flow-and-algorithms",
    "title": "Algorithms, Flowcharts and Control Flow",
    "description": (
        "Steps in problem solving, pseudocode and flowcharts, conditional "
        "statements, while and for loops, range(), break and continue, and "
        "nested loops with dry runs."
    ),
    "objectives": [
        "Write algorithms and draw flowcharts for simple problems",
        "Use if, elif and else for decisions",
        "Write while and for loops, including nested loops",
        "Dry-run a loop to find its output",
    ],
    "estimated_duration_minutes": 160,
    "lessons": [
        {
            "slug": "decisions-and-loops-in-python",
            "title": "Decisions, Loops and Dry Runs",
            "description": (
                "From an algorithm on paper to Python code: conditions, while and "
                "for loops, range, jump statements and step-by-step dry runs."
            ),
            "difficulty": "beginner",
            "minutes": 60,
            "tags": ["python", "control-flow", "loops", "algorithm", "flowchart"],
            "objectives": [
                "Explain the steps of problem solving",
                "Write if/elif/else chains correctly",
                "Use while and for loops with range()",
                "Dry-run a loop accurately",
            ],
            "content": r'''# Decisions, Loops and Dry Runs

## Problem solving

A program is a plan of steps. The stages are: **understand the problem**, **identify inputs and outputs**, **design an algorithm**, **code it**, **test it**.

An **algorithm** is a finite sequence of clear steps. A **flowchart** draws them with standard symbols: oval for start/end, parallelogram for input/output, rectangle for a process, diamond for a decision, and arrows for flow.

Example: algorithm to find the larger of two numbers.

```text
Step 1: Read a, b
Step 2: If a > b, print a
Step 3: Otherwise, print b
Step 4: Stop
```

**Pseudocode** mixes English and code-like words:

```text
INPUT a, b
IF a > b THEN
    PRINT a
ELSE
    PRINT b
END IF
```

## Conditional statements

```python
marks = int(input("Marks: "))
if marks >= 90:
    grade = "A"
elif marks >= 75:
    grade = "B"
elif marks >= 60:
    grade = "C"
else:
    grade = "Needs practice"
print(grade)
```

- Python checks conditions **in order** and runs only the first true branch.
- **Indentation** (four spaces) defines the block; Python does not use braces for blocks.
- Use `==` for comparison, not `=`.

## while loop

Repeats while a condition is true. Use it when the number of repetitions is not known in advance.

```python
total = 0
n = 1
while n <= 10:
    total = total + n
    n = n + 1
print(total)
```

**Dry run:**

| Step | n | total | Condition n <= 10 |
|---|---|---|---|
| start | 1 | 0 | True |
| 1 | 2 | 1 | True |
| 2 | 3 | 3 | True |
| ... | ... | ... | ... |
| 9 | 11 | 55 | False, loop ends |

Output: **55**. A loop that never ends (forgetting `n = n + 1`) is an **infinite loop**.

## for loop and range()

Repeats over a sequence. `range(stop)` gives 0 to stop-1; `range(start, stop)` gives start to stop-1; `range(start, stop, step)` advances by step.

```python
for i in range(1, 6):
    print(i, end=" ")
# Output: 1 2 3 4 5

for i in range(10, 0, -2):
    print(i, end=" ")
# Output: 10 8 6 4 2
```

## break and continue

- `break` leaves the loop at once.
- `continue` skips the rest of the current round and starts the next one.

```python
for n in range(1, 10):
    if n == 4:
        continue
    if n == 7:
        break
    print(n, end=" ")
# Output: 1 2 3 5 6
```

n = 4 is skipped by continue; n = 7 stops the loop before printing.

The `else:` part of a loop runs only if the loop finished without `break`.

## Nested loops

A loop inside another loop runs fully for each round of the outer loop.

```python
for r in range(1, 4):
    for c in range(1, 4):
        print(r * c, end=" ")
    print()
```

Output:

```text
1 2 3
2 4 6
3 6 9
```

The inner loop runs 3 times for each of the 3 outer rounds: 3 × 3 = 9 prints.

## Common mistakes

- Forgetting to update the loop variable in a while loop, causing an infinite loop.
- Using `if` instead of `elif` for grades, so several branches run or later ones overwrite earlier ones.
- Thinking `range(1, 6)` includes 6. It stops at 5.
- Putting the body of an `if` or `for` at the wrong indentation.

## Quick revision

Problem solving: understand, design, code, test. Flowchart symbols: oval, parallelogram, rectangle, diamond. if/elif/else checks in order; indentation defines blocks. while: condition-based, update the variable. for: sequence-based; range(start, stop, step) excludes stop. break exits, continue skips, loop else runs without break. Nested loops multiply the rounds.
''',
            "resources": [
                {
                    "title": "NCERT — Computer Science, Class XI (Flow of Control)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "Python 3 documentation — more control flow tools",
                    "url": "https://docs.python.org/3/tutorial/controlflow.html",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Dry run of a while loop",
                    "description": "Trace the loop that adds 1 to 10.",
                    "instructions": (
                        "What does this program print?\n\n"
                        "total = 0\nn = 1\nwhile n <= 10:\n    total = total + n\n"
                        "    n = n + 1\nprint(total)"
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "cs",
                    "starter": "total = 0, n = 1\nEach round adds n and increments n until n = 11\nOutput = ?\n",
                    "solution": "The loop adds 1 + 2 + ... + 10 = 55, then n becomes 11 and the loop stops. Output: 55",
                    "tests": "",
                    "answer_spec": {
                        "value": 55,
                        "tolerance": 0,
                        "unit": "",
                        "label": "Output",
                        "decimals": 0,
                    },
                    "hints": ["List the values added: 1, 2, 3, ... 10.", "Use the formula n(n+1)/2 for a quick check."],
                    "points": 10,
                    "minutes": 5,
                    "tags": ["while", "dry-run"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 4 Assessment — Control Flow",
        "description": "Algorithms, conditionals, loops, range, break and continue.",
        "passing_score": 70,
        "questions": [
            {
                "content": "What does `range(2, 8, 2)` produce?",
                "options": [
                    ("2, 4, 6", True),
                    ("2, 4, 6, 8", False),
                    ("2, 3, 4, 5, 6, 7", False),
                    ("4, 6, 8", False),
                ],
                "explanation": "range(start, stop, step) begins at 2, stops before 8, and steps by 2: 2, 4, 6.",
            },
            {
                "content": "Which symbol is used for a decision in a flowchart?",
                "options": [
                    ("Diamond", True),
                    ("Rectangle", False),
                    ("Parallelogram", False),
                    ("Oval", False),
                ],
                "explanation": "A diamond shows a condition with branches for yes and no.",
            },
            {
                "content": "What is printed by:\nfor i in range(1, 5):\n    if i == 3:\n        break\n    print(i, end=' ')",
                "options": [
                    ("1 2", True),
                    ("1 2 4", False),
                    ("1 2 3", False),
                    ("1 2 3 4", False),
                ],
                "explanation": "The loop stops when i becomes 3, before printing it, so only 1 and 2 are printed.",
            },
            {
                "content": "A while loop that never changes its condition variable causes:",
                "options": [
                    ("An infinite loop", True),
                    ("A syntax error", False),
                    ("The loop to run once", False),
                    ("The loop to run zero times", False),
                ],
                "explanation": "If the condition never becomes False, the loop repeats forever.",
            },
            {
                "content": "How many times does the inner loop body run in a nested loop where the outer loop runs 4 times and the inner loop runs 5 times each round?",
                "options": [
                    ("20", True),
                    ("9", False),
                    ("4", False),
                    ("5", False),
                ],
                "explanation": "For each of the 4 outer rounds the inner body runs 5 times: 4 × 5 = 20.",
            },
            {
                "content": "In an if/elif/else chain, when several conditions are true:",
                "options": [
                    ("Only the first true branch runs", True),
                    ("All true branches run", False),
                    ("Only the last true branch runs", False),
                    ("The else branch runs too", False),
                ],
                "explanation": "Python evaluates conditions from top to bottom and executes only the first branch that is true.",
            },
        ],
    },
    "projects": [],
}
