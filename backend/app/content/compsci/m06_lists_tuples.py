"""Module 6 — Lists and Tuples."""

MODULE = {
    "slug": "lists-and-tuples",
    "title": "Lists and Tuples",
    "description": (
        "Mutable lists and their methods, slicing and nesting, list operations "
        "and built-in functions, then immutable tuples, packing and unpacking."
    ),
    "objectives": [
        "Create and modify lists using indexing, slicing and methods",
        "Use list operations and built-in functions",
        "Explain tuples, their immutability and use cases",
        "Choose between a list and a tuple",
    ],
    "estimated_duration_minutes": 150,
    "lessons": [
        {
            "slug": "lists-tuples-and-their-methods",
            "title": "Lists, Tuples and Their Methods",
            "description": (
                "Appending, inserting, deleting and sorting lists; negative "
                "indexing, nested lists, tuple packing and unpacking, with a "
                "worked marks-analysis program."
            ),
            "difficulty": "beginner",
            "minutes": 55,
            "tags": ["python", "lists", "tuples", "methods"],
            "objectives": [
                "Create, index and slice lists",
                "Modify lists with append, extend, insert, remove, pop and sort",
                "Use built-in functions on sequences",
                "Create tuples and explain why they are immutable",
            ],
            "content": r'''# Lists, Tuples and Their Methods

## Lists

A **list** is an ordered, **mutable** sequence of items, written in square brackets. Items may be of different types.

```python
marks = [82, 91, 76, 88]
mixed = [1, "two", 3.0, True]
```

**Indexing and slicing** work like strings: `marks[0]` is 82, `marks[-1]` is 88, `marks[1:3]` is `[91, 76]`, and `marks[::-1]` reverses the list.

### Changing a list

Lists can be modified in place because they are mutable.

```python
marks = [82, 91, 76, 88]
marks[0] = 85          # change one item
marks.append(95)       # add at the end        -> [85, 91, 76, 88, 95]
marks.insert(1, 70)    # insert at index 1     -> [85, 70, 91, 76, 88, 95]
marks.remove(70)       # remove first 70
last = marks.pop()     # remove and return the last item (95)
marks.extend([60, 65]) # add several items at once
marks.sort()           # ascending order
marks.reverse()        # reverse the current order
```

| Method | Use |
|---|---|
| `append(x)` | Add one item at the end |
| `extend(iterable)` | Add all items of another sequence |
| `insert(i, x)` | Insert x before index i |
| `remove(x)` | Remove the first x (error if missing) |
| `pop()` / `pop(i)` | Remove and return the last item or item at i |
| `index(x)` | First position of x (error if missing) |
| `count(x)` | Number of times x appears |
| `sort()` / `reverse()` | Sort or reverse the list in place |
| `clear()` | Remove all items |

### Operators and built-in functions

```python
a = [1, 2]
b = [3, 4]
print(a + b)        # [1, 2, 3, 4]  concatenation
print(a * 2)        # [1, 2, 1, 2]  repetition
print(2 in a)       # True          membership

nums = [4, 9, 2, 7]
print(len(nums))    # 4
print(sum(nums))    # 22
print(max(nums))    # 9
print(min(nums))    # 2
print(sorted(nums)) # [2, 4, 7, 9] as a new list
```

`sorted(nums)` returns a new list and leaves `nums` unchanged; `nums.sort()` changes the list itself and returns `None`.

### Nested lists

A list can contain lists. Access uses two indexes.

```python
students = [["Aarav", 82], ["Diya", 91]]
print(students[1][0])    # Diya
print(students[1][1])    # 91
```

### Traversing a list

```python
marks = [82, 91, 76]
for m in marks:
    print(m, end=" ")     # 82 91 76
```

## Tuples

A **tuple** is an ordered, **immutable** sequence written in round brackets. Once created, its items cannot be changed.

```python
t = (10, 20, 30)
single = (5,)          # a one-item tuple needs a comma
empty = ()
```

Indexing and slicing work as in lists: `t[0]` is 10, `t[1:]` is `(20, 30)`. Methods available are only `count(x)` and `index(x)`, because others would modify the tuple.

```python
# t[0] = 99    -> TypeError
print(t.count(20))    # 1
print(t.index(30))    # 2
```

**Packing and unpacking:**

```python
point = 3, 4            # packing
x, y = point            # unpacking
print(x, y)             # 3 4
```

Built-ins also work: `len(t)`, `max(t)`, `min(t)`, `sum(t)`.

### List or tuple?

Use a **list** when the collection must change (adding a new student, updating marks). Use a **tuple** when the collection is fixed and should not be modified, such as the days of the week or a function returning several fixed values. Tuples are also allowed as dictionary keys because they are immutable. Memory for tuples is generally lighter.

## Worked program: marks analysis

```python
marks = [82, 91, 76, 88, 69]
print("Highest:", max(marks))
print("Lowest :", min(marks))
print("Average:", sum(marks) / len(marks))

passed = []
for m in marks:
    if m >= 75:
        passed.append(m)
print("Distinction list:", passed)    # [82, 91, 76, 88]
```

## Common mistakes

- Writing `l = l.append(5)`; `append()` returns `None`. Use `l.append(5)` alone.
- Confusing `sort()` (in place, returns None) with `sorted()` (new list).
- Expecting `remove(x)` to delete all copies of x; it deletes only the first.
- Writing a one-item tuple without a comma: `(5)` is just the number 5.
- Trying to assign to a tuple item; tuples are immutable.

## Quick revision

List: ordered, mutable, square brackets. Methods: append, extend, insert, remove, pop, index, count, sort, reverse, clear. Operators: +, *, in. Built-ins: len, sum, max, min, sorted. Nested lists: two indexes. Tuple: ordered, immutable, round brackets, comma for one item; only count and index; packing and unpacking; usable as dictionary keys.
''',
            "resources": [
                {
                    "title": "NCERT — Computer Science, Class XI (Lists and Tuples)",
                    "url": "https://ncert.nic.in/textbook.php",
                    "resource_type": "textbook",
                },
                {
                    "title": "Python 3 documentation — data structures",
                    "url": "https://docs.python.org/3/tutorial/datastructures.html",
                    "resource_type": "reference",
                },
            ],
            "exercises": [
                {
                    "title": "Range of a list using max and min",
                    "description": "Compute max(nums) - min(nums).",
                    "instructions": (
                        "For nums = [3, 1, 4, 1, 5], what is the value of "
                        "`max(nums) - min(nums)`?"
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "cs",
                    "starter": "nums = [3, 1, 4, 1, 5]\nmax(nums) = ?\nmin(nums) = ?\nDifference = ?\n",
                    "solution": "max(nums) = 5, min(nums) = 1, so 5 - 1 = 4",
                    "tests": "",
                    "answer_spec": {
                        "value": 4,
                        "tolerance": 0,
                        "unit": "",
                        "label": "max - min",
                        "decimals": 0,
                    },
                    "hints": ["Find the largest and the smallest number in the list."],
                    "points": 5,
                    "minutes": 3,
                    "tags": ["lists", "built-ins"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 6 Assessment — Lists and Tuples",
        "description": "List methods, operations, nesting and tuples.",
        "passing_score": 70,
        "questions": [
            {
                "content": "Which list method adds an item at the end?",
                "options": [
                    ("append()", True),
                    ("insert()", False),
                    ("extend()", False),
                    ("add()", False),
                ],
                "explanation": "append(x) adds one item at the end; insert() places an item at a given index.",
            },
            {
                "content": "After `l = [1, 2, 3]; l.insert(1, 9)`, the list is:",
                "options": [
                    ("[1, 9, 2, 3]", True),
                    ("[9, 1, 2, 3]", False),
                    ("[1, 2, 9, 3]", False),
                    ("[1, 2, 3, 9]", False),
                ],
                "explanation": "insert(1, 9) puts 9 before index 1, so the result is [1, 9, 2, 3].",
            },
            {
                "content": "Which tuple is correctly written as a single-item tuple?",
                "options": [
                    ("(5,)", True),
                    ("(5)", False),
                    ("[5]", False),
                    ("{5}", False),
                ],
                "explanation": "A one-item tuple needs a trailing comma; (5) is just the integer 5.",
            },
            {
                "content": "Which method is available for tuples?",
                "options": [
                    ("count()", True),
                    ("append()", False),
                    ("sort()", False),
                    ("pop()", False),
                ],
                "explanation": "Tuples are immutable, so only non-modifying methods count() and index() are available.",
            },
            {
                "content": "What does `sorted([4, 1, 3])` do to the original list?",
                "options": [
                    ("Returns a new sorted list and leaves the original unchanged", True),
                    ("Sorts the original list in place", False),
                    ("Removes the smallest item", False),
                    ("Returns None", False),
                ],
                "explanation": "sorted() builds a new list; list.sort() sorts in place and returns None.",
            },
            {
                "content": "For a 2D list students = [['Aarav', 82], ['Diya', 91]], what is students[1][0]?",
                "options": [
                    ("Diya", True),
                    ("Aarav", False),
                    ("91", False),
                    ("82", False),
                ],
                "explanation": "The first index picks the second inner list, and the second index picks its first item.",
            },
        ],
    },
    "projects": [],
}
