# DSir Curriculum & Platform QA Report

**Date:** 2026-10-24 (follow-up pass: 2026-12-27 — see section 8)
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
| `pytest -q` (full backend suite) | **253 passed, 1 skipped** at this pass; **290 passed, 1 skipped** after the follow-up in section 8 |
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
- ~~Two legacy non-syllabus tracks (`html-css-fundamentals`,
  `javascript-complete-guide`) remain in the catalog~~ — **resolved in section 8**:
  both, and the retired `python-programming` course, are archived and out of the
  catalog.
- MSME classification limits in Business Studies are marked as revised in 2025
  and point learners to msme.gov.in; verify the latest figures before an exam.
- ~~English Core has no auto-graded exercises~~ — **resolved in section 8**: 48
  keyword-graded `short_answer` exercises, six per module.
- Physical iOS/Android devices, Safari and screen readers were not tested.

## 8. Follow-up pass (2026-12-27): English short-answer practice + five-subject catalog

**Commits:** `5597640` (backend), `a54dda9` (frontend), plus the QA/docs commit
that adds this section.

### 8.1 English Core auto-graded practice

- New exercise kind `short_answer` (migration `0013_short_answer_exercises`,
autocommit `ALTER TYPE exercise_type ADD VALUE IF NOT EXISTS 'short_answer'`).
- `backend/app/services/text_grader.py` grades a typed answer against per-question
  expected key terms:
  - case, whitespace and punctuation insensitive; every required term must appear,
    in any order; each term lists accepted alternate wordings;
  - common plural/suffix slips on longer terms are accepted (`simile` → `similes`),
    while short words need an exact token match (`art` does not match `start`);
  - partial credit per matched term; score = matched / total × 100; pass at ≥ 80
    (all three required terms for the authored exercises, whose `min_score` is 80);
  - the response always contains the matched terms, the missed terms, a feedback
    line and the model answer; an empty answer is refused with 422; answers over
    16 KB are rejected; no LLM is called;
  - the exercise payload exposes only `answer_format: {type, label, term_count,
    min_score}` — never the expected terms or the model answer. The reference
    solution stays gated behind a submitted attempt.
- Schema validation: `text_grader.validate_spec` runs in the seeder; a
  `short_answer` exercise without expected terms (or with an empty model answer)
  raises and is not seeded. `public_spec` never leaks the terms.
- Content: 48 exercises, six per English Core module (grammar; Hornbill prose ×2;
  Hornbill poems; Snapshots ×2; reading & note-making; writing skills). Each has
  three expected terms with accepted alternates and a model answer. Tests also
  prove every model answer passes its own expected terms.
- API and UI: `short_answer` uses the same `POST /practice/exercises/{id}/submit`
  flow, `SubmissionResponse` shape (`test_results.verification_mode =
  "short_answer"`), retry, XP, mistakes notebook and mastery updates as numeric
  practice. The exercise page shows a written-answer editor with a “Short Answer”
  badge, and the feedback panel shows Matched/Missed term chips, feedback text and
  the model answer. The practice hub has a “Short Answer” filter.

### 8.2 Legacy coding tracks retired

- `RETIRED_COURSE_SLUGS = (html-css-fundamentals, javascript-complete-guide,
  python-programming)` are marked `archived`, `is_featured = false` by
  `seed_curriculum.archive_retired_courses()`. Rows, modules, lessons, exercises
  and all learner progress are kept; nothing is deleted.
- Catalog list, search, featured list and practice-hub exercise list expose only
  the five published CBSE courses (Accountancy, Business Studies, Economics,
  English Core, Computer Science).
- Detail, modules and reviews for an archived course answer HTTP 410 with
  "This course has been archived and is no longer available. Browse the current
  CBSE Class 11 subjects instead."; enrolling in one answers 410. Unknown slugs
  still answer a plain 404.
- The course page and the learn page render a friendly “This course has been
  archived” panel with a “Browse CBSE courses” button instead of an empty player.
- Landing, courses and practice page copy no longer advertises Python/web tracks;
  the landing preview panel now reads Computer Science.

### 8.3 Verification

| Check | Result |
|---|---|
| `pytest -q` (full backend suite) | **290 passed, 1 skipped** (37 new tests: 18 grader unit, 14 catalog/archived-course, 3 short-answer API flow incl. filter, 2 English content completeness/gradeability) |
| `npm run typecheck` | Passed |
| `npm run build` | Passed |
| Page crawl (`artifacts/qa/run_qa.py`) | 58 page/viewport checks, 0 failures, 0 console errors, 0 overflow (1440 / 834 / 390, student + admin) |
| Journeys (`artifacts/qa/journeys.py`) | 11/11 (selector updated to the shared `#typed-answer` editor) |
| English practice + catalog (`artifacts/qa/english_practice.py`) | 39/39 at 1440, 834, 390: exercise page, partial answer → matched + missed chips + model answer, retry → Passed 100% 3/3, courses list = exactly 5 CBSE slugs, archived course/learn friendly state, Short Answer filter, no console errors, no overflow |
| Screenshots inspected with vision | `english_exercise_desktop.png`, `english_feedback_desktop.png`, `english_result_desktop.png`, `english_exercise_mobile.png`, `english_feedback_mobile.png`, `english_result_mobile.png`, `english_result_tablet.png`, `courses_desktop.png`, `courses_mobile.png`, `archived_course_mobile.png`, `practice_hub_short_answer_desktop.png` |

### 8.4 Problems found by the visual pass and fixed

- Duplicate feedback line in the short-answer result panel (raw error message
  above the chips and the same sentence below) — the raw line is now hidden in
  short-answer mode.
- A retry within the toast lifetime showed “Failed” and “Passed” toasts at the
  same time over the Submit button — the handler now dismisses older toasts first.
- Stale catalog copy on `/courses` (“plus flexible tracks for Python and web
  development”) and on the practice hub (“coding and numerical exercises”) — updated.
- The tablet/mobile screenshot check uses the shared `#typed-answer` textarea id.

### 8.5 Still not verified / decisions for the owner

- `python-programming` was archived together with the two named legacy tracks so
  the catalog shows exactly five CBSE subjects. Python is still taught inside
  CBSE Class 11 Computer Science. Confirm if the standalone Python course should
  stay archived (it was named as retired in the brief only implicitly).
- A seeded exercise now requires the migration `0013_short_answer_exercises`; a
  deployment that skips Alembic would fail to insert English exercises.
- Not tested on physical iOS/Android, Safari or with assistive tech.
- The AI tutor still runs on its built-in fallback (no LLM key here); emoji show
  as boxes in this sandbox only.

## 9. Redesign pass — calm study app (2026-12-28)

**Scope:** UI/UX redesign of the whole web app. No API contract, schema or
user-data changes; backend code untouched (`pytest -q`: 291 passed).

### 9.1 What changed

| Area | Before | After |
|---|---|---|
| Navigation | One long sidebar list; no mobile tab bar | Primary nav Today (`/dashboard`), Courses, Practice, Revision, AI Tutor; collapsible desktop sidebar; "More" group split into School / Progress / You / Admin; mobile top bar + drawer + 5-tab bottom bar; focus routes (lesson player, exercise, quiz runner) drop the chrome |
| Today (`/dashboard`) | Greeting + stat cards | Greeting, streak chip, "Today's plan" (3–5 real tasks from progress, due cards, due mistakes, weak topics, quizzes, assignments) with a Start here task and one "Start studying" button; onboarding subject picker when empty; your subjects; daily-goal ring with edit form; week strip; next-exam countdown; AI card |
| Courses | Search + flat list | Subject-cover cards, filters, progress per enrolled course, states |
| Course detail | Dossier header | Back link, subject band with enrol CTA, what you'll learn, course map with Done/Next/Not started, sticky progress aside, reviews; archived (410) state kept |
| Lesson player | Long scroll page | Focus player: guided steps (H2 split) with progress bar and "Read the whole lesson" switch, objectives, code sandbox only for code lessons, Notes modal, Bookmark, Mark Complete, Next step / Next lesson, Lessons drawer; "Ask AI" passes the lesson question to `/ai?q=`; deep links `/learn/[module]/[lesson]` redirect to `?lesson=` |
| Practice | Exercises list + editor-with-result | Hub with Starting point, Review your mistakes, level/type filters, 12 cards + Show more; exercise page split into question pane and answer pane with hint, per-type grading, Matched/Missed chips, model answer, Try again, free practice only for code |
| Revision | Card list | 3D flip card, Again/Hard/Good/Easy, due progress, keyboard (Space, 1–4), compact stats, New Flashcard flow |
| Quizzes / Mock exams | Dossier lists | Subject tabs (real links), CBSE-only, grouped by subject, 4 per group with Show all; one-question-at-a-time runner with timer/elapsed, Answered/Flagged/To do palette (side panel on desktop, toggle on mobile), flag, Previous/Next, single Submit Quiz, auto-submit at 00:00, result with score, XP, time, missed questions first, collapsible correct answers, "Practice what you missed" → `/practice` |
| AI Tutor | Assistant list + chat | Chat-first layout, course-aware starters, helper chips, chat history (sidebar on desktop, sheet on mobile), bold + line breaks rendered |
| Progress (new `/progress`) | — | Level + goal ring, four figures, streak, next step, topic mastery (from `users/me/knowledge`), recent activity, links to quizzes/exams/achievements |
| Secondary pages | `// No. xx` hero cards | Shared `PageHeader` + `Card` + `Badge` + `Button` + `Segmented` + `StatStrip` + `EmptyState`/`ErrorState` on Classroom, Assignments, Calendar, Library, Messages, Discussions, Projects, Project detail, Leaderboard, Achievements, Bookmarks, Notifications, Profile, Certificates, Settings, Admin, Admin AI Import, Python Playground, auth pages, 404, landing |
| Design system | Inline one-off styles | `PageHeader`, `SectionHeading`, `Stat`, `StatStrip`, `ProgressRing`, `Segmented`, restyled `Card`/`States`, subject metadata helper; semantic tokens only (light/dark); Fraunces / Plus Jakarta Sans / JetBrains Mono kept |

### 9.2 Verification (final build)

- **Backend:** `pytest -q` → 291 passed.
- **Frontend:** `npx tsc --noEmit` → 0 errors; `npm run build` → exit 0.
- **Browser crawl** (`run_qa.py`, real production build + real API + local Postgres): 68 page/viewport checks (desktop 1440, mobile 390, tablet 834; student + admin; public home at 3 sizes) → 0 console errors, 0 failed API calls, 0 HTTP 4xx/5xx, 0 horizontal overflows, 0 unexpected redirects.
- **Student journeys** (`journeys.py`): 11/11 — signup, enrol, player + bookmark + complete, bookmark list, numeric practice, one-question quiz (6 answers, submit, review), flashcard create + flip + Easy, AI chat, Today greeting, no console errors.
- **English + catalog** (`english_practice.py`): 39/39 across 3 viewports.
- **Defects found by looking at the screenshots and fixed:** quiz wall + wrong order + dead pill toggle; mobile overflow on `/`, `/quizzes`, `/assignments`, `/classroom`; negative level percent on `/progress`; "Featured" on every course card; 102 practice cards at once; duplicate "New Flashcard" buttons; cramped mobile task row. Details and re-shots: `artifacts/qa/EVIDENCE.md`.
- **Before shots:** 78 screenshots of `main@90f4997` kept in `artifacts/qa/shots/before/`. After shots: `artifacts/qa/shots/`.

### 9.3 Not done / limitations

- **12-week activity heatmap**: built later, from real data — see section 12.
- **Revision sheets** were not shown at first: built later from seed content — see section 13.
- **Mock exam auto-submit at expiry and the timed countdown** are implemented but were not waited out in QA; seeded quizzes are untimed, so the red ≤60 s state was not seen with real data.
- **Real LLM answers** were not tested (no provider key); the tutor replied with its built-in fallback.
- **Light theme** uses the same tokens but was not screenshotted in this pass.
- **Admin AI Import** page renders clean; a real upload/import was not run.
- **Desktop companion overlay** (`/companion`) is unchanged in behaviour and is outside the web crawl.
- Emoji render as boxes in the sandbox (no emoji font); not a product issue.
- Landing keeps its editorial voice and the "01–04" numbers in one section; it is the only page still using `.eyebrow` numbering.

## 10. Second pass — light mode, landing cleanup, timed exam (2026-12-28)

Frontend changes only, plus one QA-only backend seed script (`app/seed_qa_timed.py`, never imported by app startup).

### 10.1 What changed

| Item | Change |
|---|---|
| Landing | Removed the `01`–`04` numbered section: the four principles now sit on a coral left rule. Stat labels and the footer tag are plain text instead of mono uppercase. |
| Light-mode tokens | `--ink-tertiary` light darkened to `#6B655A`; `.eyebrow` and all coral text / links / hovers use `text-coral-700` in light (`dark:text-coral-400` unchanged); brand "Academy" tag, landing code-preview colours, active filter count, Revision "Hard" label and the ≤60 s exam timer colour now pass WCAG AA on paper. |
| Kept | White text on coral-500/600 brand fills (buttons, active pills, badges): 3.26:1 / 4.12:1, unchanged to keep the brand and design direction. |
| Timed exam seed | `python -m app.seed_qa_timed` creates one quiz "QA TEST — 1-minute timed quiz (do not use)" (1 minute, 3 copied MCQs, 5 attempts, no course so it is hidden from every list). Idempotent: re-running replaces only that row and its attempts. |
| QA scripts | New `artifacts/qa/light_mode.py` (48 light-mode views + text-contrast audit) and `artifacts/qa/timed_exam.py` (countdown to 00:00, auto-submit, flag / palette / Previous / Next, single manual submit). |

### 10.2 Results (final build)

- **Light mode:** 183/183 checks, 48 views at 1440 / 834 / 390, 0 overflow, 0 console errors, 0 failed API calls, **0 non-brand low-contrast text items**; 117 white-on-coral brand-fill notes reported. Screenshots in `artifacts/qa/shots/light/`, data in `artifacts/qa/light_mode.json`.
- **Timed exam:** 21/21 checks. Red timer at `0:59 left` (desktop + mobile), palette/flag/Previous/Next, auto-submit at 00:00 reached the result page after 61.5 s with exactly one submit request, attempt 1 stored (0/3, one wrong answer); attempt 2 answered all 3 and submitted once → result "Attempt 2", server `attempt_number: 2`. Details: `artifacts/qa/EVIDENCE.md`.
- **Regression:** `pytest -q` 291 passed; `npx tsc --noEmit` 0; `npm run build` exit 0; `run_qa.py` 68 checks with 0 console errors, 0 failed API calls, 0 non-200, 0 overflow; `journeys.py` 11/11.

### 10.3 Not verified / limits

- White on coral brand fill stays at 3.26:1 / 4.12:1 by decision.
- Light-mode red timer verified from the class/contrast, not from a live timed attempt in light mode (the timed attempt was run in dark mode; the runner was screenshotted in light mode untimed).
- Hover screenshots cover a course card and a quiz card in light mode; other hover states rely on the shared tokens.
- Still open from section 9: 12-week heatmap, revision/formula sheets, real LLM answers, Admin AI Import upload, companion overlay, sandbox emoji font.


## 11. Third pass — live light timer, hover and focus states (2026-12-28)

Frontend only; dark-mode colours unchanged.

| Item | Change |
|---|---|
| Focus indicator, light mode | Global `:focus-visible` outline is coral-600 (`226 68 40`) instead of coral-500; Button and Input focus rings use coral-600; the practice answer box gets a solid coral-600 ring and border. Dark keeps coral-500. |
| Hover states, light mode | Flashcard flip card: new hover cue on both faces. Exam palette to-do button: coral tint + ring. "Flag for later": cream fill + ring. Landing FAQ row: coral border. Rating "Good": lighter hover fill so the text stays at AA (4.56:1). Course and practice card links are `rounded-2xl` so the focus outline follows the card. |
| QA tooling | `artifacts/qa/timed_exam.py` accepts `QA_THEME=light`; new `artifacts/qa/light_states.py` checks 59 hover/focus states in light mode. |

**Results (final build):**
- Light-mode timed exam, live: **23/23** — timer `0:59 left` in red-700 `rgb(185, 28, 28)` on paper `5.89:1` (desktop + mobile), auto-submit at 00:00 after 60.7 s → result page, one submit, Attempt 1 stored; Attempt 2 manual single submit stored. Shots: `artifacts/qa/shots/timed_exam_red_desktop_light.png`, `timed_exam_red_mobile_light.png`, `timed_exam_result_auto_light.png`.
- Light-mode hover and focus: **59/59** — every target has a visible hover change, AA hover text and a focus indicator of ≥2 px at ≥3.76:1. Shots: `artifacts/qa/shots/light/states_*.png`.
- `npx tsc --noEmit` 0 errors; `npm run build` exit 0.

**Not verified:** dark mode was not re-screenshotted (changed classes keep their dark values); hover/focus was scripted on the listed targets only.

## 12. Study activity heatmap on `/progress` (2026-12-28)

A GitHub-style 12-week grid, fed only by rows the app already writes.

**Backend**
- New `GET /api/v1/progress/activity?weeks=12&tz_offset_minutes=0` (auth required). `weeks` 1–26, `tz_offset_minutes` −720..840 (east positive, the browser sends `-new Date().getTimezoneOffset()`), so days split at the learner's midnight.
- One entry per day for 12 whole Monday-to-Sunday weeks (84 days; the last column is the current week, days after today are flagged `is_future`). Each day: `date`, `lessons_completed`, `practice_answered`, `quiz_attempts`, `minutes_studied`, `level` (0–4), `is_today`, `is_future`.
- Sources: `lesson_progress.completed_at` (completed lessons), `submissions.submitted_at` (practice answers), `quiz_attempts.completed_at` where status is not `in_progress`, and recorded seconds for minutes: quiz `duration_seconds` + `lesson_progress.time_spent_seconds` of lessons last updated that day, rounded to the nearest minute. Minutes are an estimate (lesson time is stored once per lesson) and the card says so.
- Intensity: items = lessons + practice answers + quiz attempts; 0 → 0, 1–2 → 1, 3–5 → 2, 6–9 → 3, ≥10 → 4. No new column or table, so no Alembic migration.
- Code: `backend/app/services/activity.py` (pure calendar and bucket logic), `backend/app/api/progress.py`, `ActivityDay` / `ActivityResponse` schemas, router in `app/main.py`.

**Frontend**
- `frontend/src/components/progress/ActivityHeatmap.tsx` on `/progress` between the streak cards and Topics. 12 week columns, 7 day rows (Mon–Sun), weekday labels, month labels, 5-swatch legend, "N active days".
- Honest days: a day without rows is a visible empty square with "No activity"; future days are blank and are not counted. 1 square = 1 day.
- Tooltip on hover and on keyboard focus: full date, items (`2 lessons · 8 practice · 2 quizzes`) and `120 min studied`. It opens below the cell for the top rows and above for the bottom rows, so it never covers the heading. Cells are buttons with full spoken labels; the grid is one tab stop and arrow keys / Home / End move between days.
- Colours: level 0 `surface-tertiary` (light) / `white/6%` (dark); levels 1–4 `coral-200, 300, 400, 600` in light and `coral-500` at 25/45/70/100% in dark.
- Loading shows the same 12×7 skeleton, so the card height does not change when data arrives (measured: 0 px shift with a 1.2 s delayed API).

**Verification**
- `pytest -q`: **307 passed** (16 new in `backend/tests/test_progress_activity.py`: empty history, a few days of rows, timezone day boundary at local midnight, auth required, privacy between learners, parameter validation; pure tests cover the week window, offset shifts, thresholds and clamping).
- `npx tsc --noEmit`: 0 errors. `npm run build`: exit 0.
- Crawl (`run_qa.py`): 69 page/viewport records, all 200, 0 console errors, 0 failed API calls, 0 horizontal overflow (includes `/progress` at 1440 and 390).
- Journeys (`journeys.py`): 11/11.
- `light_mode.py`: 183/183 (includes `/progress` at 1440 / 834 / 390 with the text contrast audit; the new legend, labels and note meet AA). `light_states.py`: 59/59.
- New `artifacts/qa/heatmap.py` (real build + real API + local Postgres): **83/83** — 6 theme × viewport passes check theme applied, 12 columns, one cell per past/current day, 5-swatch legend, hover tooltip text with the real numbers, honest empty-day label, focus tooltip, arrow-key move, no console errors, no failed API calls, no horizontal overflow; plus the layout-shift measurement. Screenshots: `artifacts/qa/shots/heatmap/heatmap_{dark,light}_{desktop,tablet,mobile}.png` and `..._tooltip.png`.
  For the screenshots only, a throwaway account `qa.heatmap.*@example.com` gets rows in the app's own tables on past days (deleted at the end of the run) so every intensity level is visible; the endpoint reads nothing else.

**Looked at:** the six clean card shots and the tooltip shots in dark and light at 1440, 834 and 390, and the full `/progress` page in light at 1440 from `light_mode.py`. The grid reads clearly in light mode: beige empty days, a clear coral ramp, the legend and the note are legible; in dark the empty days are faint panes and the coral ramp stays distinct.

**Not verified:** intensity levels were shown with QA fixture rows, not with twelve weeks of a real learner's history; real browsers were Chromium only; touch users get the aria-label but no hover tooltip (no tap-to-open tooltip was added).

## 13. Revision sheets in the Revision area (2026-12-28)

One short, exam-focused sheet per course module for all five live CBSE Class 11 subjects, stored in the database and shown under Revision → Revision sheets.

**Content (`backend/app/content/revision/`)**
- 46 sheets (Accountancy 12, Business Studies 10, Computer Science 8, Economics 8, English Core 8), 584 items in total. Every sheet has 10–15 items (checked by a test), split into 2–3 sections; each item is a short `point` or a `formula` / `format` shown in a monospace block.
- Accountancy: journal format and debit/credit rules, ledger format, cash book, BRS, trial balance, suspense account, SLM and WDV depreciation, provision for doubtful debts, Trading / P&L / Balance Sheet formats, adjustments. Economics: demand and supply elasticity, Laspeyres / Paasche / Fisher, mean / median / mode, Karl Pearson and Spearman, CPI and inflation, market equilibrium. Business Studies: key terms and comparison points. English Core: chapter points, poem summaries, formats for notice / letter / speech and grammar rules. Computer Science: number systems, Boolean laws and gates, Python syntax, strings, lists and tuples, dictionaries, modules, cyber law.
- Tagged clearly: every row has `tags = ["revision-sheet", "cbse-class-11", "<subject>", "module:<module-slug>", ...topic tags]`.
- Honest note: Class 11 Economics has statistics and microeconomics modules only. National income and the money multiplier are Class 12 macro topics and have no module here, so no sheet covers them; the elasticity and index-number formulas that do belong to Class 11 are included.

**Data**
- Model `RevisionSheet` (`revision_sheets`): `course_id`, `module_id` (unique), `title`, `summary`, `sections` (JSON), `item_count`, `tags`. Migration `0014_revision_sheets` (revision `0014_revision_sheets`).
- Seed: `python -m app.seed_revision_sheets` (optional `--course <slug>`). Upserts by module; a second run reports `0 created, 46 unchanged`.
- API (login required): `GET /api/v1/revision/sheets` (optional `?course=<slug>`), `GET /api/v1/revision/sheets/{id}`. Only sheets of published, non-deleted courses and live modules are returned; unknown id → 404; malformed id → 422; bad `?course=` → empty list. Sheets are shared content with no per-user state.

**Frontend**
- `/revision` now has two tabs: Flashcards (unchanged, default) and Revision sheets. The sheets tab lists all 46 sheets grouped by subject and chapter, with a search box (chapter title, summary, subject, section headings, tags), result count, empty-search message and clear button.
- Reading view: subject · chapter · "Revision sheet" eyebrow, chapter title, summary, numbered sections, bullets for points and mono blocks for formulas and formats. Actions: "Open flashcards" (switches tab) and "Practise this chapter" → `/practice?course=<course-slug>`; the Practice page now reads `?course=` and filters the exercise list to that subject, with Clear filters restoring all.
- Light and dark are deliberate: cards, hover and the reading card use existing tokens; formula blocks use `surface-secondary`.
- Print: `@media print` hides the sidebar, top bar, page header, tabs and actions (plus `print:hidden` on the shell); `.print-sheet` forces black text on a white card in both themes, wraps long formula lines and avoids breaking sections, lists and formula blocks across pages.

**Verification**
- `pytest -q`: **319 passed** (12 new in `backend/tests/test_revision_sheets_api.py`: every subject/module has one sheet of 10–20 items, tags, required formulas and formats; login required, list by course, draft/archived/soft-deleted hidden, unknown `?course=`, get one with sections and kinds, unknown id 404, malformed id 422, both learners see the same sheet and the table has no per-user columns).
- `npx tsc --noEmit` 0; `npm run build` exit 0.
- Crawl (`run_qa.py`): 69 records, all 200, 0 console errors, 0 failed API calls, 0 overflow. Journeys (`journeys.py`): 11/11. `light_mode.py`: 183/183. `light_states.py`: 59/59.
- New `artifacts/qa/revision_sheets.py`: **97/97** at dark and light × 1440 / 834 / 390 — tabs, 5 subjects, 46 cards, search hit / empty / clear, reading view (3 sections, formula blocks, both item kinds), actions, no overflow on list and reading view, the Practice link landing filtered, "Open flashcards" returning to the card tab, print media in desktop for both themes (sidebar and actions hidden, sheet title visible, text `rgb(17,17,17)` on `rgb(255,255,255)`), no console errors or failed API calls. Data in `artifacts/qa/revision_sheets.json`; 16 screenshots in `artifacts/qa/shots/sheets/`.

**Looked at:** the full list in dark desktop and light tablet/mobile, the reading view in dark and light desktop and dark/light mobile, both print screenshots, and the Practice page after "Practise this chapter" in light desktop. The list is scannable and the reading view shows formulas as clear mono blocks; light mode text is dark on paper with coral accents; on 390 the formula blocks wrap instead of clipping.

**Not verified:** print was checked with Chromium print-media emulation, not a real printer or a PDF export; search covers titles, summaries, headings and tags, not every item line; sheets are static seed content (no admin editor); Chromium only.

## 14. Admin AI Import in local mode, no AI key (2026-12-28)

`/admin/ai` and `POST /api/v1/admin/ai/preview` returned 503 when no `GEMINI_API_KEY`, `OPENAI_API_KEY` or `ANTHROPIC_API_KEY` was set, so an upload could never be tried. Admin AI Import now has a local, rules-based mode that runs with zero external calls. A key still wins when one exists.

**Local mode (`backend/app/services/local_outline.py`)**
- Input: the text extracted from the upload (PDF via pdfplumber, DOCX via the standard library, TXT / MD / code as UTF-8). No external service is called.
- Outline: headings are detected as markdown `#`..`######`, "Chapter N" / "Unit N" / "Part N" / "Module N" / "Book N" and "Lesson N" / "Section N" lines, numbered prefixes ("1.", "1.1", "1.2.3"), and short standalone Title Case or ALL CAPS lines (context-checked so wrapped prose lines are not taken for headings). The first title-like heading at the top becomes the course title.
- Grouping: module-level headings become modules, deeper headings become lessons. Caps: at most 14 modules and 8 lessons per module; extra chapters are merged into groups (their headings become lessons, or `###` sub-headings inside a lesson) and extra lessons are merged by size. A lesson body larger than about 520 words is split into parts when there is room. When a document has no headings, or a single title line only, the text is split into modules and lessons by paragraph and word count (parts are named "Part 1", "Part 1.1"). No text is dropped in the capped runs tested; each lesson is capped at about 1,200 words.
- Lesson body: markdown from the matching part of the source — paragraphs, `###` sub-headings, `-` lists for bullet lines, long paragraphs split at sentence breaks. Then a short "Key points" list of up to four real sentences from that same section, chosen by keyword overlap.
- No invented content: every body line and every key point is a sentence or heading from the document (checked by tests and by the QA script). No new examples, numbers or definitions are added. The builder only adds structure: course and lesson titles from detected headings, slugs, a one-line description taken from the first sentence, word-count based duration, and tags from the topic hint or the most frequent words in the document.

**Mode reporting and import**
- `GET /api/v1/admin/ai/config` (admin) returns `{"mode": "local" | "ai", "mode_reason": "..."}`. `preview` returns the same two fields and tags the structure with its generator.
- `POST /api/v1/admin/ai/preview` works with no key: 200 with `mode: "local"`, `text_length`, `text_preview`, `source_id`, `summary`, the full structure, and every lesson already carrying its `content_markdown`.
- `POST /api/v1/admin/ai/import` in local mode writes the real lesson `content` and `content_markdown` at once, sets `source_text` on the course, creates no exercises and no quizzes, and schedules no background generation. The status endpoint reports `done: true` at once. The previewed body is validated before anything is written, so a bad payload creates nothing.
- AI mode is unchanged: when a key is set, the AI outline/lesson/quiz path runs as before. A structure whose generator is local is always imported locally, even if a key is added later.
- Guard rails: max upload size unchanged (10 MB request size middleware). Empty files, too little text, broken DOCX/PDF and image-only PDFs without a key get a 400 with a plain message ("This file is empty...", "Could not find enough text...", "This PDF has no selectable text...", "Image files need an AI key..."). A generated 60-page PDF previewed in 0.66 s and imported in 0.08 s with no key.

**Frontend `/admin/ai`**
- Same page, no new route or nav item. On load it asks `/admin/ai/config` and shows a calm card in the existing theme: "Local mode · No AI key set — No AI key is set, so the course outline is built locally from the document headings and the lesson text is copied from your file. No exercises are generated." An AI-mode card shows when a key is set.
- Upload card keeps drag-drop and the file input; `.docx` is now accepted; the hint reads "PDF · DOCX · TXT · MD · Image (max 10 MB)". The button reads "Build outline from document" in local mode.
- Preview shows a "Local mode · no AI key" badge, the course card, the text-length line ("Read 1,331 characters of text from qa_ai_sample.docx and found 2 modules with 4 lessons. Each lesson is filled from the matching part of the document. No exercises are generated."), and every module with its lessons expanded by default (local mode shows each lesson's word count).
- Import keeps the polling progress card and, in local mode, says "Building the course from your document..." with no background-generation wording. Done says "Course imported — Every lesson is filled from your document. No exercises or quizzes were generated in local mode." with module, lesson and mode badges and the "View course" link. Error state unchanged.

**Verification**
- `pytest -q`: **341 passed** (319 before + 22 new). `tests/test_local_outline.py` (12 pure tests): markdown headings, "Chapter N" + ALL CAPS, numbered 1./1.1, title line before chapters, prose lines not taken for headings, no-heading fallback, tiny document, 30-chapter × 12-subsection cap (<=14 modules, <=8 lessons, no lost chapter text, under 5 s), very long single-section document, lessons contain only source text and key points are verbatim, bullets and wrapped lines, title hint / filename. `tests/test_ai_import_local.py` (10 tests): local config, AI mode still wins when a key exists, admin-only, DOCX preview → import → status done with real bodies and no placeholder, no exercises or quizzes, `source_text` set, TXT preview → import, empty / short / broken DOCX / broken PDF errors, missing lesson body rejected and nothing written, DOCX reader keeps headings and lists.
- `npx tsc --noEmit` 0; `npm run build` exit 0.
- Crawl: 69 records, all 200, 0 console errors, 0 failed calls, 0 overflow (`/admin/ai` at desktop, tablet, mobile). Journeys 11/11. `light_mode.py` 183/183. `light_states.py` 59/59.
- New `artifacts/qa/ai_import.py`: **154/154** with no AI key. API: config local, 60-page PDF preview (0.66 s) and import (0.08 s) with status done and no exercises, empty file and broken DOCX rejected. Browser (admin `admin@dsir.dev`): dark and light × 1440 / 834 / 390 — notice on `/admin/ai`, upload of a generated DOCX (`artifacts/qa/fixtures/qa_ai_sample.docx`), preview badge + text-length line + 2 modules + 4 lessons, Approve & Import, done step with badges and link, course page, lesson page with real body text, bullets and the Key points list, 0 console errors, 0 failed calls, 0 horizontal overflow. Each QA course starts with "QA-ONLY" and is soft-deleted right after its round; the script confirms 0 QA-ONLY courses in the public catalogue and the admin list. Data in `artifacts/qa/ai_import.json`; 36 screenshots in `artifacts/qa/shots/ai/`.

**Looked at:** the notice in dark and light desktop and light mobile, the preview in dark desktop and dark mobile and light tablet, the done step in light desktop and dark mobile, the key-points lesson page in light desktop and light mobile, and the course page in dark tablet. The notice is calm and uses the existing card style, the preview lists every module with its lessons and word counts, and the lesson text and Key points are readable prose from the document.

**Not verified:** the AI path with a real key was not run against a live provider (code path kept as it was); image OCR and scanned image-only PDFs need a key and were not run; the generated DOCX is a minimal Word file, not one saved by Microsoft Word; Chromium only. Local-mode courses have no quizzes or exercises by design, while the shared course page template still carries its standard line about "practice questions for every chapter".

---

## 15. Exam countdown, simpler navigation, AI chat layout and companion QA (2026-12-30)

**AI Tutor chat layout (`/ai`)**
- The AI route now fills the viewport: `AppShell` gives `/ai` a full-height column (`h-[100dvh]`, inner scroll only) and the page root is a flex column instead of the old fixed `calc(100dvh - 21rem)` height. The title stays at the top, the message list fills the middle and scrolls on its own (`min-h-0 flex-1 overflow-y-auto`, scrolled by setting `scrollTop` on the list, so the page never moves), and the reply box stays at the bottom on 1440, 834 and 390, dark and light.
- Sidebar open and collapsed, chats drawer on mobile, short thread, long thread (6 long assistant replies) and empty conversation all checked. The in-lesson AI entry is still a link to `/ai?q=...` and uses the same page.
- New `artifacts/qa/ai_chat.py`: **204/204** (`artifacts/qa/ai_chat.json`, screenshots in `artifacts/qa/shots/ai_chat/`). Checks: page does not scroll, title at the top, reply box visible above the mobile bottom bar, chat card fills the space, message list sits between title and reply box, long replies overflow neither the list nor the page sideways, long thread scrolls inside the list, newest message end is inside the list, scrolling the list up keeps the page still, typing keeps the box in place, empty conversation, chats drawer, sidebar collapsed/expanded, 0 console errors.

**Simpler navigation**
- Main items are only Today, Courses, Practice, Revision and AI Tutor (desktop sidebar and mobile/tablet bottom bar). Everything else (School, Progress, You, plus Admin for admins) lives inside one More menu.
- On the mobile drawer, More now starts closed and opens on tap; it opens by itself only when the learner is already on one of those pages. The desktop sidebar keeps More under the five items; when the sidebar is collapsed, More expands the sidebar and opens the menu. No route was removed.
- New `artifacts/qa/nav_exam.py`: **86/86** (`artifacts/qa/nav_exam.json`). Checks at 1440 / 834 / 390 dark and light: sidebar shows exactly 5 links with More closed; all 16 extra pages are inside More; More from the collapsed bar expands the sidebar and its menu; drawer shows 5 primary + closed More, opens to all 16 pages, a More link navigates and closes the drawer; every extra route returns 200 with a heading for a student; no horizontal overflow.

**Exam countdown and weekly pace**
- `GET /api/v1/users/me/exam-pace` (login required) computes from real data: the five live CBSE Class 11 courses, 46 chapters (modules) and 67 lessons; chapters finished when every lesson in them is complete; days left to 14 February 2027; weeks left; lessons per week and per day to cover every remaining lesson by that date; and this week's chapters in course order with the next lesson link and how many lessons to do in each. When all lessons are done it reports 0 per week.
- Today shows a calm card under the greeting: "CBSE Class 11 exams — Exams start in N days", the date and weeks left, chapters done out of 46, "To cover every chapter, aim for about N lessons a week (about N a day).", and up to six "This week's chapters" rows (subject, chapter, lessons this week) that open the lesson. The card is rendered from the endpoint only, so it changes every day and as lessons are ticked.
- The countdown is computed from today's date in India Standard Time (CBSE exam dates are IST), so it changes at midnight in India. On 30 December 2026 it reads 46 days to 14 February 2027 (7 weeks, 10 lessons a week, 2 a day). The QA run happened at about 01:30 IST on 30 December, so it read 46 days.
- `tests/test_exam_pace.py` (4 new tests): login required; five subjects in order, chapters/lessons totals, weekly and daily pace match the arithmetic, this week's chapters are real chapters with lesson links; completing one lesson lowers the remaining count and moves the first chapter; course detail reports its exercise count.

**Course page line**
- `GET /api/v1/courses/{slug}` now returns `exercise_count` (non-deleted exercises). The course page shows "N lessons and M modules. Clear notes and worked examples for every chapter." when the count is 0, and keeps "Practice questions for every chapter." otherwise. Verified with a seeded course (Accountancy) and a QA course with no exercises.

**Sandbox buttons and emoji**
- Found and fixed a real bug while checking emoji in the lesson sandbox: a wrapper around `<Sandbox>` used `onClickCapture` with `stopPropagation()`, which stopped React from ever delivering clicks to the sandbox's own buttons (Run, Reset, Copy, Fullscreen). It is now a bubble-phase `onClick`, so the buttons work and clicks still do not reach surrounding lesson controls.
- Font stacks for sans, mono and the sandbox HTML/output now fall back to `Segoe UI Emoji`, `Apple Color Emoji` and `Noto Color Emoji`. New `artifacts/qa/sandbox_emoji.py`: **18/18** (`artifacts/qa/sandbox_emoji.json`) — the inline Python sandbox in a Computer Science lesson loads, `print("Hello 🙂 from Python")` runs and shows the emoji in the output, the output font stack includes the emoji fallbacks, Reset restores the starting code, 0 console errors, at 1440 dark, 1440 light and 390 dark. The emoji renders as a colour emoji in the screenshots (Chromium with the Noto Color Emoji font installed in the QA environment).

**Companion overlay `/companion`**
- New `artifacts/qa/companion.py`: **80/80** (`artifacts/qa/companion.json`). Signed out, `/companion` redirects to `/login?redirect=%2Fcompanion` and the sign-in form fits. Signed in, at 1440 / 834 / 390 dark and light: the panel is fully inside the viewport, no horizontal overflow, Streak/Due/Messages shown, all four links point at `/revision`, `/exams`, `/messages` and the learner's next lesson, tutor form shown, no app chrome around the overlay; close leaves the floating button, Alt+K reopens, dragging the header moves the panel; the tutor form gives the no-key study-tip reply or a clear message; Continue learning opens the lesson player and Mock examination opens `/exams`; 0 console errors.

**Tests and QA numbers**

| Check | Result |
|---|---|
| `pytest -q` | 345 passed (4 new in `backend/tests/test_exam_pace.py`) |
| `npx tsc --noEmit` | 0 errors |
| `npm run build` | exit 0 |
| `run_qa.py` crawl | 69 records, 0 bad status, 0 console errors, 0 failed API calls, 0 overflow |
| `journeys.py` | 11/11 |
| `light_mode.py` | 183/183 |
| `light_states.py` | 59/59 |
| `revision_sheets.py` | 97/97 |
| `ai_import.py` | 154/154 |
| `ai_chat.py` (new) | 204/204 |
| `nav_exam.py` (new) | 86/86 |
| `companion.py` (new) | 80/80 |
| `sandbox_emoji.py` (new) | 18/18 |

`journeys.py`, `light_mode.py` and `light_states.py` now look up the seeded exercise and quiz ids by title with `psql` instead of hard-coding ids from an older database, so they run on any freshly seeded database.

**Looked at:** AI chat long thread in dark desktop, light desktop, dark mobile, light mobile and dark tablet; AI chat short thread in light tablet; the AI chats drawer in dark mobile; the Today page with the exam card in dark and light desktop and dark mobile; the open More drawer in dark mobile; the companion panel in dark/light desktop and dark mobile and the reply in light mobile; the sandbox output with a colour emoji in light desktop and dark mobile and the full lesson page in light desktop.

**Not verified:** the live site's admin login/upload was not run (no live admin session was used; local admin was used for `ai_import.py`); the AI provider path with a real key was not run; the desktop Electron/Tauri shell was not run — only the `/companion` web route in Chromium; the assistant reply in `companion.py` is the no-key study tip; the live site was checked in Chromium at 1440 as the demo learner only (summary card, sidebar and `/ai` layout); mobile and light live checks were local only; Chromium only; no screen reader pass.
---

## 16. Local AI Tutor, Do this now card, saved exam date and live checks (2026-12-30)

**Local AI Tutor (no AI key)**
- New `backend/app/services/local_tutor.py` answers from the course notes with rules and search only: no network call. It loads the published lessons, their revision notes and exercises, ranks them against the question terms (title, chapter, text and phrase weighting), and formats a short grounded answer: **Definition** from the lesson text, **Key points** from the lesson's Quick revision / Summary (or learning objectives), one **Format / Formula / Example** block when the chapter has one, and **Read and practise** links to the lesson and up to two exercises for that lesson (or chapter). The Writing Skills question uses the seeded revision sheet format block and links to the chapter and its exercises.
- Revision notes fallback: the live database has no `revision_sheets` rows (the Revision page there is empty; not changed because sheets must stay as they are). `_load_tutor_notes` therefore reads the seeded revision notes in `app/content/revision` for any missing sheet. This is read-only and never doubles rows that already exist (local has all 46 rows; the live answer for "how do I write a business letter" uses the seeded Writing Skills sheet).
- Six common questions now get a real answer: trial balance (definition, summary, format, lesson + practice links), accounting equation (definition, summary, `Assets = Liabilities + Capital`, links), capital vs revenue expenditure (both definitions, summary, links), elasticity of demand (Ed definition, summary, formula, links), business letter (formal letter format, marking points, chapter + practice, revision link), loop in Python (while-loop definition, revision points, while-loop example, links).
- When no note is close, the answer says "I could not find this in your course notes, so I will not guess." and names the closest chapter only when the question shares enough real terms; otherwise it suggests asking about a chapter and links to Courses. Greetings get a short guide, never an invented answer.
- Mode is explicit: `GET /api/v1/ai/mode` returns `local` / "From your course notes" / the reason. Each assistant message stores `mode` (`local` or `ai`, new column `ai_messages.mode`), and the chat shows a small "From your course notes" or "AI" line under every reply. The empty chat shows a "Local mode: answers come from your course notes" note and four concrete starter questions. Internal links in answers render as Links. Layout is unchanged (only the list scrolls; reply box at the bottom). The AI provider path is used when a key is set; if every provider fails, the answer falls back to the course notes and is marked local.
- Also fixed: chat create / send / archive now commit before the reply, so a fast follow-up request cannot miss the conversation.
- `backend/tests/test_local_tutor.py` (13 tests): pure tests for definition/key points/formula/links, no-match wording, closest chapter, greeting, revision format; API tests for the mode endpoint, the six questions and the off-topic case (stored mode `local`).
- New `artifacts/qa/local_tutor.py`: **196/196** (`artifacts/qa/local_tutor.json`). API: mode local, six answers with expected text and `/courses/` + `/practice/` links, off-topic wording, stored mode. Browser at 1440x900, 834x1112 and 390x844 in dark and light: empty chat note and starters, trial balance answer (badge, definition, format, lesson and practice links, page does not scroll, list scrolls top/bottom, reply box visible, no sideways overflow), business letter and off-topic answers, empty conversation, 0 console errors. 12 screenshots in `artifacts/qa/shots/local_tutor/`.

**Today "Do this now" card**
- `GET /api/v1/users/me/exam-pace` now also returns `next_lesson`: the first unfinished lesson of this week's first planned chapter, with course, chapter, lesson title and slug, description, up to three objectives, lesson number and lessons in the chapter. It is null when every lesson is done.
- Today shows a small "Do this now" card directly under the exam card: the lesson title, "Course · Chapter · Lesson N of M", "What it covers" (description + objectives) and a Start button that opens `/courses/<slug>/learn?lesson=<slug>`. When every chapter is done the card says "Every chapter is done. Next: revise and practise." with links to Revision and Mock exams.

**Exam date in Settings**
- New column `users.exam_date` (migration `0015_exam_date_answer_mode`, nullable, NULL = default 14 February 2027). `PATCH /api/v1/users/me` accepts `exam_date` (YYYY-MM-DD) and validates 30 Dec 2026 to 31 Dec 2029; sending `null` goes back to the default. `UserResponse` / `/auth/me` return it.
- `GET /api/v1/users/me/exam-pace` keeps its path and India-time day count and uses the saved date (or the default) for days left, weeks left and the weekly/daily pace; `exam_date` in the response is the date in use.
- Settings now has an "Exam date" card with a date input, Save, "Use 14 Feb 2027" reset (shown for a custom date), and a status line ("Using the default date: 14 February 2027" / "Saved on your account: YYYY-MM-DD"). Saving refreshes the user and invalidates the exam pace and dashboard queries.
- `backend/tests/test_exam_date.py` (4 tests): default date and next lesson; saved date changes countdown and pace and survives reload; reset with null; invalid dates rejected (422); next lesson null and pace 0 when every chapter is done.
- New `artifacts/qa/exam_date.py`: **72/72** (`artifacts/qa/exam_date.json`). API: default, saved date arithmetic (IST), other learner keeps default, 422 for bad dates, reset, next lesson, done state. Browser at 1440x900 and 390x844 dark and light: default countdown and Do this now card with Start (Start opens the lesson), Settings default value, save 1 March 2027, reload persistence, Today shows 61 days / 1 March 2027 and the new weekly pace, reset, back to 46 days, no sideways overflow, 0 console errors; done-state learner sees "Every chapter is done" with Revision and Mock exams links. 10 screenshots in `artifacts/qa/shots/exam_date/`.

**Live checks on https://dsir.dpdns.org (demo learner, real Chromium)**
- After deploy of `cac2853` and `185f4cf`, a live browser script logged in as `demo@dsir.dev` and ran 36 checks, all passed: Today at 1440x900 and 390x844 in dark and light (46 days, 14 February 2027, Do this now with the first Accountancy lesson and Start link, no overflow), AI Tutor at the same sizes and themes (local note, starter -> "What is a trial balance?" answer with badge "From your course notes", definition, format, lesson link `.../learn?lesson=preparing-a-trial-balance` and practice links, page and list scrolling correct, reply box visible, no overflow, 0 page errors), API answers for business letter, loop and off-topic, Settings save of 1 March 2027 -> Today showed "Exams start in 61 days" and "1 March 2027", then reset back to the default (demo account restored). Screenshots: `artifacts/qa/shots/live_final/` (`live_desktop_dark_today.png`, `live_desktop_light_today.png`, `live_desktop_dark_ai_trial.png`, `live_desktop_light_ai_trial.png`, `live_mobile_dark_today.png`, `live_mobile_dark_ai_trial.png`, `live_mobile_light_today.png`, `live_mobile_light_ai_trial.png`, `live_business_letter.png`, `live_settings_saved.png`, `live_today_saved_date.png`).
- Test chat conversations made by the live check on the demo account were archived afterwards.

**Full checks (local, same run)**
- `pytest -q`: 362 passed (13 new local tutor, 4 new exam date, 4 exam pace); `npx tsc --noEmit`: 0 errors; `npm run build`: exit 0.
- `run_qa.py` crawl: 69 records, 0 bad status, 0 console errors, 0 failed calls, 0 overflow. `journeys.py` 11/11. `light_mode.py` 183/183. `light_states.py` 59/59. `revision_sheets.py` 97/97. `ai_import.py` 154/154. `ai_chat.py` 204/204. `nav_exam.py` 86/86. `companion.py` 80/80. `sandbox_emoji.py` 18/18. `local_tutor.py` 196/196. `exam_date.py` 72/72.

**Not verified**
- AI provider path with a real key (AI badge and provider answers) was not run; only the local mode is tested live.
- Live admin login/upload was not run; admin checks stay local.
- Live `/revision` has 0 sheets in the production database (pre-existing; sheets were left as they are). The local tutor reads the seeded revision notes for those answers.
- Electron/Tauri shell, non-Chromium browsers and screen reader were not run.

---

## 17. Final verification pass (2026-12-30) — live seed, screenshots and full checks

**Base:** `main` at `bb4cb32`. Live site `https://dsir.dpdns.org` (demo learner `demo@dsir.dev`). Local checks on a freshly migrated and seeded database (PostgreSQL via `pgserver`, FastAPI on :8010, Next.js production build on :3000, no AI key).

### 17.1 Live screenshots inspected (`artifacts/qa/shots/live_seed/`)

The saved shots from the earlier stopped turn were not present in this workspace, so they were taken again with `artifacts/qa/live_seed.py` after two QA-script fixes (below). 28 real PNGs at 1440×900 and 390×844, dark and light.

| Screen (files) | What it shows |
|---|---|
| Revision — `{desktop,mobile}_{dark,light}_revision.png` | Revision page with Flashcards and Revision sheets tabs (sheets active), search box, "46 sheets · 5 subjects", Accountancy · 12 chapters, chapter cards with CHAPTER 01/02/03, item counts (14, 14, 13 items) and "Open sheet". Dark and light both readable; 390 shows the bottom tab bar and single-column cards; no sideways overflow. |
| Practice — `{desktop,mobile}_{dark,light}_practice.png` | Practice hub filtered to Accountancy via `/practice?course=...`, cards with type icon, difficulty chip (MEDIUM/EASY), title, description, "Numerical Problem · 10 XP · time" and Start link. Accountancy project/exam chapter practice ("Minutes left for long-answer questions", "Viva share of the project marks") is present and reachable in the list. No overflow at 390. |
| Mock result — `{desktop,mobile}_{dark,light}_mock_result_top.png` and `..._mock_result_wrong.png` | "Not quite yet" result card with score %, correct/total, XP earned, time, attempt line (Attempt 2 of 2 / 2 of 3 / 3 of 3, best score, no-attempts-left state with disabled "No attempts left" button), "Practice what you missed" and "Back to mock exams". Below: "Review your answers", "N to review", wrong answers first with correct answer, explanation and a "Revise this chapter: <chapter> →" link (for example Recording of Transactions — II, Project Work and Exam Preparation, Trial Balance and Rectification of Errors). Chapter links returned HTTP 200. |
| Tutor — `{desktop,mobile}_{dark,light}_tutor_forms.png` | AI Tutor with "forms of business organisation" reply: heading "Forms of Business Organisation Compared", badge "From your course notes", key points (sole trader, partnership, HUF, cooperative, company), Read and practise links to the Business Studies lesson and a practice exercise; reply box stays at the bottom on 390; no overflow. |
| Tutor — `{desktop,mobile}_{dark,light}_tutor_depreciation.png` | AI Tutor with "depreciation straight line and written down value" reply: heading "Depreciation — Straight-Line and Written-Down-Value Methods", badge "From your course notes", formula block (closing book value = opening book value − depreciation), Read and practise links to both Accountancy lessons and two practice exercises; no overflow. |

Things that looked off (none block use): on 390 the result toast ("Score: 0% — need 40% to pass.") briefly overlaps the fixed top bar title (shown as "Pre-Bo…") on the mock result screen. The tutor sidebar showed "Chats (N)" because the live QA runs left test conversations on the demo account; those test conversations were deleted afterwards (demo account now has 0 conversations).

### 17.2 Live content counts (exact, from the live API)

| Subject | Chapters (modules) | Lessons | Practice exercises | Chapters with practice | Mock papers |
|---|---:|---:|---:|---:|---|
| Accountancy | 12 | 26 | 30 | 12 / 12 | **3** — Half-Yearly (30 q, 90 min), Annual (48 q, 180 min), Pre-Board (36 q, 120 min) |
| Business Studies | 10 | 10 | 10 | 10 / 10 | 1 — Full-Syllabus (48 q, 90 min) |
| Computer Science | 8 | 8 | 8 | 8 / 8 | 1 — Full-Syllabus (48 q, 90 min) |
| Economics | 8 | 8 | 8 | 8 / 8 | 1 — Full-Syllabus (48 q, 90 min) |
| English Core | 8 | 15 | 48 | 8 / 8 | 1 — Full-Syllabus (48 q, 90 min) |
| **Total** | **46** | **67** | **104** | **46 / 46** | **7** |

- Revision sheets (already confirmed, re-read): 46 sheets, 584 items — Accountancy 12 sheets/155 items, Business Studies 10/132, Computer Science 8/89, Economics 8/118, English Core 8/90.
- **Mock paper count note:** the brief expected exactly one mock paper per subject. Four subjects have exactly one (the new 48-question, 90-minute full papers). Accountancy has **three** pre-existing seeded papers (Half-Yearly, Annual, Pre-Board) from an earlier seed; `seed_mock_exams.py` leaves a subject untouched when any mock paper exists. These seeded papers were kept as they are (the brief says not to change seeded content). No mock paper was added, removed or edited in this pass.
- Live demo account state: Business Studies, Economics, Computer Science and English Core mock papers now have 0 of 2 attempts left (used by live QA runs); Accountancy Half-Yearly 1/2, Annual 1/2, Pre-Board 3/3 remain. Business Studies and Economics show "used 2" but their results endpoint answers 404 (no completed attempt saved), so "Review last attempt" is not available for those two.

### 17.3 Live verification (`artifacts/qa/live_seed.py`): 72 / 72 checks passed

Two QA-script fixes were needed before the run:
- `live_seed.py` took the paper's question count from the header with a case-sensitive regex; the header is uppercased by CSS ("QUESTION 1 OF 30"), so it defaulted to 48 and tried to go past the last question. The regex is now case-insensitive.
- `live_seed.py` assumed the four new papers still had attempts. It now picks a playable paper per viewport/theme (preferring the new papers, then any mock with attempts left) and prints the paper it used. It also asks the two tutor questions the brief names: "forms of business organisation" and "depreciation straight line and written down value" (it used to ask "journal entries and posting").

Results: API (demo login, 46 sheets/584 items, 5 subjects, 104 exercises covering 46/46 chapters, Accountancy project chapter practice, mock papers for all 5 subjects, four new papers 48 q / 90 min) — all passed. Browser at 1440×900 and 390×844, dark and light: Revision (46 cards, 5 subjects, no overflow), Practice (Accountancy filter with project-chapter exercise, no overflow), mock paper opened and completed to the result screen (30, 48 and 36 questions across the combos; wrong-answer chapter links 30/36/36/36, all links 200, no overflow), both tutor answers (badge "From your course notes", lesson and practice links, no overflow), 0 page/console errors. JSON: `artifacts/qa/live_seed.json`.

### 17.4 Remaining local checks (all passed on the final tree)

| Check | Result |
|---|---|
| `pytest -q` (backend) | **374 passed** (782 warnings), 0 failed |
| `npx tsc --noEmit` | 0 errors |
| `npm run build` | exit 0 |
| `run_qa.py` crawl | **69 records** (desktop 30, mobile 30, tablet 8 + 1 meta line), all HTTP 200, 0 console errors, 0 failed `/api/` calls, 0 horizontal overflows |
| `journeys.py` | **11/11** steps |
| `light_mode.py` | **183/183** |
| `light_states.py` | **59/59** |
| `revision_sheets.py` | **97/97** |
| `ai_import.py` | **154/154** |
| `ai_chat.py` | **204/204** |
| `nav_exam.py` | **86/86** |
| `companion.py` | **80/80** |
| `sandbox_emoji.py` | **18/18** |
| `local_tutor.py` | **204/204** |
| `exam_date.py` | **72/72** |
| `live_seed.py` (live) | **72/72** |

The crawl's meta line still reports `resolved_lesson: null / lesson_links: 0`; the crawl exit status is 0 and every page passed its checks. No application code changed in this pass, so no product code required a fix.

### 17.5 What changed since `e1b9a27`

- `bb4cb32` — startup content sync (`app.seed_startup`, `app.seed_mock_exams`, missing-exercise insert, revision-sheet upsert), question chapter links (migration `0016_question_chapter_links`, `_chapter_links` in quiz submit/results, "Revise this chapter" link on the result screen), one full mock paper per subject where missing, Accountancy project/exam chapter practice exercises, eight new local-tutor commerce topics, and deploy/render startup updates.
- `f4a3d8d` (this pass) — QA-only: `live_seed.py` picks a playable mock paper, parses the uppercase question count, and asks the two tutor questions from the brief; QA report, evidence log and JSON outputs updated. No product code changed.

### 17.6 Still not verified

- Real AI provider answers (no key configured); only local tutor mode was run.
- Live admin login/upload was not run; admin checks are local.
- Live demo account has 0 attempts left on Business Studies, Economics, Computer Science and English Core mock papers (and Business Studies/Economics have no saved completed attempt to review), so the live mock-result flow was verified on the Accountancy papers instead. A full fresh-account pass on live was not run.
- The 390 px toast-over-title overlap on the mock result screen was fixed after this pass: `Toaster` now starts at `top: 72`, below the 56 px top bar.
- Electron/Tauri shell, non-Chromium browsers, touch devices and screen readers were not run.

## 18. Round 2 — accessibility, tutor matching, admin delete cache, enroll race, exam ladder (`dsir-round1.patch` + `dsir-round3.patch`)

### 18.1 What changed

- **Dark-theme contrast (axe-core 4.10.2, 24 routes × dark and light):** `--ink-tertiary` raised to `#8A93A5` (≈5.1:1 on dark cards); new `on-coral` token `#140B07` replaces white text on coral-500/600 buttons, badges, tab counters and message bubbles; `EmptyState`/`ErrorState` headings are `<h2>`; landing and auth pages sit in `<main>`; the landing code block is focusable. Result: **0 violations in 48 page/theme combinations** (was 514 serious `color-contrast` hits in the first dark audit). Raw result: `artifacts/qa/axe_audit_round2.json`.
- **Local tutor matching:** hyphenated compounds ("e-business"), two-word phrases ("book keeping") and a 60% term-coverage floor for multi-word questions; 7 new tests in `tests/test_local_tutor.py`.
- **Library empty state:** distinguishes "nothing matches that search" (with Clear filters) from "nothing has been shared yet".
- **Admin course deletion now clears Redis:** `admin_delete_course` drops `courses:list:*`, `courses:featured`, `course:detail:{slug}` and `course:modules:{id}:*` after commit. Before, a deleted course stayed publicly readable for up to 5 minutes (`ai_import` QA caught `deleted_course_status=200`). Regression test: `tests/test_ai_import_local.py::test_admin_delete_course_clears_public_caches`.
- **Enroll race (the intermittent `journeys` failure "enroll in Business Studies → continue button missing"):** `POST /users/me/enrollments/{course_id}` only flushed; the commit happened in the `get_db` teardown after the 201 was sent, so the course page's immediate enrollment refetch could return an empty list and leave the CTA on "Enroll Now". The endpoint now commits before responding. Regression test: `tests/test_catalog.py::test_enroll_is_committed_before_the_response_is_sent`. It was not state carry-over: a fresh account failed on the second consecutive run.
- **Mock exam ladder (`app.seed_mock_exams`):** every CBSE subject now has three papers — Half-Yearly (first half of the chapters, 2 min per question, 33% pass, 2 attempts), Full-Syllabus (48 questions, 90 minutes — the existing paper, unchanged) and Pre-Board (full syllabus, 40 questions, 120 minutes, 3 min per question, 40% pass, 3 attempts). The new papers are copies of the authored question bank with options, answers and explanations, each question linked to its source chapter. Added for Business Studies, Computer Science, Economics and English Core (8 papers); Accountancy already had its three from `seed_classroom` (Half-Yearly 30 q/90 min, Annual 48 q/180 min, Pre-Board 36 q/120 min) and was left untouched by title-based idempotency. Tests: `tests/test_mock_paper_ladder.py` (7 tests: pure picker + DB seeder, idempotency, no-duplicate when a title exists).

### 18.2 Verification in this round

| Check | Result |
|---|---|
| Backend `pytest` | **390 passed** |
| axe-core 24 routes × dark/light | **0 violations / 48** |
| `run_qa.py` crawl | 69 records / 68 pages, 0 flagged |
| `journeys.py` | 11/11 (holds with the enroll commit; previously failed intermittently) |
| `light_mode.py` | 183/183 |
| `light_states.py` | see round-3 note below |
| `revision_sheets.py` | 97/97 |
| `ai_import.py` | 154/154 |
| `ai_chat.py` | 204/204 |
| `nav_exam.py` | 86/86 |
| `companion.py` | 80/80 |
| `sandbox_emoji.py` | 18/18 |
| `local_tutor.py` | 204/204 |
| `exam_date.py` | 72/72 |

### 18.3 Still open

- Accountancy's existing Half-Yearly (90 min) and Pre-Board (36 q) papers predate the ladder and were deliberately not modified; only the four other subjects follow the 60/120-minute rungs.
- Crawl meta still reports `resolved_lesson: null / lesson_links: 0`.
- No real AI provider keys in this environment (local tutor mode only); screenshots cover desktop 1440×900, tablet 834×1112 and mobile 390×844 in dark mode.

## 19. Round 4 — exams page grouped by subject, own progress, real lesson links (`dsir-round4.patch`)

### 19.1 What changed

- **`/exams` grouped by subject.** The 15 mock papers (five CBSE subjects × Half-Yearly, Full-Syllabus, Pre-Board) are listed under their subject instead of one flat grid; each card shows the paper's question count, time limit and pass mark, and an **Open exam** link.
- **Each learner's own progress on every paper.** `GET /api/v1/quizzes` now resolves the caller's attempts per quiz and returns `attempts_used`, `attempts_remaining`, `best_score`, `passed` and `can_attempt`, plus `course_title` / `course_slug` taken from the quiz's course (or its module's course for module quizzes). The exam cards show attempts left and best score, and a paper with no attempts left says so before it is opened.
- **Real lesson links.** Each mock paper's blueprint names the chapters it covers (`blueprint.syllabus`) and links back to an existing lesson slug, so "revise this chapter" never points at a dead URL.
- New backend test: `test_mock_exam_list_shows_each_learners_own_progress` in `backend/tests/test_classroom_api.py` (a fresh learner sees 0 attempts and `can_attempt`; after a submitted attempt the count and best score belong to that learner only).

### 19.2 Verification on the round-4 tree

| Check | Result |
|---|---|
| `run_qa.py` crawl | 70 pages, 0 flagged; meta `resolved_lesson` = `/courses/cbse-class-11-business-studies/learn/nature-and-purpose-of-business/nature-purpose-and-classification-of-business`, `resolved_lesson_title` = "Business: Meaning, Objectives and Classification", `lesson_links: 10` |
| `nav_exam.py` | 86/86 |
| `exam_date.py` | 72/72 |
| `journeys.py` | 11/11 (run twice) |
| `axe_exams.py` (axe-core 4.10.2, dark/light × 390/768/1440) | 6/6, 0 violations, no overflow, no console errors |

### 19.3 Still open

- Round-4 numbers were collected on the round-4 build; the `run_qa` meta fields above are the ones re-confirmed on later builds too.

## 20. Round 5 — Practice hub subject picker (`dsir-round5.patch`)

### 20.1 What changed

- **`GET /api/v1/practice/subjects`** returns the five subjects that actually have exercises, with exercise counts (Accountancy 30, Business Studies 10, Computer Science 8, Economics 8, English Core 48 — 104 in total at the time of the run).
- **`/practice` has a subject row.** Subject chips at the top filter the exercise cards; each exercise carries `course_slug` and `course_title` so cards say which subject they belong to. "All subjects" shows every exercise.
- New test: `test_practice_hub_lets_a_student_pick_a_subject` in `backend/tests/test_catalog.py`.
- New QA script: `artifacts/qa/axe_practice.py` (writes `axe_practice.json` and `shots/practice_<theme>_<width>.png`).

### 20.2 Verification on the round-4+5 build

| Check | Result |
|---|---|
| Backend `pytest -q` | **392 passed** (includes the new practice picker test) |
| `npx tsc --noEmit` | exit 0 |
| `npm run build` | exit 0 |
| `axe_practice.py` | **6/6** — 6 subject chips visible, Business Studies filters to exactly 10 cards, axe 0 violations, no overflow, no console errors at 390/768/1440 × dark/light |

### 20.3 Still open

- The nine general QA scripts were not re-run on the round-5 build in that round; their numbers on the round-6 build are in section 21.

## 21. Round 6 — mock exam "Before you start" screen, resumable attempts, live seed reset (`dsir-round6.patch`)

### 21.1 What changed

- **Mock exams wait for the learner.** Opening a mock paper used to `POST /quizzes/{id}/attempts` straight away, so the 90–120 minute clock started on the click of "Open exam" and the chapters covered were never shown. Mock papers now open on a **Before you start** screen: subject, title, description, time, question count, pass mark, attempts left, best score so far, the chapters in the paper (`blueprint.syllabus`) and the "Before you start" instructions, with **Back to mock exams** and **Start exam now**. The timer starts on Start exam now. Topic quizzes are unchanged.
- **A paper already open resumes.** `GET /api/v1/quizzes/{id}` now reports `active_attempt_id` and `active_attempt_expires_at` for an unexpired `in_progress` attempt (plus `course_title` / `course_slug`). If the paper is reopened, the exam page skips the start screen and resumes the same attempt with the same deadline; an open attempt whose limit has passed is not reported.
- **`live_seed.py` no longer fails on spent demo attempts.** `--reset-demo {auto,yes,no}` (default `auto`, only when `--api` is a loopback address) deletes the demo account's attempts on mock papers before seeding (`removed N spent mock attempts for demo@dsir.dev`), records a step for it, and exports `demo_attempts_reset` and `mock_papers_available`. If no paper is left, the mock-paper run is recorded as **skipped** instead of failed; the summary prints `N/M passed (S skipped)` and the exit code is 1 only when a check failed. The browser run clicks **Start exam now** when the before-start screen is shown and checks that screen (chapters, no overflow, screenshot).
- New backend test: `test_mock_exam_detail_reports_an_attempt_in_progress` in `backend/tests/test_classroom_api.py` (fresh paper has no active attempt and does carry subject + chapters; starting reports the attempt; reopening keeps the same attempt id and deadline; submitting clears it and spends one attempt; an open attempt past its deadline is not reported).

### 21.2 Verification on the round-6 build (fresh VM, app rebuilt from the tree)

| Check | Result |
|---|---|
| Backend `pytest -q` | **393 passed** (392 + the new in-progress test) |
| `npx tsc --noEmit` | exit 0 |
| `npm run build` | exit 0 |
| `light_mode.py` | **183/183** |
| `light_states.py` | **57/58** — `lesson / lesson_step_row` timed out (`scroll_into_view_if_needed: Timeout 5000ms exceeded` while the lesson-list drawer was still animating); the page itself had no error. Fixed and re-run in round 7 (58/58, section 22) |
| `revision_sheets.py` | **97/97** |
| `ai_import.py` | **154/154** |
| `ai_chat.py` | **204/204** |
| `companion.py` | **80/80** |
| `sandbox_emoji.py` | **18/18** |
| `local_tutor.py` | **204/204** |
| `run_qa.py` crawl | **71 records, 0 flagged**; meta resolved lesson, `lesson_links: 10` |
| `axe_practice.py` / `axe_exams.py` | 6/6 each (recorded in section 20; not re-run on this build) |

The first attempt of `light_mode`/`light_states` in that round failed before any browser opened because the QA machine's `psql` shim did not pass `PGPASSWORD`; that is a local-environment shim, not app code, and the scripts were re-run after fixing it.

### 21.3 Still open

- `live_seed.py` was still on its mock-paper run when round 6 ended; its final line is recorded in section 22.
- The practice-hub numbers from round 5 were not re-measured on the round-6 build.

## 22. Round 7 — Today's plan follows the exam countdown (`dsir-round7.patch`, verified in round 8)

### 22.1 What changed

- **Today's plan starts with the lesson the countdown paces to.** For a Class 11 learner with no course in progress yet, "Today's plan" listed only *"Try a quick quiz: Module 1 Assessment — Introduction to Accounting"* while the exam countdown's "Do this now" card pointed at the first Accountancy lesson, *"Meaning, Objectives and Users of Accounting"* — two different "next things" on one screen, and the plan never mentioned the daily pace. Now the first plan task is `exam-pace.next_lesson` (same link as the "Do this now" Start button, "Start here" badge, **Start lesson**), and both the task and the plan header carry the daily target worked out from the exam date ("2 lessons a day to finish before 14 Feb"). When a course *is* in progress, its "Continue lesson" task also shows the daily target in its meta line.
- **A school assignment can no longer be pushed out of the plan.** The plan keeps at most five tasks; the upcoming assignment was added last, so with a due flashcard review, a mistake to fix, a weak topic and a quiz it was the one dropped. The assignment ("Hand in: … Due …") is now placed right after the lesson task, before flashcards, mistakes, weak topic and quiz.
- **Test hook.** The plan list carries `data-testid="today-plan"`.
- **New QA script** `artifacts/qa/today_plan.py` (25 checks, `today_plan.json`, `shots/today_plan/`): a fresh account's plan starts with the pace lesson, "Start here", linking to the same lesson as "Do this now"; the plan states the lessons-a-day target for 14 Feb 2027; the lead task is not an unpractised quiz; no sideways overflow and no console/page errors at 1440×900 and 390×844 in dark and light.
- **Checker fixes (round 8).**
  - `light_states.py` — `lesson / lesson_step_row` had failed in round 6 (57/58) with a 5 s scroll timeout. The real cause: the lesson rows in the lesson-list drawer are `<a>` links, not `<button>`s, so the old selector matched the list behind the drawer backdrop or nothing. `check()` now brings targets into view with a wait-for-attached/visible helper and an in-page scroll fallback, and the row is taken from the open drawer (`[role="dialog"][aria-label="Lessons"] nav[aria-label="Course lessons"] a:visible`). Result: **59/59** (the step now reports hover + focus instead of one error).
  - `today_plan.py` — the "Start here" badge is styled uppercase and `inner_text()` returns "START HERE"; the check is now case-insensitive.

### 22.2 Verification on the round-7 build (round-8 run, fresh VM rebuilt from the tree)

| Check | Result |
|---|---|
| Backend `pytest -q` | **393 passed** |
| `npx tsc --noEmit` | exit 0 |
| `npm run build` | exit 0 |
| `today_plan.py` | **25/25** |
| `light_mode.py` | **183/183** |
| `light_states.py` | **59/59** |
| `live_seed.py` (against `:3000` / `:8010`) | **81/81 passed, 0 skipped** — final line `81/81 passed`; reset step "removed 0 spent mock attempts for demo@dsir.dev"; `mock_papers_available: 4`; all four viewport/theme runs went through the **Before you start** screen and **Start exam now** |
| `run_qa.py` | 71 records, 0 flagged (round-6 build; the dashboard plan does not change the crawl) |

### 22.3 Still open

- `revision_sheets`, `ai_import`, `ai_chat`, `companion`, `sandbox_emoji`, `local_tutor` and `run_qa` were last run on the round-6 build (section 21); round 7 only touched the dashboard plan and a QA script, and those scripts were not re-run on the round-7 build.
- `live_seed.py`'s demo-attempt reset only runs when `--api` is a loopback address; on the deployed site no reset is attempted.
- The plan still picks its lesson task from the learner's most recent course when one is in progress and from the exam pace otherwise; a learner juggling two active courses sees only one lesson in the plan (the other courses stay under "Your subjects").

## 23. Round 9 — revision-first Today in the last three weeks before the first paper (`dsir-round9.patch`)

### 23.1 What changed

- **Today switches from "learn" to "revise" 21 days before the first paper.** `GET /api/v1/users/me/exam-pace` now returns `phase` (`"learn"` or `"revise"`; `REVISION_WINDOW_DAYS = 21` in `backend/app/api/users.py`, schema field on `ExamPaceResponse`). Inside the window the pace stops planning new chapters: `lessons_per_week = 0`, `lessons_per_day = 0`, `this_week_chapters = []`, `this_week_lessons = 0`. `next_lesson` is still returned so the next chapter stays available as optional reading. With the default exam date (14 Feb 2027) the switch happens on 24 Jan 2027; the day before the first paper a learner is in the revise phase.
- **Dashboard, revise phase (`frontend/src/app/dashboard/page.tsx`):**
  - *Exam countdown card*: drops the "aim for about N lessons a week" target and the "This week's chapters" list. Shows revision guidance for 1 day / 0 days / more than a day to go, plus two links: **Revise with flashcards** (`/revision`) and **Take a mock exam** (`/exams`).
  - *Do this now*: leads with the best revision move for the learner's real state — due flashcards → *Review your N due flashcards* (`/revision`); else a weak topic → *Practise <topic>* (`/practice`); else *Take a mock exam today* (`/exams`). The card notes "Exams start in N days · revise, don't start new chapters". It no longer sends the learner into a new lesson in this window.
  - *Today's plan*: the next lesson is pushed to the end and only appears if a slot is free. When nothing is due (no cards, no mistakes, no weak topic), a **Take a mock exam: <paper>** task (CBSE full-syllabus paper, question count, time limit, pass mark) is placed first with the "Start here" badge and a direct link to the paper (`/quizzes/<id>`).
  - More than 21 days out nothing changes: the lessons-a-week target, this-week chapters, and "Do this now" → next lesson are as in round 7.
- **Tests.** `backend/tests/test_exam_pace.py::test_exam_pace_switches_to_revision_in_the_last_weeks`: default date is learn with chapters planned; 21, 10, 1 and 0 days out are revise with zero targets and no weekly chapters while `next_lesson` and remaining lessons stay; 22 days out is learn again.
- **New QA script** `artifacts/qa/revision_first.py` (30 checks, `revision_first.json`, `shots/revision_first/`): API phase checks (default 45-day learn; exam date set to the day before the first paper → revise, zero targets, no chapters, next lesson still present) and, at 1440×900 and 390×844 in dark and light, the revise-phase Today (countdown guidance + flashcard/mock links, no lessons-a-week text, no this-week chapters, "Do this now" = *Take a mock exam today* → `/exams`, first plan task = mock paper with "Start here" → `/quizzes/…`, no sideways overflow, no console errors), plus a 45-day learn-phase control (lessons-a-week target, this-week chapters, "Do this now" → `/courses/…?lesson=…`).

### 23.2 Verification

Job 1 — the seven scripts last measured on the round-6 build, run on the current build (main `3ced2cc` + `dsir-round8.patch`, before any round-9 edit):

| Script | Result |
|---|---|
| `revision_sheets.py` | **97/97** |
| `ai_import.py` | **154/154** |
| `ai_chat.py` | **204/204** |
| `companion.py` | **80/80** |
| `sandbox_emoji.py` | **18/18** |
| `local_tutor.py` | **204/204** |
| `run_qa.py` crawl | **71 records, 0 flagged**; meta resolved lesson, `lesson_links: 10` |

All seven exited 0 with no real failure and no script change needed.

Job 2 — on the rebuilt round-9 app (backend `:8010`, Next `:3000`):

| Check | Result |
|---|---|
| `revision_first.py` | **30/30** (first run 26/30: the script only accepted the "revising" wording and missed the one-day-to-go "Revise what you already know" text; the check now accepts both) |
| `today_plan.py` | **25/25** (default 45 days out is still the learn phase) |
| `exam_date.py` | **72/72** |
| Backend `pytest -q` | **394 passed** (393 + the new exam-pace test) |
| `npx tsc --noEmit` | exit 0 |
| `npm run build` | exit 0 |

### 23.3 Still open

- `revision_sheets`, `ai_import`, `ai_chat`, `companion`, `sandbox_emoji`, `local_tutor` and `run_qa` were measured on the pre-round-9 build (table above); round 9 only changes the dashboard plan in the revise window, the pace endpoint's new `phase` field and the pace tests, so they were not re-run on the round-9 build.
- `light_mode.py`, `light_states.py` and `live_seed.py` were not re-run on the round-9 build either; the revise-phase UI was checked at both viewports and themes by `revision_first.py` (layout, overflow, console errors, screenshots) but not axe-audited.
- The "weakest-chapter task from real practice results" and the "study this chapter now" path on the mock result screen were not done — revision-first was the one chosen for this round.
- The countdown card used to read "1 week to go" with one day left (`weeks_left` is at least 1). Round 9 changes it to "N day(s) to go" when 7 days or fewer remain (dashboard countdown line; `tsc` and `npm run build` exit 0). That one-line wording change was made after `revision_first.py`'s 30/30 run and was not re-checked in the browser.

## 24. Round 10 — weakest-chapter task from real practice results, axe audit and countdown scripts (`dsir-round10.patch`)

### 24.1 What changed

- **Weakest-chapter task from real practice results.** New endpoint `GET /api/v1/practice/weakest-chapter` (`backend/app/api/practice.py`, `WeakestChapterResponse` in `backend/app/schemas/__init__.py`) reads the learner's own graded practice submissions: per exercise the best score counts, a chapter's accuracy is the mean of those best scores, only chapters with an exercise not yet passed are candidates, and the lowest accuracy wins (ties: more attempts, then most recent). It returns the chapter (course/lesson links), accuracy, attempted/passed counts and the unpassed question as a one-tap target (`practice_href: /practice/<exercise_id>`), or `null` when nothing is unpassed or there is no practice yet.
- **Dashboard (`frontend/src/app/dashboard/page.tsx`, `lib/types.ts`, `lib/api.ts`):** Today's plan gains a **Redo practice: <chapter>** task ("70% best score on 2 questions · Your weakest chapter · 1 of 2 passed") linking straight to that question. In the revise phase it is the "Do this now" lead after due flashcards and before the weak topic / mock exam, and it counts as revision work there.
- **Test:** `backend/tests/test_practice_weakest_chapter.py` — requires login; `null` for a fresh learner; picks the lower-accuracy chapter and its unpassed exercise and links; a later low score does not lower the best score; passing the failed exercise moves the task to the next weakest chapter; `null` again once every attempted chapter is passed. **2 passed.**
- **New QA scripts (written, not yet run in the browser):**
  - `artifacts/qa/countdown_days.py` — sets a throwaway account's exam date 2 days away, checks "2 days to go" (never "week to go") at 1440/390 in dark and light, then sets the date back to 14 Feb 2027 and checks "7 weeks to go" returns.
  - `artifacts/qa/axe_revise.py` — axe audit of the revise-phase `/dashboard` at 390/768/1440 in dark and light: zero violations, no overflow, no console errors, theme applied, revise-phase markers present.
  - `artifacts/qa/weakest_chapter.py` — API checks for the new endpoint plus a 1440/390 browser check that the weakest-chapter task appears in Today's plan and opens the practice question, then removes its QA submissions.

### 24.2 Verification

Job 1 — the ten scripts named in the round-9 report, on a freshly rebuilt round-9 VM (Postgres/Redis, backend venv + seeds, QA venv + Chromium + axe, `npm run build` exit 0):

| Script | Result |
|---|---|
| `revision_sheets.py` | **97/97** |
| `ai_import.py` | **154/154** |
| `ai_chat.py` | **204/204** |
| `companion.py` | **80/80** |
| `sandbox_emoji.py` | **18/18** |
| `local_tutor.py` | **204/204** |
| `run_qa.py` crawl | **71 records, 0 flagged** |
| `light_mode.py` | **183/183** |
| `light_states.py` | **59/59** |
| `live_seed.py` | **81/81 passed** |

All ten exited 0; no real failure and no script change needed.

Round-10 code after the rebuild:

| Check | Result |
|---|---|
| `pytest tests/test_practice_weakest_chapter.py` | **2 passed** |
| `npx tsc --noEmit` | exit 0 |
| `npm run build` | exit 0 |
| `countdown_days.py`, `axe_revise.py`, `weakest_chapter.py` | written and compile-checked; browser runs not completed in this round |
| Full `pytest -q` on the round-10 tree | not re-run (only the new test file was run) |

### 24.3 Still open

- The three new round-10 scripts (`countdown_days.py`, `axe_revise.py`, `weakest_chapter.py`) have not been executed against the rebuilt app — the VM rebuild and the ten Job-1 runs used the time. `revision_first.py`, `today_plan.py` and `exam_date.py` were not re-run on the round-10 build either.
- Full backend `pytest -q` (expected 396 = 394 + 2 new), `light_mode`, `light_states` and `live_seed` were not re-run after the weakest-chapter dashboard change.
- The mock-result "study this chapter now" path was not chosen; the result screen already links each wrong answer to its chapter ("Revise this chapter").

## 25. Round 11 — "Study this chapter now" and the weakest-chapter line on the mock result screen (`dsir-round11.patch`)

### 25.1 What changed

- **Mock/quiz result screen (`frontend/src/app/quizzes/[id]/page.tsx`, `lib/types.ts`).**
  - Every wrong answer now has a **Study this chapter now** button (coral pill, book icon) that opens that chapter's lesson page (`chapter_href`, `/courses/<slug>/learn?lesson=<lesson>`), with the chapter name beside it. It keeps `data-testid="wrong-answer-chapter-link"` so `live_seed.py` and other checkers keep working.
  - A summary line at the top of the result card: **"Your weakest chapter: <chapter>, accuracy Y% (<c> of <t> correct). Practise this chapter"**, the last part a link (`data-testid="weakest-chapter-practice"`) to that chapter's practice.
- **Backend (`backend/app/api/quizzes.py`, `backend/app/schemas/__init__.py`).** `QuizResultResponse` gains `weakest_chapter: QuizWeakestChapter | None` (`chapter_title, correct, total, accuracy, lesson_href, practice_href`). `_chapter_links` now also returns `course_slug` and `lesson_id`; new `_weakest_chapter(db, chapters, feedback)` groups the paper's questions by chapter, scores each chapter by the share answered correctly, only considers chapters with at least one wrong answer, and picks the lowest accuracy (ties: more questions, then title). `practice_href` is `/practice/<exercise_id>` for the first practice exercise of that chapter's lesson, else `/practice?course=<course_slug>`. Both the submit response and `GET /api/v1/quizzes/{id}/results` include it; a perfect paper returns `null`.
- **Tests.** `backend/tests/test_quiz_weakest_chapter.py` (2 passed): pure tests of `_weakest_chapter` (lowest accuracy wins, ties, fully-correct chapter is not a candidate, practice-exercise link vs subject fallback, perfect paper → `None`) and an end-to-end check on a seeded mock paper: start an attempt, submit with every question unanswered, assert the weakest chapter has a lesson link and a practice link, every feedback item keeps its chapter link, and the stored `/results` payload matches.
- **New QA script** `artifacts/qa/mock_study.py` (32 checks, `mock_study.json`, `shots/mock_study/`): for each of 1440/390 in dark and light, a throwaway learner spends both attempts on a seeded CBSE mock paper via the API (all questions unanswered), then the browser opens the paper, presses **Review last attempt**, and checks the summary line ("Your weakest chapter: X, accuracy 0% (0 of 6 correct)"), its practice link (resolves to a real practice question via `GET /api/v1/practice/exercises/<id>`), that every wrong answer (48/48) has a **Study this chapter now** button whose href is a real lesson in the course (checked against `GET /api/v1/courses/<slug>/modules`) and whose page returns 200, theme applied, no sideways overflow, no app console errors, and screenshots.

### 25.2 Verification

Job 1 — fresh clone of main `b1d0d74` with `dsir-round9.patch` then `dsir-round10.patch` applied, committed as round 9 and round 10 on top of `b1d0d74`, VM rebuilt (Postgres, Redis, backend venv + seeds, QA venv + Chromium + axe, Next production build):

| Check | Result |
|---|---|
| Backend `pytest -q` | **396 passed** |
| `npx tsc --noEmit` | exit 0 |
| `npm run build` | exit 0 |
| `countdown_days.py` | **21/21** |
| `axe_revise.py` | **6/6 combos clean** (0 violations, no overflow, no console errors) |
| `weakest_chapter.py` | **13/13** |
| `revision_first.py` | **30/30** (a first run right after the other scripts timed out waiting for the login redirect — a shared auth rate-limit flake, not an app failure; passed standalone) |
| `today_plan.py` | **25/25** |
| `exam_date.py` | **72/72** |

Job 2 — on the rebuilt round-11 app:

| Check | Result |
|---|---|
| `mock_study.py` | **32/32** (first run) |
| `pytest tests/test_quiz_weakest_chapter.py` | **2 passed** |
| Backend `pytest -q` | **398 passed** |
| `npx tsc --noEmit` | exit 0 |
| `npm run build` | exit 0 |

### 25.3 Still open

- **Push to GitHub could not be done from this workspace:** there are no GitHub credentials here (`git push` fails with "could not read Username", no `gh`, no SSH key, no token). The three commits (round 9, round 10, round 11) exist locally and are exported as a git bundle `dsir-rounds9-11.bundle` (prerequisite `b1d0d74`) plus the three patch files; they still need to be pushed from a machine that has access.
- Because main has not moved, `dsir-round11.patch` is cut against `b1d0d74` + `dsir-round9.patch` + `dsir-round10.patch`, not against a pushed main.
- The ten scripts from round 10 (`revision_sheets`, `ai_import`, `ai_chat`, `companion`, `sandbox_emoji`, `local_tutor`, `run_qa`, `light_mode`, `light_states`, `live_seed`) were not re-run after the round-11 result-screen change; `live_seed.py` exercises the mock result screen, so it should be re-run once — the `wrong-answer-chapter-link` test id and href format it checks are unchanged.
- `revision_first.py`'s login does not retry on a 429, which is why it flaked once under back-to-back QA runs; a retry would make it robust.
- The other candidate (a weakest-chapter task on Today's plan) was delivered in round 10; nothing else from the round-9 report is open.
