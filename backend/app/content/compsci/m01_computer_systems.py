"""Module 1 — Computer Systems and Number Systems."""

MODULE = {
    "slug": "computer-systems-and-organisation",
    "title": "Computer Systems and Number Systems",
    "description": (
        "Hardware, CPU, memory and software, then binary, octal, decimal and "
        "hexadecimal conversions and character encoding with ASCII, ISCII and "
        "Unicode."
    ),
    "objectives": [
        "Describe the functional units of a computer and types of software",
        "Explain memory units and operating system functions",
        "Convert between binary, octal, decimal and hexadecimal",
        "Explain ASCII, ISCII and Unicode",
    ],
    "estimated_duration_minutes": 150,
    "lessons": [
        {
            "slug": "computer-organization-and-number-systems",
            "title": "Computer Organisation and Number Systems",
            "description": (
                "CPU, memory, input and output, software types, and step-by-step "
                "number conversion with worked examples."
            ),
            "difficulty": "beginner",
            "minutes": 55,
            "tags": ["hardware", "memory", "number-system", "ascii", "unicode"],
            "objectives": [
                "Explain the block structure of a computer",
                "Compare system and application software and list OS functions",
                "Convert numbers between bases 2, 8, 10 and 16",
                "Describe character encoding with ASCII, ISCII and Unicode",
            ],
            "content": r'''# Computer Organisation and Number Systems

## Block structure of a computer

A computer takes **input**, processes it, stores it and gives **output**. The main units are:

- **Input unit:** keyboard, mouse, scanner, microphone, touch screen.
- **Central Processing Unit (CPU):** the brain. It has the **Arithmetic Logic Unit (ALU)**, which does calculations and comparisons, the **Control Unit (CU)**, which directs operations, and **registers** that hold data temporarily.
- **Memory unit:** **primary memory** (RAM and ROM) and **secondary memory** (hard disk, SSD, pen drive, DVD).
- **Output unit:** monitor, printer, speakers.

## Memory units

| Unit | Value |
|---|---|
| 1 byte | 8 bits |
| 1 kilobyte (KB) | 1024 bytes |
| 1 megabyte (MB) | 1024 KB |
| 1 gigabyte (GB) | 1024 MB |
| 1 terabyte (TB) | 1024 GB |

**RAM** is volatile: its contents vanish when power goes off. **ROM** is non-volatile and stores start-up instructions. **Cache** is very fast memory close to the CPU.

## Software

- **System software:** the **operating system** (Windows, Linux, macOS) and utility programs. The OS manages hardware, files, memory, processes and the user interface.
- **Application software:** programs that do the user's work, such as word processors, browsers or a school marks program.
- **Utilities:** virus scanners, backup tools, disk cleaners.

## Number systems

| System | Base | Digits used |
|---|---|---|
| Binary | 2 | 0, 1 |
| Octal | 8 | 0 to 7 |
| Decimal | 10 | 0 to 9 |
| Hexadecimal | 16 | 0 to 9 and A to F (A=10, B=11, C=12, D=13, E=14, F=15) |

### Decimal to binary (repeated division)

To convert decimal 13 to binary, divide by 2 and record remainders until the quotient is 0. Read remainders **from bottom to top**.

```text
13 / 2 = 6, remainder 1
 6 / 2 = 3, remainder 0
 3 / 2 = 1, remainder 1
 1 / 2 = 0, remainder 1
Reading upward: 1101
```

So (13)10 = (1101)2.

### Binary to decimal (positional value)

```text
(1101)2 = 1×2^3 + 1×2^2 + 0×2^1 + 1×2^0
        = 8 + 4 + 0 + 1 = 13
```

### Binary to octal and hexadecimal

Group bits from the **right**: groups of **3** for octal, groups of **4** for hex, adding leading zeros if needed.

```text
(11010110)2 -> octal: 011 010 110 = 3 2 6 = (326)8
(11010110)2 -> hex:   1101 0110 = D 6 = (D6)16
```

Convert octal or hex to binary by doing the reverse: each octal digit becomes 3 bits, each hex digit becomes 4 bits.

### Decimal to octal and hex

Divide repeatedly by 8 or 16, recording remainders. For example, 250 in octal:

```text
250 / 8 = 31, remainder 2
 31 / 8 = 3,  remainder 7
  3 / 8 = 0,  remainder 3
Reading upward: (372)8
```

## Character encoding

Computers store letters as numbers. **ASCII** is a 7-bit code representing 128 characters (0-127), for example A = 65, a = 97, 0 = 48. **ISCII** (Indian Standard Code for Information Interchange) supports Indian scripts. **Unicode** covers almost every script in the world and is the modern standard, with UTF-8 a common encoding form. ASCII is a subset of Unicode.

## Common mistakes

- Reading binary remainders from top to bottom in the division method. Read them from bottom to top.
- Forgetting to pad a binary number with leading zeros before grouping into threes or fours.
- Calling application software "operating system". The OS is system software.
- Confusing bits and bytes: 8 bits = 1 byte.

## Quick revision

Input -> CPU (ALU, CU, registers) + memory -> output. 1 KB = 1024 bytes. RAM volatile; ROM non-volatile. System software (OS) vs application software. Bases: 2, 8, 10, 16. Decimal to binary: divide by 2, remainders bottom-up. Binary to decimal: powers of 2. Group 3 bits for octal, 4 for hex. ASCII 7-bit, 128 characters; Unicode covers all scripts.
''',
            "resources": [
                {
                    "title": "NCERT — Computer Science, Class XI (Chapter 1)",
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
                    "title": "Binary to decimal conversion",
                    "description": "Convert the binary number 1101 to decimal.",
                    "instructions": "What is the decimal value of the binary number 1101?",
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "cs",
                    "starter": "(1101)2 = 1x2^3 + 1x2^2 + 0x2^1 + 1x2^0 = ?\n",
                    "solution": "1x8 + 1x4 + 0x2 + 1x1 = 8 + 4 + 0 + 1 = 13",
                    "tests": "",
                    "answer_spec": {
                        "value": 13,
                        "tolerance": 0,
                        "unit": "",
                        "label": "Decimal value",
                        "decimals": 0,
                    },
                    "hints": ["Use powers of 2 from right to left: 1, 2, 4, 8."],
                    "points": 5,
                    "minutes": 3,
                    "tags": ["number-system", "binary"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 1 Assessment — Computer Systems and Organisation",
        "description": "Hardware, memory, software, number systems and encoding.",
        "passing_score": 70,
        "questions": [
            {
                "content": "Which part of the CPU performs addition and comparison?",
                "options": [
                    ("Arithmetic Logic Unit", True),
                    ("Control Unit", False),
                    ("Hard disk", False),
                    ("RAM", False),
                ],
                "explanation": "The ALU carries out arithmetic operations and logical comparisons; the Control Unit directs operations.",
            },
            {
                "content": "1 KB (as used in memory measurement) equals:",
                "options": [
                    ("1024 bytes", True),
                    ("1000 bytes", False),
                    ("1024 bits", False),
                    ("8 bytes", False),
                ],
                "explanation": "Memory units use powers of 2: 1 KB = 1024 bytes.",
            },
            {
                "content": "Which memory loses its contents when the computer is switched off?",
                "options": [
                    ("RAM", True),
                    ("ROM", False),
                    ("Hard disk", False),
                    ("Pen drive", False),
                ],
                "explanation": "RAM is volatile; ROM and secondary storage keep data without power.",
            },
            {
                "content": "The decimal number 13 in binary is:",
                "options": [
                    ("1101", True),
                    ("1011", False),
                    ("1110", False),
                    ("1001", False),
                ],
                "explanation": "8 + 4 + 0 + 1 = 13, so 13 in binary is 1101.",
            },
            {
                "content": "The hexadecimal digit F represents which decimal value?",
                "options": [
                    ("15", True),
                    ("16", False),
                    ("14", False),
                    ("10", False),
                ],
                "explanation": "Hex digits go 0-9 then A=10, B=11, C=12, D=13, E=14, F=15.",
            },
            {
                "content": "Which statement about ASCII and Unicode is correct?",
                "options": [
                    ("ASCII is a 7-bit code for 128 characters, and it is a subset of Unicode", True),
                    ("ASCII covers all world scripts", False),
                    ("Unicode is a 7-bit code", False),
                    ("Unicode replaces binary numbers", False),
                ],
                "explanation": "ASCII encodes 128 characters in 7 bits; Unicode supports almost all scripts and includes ASCII.",
            },
        ],
    },
    "projects": [],
}
