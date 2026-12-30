# DSir redesign pass — browser QA evidence log

**Date:** 2026-12-28
**Stack under test:** Next.js production build (`next start`, :3000) → FastAPI (:8010) → PostgreSQL (local, seeded: `app.seed`, `app.seed_curriculum`, `app.seed_classroom`).
**Tooling:** Playwright + headless Chromium (`chromium_headless_shell`), real network, real database. System libraries and DejaVu/Liberation fonts were extracted to `/tmp/clibs` with `/tmp/fonts.conf` (the sandbox has no system fonts; see limitations).
**Scripts:** `artifacts/qa/run_qa.py` (`report.json`), `artifacts/qa/journeys.py` (`journeys.json`), `artifacts/qa/english_practice.py` (`english_practice.json`), `artifacts/qa/measure_overflow.py`.

## Final numbers (all on the final build)

| Check | Result |
|---|---|
| `pytest -q` (backend) | **291 passed**, 0 failed |
| `npx tsc --noEmit` (frontend) | 0 errors |
| `npm run build` (frontend, production) | exit 0 |
| Page crawl (`run_qa.py`): student + admin, desktop 1440×900, mobile 390×844, tablet 834×1112 on key pages, public home at 3 sizes | **68 checks** — 0 console errors, 0 failed `/api/` calls, 0 HTTP 4xx/5xx, 0 horizontal overflows, 0 unexpected redirects |
| Student journeys (`journeys.py`, fresh account) | **11/11 steps passed** |
| English short-answer + catalog checks (`english_practice.py`, 3 viewports) | **39/39 checks passed** |
| Focused overflow probe (`measure_overflow.py`) on `/`, `/quizzes`, `/assignments`, `/exams` at 390 px | `scrollWidth 390 == innerWidth 390` on all four |

Crawl viewports: desktop 30 page checks, mobile 30, tablet 8. Tablet pages: `/`, `/courses`, `/dashboard`, `/classroom`, `/assignments`, `/admin` (plus `/` home).

## Before / after captures

- **Before** (previous build on `main`, `90f4997`): 78 screenshots from the 2026-12-27 pass, kept in `artifacts/qa/shots/before/` (for example `before/desktop__dashboard.png`, `before/desktop__courses.png`, `before/desktop__classroom.png`). They show the old `// No. xx` dossier headers, mono stat grids, the old sidebar and the old dashboard.
- **After** (this pass): screenshots in `artifacts/qa/shots/` — `desktop__*`, `mobile__*`, `tablet__*` (one per crawled page), plus `journey_*.png`, `english_*.png`, `courses_*.png`, `archived_*.png`, `practice_hub_short_answer_desktop.png`.
- Screenshots are kept untracked in git (same policy as before); they are not part of the commit.

## Images inspected with vision

Each image below was opened as real PNG data (not filename or DOM text) and checked for layout, spacing, clipping and copy.

| Image | What I saw | Defect? |
|---|---|---|
| `journey_dashboard.png` | Today plan with Start here task, subjects, goal ring, week strip, next exam, AI card | None |
| `journey_learn_player.png` | Guided lesson player, step 1 of 10, progress bar, objectives, top bar | None |
| `journey_quiz_result.png` | "Not quite yet", 33.3%, 2/6, XP, time, review with missed questions | None |
| `journey_revision.png` | "You're all caught up" state with stats and Add a card | None |
| `journey_ai.png` | Tutor chat, assistant reply with headings, composer | None |
| `journey_practice_result.png` | Numeric result "Passed — 100%", matched key term, reference answer link | None |
| `desktop__dashboard.png` (demo account, empty state) | Greeting, plan, "Pick a subject" cards, clear empty states | None |
| `desktop__courses.png` | Five subject cards with cover bands and progress | Every card carried a "Featured" chip (noise) → removed and re-shot |
| `mobile__courses.png` | Single-column subject cards at 390 | Same "Featured" chip → removed |
| `desktop__courses_cbse-class-11-business-studies.png` | Course header, what you'll learn, course map, sticky progress aside | None |
| `desktop__practice.png` | Practice hub with 102 exercise cards rendered at once (a wall) | Capped to 12 with "Show more"; type chips scroll sideways on purpose |
| `desktop__quizzes.png` (first run) | 48 quiz cards, including archived Python quizzes, in alphabetical order ("Module 1, Module 10, Module 11, Module 2…") and a non-working pill toggle | Filtered to the five CBSE subjects, natural module order, grouped by subject with "Show all N" per section, real Quizzes / Mock exams links |
| `mobile__quizzes.png` (first run) | Same wall + 397 > 390 px overflow from a nowrap course title | Rebuilt; final shot shows 4 cards per subject, Order 1–4, no overflow |
| `desktop__progress.png` (first run) | Level line read "−54.94505494505495% of the way to level 2" for a 0-XP account | Clamped to 0–100; final shot reads "0% of the way to level 2" |
| `desktop__exams.png` | Three mock papers with duration, questions, attempts, instructions, Start button | Fake pill toggle replaced with real links |
| `desktop__revision.png` | Empty state, stats row, New Flashcard action | None |
| `desktop__classroom.png`, `mobile__classroom.png` | Announcement stream at 405 > 390 px on mobile | Added `min-w-0` to grid children; re-shot clean |
| `desktop__assignments.png`, `mobile__assignments.png` | Filters, empty state, attendance panel; 405 > 390 px on mobile | Same grid fix + Segmented control no longer uses negative margins; re-shot clean |
| `desktop__calendar.png` | Month grid, selected day, event legend, Previous/Next/Today | None |
| `desktop__messages.png` | Thread list + conversation pane, bubbles, composer | None |
| `desktop__library.png` | Search, type pills, empty state | None |
| `desktop__admin.png` | Six stats, AI Import tool card, session note | None |
| `desktop__home.png`, `mobile__home.png` | Landing hero, catalog, principles, FAQ, CTA | Mobile overflow 409 > 390 px from the code-preview panel in the hero grid → added `min-w-0`; re-shot clean |
| `mobile__dashboard.png` (first run) | Plan task title squeezed to 4 lines beside its CTA | Text block now has a minimum width, so the CTA wraps below on narrow screens; final shot shows title on 2 lines and CTA right-aligned on its own row |
| `english_exercise_*.png`, `english_feedback_*.png`, `english_result_*.png` | Short-answer editor, partial feedback with Matched / Missed chips, passed state | None |

## Defects found, fixed and re-checked

| # | Where | Issue | Fix | Verified by |
|---|---|---|---|---|
| 1 | `/quizzes`, `/exams` | Old pill tabs were static; archived Python quizzes listed; modules sorted 1, 10, 11, 2…; long page | Subject tabs as links, filter to `cbse-class-11-*`, natural module order, group by subject, 4 per group by default with "Show all N" | `desktop__quizzes.png`, `mobile__quizzes.png` |
| 2 | `/quizzes` mobile | 397 > 390 px overflow (nowrap course title inside grid card) | `line-clamp-1` + `min-w-0` on card | crawl: 0 overflow; `mobile__quizzes.png` |
| 3 | `/assignments`, `/classroom` mobile | 405 > 390 px overflow (Segmented row forced grid track wider) | Removed `-mx-1` from `Segmented`; `min-w-0` on grid children | `measure_overflow.py` → 390; crawl 0 |
| 4 | `/` mobile | 409 > 390 px overflow (hero grid item sized by the code preview) | `min-w-0` on both hero columns | `measure_overflow.py` → 390; `mobile__home.png` |
| 5 | `/progress` | Negative / unrounded level percent | Clamp 0–100 and round | `desktop__progress.png` |
| 6 | `/practice` | 102 cards rendered at once | Show 12, "Show more (N left)", reset on filter change | `desktop__practice.png`, `mobile__practice.png` |
| 7 | `/courses` | "Featured" chip on every card | Removed from the cover band | `desktop__courses.png` |
| 8 | `/revision` | Two buttons named "New Flashcard" (header + empty state) broke strict-mode QA and duplicated the action | Empty-state button renamed "Add a card" | `journeys.py` step 7 |
| 9 | Today, mobile | Task title crushed beside CTA | `min-w-[13rem]` on text column so CTA wraps | `mobile__dashboard.png` |
| 10 | `/ai` | Starter prompts were generic; lesson "Ask AI" had no hand-off | Starters tied to the current course from the dashboard; `/ai?q=` auto-starts a tutor chat and sends once; "New chat" button in header | `journey_ai.png`, `journeys.py` step 8 |

## Student journeys (`artifacts/qa/journeys.py`, fresh account, final build)

| Step | Result |
|---|---|
| Sign up a new learner → lands on `/dashboard` (Today) | PASS |
| Open Business Studies, Enroll Now → toast "Enrolled successfully", Continue learning present | PASS |
| Player loads the non-coding lesson without a Python sandbox; Bookmark works | PASS |
| Mark Complete → button flips to Completed | PASS |
| Bookmark persisted on `/bookmarks` with lesson title | PASS |
| Numeric practice exercise (₹80,000 average clause) → "Passed — 100%" | PASS |
| Module 1 Assessment: one question at a time, answer 6, Next, Submit Quiz → result "Not quite yet", 33.3%, 2/6, review list | PASS |
| Flashcard: New Flashcard → fill front/back → Create Card → flip → Easy | PASS |
| AI tutor: New chat → send "In one line, what is partnership deed?" → reply with the topic | PASS (built-in fallback; no LLM key in the sandbox) |
| Dashboard shows the learner's live state (greeting) | PASS |
| Console / page errors during the journey | none |

## English short-answer + catalog (`artifacts/qa/english_practice.py`, final build)

39/39 checks across 1440 / 834 / 390 px: short-answer editor shows "Short Answer" + "Your written answer" and no Python editor / free-practice control; partial answer shows `Failed — 33.3%`, `1/3 key terms`, Matched and Missed chips, "Matched 1 of 3 key terms." and the model answer; retry with key terms shows `Passed — 100%`, `3/3 key terms`, Matched chips, no Missed, model answer; `/courses` exposes exactly the five CBSE slugs and no retired wording; archived course and archived learn page show the friendly archived state; practice hub Short Answer filter works; 0 horizontal overflow and 0 unexpected console errors at every size.

## What was NOT verified end to end

- **Study time vs daily goal from real timers**: the sandbox account has 0 minutes; the ring and "min left" logic was checked with the demo account's 0/30 state and by reading the code, not by waiting out a real timed study session.
- **Mock exam auto-submit at 00:00**: the runner counts down and submits on expiry in code, but the QA run submitted manually; a 3-attempt timed expiry was not waited out.
- **Timed exam with `time_limit_minutes`**: the seeded quizzes are untimed ("Untimed" shown); the timer pill and its red state at ≤60 s were not seen with real data.
- **Admin AI Import full pipeline**: `/admin/ai` renders at all three viewports with 0 errors; an actual file upload and import were not run (no LLM key).
- **Light theme**: all after-shots above are dark mode (the default). Light mode uses the same semantic tokens but was not screenshotted in this pass.
- **Real LLM answers**: no provider key is configured; the AI tutor answered with its built-in fallback text.
- **Desktop companion window**: `/companion` is a transparent always-on-top overlay for the desktop shell and is not part of the web crawl.
- **12-week activity heatmap**: not built — the backend has no daily-history endpoint (only today's goal and a string of recent activity).
- **Revision sheets / formula sheets**: no backend data or endpoint exists, so nothing was shown or faked.

## Environment notes (not product defects)

- The sandbox has no system fonts and no libglib/libnss/etc. Headless Chromium only launches with libraries and fonts extracted from Ubuntu 24.04 `.deb` packages into `/tmp/clibs` and `FONTCONFIG_FILE=/tmp/fonts.conf`.
- No emoji font is installed, so achievement emoji render as boxes in screenshots only.
- No Redis: rate-limit/cache warnings only; the API fails open.
- The QA database was re-seeded in this sandbox, so the two hard-coded QA UUIDs (numeric exercise, Business Studies Module 1 quiz) were updated in `artifacts/qa/journeys.py` to the current rows.

---

# Second pass — light mode, landing cleanup, timed exam (2026-12-28)

## What changed in this pass

- **Landing cleanup** (`frontend/src/app/page.tsx`): the "How DSir works" beliefs no longer carry the `01`–`04` mono numbers. Each principle now sits on a coral left rule, like the section headers elsewhere. The catalog stat labels and the footer tag are plain text, not mono uppercase. The landing is the same editorial page; the numbered eyebrow section is gone.
- **Light-mode colours** (design tokens + one-class fixes; dark mode unchanged):
  - `--ink-tertiary` light: `#7A7468` → `#6B655A` (5.26 on paper, 5.68 on surface, 4.9 on surface-tertiary; was 4.22 / 4.56 / 3.94).
  - `.eyebrow`, coral links, coral text and coral text hovers: `text-coral-700` in light (`#B3331C`, 5.61–6.06 on paper), `dark:text-coral-400` in dark (7.09 on the dark page, 6.56 on the card surface).
  - Brand "Academy" tags (landing, login, signup, forgot, reset): coral-700 in light instead of coral-500 (2.96 → 5.6+).
  - Landing code preview: emerald and sky tokens use the 700 step in light (was 3.43–4.03).
  - Active `Segmented` count is solid white (was white/80 on coral, 2.57).
  - Revision "Hard" rating uses amber-800 in light (6.15 on its tinted background; was 4.36).
  - Timed exam timer at ≤60 s: `text-red-700` in light (6.5 on paper), `text-red-400` in dark (7.09). Both are the same red in reading, both pass AA.
- **Not changed on purpose:** white text on the coral brand fill (`bg-coral-500`, hover `bg-coral-600`) for primary buttons, active pills and number badges. Measured 3.26:1 and 4.12:1. It is the brand's action colour in both themes; changing it would change the design direction. Every view keeps this one brand exception, listed in the audit output.

## Light mode (`artifacts/qa/light_mode.py`, final build)

- **183 / 183 checks passed** across 48 views: 1440, 834, 390 px; light theme set through `localStorage.theme = "light"` before every page load.
- Views per viewport: public `landing`, `login`, `signup`; student `today`, `courses`, `course_detail`, `lesson_player`, `practice`, `exercise_feedback` (partial English answer submitted, result scrolled into view), `revision_form`, `revision` (card flipped to the answer), `quizzes`, `exam_runner` (option picked + flagged), `ai_tutor` (question sent, answer received), `progress`; plus desktop `landing_faq_open`, `courses_card_hover`, `quizzes_card_hover`. Files: `artifacts/qa/shots/light/{desktop|tablet|mobile}__<view>.png`.
- Every view: HTTP 200, `html` has no `dark` class, 0 px horizontal overflow, 0 console errors, 0 failed `/api/` calls.
- **Text contrast audit** (`artifacts/qa/light_mode.json`): 0 non-brand low-contrast text items across the 48 views (WCAG AA: 4.5 normal, 3.0 large). 117 brand-fill notes: white on coral-500/600, as described above.
- Defects fixed after seeing the PNGs / the audit: muted helper text and dates (all `text-ink-tertiary`), coral eyebrow + coral links + coral hover states, "Academy" tag on the landing and auth pages, the landing code preview's green and blue tokens, the active filter count, the "Hard" rating label, the light-mode timer red.

## Landing and auth in both modes

- Checked in light at 1440 / 834 / 390 (`light/*__landing.png`, `*__login.png`, `*__signup.png`, `desktop__landing_faq_open.png`), in dark by the crawl (`artifacts/qa/shots/desktop__home.png`, `mobile__home.png`, and the auth pages) and by the earlier pass. Both modes show the same layout with no overflow. The FAQ open state, the dark navy CTA block on paper and the navy right-hand panel on login all read as deliberate in light mode.

## Timed exam (`artifacts/qa/timed_exam.py`, final build — 21 / 21 checks)

QA-only quiz: `backend/app/seed_qa_timed.py` (run: `python -m app.seed_qa_timed`). One row titled "QA TEST — 1-minute timed quiz (do not use)": 1 minute, 3 copied multiple-choice questions, 5 attempts, **no course / module / lesson**, so it never appears in the Quizzes or Mock exams lists. Re-running replaces only that row and its attempts. No seeded course, quiz or other user's data is touched. The test used fresh `qa.timed.*@example.com` users.

| Check | Result |
|---|---|
| Mobile 390: timer reads `0:59 left`, red (`text-red-700` light / `text-red-400` dark), class and computed colour checked | PASS (`timed_exam_red_mobile.png`) |
| Desktop: page shows "QA TEST — 1-minute timed quiz (do not use)", one question at a time | PASS |
| Desktop: timer starts at `0:59 left` and is red, not grey | PASS (`timed_exam_red_desktop.png`) |
| Next → Next → Previous moves between Q2 and Q3 and back to Q2 | PASS |
| Palette shows `Question 1, answered, flagged`, `Question 2, not answered`, `Question 3, not answered`; clicking Q1 goes back and shows the flag | PASS (`timed_exam_nav.png`) |
| `Submit Quiz` is disabled while questions are unanswered | PASS |
| Countdown runs to 00:00 → auto-submit reaches the result page after 61.5 s, body has "Review your answers" and no "Submit Quiz" | PASS (`timed_exam_result_auto.png`) |
| Auto-submit sent exactly one `POST /api/v1/quizzes/{id}/submit` | PASS |
| Result shows "Attempt 1"; server `GET /quizzes/{id}/results` has `attempt_number: 1`, `total_questions: 3`, score 0% (only Q1 answered, wrong option) | PASS |
| Attempt 2: answer all 3, flag, Previous / Next, click `Submit Quiz` once → result page "Attempt 2", exactly one submit request, server `attempt_number: 2` | PASS (`timed_exam_result_manual.png`) |
| Console errors / failed API calls during the timed flow | 0 / 0 |

## Regression on the final build

| Check | Result |
|---|---|
| `pytest -q` (backend) | 291 passed |
| `npx tsc --noEmit` | 0 errors |
| `npm run build` | exit 0 |
| `run_qa.py` crawl (68 page/viewport checks; 30 desktop, 30 mobile, 8 tablet; student + admin + public home) | 0 console errors, 0 failed API calls, 0 non-200, 0 px overflow, 0 unexpected redirects |
| `journeys.py` (fresh learner, real backend) | 11 / 11 |
| `light_mode.py` | 183 / 183 |
| `timed_exam.py` | 21 / 21 |

## Still not verified / limits after this pass

- **White on coral brand fill** (primary buttons, active pills, badges): 3.26:1 / 4.12:1, kept as the brand action in both themes. It is the only contrast item left in the light-mode audit (117 notes across 48 views).
- **Light-mode timed exam**: the red timer was captured in dark mode at desktop and mobile; the light colour (`text-red-700`) was verified from the class change and contrast numbers, not screenshotted inside a live countdown. The light-mode runner itself was screenshotted (`light/desktop__exam_runner.png`, untimed quiz).
- **Hover states**: verified for a course card and a quiz card (light, desktop) plus primary buttons by their hover token (`bg-coral-600`, `hover:text-coral-700`); other hover states were not screenshotted.
- **Still open from the first pass (unchanged):** 12-week heatmap (no daily-history API), revision/formula sheets (no backend data), real LLM answers (no key), Admin AI Import full upload, desktop companion `/companion`, emoji font in the sandbox.

## Environment note (second pass)

- Between sessions the sandbox cleared `/tmp`, `node_modules` and the Python venvs. The runtime was rebuilt (Postgres via `pgserver`, backend venv, `npm ci`, Playwright Chromium with libraries in `/tmp/clibs`), the database was migrated and seeded again (`alembic upgrade head`, `app.seed`, `app.seed_learning`, `app.seed_curriculum`, `app.seed_classroom`), and the QA timed quiz was reseeded.
- Because the seed creates new UUIDs, the IDs hard-coded in `artifacts/qa/journeys.py` and `artifacts/qa/light_mode.py` were refreshed to the new rows: numeric exercise `847d9e3d-b2de-4f02-b963-5093948c5936`, English exercise `84fb6f85-fd55-4eb1-87e7-512f4880e43b`, Business Studies Module 1 quiz `6ce8c5ea-08b9-4fa0-8c44-7127843ed212`. All numbers above come from this rebuilt environment on the final build.


---

# Third pass — live light-mode timer, hover and focus states (2026-12-28)

## Light-mode timed exam, live (`artifacts/qa/timed_exam.py`, `QA_THEME=light`)

Reseeded the QA-only quiz first: `python -m app.seed_qa_timed` → new id `0ed46aad-f308-4335-9340-0b4b4baa8740` ("QA TEST — 1-minute timed quiz (do not use)", 1 minute, 3 questions, no course, hidden from every list). The same script now takes `QA_THEME=light`: it sets `localStorage.theme = "light"` before every page load, saves `*_light` screenshots and writes `artifacts/qa/timed_exam_light.json`.

**23 / 23 checks passed in light mode** (fresh `qa.timed.*@example.com` users only):

| Check | Result |
|---|---|
| Light theme applied at 390 px and 1440 px (`html` has no `dark` class) | PASS |
| Mobile 390: timer reads `0:59 left`, class `text-red-700`, computed colour `rgb(185, 28, 28)` on page `rgb(247, 244, 237)` = **5.89:1** (AA normal text needs 4.5) | PASS (`timed_exam_red_mobile_light.png`) |
| Desktop 1440: timer reads `0:59 left`, same red-700, 5.89:1 on the light page | PASS (`timed_exam_red_desktop_light.png`) |
| Next → Next → Previous moves between Q2 and Q3 and back; flag, palette (`Question 1, answered, flagged`, `Question 2, not answered`, `Question 3, not answered`), palette jump back to Q1, Submit disabled while unanswered | PASS |
| Countdown ran to 00:00; auto-submit opened the result page after **60.7 s** with exactly one `POST /quizzes/{id}/submit`; result "Attempt 1"; server stored `attempt_number: 1`, `total_questions: 3` | PASS (`timed_exam_result_auto_light.png`) |
| Attempt 2: answered all 3, flag, Previous / Next, one click on Submit Quiz → one submit request, result "Attempt 2", server `attempt_number: 2` | PASS |
| Console errors / failed API calls | 0 / 0 |

Screenshots (light): `artifacts/qa/shots/timed_exam_red_desktop_light.png`, `timed_exam_red_mobile_light.png`, `timed_exam_nav_light.png`, `timed_exam_result_auto_light.png`, `timed_exam_result_manual_light.png`.

## Light-mode hover and focus states (`artifacts/qa/light_states.py`)

Real mouse hover and real keyboard-style focus on 59 state checks: desktop 1440, light theme, fresh QA user. Each target is checked for a visible hover change, readable hover text (AA), and a focus indicator of at least 2 px with at least 3:1 contrast against what is next to it. Data: `artifacts/qa/light_states.json`; 56 clipped screenshots: `artifacts/qa/shots/light/states_<target>_{hover,focus}.png`.

Coverage: landing header Sign Up, hero Browse Courses, FAQ row, footer link; login email input, Sign In button, "Create one free" link; sidebar nav item; primary button (Today "Start studying", "Next step", "Submit answer"), outline button ("Start quiz", "Mark Complete", "Next"), secondary ("Filters"); course card, practice card, quiz card, flashcard front and back; lesson top-bar "Lessons", lesson step row in the drawer; practice filter pill and answer box; exam answer option, palette current, palette to-do, Flag button; Revision rating "Good" and "Again".

**Result: 59 / 59 passed.** Every element shows a visible hover change and a focus indicator. Measured focus contrast: 2 px coral-600 outline `rgb(226, 68, 40)` = 3.76:1 on the page and 4.06:1 on a card; focus rings on buttons, inputs and the answer box = 3.76–4.06:1. Lowest non-brand hover text contrast: 4.56 ("Good" rating on hover). White on the coral brand fill stays 4.12:1 on hover (brand fill note, as before).

Fixes made from this check (all light mode; dark values kept):

| Item | Before (light) | After (light) |
|---|---|---|
| Global focus outline (nav items, cards, palette, flip card, rating buttons, links) | coral-500, 2.79:1 on the page (below 3:1) | `--coral-focus: 226 68 40` → coral-600, 3.76:1; dark keeps coral-500 |
| Button focus ring | coral-500 ring, ~2.8–3.0:1 | `ring-coral-600` (3.76–4.06:1); `dark:ring-coral-500` |
| Input and answer box focus | coral-500 ring with 30% ring on the answer box (nearly invisible) | solid coral-600 ring and border in light; dark keeps its old values |
| Flashcard flip card hover | no hover style at all | coral-300 border + faint paper tint on the front face, stronger coral border on the back face (light only) |
| Exam palette "to do" button hover | text colour only | coral-500/10 fill + coral-300 ring (light) |
| "Flag for later" hover | text colour only | cream fill + stronger ring (light) |
| FAQ row hover (landing) | none | coral-300 border on the card (light only) |
| Rating "Good" hover text | 4.37:1 | 4.56:1 (hover fill 15% → 10% in light) |
| Course and practice card focus outline | square outline around a rounded card | `rounded-2xl` on the link so the outline follows the card |

## Still not verified

- Dark mode was not re-screenshotted in this pass; the changed classes keep their previous dark values (`dark:` overrides) except the rounded focus outline on course and practice card links, which now follows the card corners in both modes.
- Hover and focus were checked on the listed targets only (plus the landing, auth and footer links). Other pages keep the shared tokens (coral-600 outline, coral-600 button/input rings) but were not forced through this script.
- Still open from earlier passes: 12-week heatmap, revision/formula sheets, real LLM answers, Admin AI Import upload, companion overlay, sandbox emoji font.

---

# Fourth pass — 12-week study activity heatmap on `/progress` (2026-12-28)

## Backend: `GET /api/v1/progress/activity?weeks=12&tz_offset_minutes=0`

- Auth required (401 without a token). `weeks` 1–26 (default 12), `tz_offset_minutes` −720..840 (east positive).
- 84 day entries: 12 whole Monday-to-Sunday weeks ending with the current week; days after today are `is_future` and always zero. Fields: `date`, `lessons_completed`, `practice_answered`, `quiz_attempts`, `minutes_studied`, `level` (0–4), `is_today`, `is_future`.
- Real sources only: `lesson_progress.completed_at` (is_completed), `submissions.submitted_at`, `quiz_attempts.completed_at` (status not `in_progress`). Minutes = quiz `duration_seconds` + `lesson_progress.time_spent_seconds` (by `updated_at`), rounded to the nearest minute; an estimate, and the card says so.
- `level` from items done that day: 0 → 0, 1–2 → 1, 3–5 → 2, 6–9 → 3, ≥10 → 4.
- No schema change, so no Alembic migration.

## Tests

`backend/tests/test_progress_activity.py` — 16 tests, all passing; full suite **307 passed**:

| Test | Checks |
|---|---|
| `test_window_is_whole_monday_to_sunday_weeks_ending_with_today` / `..._monday_and_of_a_sunday` | 12 columns Mon–Sun, 84 days, stable within a week |
| `test_local_date_shifts_across_midnight...` / `..._naive_database_datetimes` | +330 and −300 offsets, 23:30 / 00:30 boundary, naive rows read as UTC |
| `test_utc_window_covers_exactly_the_local_days` | window starts/ends at local midnight |
| `test_heat_level_thresholds`, `test_build_activity_sums_counts_minutes_and_flags`, `..._by_local_day_not_utc_day`, `..._drops_rows_outside_the_grid`, `..._clamps_offset_and_weeks` | level scale, per-day sums, minutes rounding, local-day bucketing, 12-week cut-off |
| `test_activity_requires_authentication` | 401 |
| `test_empty_history_returns_twelve_weeks_of_honest_zeros` | fresh learner: 84 contiguous days, all zeros, one `is_today`, correct `is_future` |
| `test_a_few_days_of_real_rows_are_counted_per_day` | lesson + quiz day (1 lesson, 1 quiz, 35 min, level 1), time-only day (5 min, level 0), 3 practice answers (level 2), in-progress quiz not counted, nothing outside those days |
| `test_timezone_day_boundary_moves_an_event_to_the_learner_day` | answer at 00:30 IST lands on the IST day with `tz_offset_minutes=330` and on the UTC day with `0` |
| `test_activity_is_private_to_the_logged_in_learner` | another learner sees zeros |
| `test_activity_weeks_and_offset_are_validated` | 422 for weeks 0 / 27 / text and offsets ±beyond range; `weeks=13` → 91 days |

## Frontend and QA results

- `frontend/src/components/progress/ActivityHeatmap.tsx` on `/progress`; `npx tsc --noEmit` 0, `npm run build` exit 0.
- `artifacts/qa/heatmap.py`: **83/83** (`artifacts/qa/heatmap.json`) at dark and light × 1440 / 834 / 390: theme applied, 12 columns, one cell per past day (future days blank), 5-swatch legend, hover tooltip with the real numbers (`2 lessons · 8 practice · 2 quizzes`, `120 min studied`), honest `No activity` label, focus tooltip, ArrowRight moves a week, no console errors, no failed API calls, no overflow; layout shift 0 px with a 1.2 s delayed API.
- Crawl `run_qa.py`: 69 records, all 200, 0 console errors, 0 failed calls, 0 overflow. Journeys `journeys.py`: 11/11. `light_mode.py`: 183/183. `light_states.py`: 59/59.

Screenshots (`artifacts/qa/shots/heatmap/`), all viewed:

| File | What it shows |
|---|---|
| `heatmap_dark_desktop.png`, `heatmap_dark_tablet.png`, `heatmap_dark_mobile.png` | 12×7 grid, empty days as faint panes, coral ramp, legend, note |
| `heatmap_light_desktop.png`, `heatmap_light_tablet.png`, `heatmap_light_mobile.png` | same in light: beige empty days, coral ramp from coral-200 to coral-600, all text legible |
| `heatmap_{dark,light}_{desktop,tablet,mobile}_tooltip.png` | tooltip on hover over the level-4 day: date line, items, minutes; opens below the top-row cell |

The screenshot account (`qa.heatmap.*@example.com`, deleted after the run) had rows written in the app's own tables on past days so every level appears. Real activity from `light_mode.py`'s account shows the same card with "1 active day" and one coral square for today (`artifacts/qa/shots/light/desktop__progress.png`).

## Not verified

- Intensity levels were seen with QA fixture rows, not with twelve weeks of a real learner's history.
- Chromium only. Touch devices get no hover tooltip and no tap-to-open tooltip was added; the aria-label still carries the numbers.

---

# Fifth pass — Revision sheets in the Revision area (2026-12-28)

## Content and data

- `backend/app/content/revision/` — 46 sheets, 584 items, one per module of the five live CBSE subjects (Accountancy 12, Business Studies 10, Computer Science 8, Economics 8, English Core 8); 10–15 items per sheet; each item is `point` or `formula`; tags `["revision-sheet", "cbse-class-11", "<subject>", "module:<slug>", ...]`.
- Model `RevisionSheet` (`revision_sheets`) + migration `0014_revision_sheets`; seed `python -m app.seed_revision_sheets` → first run `46 created … 584 items`; second run `0 created, 0 updated, 46 unchanged`.
- API: `GET /api/v1/revision/sheets[?course=slug]`, `GET /api/v1/revision/sheets/{id}`; login required; live published courses and live modules only; 404 unknown, 422 malformed; shared content, no per-user state.
- `GET /api/v1/practice/exercises?course=<slug>` added so "Practise this chapter" opens Practice filtered to the subject.

## Tests and QA numbers

| Check | Result |
|---|---|
| `pytest -q` | 319 passed (12 new in `backend/tests/test_revision_sheets_api.py`) |
| `npx tsc --noEmit` | 0 errors |
| `npm run build` | exit 0 |
| `run_qa.py` crawl | 69 records, all 200, 0 console errors, 0 failed API calls, 0 overflow (`/revision` at desktop and mobile) |
| `journeys.py` | 11/11 |
| `light_mode.py` | 183/183 |
| `light_states.py` | 59/59 |
| `revision_sheets.py` (new) | 97/97 — `artifacts/qa/revision_sheets.json` |

`revision_sheets.py` checks at dark and light × 1440 / 834 / 390: two tabs, 5 subject groups in order, 46 chapter cards, search `depreciation` → 1 of 46, a no-match message, clear search → 46, reading view (Depreciation: 3 sections, 3 formula blocks, formulas and points visible), both action buttons, no horizontal overflow on list and reading view, the Practice link → `/practice?course=cbse-class-11-accountancy` with Clear filters, "Open flashcards" → Flashcards tab; desktop print media in both themes hides the sidebar and actions and keeps black text (`rgb(17, 17, 17)`) on a white card (`rgb(255, 255, 255)`); no console errors or failed calls.

Screenshots viewed (`artifacts/qa/shots/sheets/`): `sheets_dark_desktop_list.png`, `sheets_light_tablet_list.png`, `sheets_light_mobile_list.png`, `sheets_light_desktop_read.png`, `sheets_dark_desktop_read.png`, `sheets_dark_mobile_read.png`, `sheets_light_mobile_read.png`, `sheets_light_print.png`, `sheets_dark_print.png`, `sheets_light_practise.png`.

## Notes and limits

- Class 11 Economics modules do not include national income or the money multiplier (Class 12 macro); those two formulas were not added.
- Print was checked with Chromium print-media emulation only; search covers titles, summaries, headings and tags, not every item line; sheets are seed content without an admin editor; Chromium only.

---

# Sixth pass — Admin AI Import in local mode, no AI key (2026-12-28)

## What runs without a key

- `backend/app/services/local_outline.py`: rules-based outline builder (headings, numbered prefixes, Title Case / ALL CAPS, markdown `#`), paragraph / word-count fallback, caps of 14 modules and 8 lessons per module, lesson bodies and "Key points" taken only from the document. `ai_content.extract_text` now also reads DOCX with the standard library.
- `GET /api/v1/admin/ai/config` → `{"mode": "local", "mode_reason": "No AI key is set, so the outline is built locally from the document headings and no exercises are generated."}`.
- `POST /api/v1/admin/ai/preview` and `POST /api/v1/admin/ai/import` work with no key; responses carry `mode: "local"` and the reason. Local import stores real lesson `content` / `content_markdown`, sets `source_text`, makes no quizzes or exercises, schedules no background generation. Status is `done` at once.
- AI path unchanged when a key exists; local generator structures always import locally.

## Tests and QA numbers

| Check | Result |
|---|---|
| `pytest -q` | 341 passed (22 new: 12 in `tests/test_local_outline.py`, 10 in `tests/test_ai_import_local.py`) |
| `npx tsc --noEmit` | 0 errors |
| `npm run build` | exit 0 |
| `run_qa.py` crawl | 69 records, all 200, 0 console errors, 0 failed calls, 0 overflow (`/admin/ai` at desktop, tablet, mobile) |
| `journeys.py` | 11/11 |
| `light_mode.py` | 183/183 |
| `light_states.py` | 59/59 |
| `ai_import.py` (new) | 154/154 — `artifacts/qa/ai_import.json` |

`ai_import.py` highlights:
- API: 60-page generated PDF preview in 0.66 s (14,766 chars), import in 0.08 s, 10 modules / 50 lessons, status done, 0 exercises; empty file → 400 "This file is empty..."; broken DOCX → 400 "Could not read this file...".
- Browser, dark and light × 1440 / 834 / 390, admin `admin@dsir.dev`: local-mode notice on `/admin/ai`; upload `artifacts/qa/fixtures/qa_ai_sample.docx`; preview badge, text-length line ("Read 1,331 characters of text from qa_ai_sample.docx and found 2 modules with 4 lessons"), 2 modules and 4 lessons listed; Approve & Import; done step with 2 modules / 4 lessons / Local mode badges and View course link; course page `qa-only-light-and-sound…`; lesson `sources-of-light` shows document text, bullets and the Key points list; 0 console errors, 0 failed API calls, 0 horizontal overflow.
- Cleanup: every QA course (title starts with "QA-ONLY") is soft-deleted after each round; final checks show 0 QA-ONLY courses in the public catalogue (deleted course → 404) and in the admin list.

Screenshots viewed (`artifacts/qa/shots/ai/`): `ai_dark_desktop_notice.png`, `ai_light_desktop_notice.png`, `ai_dark_desktop_preview.png`, `ai_light_tablet_preview.png`, `ai_dark_mobile_preview.png`, `ai_light_mobile_notice.png`, `ai_light_desktop_done.png`, `ai_dark_mobile_done.png`, `ai_dark_desktop_lesson.png`, `ai_light_desktop_lesson_full.png`, `ai_light_mobile_lesson_full.png`, `ai_dark_tablet_course.png`.

## Notes and limits

- The AI path with a real key was not run against a live provider; it is unchanged.
- Image OCR and scanned image-only PDFs need a key; without one, the preview rejects them with a plain message.
- The generated DOCX is a minimal valid Word file made by the QA script and the tests, not one saved by Microsoft Word.
- Local mode generates no exercises or quizzes; the shared course page template still shows its standard "practice questions for every chapter" line.
- Chromium only. QA fixtures: `artifacts/qa/fixtures/qa_ai_sample.docx`, `artifacts/qa/fixtures/qa_ai_60_pages.pdf`.
---

# Seventh pass — exam countdown, simpler nav, AI chat layout, companion QA (2026-12-30)

## What changed
- **AI Tutor layout (`/ai`)**: fills the viewport; title at top, message list scrolls alone, reply box at the bottom. `AppShell` gives `/ai` a full-height column; the page drops the fixed `calc(100dvh - 21rem)` height. Checked at 1440 / 834 / 390, dark and light, short / long / empty thread, sidebar open and collapsed, mobile chats drawer. The in-lesson AI panel is only a link to `/ai?q=...`.
- **Navigation**: five main items (Today, Courses, Practice, Revision, AI Tutor); all other pages (School, Progress, You, Admin for admins) in one More menu. Mobile drawer More starts closed; desktop collapsed sidebar More expands the sidebar and opens the menu. No route removed.
- **Exam countdown and pace**: `GET /api/v1/users/me/exam-pace` returns days to 14 February 2027, weeks left, chapters and lessons done, lessons per week/day and this week's chapters from the five live CBSE courses (46 chapters, 67 lessons). Today shows a calm countdown card with the pace hint and chapter links. `tests/test_exam_pace.py` (4 tests) covers the arithmetic, ordering and progress change.
- **Course page line**: course detail returns `exercise_count`; courses with no exercises show "Clear notes and worked examples for every chapter." instead of promising practice questions.
- **Sandbox emoji and controls**: fixed an `onClickCapture` wrapper that blocked the sandbox's own buttons in lessons. Sans/mono/sandbox font stacks now fall back to emoji fonts; verified a colour emoji in real Python sandbox output.
- **Companion QA**: new script for `/companion` (signed-out redirect, signed-in panel at three sizes and two themes, links, close/Alt+K/drag, tutor reply, navigation).

## Tests and QA numbers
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
| `ai_chat.py` (new) | 204/204 — `artifacts/qa/ai_chat.json` |
| `nav_exam.py` (new) | 86/86 — `artifacts/qa/nav_exam.json` |
| `companion.py` (new) | 80/80 — `artifacts/qa/companion.json` |
| `sandbox_emoji.py` (new) | 18/18 — `artifacts/qa/sandbox_emoji.json` |

`journeys.py`, `light_mode.py` and `light_states.py` now resolve the seeded exercise and quiz ids by title with `psql`, so they are not tied to one database's UUIDs.

## Screenshots viewed
- `artifacts/qa/shots/ai_chat/`: `ai_chat_dark_desktop_long.png`, `ai_chat_light_desktop_long.png`, `ai_chat_dark_mobile_long.png`, `ai_chat_light_mobile_long.png`, `ai_chat_dark_tablet_long.png`, `ai_chat_light_tablet_short.png`, `ai_chat_dark_mobile_chats_drawer.png`.
- `artifacts/qa/shots/nav_exam/`: `nav_exam_dark_desktop_dashboard.png`, `nav_exam_light_desktop_dashboard.png`, `nav_exam_dark_mobile_dashboard.png`, `nav_exam_dark_mobile_drawer_more.png`.
- `artifacts/qa/shots/companion/`: `companion_dark_desktop_panel.png`, `companion_light_desktop_panel.png`, `companion_dark_mobile_panel.png`, `companion_light_mobile_panel_after_ask.png`.
- `artifacts/qa/shots/sandbox/`: `sandbox_light_desktop_emoji.png`, `sandbox_dark_mobile_emoji.png`, `sandbox_light_desktop_page.png`.

## Notes and limits
- The countdown uses today's date in India Standard Time (CBSE exam dates are IST), so it changes at midnight in India. On 30 December 2026 it reads 46 days; the QA run at about 01:30 IST on 30 December read 46 days.
- Signed-out `/companion` goes to `/login?redirect=%2Fcompanion` (it is a protected route); the signed-in overlay was tested in Chromium, not inside the Electron/Tauri shell.
- Companion tutor reply is the no-key study tip; the AI provider path with a real key was not run.
- Live admin login/upload on `https://dsir.dpdns.org` was not run; local admin was used for `ai_import.py`.
- Live `https://dsir.dpdns.org` was checked in Chromium at 1440 as the demo learner: exam card with 46 days and this week's chapters, sidebar with the 5 primary items, and the `/ai` chat card filling the viewport with the reply box visible. Live mobile and light checks were local only.
- Chromium only; no screen reader pass.

---

## Pass 8 — Local AI Tutor, Do this now, saved exam date, live checks (2026-12-30)

Commits: `cac2853` (local tutor, Do this now card, saved exam date, tests, QA scripts) and `185f4cf` (seeded revision notes fallback for local tutor).

### What changed
- **Local AI Tutor**: `backend/app/services/local_tutor.py` builds answers from the published lessons, exercises and revision notes with rules and search only. Answer = definition, key points, one format/formula/example, lesson and exercise links. No close match says so and points to the closest chapter. `GET /api/v1/ai/mode` reports `local` / "From your course notes"; each assistant message stores `mode` and the chat shows a "From your course notes" or "AI" line under it. The chat layout is unchanged. If no AI key is set, or every provider fails, the answer is local. When a database has no `revision_sheets` rows (the live one has none), the loader reads the seeded revision notes read-only.
- **Do this now**: `exam-pace` returns `next_lesson` (first unfinished lesson of this week's first chapter with description, objectives, lesson N of M). Today shows a card under the exam card with the lesson, "What it covers" and a Start button; the done state says every chapter is done with links to Revision and Mock exams.
- **Exam date**: `users.exam_date` (migration 0015), `PATCH /api/v1/users/me` with date validation and null reset, Settings "Exam date" card with Save and "Use 14 Feb 2027", and exam pace uses the saved date with the India-time day count.
- **Chat reliability**: AI conversation create/send/archive now commit before returning.
- New tests: `backend/tests/test_local_tutor.py` (13), `backend/tests/test_exam_date.py` (4).

### Test and QA numbers (local)
| Check | Result |
|---|---|
| `pytest -q` | 362 passed |
| `npx tsc --noEmit` | 0 errors |
| `npm run build` | exit 0 |
| `run_qa.py` crawl | 69 records, 0 bad status, 0 console errors, 0 failed calls, 0 overflow |
| `journeys.py` | 11/11 |
| `light_mode.py` | 183/183 |
| `light_states.py` | 59/59 |
| `revision_sheets.py` | 97/97 |
| `ai_import.py` | 154/154 |
| `ai_chat.py` | 204/204 |
| `nav_exam.py` | 86/86 |
| `companion.py` | 80/80 |
| `sandbox_emoji.py` | 18/18 |
| `local_tutor.py` (new) | 196/196 — `artifacts/qa/local_tutor.json` |
| `exam_date.py` (new) | 72/72 — `artifacts/qa/exam_date.json` |

### Live (`https://dsir.dpdns.org`, demo learner, real Chromium): 36/36 checks passed
- Today at 1440x900 and 390x844, dark and light: "Exams start in 46 days", 14 February 2027, pace hint, Do this now card with "Meaning, Objectives and Users of Accounting", "What it covers", Start link `/courses/cbse-class-11-accountancy/learn?lesson=meaning-objectives-and-users-of-accounting`, no sideways overflow.
- AI Tutor at 1440x900 and 390x844, dark and light: local note visible, starter "What is a trial balance?" gives an answer with badge "From your course notes", definition, key points, format and links to the lesson and practice; page does not scroll, list scrolls, reply box visible, no horizontal overflow, 0 page errors. Live API answers: business letter (Writing Skills revision sheet format, 1156 chars), loop in Python, off-topic ("I could not find this in your course notes").
- Saved exam date on live with the demo learner: Settings Save of 1 March 2027 -> Today showed "Exams start in 61 days" and "1 March 2027"; reset restored 14 February 2027 (46 days) and the demo account was put back as it was (no saved date). Screenshots in `artifacts/qa/shots/live_final/`.
- Test conversations made on the demo account were archived.

### Screenshots viewed
- Local tutor (`artifacts/qa/shots/local_tutor/`): `desktop_dark_trial_balance.png`, `desktop_dark_business_letter.png`, `desktop_light_trial_balance.png`, `mobile_dark_trial_balance.png`, `mobile_light_trial_balance.png`, `mobile_dark_empty.png`, `desktop_dark_empty.png`.
- Exam date (`artifacts/qa/shots/exam_date/`): `desktop_dark_today.png`, `mobile_dark_today.png`, `mobile_light_today_saved_date.png`, `desktop_light_done.png`, `mobile_dark_settings_saved.png`.
- Live (`artifacts/qa/shots/live_final/`): `live_desktop_dark_today.png`, `live_desktop_dark_ai_trial.png`, `live_desktop_light_today.png`, `live_desktop_light_ai_trial.png`, `live_mobile_dark_today.png`, `live_mobile_dark_ai_trial.png`, `live_mobile_light_today.png`, `live_mobile_light_ai_trial.png`.

### Notes and limits
- AI provider path with a real key was not run (AI badge and provider answers); local mode is what runs with no key, as live.
- Live admin login/upload was not run; admin checks are local.
- Live `/revision` had 0 sheets at that time; after `bb4cb32` the live site returns 46 sheets / 584 items (see Pass 9).
- Electron/Tauri shell, non-Chromium browsers and screen reader were not run.

---

## Pass 9 — Final live verification on `bb4cb32` (2026-12-30)

**Live site:** `https://dsir.dpdns.org`, demo learner `demo@dsir.dev`. **Local:** fresh PostgreSQL (pgserver), migrations 0001–0016, `app.seed`, `app.seed_curriculum`, `app.seed_startup`, `app.seed_classroom`, `app.seed_learning`; FastAPI :8010, Next.js production build (`NEXT_PUBLIC_API_URL=` empty, `API_PROXY_TARGET=http://127.0.0.1:8010`) on :3000; no AI key.

### Live content counts (live API)

| Subject | Chapters | Lessons | Exercises | Chapters with practice | Mock papers |
|---|---:|---:|---:|---:|---|
| Accountancy | 12 | 26 | 30 | 12/12 | 3 (Half-Yearly 30 q/90 min, Annual 48/180, Pre-Board 36/120) |
| Business Studies | 10 | 10 | 10 | 10/10 | 1 (Full-Syllabus 48/90) |
| Computer Science | 8 | 8 | 8 | 8/8 | 1 (Full-Syllabus 48/90) |
| Economics | 8 | 8 | 8 | 8/8 | 1 (Full-Syllabus 48/90) |
| English Core | 8 | 15 | 48 | 8/8 | 1 (Full-Syllabus 48/90) |
| Total | 46 | 67 | 104 | 46/46 | 7 |

Revision sheets: 46 sheets, 584 items (Accountancy 12/155, Business Studies 10/132, Computer Science 8/89, Economics 8/118, English Core 8/90). Accountancy has three pre-existing mock papers; the other four subjects have exactly one each. Seeded papers were not changed.

### Live browser checks (`artifacts/qa/live_seed.py`): 72 / 72

Script fixes before the run (committed): playable paper selection when a paper's attempts are used, case-insensitive question-count parsing ("QUESTION 1 OF 30"), and the tutor question "forms of business organisation" instead of "journal entries and posting".

- API: demo login, 46 sheets / 584 items / 5 subjects, 104 exercises covering 46/46 chapters, Accountancy project chapter exercises present, 5 subjects have a mock paper, four new papers are 48 q / 90 min — all PASS.
- Browser at 1440×900 and 390×844, dark and light: Revision (46 cards, 5 subjects, 0 overflow), Practice Accountancy filter including project chapter (0 overflow), mock paper opened and completed to result screen (30 / 48 / 36 / 36 questions; 30 / 36 / 36 / 36 wrong-answer chapter links; chapter link 200; 0 overflow), tutor answers for "forms of business organisation" and "depreciation straight line and written down value" (badge "From your course notes", lesson + practice links, 0 overflow), 0 page/console errors. JSON `artifacts/qa/live_seed.json`, 28 screenshots `artifacts/qa/shots/live_seed/`.

### Screenshots inspected (vision)

All 24 screen shots for Revision, Practice, mock result top/wrong and both tutor answers at 1440 and 390, dark and light (plus the 4 exams list shots exist): Revision shows 46 sheets · 5 subjects with 12 Accountancy chapters and 14-item cards; Practice shows the Accountancy filter and numerical exercise cards; mock result shows "Not quite yet", score, attempt line, "Review your answers" with wrong answers first and "Revise this chapter: <chapter> →" links; tutor shows the two grounded answers with formula/definition, badge and Read and practise links. Only cosmetic issue seen: on 390 the error toast briefly covers the fixed top-bar title on the result screen. Test tutor chats left on the demo account by earlier/current QA runs (30) were deleted afterwards.

### Local checks (final tree)

| Check | Result |
|---|---|
| `pytest -q` | 374 passed (782 warnings) |
| `npx tsc --noEmit` | 0 errors |
| `npm run build` | exit 0 |
| `run_qa.py` crawl | 69 records (desktop 30, mobile 30, tablet 8 + meta): all 200, 0 console errors, 0 failed API calls, 0 overflow |
| `journeys.py` | 11/11 |
| `light_mode.py` | 183/183 |
| `light_states.py` | 59/59 |
| `revision_sheets.py` | 97/97 |
| `ai_import.py` | 154/154 |
| `ai_chat.py` | 204/204 |
| `nav_exam.py` | 86/86 |
| `companion.py` | 80/80 |
| `sandbox_emoji.py` | 18/18 |
| `local_tutor.py` | 204/204 |
| `exam_date.py` | 72/72 |
| `live_seed.py` (live) | 72/72 |

Commits: `bb4cb32` (content/seed/results/tutor changes since `e1b9a27`) and `f4a3d8d` (QA script fixes + this record, pushed to `main`). No product code changed in this final pass.
- Toast fix: `Toaster` in `frontend/src/lib/providers.tsx` now has `containerStyle={{ top: 72 }}`, so on 390 px the toast sits below the 56 px mock-result top bar and never covers the title; verified in `artifacts/qa/shots/toast_fix/result_toast_390_{dark,light}.png` (toast `y=89`, header ends at 56, title fully visible).
