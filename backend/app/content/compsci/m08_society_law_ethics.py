"""Module 8 — Society, Law and Ethics."""

MODULE = {
    "slug": "society-law-and-ethics",
    "title": "Society, Law and Ethics",
    "description": (
        "Digital footprints and netiquette, intellectual property and licensing, "
        "cybercrime and malware, cyber safety, e-waste, the IT Act and inclusive "
        "technology."
    ),
    "objectives": [
        "Explain digital footprints and netiquette rules",
        "Describe intellectual property rights and types of software licences",
        "Identify cybercrimes, malware and safety measures",
        "Explain e-waste, the IT Act and the social role of technology",
    ],
    "estimated_duration_minutes": 130,
    "lessons": [
        {
            "slug": "cyber-safety-ipr-and-ethics",
            "title": "Cyber Safety, Intellectual Property and Digital Ethics",
            "description": (
                "What we leave online, how software is licensed, how criminals "
                "attack and how to stay safe, the IT Act and e-waste."
            ),
            "difficulty": "beginner",
            "minutes": 50,
            "tags": ["cyber-safety", "ipr", "netiquette", "e-waste", "it-act"],
            "objectives": [
                "Define digital footprint and netiquette",
                "Distinguish copyright, patent, trademark and licences",
                "Identify cybercrimes and malware and state safety measures",
                "Explain e-waste, the IT Act and technology for inclusion",
            ],
            "content": r'''# Cyber Safety, Intellectual Property and Digital Ethics

## Digital footprint and netiquette

A **digital footprint** is the record of everything you do online: posts, searches, comments, location check-ins, purchases and messages. Footprints can be **active** (what you deliberately post) or **passive** (data collected about you). Once something is online, it is hard to remove, so think before you post.

**Netiquette** means accepted manners on the internet:

1. Be polite; do not type what you would not say face to face.
2. Do not share personal details of others without consent.
3. Respect privacy and do not post photos without permission.
4. Avoid ALL CAPS, which reads as shouting.
5. Do not spread rumours, hate speech or forwarded rumours without checking.
6. Respect copyright when downloading and sharing material.

## Intellectual property and licensing

**Intellectual property (IP)** is a creation of the mind. It is protected by law:

| Right | Protects | Example |
|---|---|---|
| Copyright | Creative works: books, music, films, software | A song or a game program |
| Patent | New inventions and processes | A new type of solar cell |
| Trademark | Brand names, logos, slogans | A brand's logo |
| Design | Appearance and shape of a product | The shape of a bottle |
| Trade secret | Confidential business information | A company's special recipe |

**Software licensing:**

- **Proprietary software:** the source code is closed; the licence limits copying and modification. Example: paid operating systems with an end-user licence.
- **Open-source software:** the source code is public and may be studied and modified under the licence terms. Example: Linux, Firefox, Python under its own licence.
- **Freeware:** free to use, but may still be closed source.
- **Shareware:** distributed free for a trial period, then paid.
- **Public domain:** no rights remain; free for all use.

## Cybercrime and malware

**Cybercrime** is crime that uses computers or the internet. Common types:

- **Hacking:** unauthorized access to a system or account.
- **Phishing:** fake emails or websites that trick you into sharing passwords or card details.
- **Identity theft:** using another person's personal data for fraud.
- **Cyberstalking:** repeatedly threatening or following a person online.
- **Cyberbullying:** harassing someone through messages or posts.
- **Financial fraud:** fake shopping sites, lottery traps and card cloning.
- **Ransomware:** locking files or systems and demanding money for unlocking.

**Malware** (malicious software): **virus** (attaches to files and spreads with them), **worm** (copies itself across networks), **trojan** (pretends to be a useful program), **spyware** (secretly watches activity), **adware** (shows unwanted ads) and **key loggers** (record keystrokes).

### Cyber safety measures

- Use strong, different passwords and turn on **two-factor authentication**.
- Never share OTPs, PINs or passwords; banks never ask for them.
- Install and update antivirus software and a firewall.
- Keep the operating system and apps updated to fix security holes.
- Do not open links or attachments from unknown senders.
- Use encryption (for example HTTPS websites) when sharing sensitive information.
- Report cybercrime to your school, your parents and the cybercrime portal or helpline 1930.

## E-waste

**E-waste** is discarded electronics: old phones, computers, chargers, tubes and batteries. It contains metals like lead, mercury and cadmium that pollute soil and water if thrown with household waste. Safe handling: **reduce** purchases, **reuse** or donate working devices, **recycle** through authorised e-waste recyclers, and never burn cables or batteries. Many e-waste items also hold personal data, so erase them before disposal.

## The IT Act, 2000

The **Information Technology Act, 2000**, amended in 2008, is India's main cyber law. It gives legal recognition to **electronic records and digital signatures**, sets duties for intermediaries, and punishes offences such as unauthorized access, hacking, identity theft, obscene content and cyberterrorism. It also created CERT-In, the national agency for responding to computer security incidents.

## Technology, gender and disability

Technology can include or exclude. Digital access is unequal between men and women in many regions: fewer women own devices or have internet access. **Assistive technology** such as screen readers, speech-to-text and captions helps persons with disabilities use computers. Ethical technology use means designing tools that all can use and providing equal access, for example in schools and public libraries.

## Common mistakes

- Treating a digital footprint as private. Even deleted posts may be copied or cached.
- Calling open-source software "free of copyright". It is governed by a licence that requires credit and conditions.
- Thinking antivirus alone is enough. Updates, strong passwords and safe behaviour matter more.
- Calling any old device garbage; working e-waste should be donated or recycled properly.

## Quick revision

Digital footprint: active and passive records. Netiquette: polite, careful, respect privacy and copyright. IP rights: copyright, patent, trademark, design, trade secret. Licences: proprietary, open source, freeware, shareware, public domain. Cybercrime: hacking, phishing, identity theft, stalking, bullying, ransomware. Malware: virus, worm, trojan, spyware. Safety: strong passwords, 2FA, updates, no OTP sharing, report to 1930. E-waste: reduce, reuse, recycle, erase data. IT Act, 2000 (amended 2008): digital signatures, offences, CERT-In.
''',
            "resources": [
                {
                    "title": "NCERT — Computer Science, Class XI (Cyber Safety / Society, Law and Ethics)",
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
                    "title": "Number of characters in 7-bit ASCII",
                    "description": "Use the 2^n rule for 7-bit codes.",
                    "instructions": (
                        "ASCII is a 7-bit code representing how many different "
                        "characters? Answer with the number."
                    ),
                    "type": "numeric_answer",
                    "difficulty": "easy",
                    "language": "cs",
                    "starter": "Bits = 7\nCharacters = 2^7 = ?\n",
                    "solution": "2^7 = 128 characters, numbered 0 to 127",
                    "tests": "",
                    "answer_spec": {
                        "value": 128,
                        "tolerance": 0,
                        "unit": "",
                        "label": "ASCII characters",
                        "decimals": 0,
                    },
                    "hints": ["Each bit doubles the number of codes."],
                    "points": 5,
                    "minutes": 3,
                    "tags": ["ascii", "encoding"],
                }
            ],
            "quiz": None,
        }
    ],
    "quiz": {
        "title": "Module 8 Assessment — Society, Law and Ethics",
        "description": "Digital footprint, netiquette, IPR, cybercrime, e-waste and the IT Act.",
        "passing_score": 70,
        "questions": [
            {
                "content": "The record of your online activity, posts and searches is called:",
                "options": [
                    ("Digital footprint", True),
                    ("Cyberlaw", False),
                    ("Malware", False),
                    ("Firewall", False),
                ],
                "explanation": "A digital footprint is the trail of data you leave online, actively or passively.",
            },
            {
                "content": "Which law protects an original song or a software program?",
                "options": [
                    ("Copyright", True),
                    ("Patent", False),
                    ("Trademark", False),
                    ("Design", False),
                ],
                "explanation": "Copyright covers creative works such as songs, books, films and software.",
            },
            {
                "content": "Software whose source code is public and may be modified under licence terms is:",
                "options": [
                    ("Open-source software", True),
                    ("Proprietary software", False),
                    ("Ransomware", False),
                    ("Shareware", False),
                ],
                "explanation": "Open-source software makes its source code available for study and modification under its licence.",
            },
            {
                "content": "A fake email asking you to confirm your bank password is an example of:",
                "options": [
                    ("Phishing", True),
                    ("A virus", False),
                    ("E-waste", False),
                    ("Netiquette", False),
                ],
                "explanation": "Phishing tricks users into revealing passwords or card details through fake messages or sites.",
            },
            {
                "content": "Which is the safest way to dispose of an old phone that still works?",
                "options": [
                    ("Erase personal data and donate or recycle it through an authorised recycler", True),
                    ("Throw it in a river", False),
                    ("Burn it with household waste", False),
                    ("Store it in a sealed box forever", False),
                ],
                "explanation": "Erasing data protects privacy; donation or authorised recycling keeps e-waste out of the environment.",
            },
            {
                "content": "The main Indian law dealing with cybercrime and electronic records is:",
                "options": [
                    ("The Information Technology Act, 2000", True),
                    ("The Companies Act, 2013", False),
                    ("The Indian Contract Act, 1872", False),
                    ("The Right to Information Act, 2005", False),
                ],
                "explanation": "The IT Act, 2000, amended in 2008, provides legal recognition for electronic records and punishes cyber offences.",
            },
        ],
    },
    "projects": [
        {
            "title": "Project — Python Mini-Application with Report",
            "description": (
                "Build a small, working Python program for a real school need, "
                "document its design and algorithms, and test it with sample data "
                "for the CBSE practical file."
            ),
            "requirements": (
                "1. Choose a problem such as a class marks register, a library "
                "issue tracker, a quiz program or a bill calculator.\n"
                "2. Write the algorithm and draw a flowchart for the main menu.\n"
                "3. Code the program in Python using variables, decisions, loops, "
                "lists or dictionaries, and at least one module (math, random or "
                "statistics).\n"
                "4. Include input validation so the program does not crash on bad "
                "input (for example a non-number where a mark is expected).\n"
                "5. Test it with at least five sample inputs and record the "
                "expected and actual output in a table.\n"
                "6. Write a short report: aim, data structures used, two "
                "limitations of your program and how you could improve it."
            ),
            "difficulty": "medium",
            "is_capstone": True,
            "estimated_duration_hours": 15,
            "skill_tags": ["python", "programming", "algorithm", "testing", "project"],
            "starter_files": {
                "README.md": (
                    "CBSE Computer Science practical project. Put the algorithm, "
                    "flowchart, source file and test record in this folder."
                ),
                "test_cases.csv": "input,expected_output,actual_output,pass\n",
                "main.py": "# Start your project program here\n",
            },
            "rubric": [
                {"criterion": "Problem is clear and useful", "points": 10},
                {"criterion": "Algorithm and flowchart correct", "points": 15},
                {"criterion": "Working code using appropriate data structures", "points": 30},
                {"criterion": "Input validation and handling of errors", "points": 15},
                {"criterion": "Test record with at least five cases", "points": 15},
                {"criterion": "Report with limitations and improvements", "points": 15},
            ],
        }
    ],
}
