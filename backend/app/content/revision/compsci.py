"""CBSE Class 11 Computer Science — one revision sheet per module."""

from ._build import F, P, sheet

COURSE_SLUG = "cbse-class-11-computer-science"

SHEETS = [
    sheet(
        "computer-systems-and-organisation",
        "Computer Systems and Number Systems — Revision Sheet",
        "Functional units, memory and number base conversions.",
        [
            ("Computer organisation", [
                P("Functional units: input unit, central processing unit (ALU + control unit), memory unit, output unit."),
                P("Primary memory: RAM (volatile, read/write) and ROM (permanent: PROM, EPROM, EEPROM). Cache memory is the fastest memory."),
                P("Secondary memory: hard disk, SSD, CD/DVD, pen drive, cloud storage — slower, larger, non-volatile."),
                P("Memory units: 1 byte = 8 bits; 1 KB = 1024 B; 1 MB = 1024 KB; 1 GB = 1024 MB; 1 TB = 1024 GB."),
                P("Software: system software (operating system, language translator, utilities) and application software (word processor, browser)."),
                P("Open source vs proprietary software: open source gives the source code and freedom to modify (Linux, Python); proprietary is closed (Windows, MS Word)."),
            ]),
            ("Number systems", [
                F("Binary to decimal: (1011)₂ = 1×2³ + 0×2² + 1×2¹ + 1×2⁰ = 11\nDecimal to binary: divide by 2 repeatedly, read remainders bottom-up"),
                F("Octal → decimal: digits × 8^n\nHex → decimal: digits × 16^n (A=10, B=11, ..., F=15)\nBinary → octal: group bits in 3s from the right\nBinary → hex: group bits in 4s from the right"),
                P("Example: (25)₁₀ = (11001)₂ = (31)₈ = (19)₁₆."),
                P("Character encoding: ASCII (7-bit/8-bit for English) and Unicode (covers all world scripts, UTF-8/UTF-16)."),
                P("Bits and bytes: an n-bit number can store 2^n different values."),
            ]),
        ],
        ["number-systems", "memory"],
    ),
    sheet(
        "boolean-logic-and-gates",
        "Boolean Logic and Logic Gates — Revision Sheet",
        "Laws, gates, truth tables and simplification.",
        [
            ("Boolean laws", [
                F("Identity: A + 0 = A ; A · 1 = A\nNull:     A + 1 = 1 ; A · 0 = 0\nIdempotent: A + A = A ; A · A = A\nComplement: A + A' = 1 ; A · A' = 0\nCommutative: A + B = B + A ; A · B = B · A\nAssociative: A + (B + C) = (A + B) + C\nDistributive: A · (B + C) = A·B + A·C\nAbsorption: A + A·B = A ; A · (A + B) = A\nDe Morgan: (A + B)' = A' · B' ; (A · B)' = A' + B'"),
                P("Other useful rules: A + A'·B = A + B; A · (A' + B) = A·B; double negation (A')' = A."),
            ]),
            ("Gates and truth tables", [
                F("AND:  Y = A · B    (Y = 1 only when both inputs are 1)\nOR:   Y = A + B    (Y = 1 when at least one input is 1)\nNOT:  Y = A'       (inverts the input)\nNAND: Y = (A·B)'   NOR: Y = (A+B)'\nXOR:  Y = A·B' + A'·B  (1 when inputs differ)\nXNOR: Y = A·B + A'·B'  (1 when inputs are equal)"),
                P("NAND and NOR are universal gates: any gate can be built from them alone."),
                P("NOT from NAND: join both inputs of a NAND. AND from NAND: NAND followed by a NAND inverter."),
                P("NAND gate truth table: 00→1, 01→1, 10→1, 11→0. NOR: 00→1, 01→0, 10→0, 11→0."),
                P("XOR is 1 when the number of 1 inputs is odd; XNOR is 1 when it is even."),
            ]),
            ("Simplifying expressions", [
                P("Sum of Products (SOP): OR of AND terms (e.g. A'B + AB'). Product of Sums (POS): AND of OR terms."),
                P("Minterm: a product term with every variable (A'B is a minterm for two variables). Maxterm: a sum term with every variable."),
                P("Steps: draw the truth table, write a minterm for each output 1, then OR them and simplify with Boolean laws."),
                P("Example: F(A,B) = (A + B)' + A·B = A'·B' + A·B (XNOR)."),
                P("Odd-parity generator output is 1 when the input has an odd number of 1s — that is the XOR of all inputs."),
            ]),
        ],
        ["logic-gates", "boolean-laws"],
    ),
    sheet(
        "python-basics",
        "Python Basics: Variables, Data Types and Operators — Revision Sheet",
        "Tokens, data types, operators and input/output.",
        [
            ("Tokens and data types", [
                P("Tokens: keywords, identifiers, literals, operators and punctuators. Keywords are reserved words (e.g. if, for, def, None, True)."),
                P("Identifier rules: starts with a letter or underscore, no spaces, case sensitive, not a keyword."),
                P("Immutable types: int, float, bool, complex, str, tuple. Mutable types: list, dict, set."),
                P("Numeric types: int (whole number), float (decimal), complex (a + bj), bool (True/False)."),
                P("Type conversion: int('5'), float('2.5'), str(10), bool(0). Explicit conversion is done by the programmer; implicit conversion is automatic."),
            ]),
            ("Operators", [
                F("Arithmetic: +  -  *  /  // (floor)  % (remainder)  ** (power)\nRelational: ==  !=  >  <  >=  <=\nLogical: and  or  not\nMembership: in  not in\nIdentity: is  is not\nBitwise: &  |  ^  ~  <<  >>"),
                P("Operator precedence (high to low): **, unary + −, * / // %, + −, comparisons, not, and, or."),
                F("Example: 7 // 2 = 3,  7 % 2 = 1,  2 ** 3 = 8,  'a' in 'cat' = True,  10 / 4 = 2.5"),
                P("The input() function always returns a string — convert it: n = int(input('Enter n: '))."),
                P("print() with sep and end: print('a', 'b', sep='-', end='!') → a-b!"),
            ]),
        ],
        ["operators", "data-types"],
    ),
    sheet(
        "control-flow-and-algorithms",
        "Algorithms, Flowcharts and Control Flow — Revision Sheet",
        "Algorithm steps, flowchart symbols, decisions and loops.",
        [
            ("Algorithms and flowcharts", [
                P("Algorithm: a finite step-by-step process to solve a problem; it must be clear, finite, definite, effective and have input and output."),
                P("Flowchart symbols: oval (start/end), parallelogram (input/output), rectangle (process), diamond (decision), circle (connector), arrow (flow line)."),
                P("Pseudocode is structured English that looks like code without the rules of a language."),
                P("Three control structures: sequence, selection (if) and iteration (loop)."),
            ]),
            ("Selection and loops", [
                F("if condition:\n    statement(s)\nelif another_condition:\n    statement(s)\nelse:\n    statement(s)"),
                F("for i in range(start, stop, step):\n    statements        # stop is not included\n\nwhile condition:\n    statements\n    update          # or the loop never ends"),
                P("break exits the loop immediately; continue skips the rest of the current iteration; the else part of a loop runs when the loop ends without break."),
                P("range(5) gives 0,1,2,3,4. range(1, 10, 2) gives 1,3,5,7,9."),
                P("Example — sum of first n natural numbers: total = 0; for i in range(1, n + 1): total += i."),
            ]),
            ("Loop patterns", [
                F("Sum:      total = 0; for i in range(1, n + 1): total += i\nFactorial: fact = 1; for i in range(1, n + 1): fact *= i\nCount digits: n = int(input()); c = 0\nwhile n > 0: c += 1; n //= 10"),
                P("A nested loop runs the inner loop completely for each value of the outer loop."),
                P("Pattern printing: the outer loop controls the rows and the inner loop controls the columns."),
            ]),
        ],
        ["flowcharts", "loops"],
    ),
    sheet(
        "strings",
        "Strings — Revision Sheet",
        "Indexing, slicing, operators and common methods.",
        [
            ("Basics", [
                P("Strings are immutable sequences of characters inside single, double or triple quotes."),
                P("Index from the left starts at 0; from the right starts at −1. s[-1] is the last character."),
                F("Slicing: s[start:stop:step]  (stop is excluded)\n'COMPUTER'[1:4] = 'OMP'   'COMPUTER'[::-1] = 'RETUPMOC'   'PYTHON'[0:6:2] = 'PTO'"),
                P("Operations: + joins strings, * repeats them, in / not in check membership, comparison is lexicographic (by ASCII)."),
                P("Traversal: for ch in s: print(ch) visits every character in order."),
            ]),
            ("Methods", [
                F("len(s)  s.upper()  s.lower()  s.strip()  s.lstrip()  s.rstrip()\ns.find('a')  s.index('a')  s.count('a')\ns.replace(old, new)  s.startswith('a')  s.endswith('a')\ns.split(',')  s.split()  ' '.join(list)  s.isalpha()  s.isdigit()  s.isalnum()  s.title()"),
                P("split() breaks a string into a list; join() builds a string from a list: '-'.join(['a', 'b']) → 'a-b'."),
                P("find() returns −1 if not found; index() raises a ValueError if not found."),
                P("f-strings: f'Hello {name}, you are {age}' — the cleanest way to format output."),
                P("Example: count vowels: sum(1 for ch in s.lower() if ch in 'aeiou')."),
            ]),
        ],
        ["string-slicing", "string-methods"],
    ),
    sheet(
        "lists-and-tuples",
        "Lists and Tuples — Revision Sheet",
        "List methods, slicing, aliasing and tuples.",
        [
            ("Lists", [
                P("List: an ordered, mutable sequence written in square brackets. It can hold different types and even nested lists."),
                F("lst = [10, 20, 30, 40]\nlst[1] = 20   lst[-1] = 40   lst[1:3] = [20, 30]   lst[::2] = [10, 30]"),
                F("Methods:\nlst.append(x)       add one item at the end\nlst.extend([x, y])  add several items\nlst.insert(i, x)    insert at index i\nlst.remove(x)       remove the first x (error if missing)\nlst.pop() / lst.pop(i)  remove and return an item\nlst.index(x)  lst.count(x)  lst.sort()  lst.reverse()\ndel lst[i]  del lst[1:3]   lst.clear()"),
                P("Aliasing: b = a makes both names point to the same list; a change through one is visible through the other."),
                P("Copying: b = a[:] or b = list(a) or b = a.copy() creates an independent copy."),
                P("Membership: 'x in a'. Iteration: for item in a. List of lists: m[i][j] is the j-th item of the i-th row."),
            ]),
            ("Tuples", [
                P("Tuple: an ordered, immutable sequence written in round brackets: t = (1, 2, 3) or t = 1, 2, 3."),
                P("A one-item tuple needs a comma: (5,). A tuple without brackets: a, b = 1, 2."),
                P("Tuple methods: count(x), index(x). Slicing, indexing, in, len and + / * work as with lists."),
                P("Tuple assignment: a, b = b, a swaps two values. A tuple cannot be changed after creation."),
                P("Tuples are used for fixed records and as dictionary keys; lists cannot be dictionary keys."),
            ]),
        ],
        ["list-methods", "tuples"],
    ),
    sheet(
        "dictionaries-and-modules",
        "Dictionaries and Python Modules — Revision Sheet",
        "Dictionary operations and using modules.",
        [
            ("Dictionaries", [
                P("Dictionary: a mapping of key → value in curly brackets; keys must be immutable and unique, order is insertion order."),
                F("d = {'a': 1, 'b': 2}\nd['c'] = 3        add a key\nd['a']            access (KeyError if missing)\nd.get('x', 0)     access with a default\nd.keys()  d.values()  d.items()\n'd' in d          membership on keys\ndel d['a']  d.pop('b')  len(d)"),
                P("Iterating: for k in d: uses keys; for k, v in d.items(): uses keys and values together."),
                P("A nested dictionary holds another dictionary as a value: d['a']['b']."),
                P("A KeyError means the key is not present; get() avoids it by returning a default."),
            ]),
            ("Modules", [
                F("import math:            math.sqrt(16), math.pi, math.floor(2.7), math.pow(2, 3)\nimport random:          random.random(), random.randint(1, 6), random.choice(lst)\nimport statistics:      statistics.mean(data), statistics.median(data), statistics.mode(data)\nfrom math import sqrt  # then sqrt(16) directly\nimport math as m       # then m.sqrt(16)"),
                P("A module is a Python file (.py) containing functions, classes and variables; it is imported with import."),
                P("A random module: random() gives a float between 0 and 1; randint(a, b) includes both ends; choice() picks one item from a sequence."),
                P("Standard library modules come with Python; a user-defined module is a file you write and import in the same folder."),
                P("The math module has sqrt, pi, floor, ceil, pow. The statistics module has mean, median, mode."),
            ]),
        ],
        ["dictionary", "modules"],
    ),
    sheet(
        "society-law-and-ethics",
        "Society, Law and Ethics — Revision Sheet",
        "Digital safety, cyber crime, intellectual property and cyber laws.",
        [
            ("Digital safety and etiquette", [
                P("Digital footprint: the record of a person's online activity; it stays online and can be searched."),
                P("Netiquette: polite and responsible behaviour online — no abuse, no spamming, respect privacy and others' work."),
                P("e-Waste: discarded computers and electronics; should be recycled through authorised centres because of toxic materials."),
                P("Online privacy: sharing personal data only with trusted sites; using strong and different passwords; cookies track browsing."),
            ]),
            ("Cyber crime and security", [
                P("Cyber crime: crime committed using computers or the internet — hacking, identity theft, phishing, online fraud, cyberbullying, ransomware."),
                P("Phishing: fake emails or sites that trick users into giving passwords or card details. Hacking: unauthorised access to a system."),
                P("Malware: malicious software — virus, worm, Trojan, spyware, ransomware. Antivirus software detects and removes it."),
                P("Firewall filters network traffic. Encryption turns readable data into code; decryption turns it back. A digital signature verifies the sender."),
                P("Cyber forensics: collecting and analysing digital evidence to investigate cyber crime."),
            ]),
            ("Intellectual property and laws", [
                P("Intellectual property: creations of the mind — copyright (literary, artistic work), patent (inventions), trademark (brand marks), trade secrets."),
                P("Licenses: proprietary (all rights reserved), open source (source code free to use and modify). MIT allows almost anything; GPL requires modified software to stay under GPL."),
                P("The Information Technology Act, 2000 deals with cyber crime and electronic commerce in India; the main offences are unauthorised access, data theft, fraud and obscene content."),
                P("Ethics: doing the right thing even when no one enforces it — no piracy, no plagiarism, respect privacy and give credit to sources."),
            ]),
        ],
        ["cyber-security", "ipr", "it-act"],
    ),
]
