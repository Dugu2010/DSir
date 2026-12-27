# DSir — CBSE Class 11 Learning Platform

A full-stack learning platform for Class 11 CBSE (Accountancy, Business Studies,
Economics, English Core, Computer Science) — five subjects only — with
exam-ready notes, a real in-browser code sandbox, auto-graded numerical and
written short-answer practice, spaced-repetition flashcards, quizzes, mock
exams, projects, classroom tools, discussions, leaderboards, achievements and
certificates.

## Stack

- **Backend** — FastAPI + SQLAlchemy (async) + PostgreSQL + Redis, Alembic migrations
- **Frontend** — Next.js 15 (App Router, TypeScript, Tailwind)
- **AI** — local Ollama (`qwen2.5-coder:7b`), multi-provider fallback (Cloudflare/Gemini/OpenAI/Anthropic)
- **Code sandbox** — Pyodide (Python in WebAssembly, loaded from pinned jsDelivr assets) + isolated JS/HTML iframes; optional server-side grading in a resource-limited child process
- **Deploy** — self-hosted (systemd + nginx + cloudflared tunnels), alt. Render/Vercel configs included

## Documentation

| Doc | What it covers |
|-----|----------------|
| [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md) | **Production deployment & operations** — services, systemd, nginx, cloudflared, AI setup, sandbox, troubleshooting |
| [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) | System architecture |
| [`docs/DATABASE_SCHEMA.md`](docs/DATABASE_SCHEMA.md) | Database schema reference |
| [`docs/QA_REPORT.md`](docs/QA_REPORT.md) | Curriculum content, platform fixes, and verification evidence |
| [`backend/README.md`](backend/README.md) | Backend quick start |
| [`frontend/README.md`](frontend/README.md) | Frontend quick start |

## Quick start (local dev)

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # fill in DATABASE_URL, JWT_SECRET_KEY, AI keys
alembic upgrade head
python -m app.seed
python -m app.seed_curriculum              # all five CBSE Class 11 subjects; archives retired coding tracks
python -m app.seed_curriculum --course python
python -m app.seed_curriculum --course accountancy
python -m app.seed_curriculum --course business-studies
python -m app.seed_curriculum --course economics
python -m app.seed_curriculum --course english-core
python -m app.seed_curriculum --course computer-science
uvicorn app.main:app --reload --port 8000

# Frontend
cd ../frontend
npm install
cp .env.example .env.local    # set NEXT_PUBLIC_API_URL
npm run dev
```

## Retired tracks (archived, not in the catalog)

The former coding-bootcamp tracks `html-css-fundamentals` and
`javascript-complete-guide`, and the earlier `python-programming` course, are
marked **archived** in the database. Their rows, lessons, exercises and learner
progress are kept so nobody loses history, but they no longer appear in
`/courses`, search, the featured list, enrollments or the practice hub. A direct
request for one answers HTTP 410 with a friendly "This course has been archived"
message, and the course and learn pages show the same state with a link back to
the catalog. Python itself is still taught inside CBSE Class 11 Computer Science.

The archived course, **Python Programming: Zero to Job-Ready**, is authored for DSir
and seeded idempotently by `python -m app.seed_curriculum --course python`. It contains 20 modules,
40 substantive lessons, 45 coding/debugging exercises, 20 module assessments
(80 questions), and 12 documented projects (including a capstone). Every exercise's
reference solution is checked by the test suite. Re-running the seeder updates
authored content by stable slugs and never deletes progress, submissions, or accounts.
Its sequence is informed by MIT OCW 6.100L, the official Python Tutorial and
documentation, python.org's beginner resources, and CodeWithHarry's Python handbook;
all lesson prose and exercises are original DSir material.

## CBSE Class 11 Accountancy

The second course, **CBSE Class 11 Accountancy — Full Course**, follows the CBSE
Senior Secondary Accountancy (Code 055) syllabus and the NCERT *Financial
Accounting* textbooks for Class XI. It contains 12 modules and 26 lessons:
theory base, the accounting equation, journal, ledger, subsidiary books, cash
book, bank reconciliation, trial balance and rectification, depreciation,
provisions and reserves, financial statements with adjustments, and
computerised accounting, followed by a project workbook and exam strategy.
There are 28 numerical exercises, 12 module assessments (72 questions) and four
documented projects including a capstone final-accounts project.

## CBSE Class 11 subjects (five complete courses)

Each subject follows the CBSE 2026–27 syllabus and is seeded idempotently by
`python -m app.seed_curriculum`. All lesson prose, worked examples, questions and
case studies are original DSir material.

| Subject (code) | Slug | Modules | Lessons | Numeric exercises | Quizzes (questions) | Projects |
|---|---|---:|---:|---:|---:|---:|
| Accountancy (055) | `cbse-class-11-accountancy` | 12 | 26 | 28 | 12 (72) | 4 |
| Business Studies (054) | `cbse-class-11-business-studies` | 10 | 10 | 10 | 10 (60) | 1 |
| Economics (030) | `cbse-class-11-economics` | 8 | 8 | 8 | 8 (48) | 1 |
| English Core (301) | `cbse-class-11-english-core` | 8 | 15 | 0 | 8 (48) | 1 |
| Computer Science (083) | `cbse-class-11-computer-science` | 8 | 8 | 8 | 8 (48) | 1 |

- **Business Studies** — nature and purpose of business, forms of organisation,
  public/private/global enterprises, business services, e-business, social
  responsibility and ethics, sources of finance, MSMEs and entrepreneurship,
  internal trade, international business. MSME thresholds are flagged as revised
  in 2025 with a pointer to msme.gov.in.
- **Economics** — introduction to economics, collection and presentation of data,
  measures of central tendency, correlation, index numbers, consumer equilibrium
  and demand, producer behaviour and supply, perfect competition and market
  equilibrium.
- **English Core** — Hornbill prose and poems, Snapshots, reading skills and note
  making, writing skills (classified ads, posters, speeches, debates), grammar.
  Every module ends with six auto-graded `short_answer` exercises (48 in all)
  graded on expected key terms, with partial credit, matched/missed term chips
  and a model answer after each attempt.
- **Computer Science** — computer systems, boolean logic, Python basics, control
  flow and algorithms, strings, lists and tuples, dictionaries and modules,
  society, law and ethics. Lessons with Python code keep the in-browser sandbox.
- Each course ends with a capstone project with a 100-point rubric, and every
  lesson carries a chapter revision sheet and exam-style practice.

Numerical exercises are graded by `app/services/numeric_grader.py`, which parses
a typed answer (currency symbols, Indian comma grouping and workings are
accepted) and compares it with the authored value in `Exercise.answer_spec`.
English short-answer exercises are graded by `app/services/text_grader.py`:
case and whitespace insensitive, all required terms in any order, accepted
alternate wordings, partial credit per matched term, and always the matched
terms, the missed terms and the model answer. No LLM is called. The seeder
refuses a `short_answer` spec without expected terms or a model answer, and the
exercise payload never exposes the expected terms before submission.
No learner submission is ever executed. Re-running the seeder updates content
by stable slugs and never deletes progress or submissions.

## Production

The production setup runs `next build` + `next start` under systemd behind nginx,
served publicly through cloudflared tunnels. See [`docs/DEPLOYMENT.md`](docs/DEPLOYMENT.md)
for the full operations guide.

## Demo accounts

| Role | Email | Password |
|------|-------|----------|
| Student | `demo@dsir.dev` | `Demo@123!` |
| Superadmin | `admin@dsir.dev` | `Admin@123!` |
