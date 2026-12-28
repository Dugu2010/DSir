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
