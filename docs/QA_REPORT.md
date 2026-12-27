# DSir Curriculum & Platform QA Report

**Date:** 2026-10-24
**Scope:** authored Python curriculum, learning flows, practice workspace, quiz
integrity, responsive layout, and deploy documentation.

## 1. Outcome

The platform now ships a complete, original Python curriculum and the learning
flows needed to use it end to end. The practice sandbox was split into two clear
paths: graded exercises and an independent saved-snippet workspace. Quiz answer
keys no longer reach the browser before submission, exercise reference solutions
are gated behind an attempt, and previously exposed session checks no longer
count against the login rate limit.

The legacy `python` course remains in the database as **archived**; its rich
foundation module was moved into the canonical course so existing lesson IDs and
learner progress survive. Nothing user-facing was deleted.

## 2. Curriculum delivered

| Content | Count | Notes |
|---|---:|---|
| Course | 1 | `python-programming` — Python Programming: Zero to Job-Ready |
| Modules | 20 | From execution model through FastAPI, shipping, and interviews |
| Lessons | 40 | Each ≥1,500 characters, with objectives and further reading |
| Exercises | 45 authored | Starter code, tests, hints, tags, reference solution |
| Module assessments | 20 | 80 questions total, explanations shown after submission |
| Projects | 12 authored | Requirements, rubric totalling 100 points, one capstone |

Sequence and references are informed by MIT OCW 6.100L, the official Python
Tutorial/documentation, python.org beginner resources, and CodeWithHarry's Python
handbook. Lesson prose, exercises, tests, and projects are original DSir material.

Seeding is idempotent and additive: `python -m app.seed_curriculum` upserts by
stable natural keys and never deletes progress, submissions, quiz attempts, or
accounts. `python -m app.seed` no longer wipes tables when it finds placeholder
content; it only seeds when the demo admin is absent.

## 3. Platform fixes

- **Quiz integrity** — `GET /quizzes/{id}` withholds `is_correct` and
  explanations. Submission returns per-question feedback, and the result history
  endpoint rebuilds feedback only for the learner's own attempt.
- **Quiz attempts and timing** — quizzes have a configurable attempt limit
  (`quizzes.max_attempts`, default 3, `NULL` = unlimited). `POST
  /quizzes/{id}/attempts` starts or resumes exactly one in-progress attempt, so
  reloading cannot reset a clock or buy extra tries. Server-side attempt states
  (`in_progress`, `submitted`, `expired`) make a timed-out attempt spend a try,
  and late submissions are rejected after a 60-second network grace window.
  Per-question seconds are reported by the client and clamped against the
  attempt's real elapsed time before storage. XP is granted only for the
  improvement over the learner's previous best (`quiz_attempts.xp_awarded`), so
  repeating or replaying a quiz cannot farm XP; a pass also counts once toward
  daily activity.
- **Exercise integrity** — `GET /practice/exercises/{id}/solution` requires at
  least one prior submission; the UI reveals the reference only after an attempt.
- **Graded Python runner** — the child process now supports the standard-library
  modules the curriculum teaches, including exceptions, `dataclasses`, `json`,
  `re`, `sqlite3` (tests only), and class definitions, while keeping a restricted
  importer, blocked `open`/`os`/`sys`/`subprocess`/dunder access, and CPU,
  memory, and file-size limits. Learner-reported scores remain ignored.
- **Saved snippets** — new `saved_snippets` table (migration `0008`), per-user
  CRUD scoped by `user_id`, and a `/practice/workspace` page with templates,
  stdin, run, save, load, and delete.
- **Rate limiting** — `/auth/me` is treated as a normal session probe instead of
  a credential attempt, so refreshing the app cannot lock a learner out.
- **Learning UI** — course progress and recently viewed endpoints, lesson
  navigation, runnable examples, quiz review, exercise solution reveal, and
  clearer loading/error/empty states.
- **Responsive fixes** — long code, tables, filters, navigation, quiz options,
  and sticky action bars no longer cause horizontal page overflow at 320–430 px.

## 4. Verification evidence

Environment: local FastAPI (`:8000`) + Next.js dev server (`:3000`) against the
project PostgreSQL database.

| Check | Result |
|---|---|
| `backend/.venv/bin/python -m pytest -q` | **79 passed**, including quiz attempt/timing rules and every exercise reference solution |
| `npx tsc --noEmit` | Passed, no errors |
| `npm run lint` | “No ESLint warnings or errors” |
| `npm run build` | Passed; 32 routes built, `/practice/workspace` included |
| Curriculum seeder run twice | Identical counts; 0 created on the second run |
| Responsive audit | 147 page/width combinations, 0 horizontal overflows; final 32-combination regression on changed pages, 0 issues |
| Browser journey: workspace | Loaded Pyodide from CDN, used “Read input” template, produced `Hi Ada, next year you will be 37.`, saved a snippet |
| Browser journey: quiz | Submitted answers, saw post-submission review, per-question times, attempt count and XP delta |
| Quiz integrity (live API + DB) | Attempt limit enforced at 3; reload resumed the same attempt; replay rejected with 409; identical retake granted 0 XP; fabricated timings clamped; expired timed attempts spent a try; legacy no-attempt submissions still graded; another learner's attempt rejected |
| Quiz UI at 1280/390 px | Attempt chip, elapsed clock, results stats (`XP earned`, `Time taken`), per-question review times, exhausted state; 0 px horizontal overflow |
| Browser journey: exercise | Submitted a binary search solution and received 100% |
| Browser journey: lesson | Opened the first authored lesson and marked it complete |

The full-suite run includes content tests that execute every reference solution
in an isolated subprocess with a 20-second timeout.

## 5. Deployment notes

- Apply `alembic upgrade head` before starting the new backend (adds
  `saved_snippets` in `0008` and quiz attempt limits/timing in `0009`).
- Run `python -m app.seed_curriculum` once after migrating, or let the Render
  start command do it.
- The browser sandbox loads pinned Pyodide `314.0.6` assets from
  `cdn.jsdelivr.net`; deployments with a Content-Security-Policy must allow that
  host in `script-src` and `connect-src`. The app does not fall back to executing
  learner Python on the server.
- `render.yaml` now uses `rootDir: backend` and runs migrations plus both seeders
  before Gunicorn.

## 6. Known limitations

- Pyodide execution depends on the learner's browser and network access to the
  pinned CDN; offline deployments must self-host those assets.
- Server-side grading is intentionally limited to Python standard-library
  exercises and is not a general-purpose code execution service.
- Responsive checks used Chromium at 320, 360, 375, 390, 430, 768, and 1280 px.
  Physical iOS/Android devices and Safari were not available in this environment.
- Per-question timing is client-reported and clamped to server-observed
  elapsed time; it is diagnostic data, not a proctoring guarantee. Clients that
  submit without starting an attempt are still graded but record no duration.

## 7. Revamp pass — five CBSE Class 11 subjects (2026-12-27)

### 7.1 Content coverage (seeded database)

| Course (slug) | Code | Modules | Lessons | Numeric exercises | Quizzes (questions) | Projects |
|---|---|---:|---:|---:|---:|---:|
| `cbse-class-11-accountancy` | 055 | 12 | 26 | 28 | 12 (72) | 4 |
| `cbse-class-11-business-studies` | 054 | 10 | 10 | 10 | 10 (60) | 1 |
| `cbse-class-11-economics` | 030 | 8 | 8 | 8 | 8 (48) | 1 |
| `cbse-class-11-english-core` | 301 | 8 | 15 | 0 | 8 (48) | 1 |
| `cbse-class-11-computer-science` | 083 | 8 | 8 | 8 | 8 (48) | 1 |
| `python-programming` (existing) | — | 20 | 40 | 50 | 20 (80) | 12 |

New content packages live in `backend/app/content/business`, `economics`,
`english` and `compsci`, registered in `backend/app/content/curricula.py`.
Every new lesson is at least 3,000 characters and contains headings, worked
examples, common-mistake notes, a revision sheet and practice questions with
answers. The four new subjects add 33 modules, 41 lessons, 26 quizzes (204
questions), 26 numeric exercises and 4 capstone projects.

`backend/tests/test_cbse_subjects_content.py` (29 tests) checks structure:
course metadata, modules/lessons/quizzes/exercises/projects present, quiz keys
(one correct option, at least 4 unique options, 6+ questions), numeric
`answer_spec` validity and solution/final-number consistency, rubric total 100
with exactly one capstone, and a guard against authoring notes in lesson prose.

### 7.2 Fixes from this pass

- **Course player mounted the Python sandbox on every lesson.** `/learn` now
  renders the Pyodide sandbox and the "Run Code" button only when the lesson has
  runnable code. Business Studies, Economics and English lessons load without
  downloading Pyodide.
- **Duplicate lesson title.** The player header and a leading markdown H1 both
  showed the title; the renderer now drops the duplicated H1.
- **Mobile overflow on the course page.** `min-w-0` on the grid columns stops a
  truncated module title from widening the page (473 px → 390 px).
- **Course page labels.** Eyebrow now shows the subject (was hard-coded "No. 03 ·
  english curriculum"), "Engineers" → "Learners", "1 LESSONS" → "1 lesson".
- **Product copy.** Landing, `/courses`, login panel and page metadata now
  describe the CBSE Class 11 platform instead of a coding bootcamp.
- **Enroll button state.** Enrolling now refreshes the enrollment query, so the
  button flips to "Continue learning" without a reload.
- **Bookmarks were unreadable.** `GET /users/me/bookmarks` returns `title` and
  `href`; `/bookmarks` lists linked lesson/exercise titles instead of the word
  "Lesson".
- **AI fallback reply.** The tutor reply now renders bold text and line breaks,
  and the built-in fallback says plainly that the live AI service is not
  connected instead of listing coding-specific tips.

### 7.3 Verification evidence

Environment: Next.js production build (`next start`, :3000) proxying to FastAPI
(:8010) and PostgreSQL. Browser: Playwright + headless Chromium.

| Check | Result |
|---|---|
| `pytest -q` (full backend suite) | **253 passed, 1 skipped** |
| `npm run typecheck` | Passed |
| `npm run build` | Passed |
| `seed_classroom` + `seed_curriculum` | OK; six curricula seeded, idempotent re-run |
| Page crawl (`artifacts/qa/run_qa.py`) | 57 page/viewport checks across desktop (1440), tablet (834), mobile (390), student + admin: 0 console errors, 0 failed API calls, 0 HTTP errors, 0 horizontal overflows |
| Journeys (`artifacts/qa/journeys.py`) | 11/11: signup, enroll, lesson + complete, bookmark, numeric practice (100%), quiz submit + review, flashcard create + review, AI tutor reply, dashboard state |
| Screenshots inspected with vision | 30+ real PNGs across landing, courses, course detail, player, dashboard, practice hub + result, quiz result, revision, AI, classroom, assignments; full log in `artifacts/qa/EVIDENCE.md` |

### 7.4 Known limitations of this pass

- The AI tutor ran against its built-in fallback: no LLM provider key is
  configured in this environment. Replies are real HTTP responses but not model
  output.
- The QA sandbox has no emoji font, so achievement emoji show as boxes in the
  screenshots only.
- The QA browser could not open the shared preview URLs (403 private / sign-in
  required); testing used the local production build on `127.0.0.1:3000`.
- Two legacy non-syllabus tracks (`html-css-fundamentals`,
  `javascript-complete-guide`) remain in the catalog from earlier seeding. They
  are outside the five CBSE subjects and were not expanded.
- MSME classification limits in Business Studies are marked as revised in 2025
  and point learners to msme.gov.in; verify the latest figures before an exam.
- English Core has no auto-graded exercises (practice is quizzes and exam-style
  questions inside lessons), because the grader supports numeric answers and
  Python only.
- Physical iOS/Android devices, Safari and screen readers were not tested.
