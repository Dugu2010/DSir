# DSir revamp — browser QA evidence log

**Date:** 2026-12-27
**Stack under test:** Next.js production build (`next start`, :3000) → FastAPI (:8010) → PostgreSQL (local, seeded with all six curricula).
**Tooling:** Playwright + headless Chromium (`chromium_headless_shell`), real network, real DB.
**Scripts:** `artifacts/qa/run_qa.py` (page crawl, `report.json`), `artifacts/qa/journeys.py` (`journeys.json`), `artifacts/qa/measure_overflow.py` (per-element overflow finder).
**Final crawl:** 57 page/viewport checks (student + admin; desktop 1440×900, mobile 390×844, tablet 834×1112 on key pages) + public home. **0 console errors, 0 failed `/api/` calls, 0 HTTP 4xx/5xx, 0 horizontal overflows, 0 unexpected redirects.**
**Journeys:** 11/11 steps passed on the final build.

## How images were inspected

Every screenshot listed below was opened with the vision-capable model as real image data (PNG decoded by the tool, not filename/DOM/a11y text). Issues listed were found by looking at those images and, where needed, confirmed with a DOM measurement.

## Defects found, fixed and re-checked

| # | Screenshot(s) | Page | Viewport | Issue found (vision / measurement) | Fix | Final inspection result |
|---|---|---|---|---|---|---|
| 1 | `desktop__courses_cbse-class-11-business-studies_learn.png` (first run) | `/courses/[slug]/learn` player | desktop | Browser crashed on the player; DOM showed the Python Live Sandbox (Pyodide from CDN) mounting on a Business Studies lesson | `learn/page.tsx`: render `<Sandbox>` and the "Run Code" button only when a runnable code fence exists (`extractStarterCode`); same guard already existed on the lesson page | `desktop__courses_cbse-class-11-business-studies_learn.png`, `journey_learn_player.png`: no sandbox, "Live sandbox" text absent |
| 2 | `desktop__courses_cbse-class-11-business-studies_learn.png` | `/courses/[slug]/learn` | desktop | Lesson title shown twice — the player header and the markdown H1 | Strip a duplicated leading `# H1` in the player and lesson-page renderers | Re-shot: title appears once (`journey_learn_player.png`) |
| 3 | `mobile__courses_cbse-class-11-business-studies.png` | `/courses/[slug]` | mobile 390 | Horizontal overflow 473 > 390 px: the `lg:col-span-2` grid child expanded to the min-content of a `truncate` module title | Added `min-w-0` to both grid children; pluralised "1 lesson" | `measure_overflow.py`: `innerWidth 390 scrollWidth 390`; mobile screenshot shows clean 390 px layout |
| 4 | `desktop__courses_cbse-class-11-business-studies.png` | `/courses/[slug]` | desktop | Eyebrow read "// No. 03 · english curriculum" on a Business Studies course; spec label "Engineers"; "1 LESSONS" | Eyebrow now "Course dossier · <subject> curriculum"; "Learners"; "1 lesson" | Re-shot: "COURSE DOSSIER · BUSINESS STUDIES CURRICULUM", "LEARNERS", "1 LESSON" |
| 5 | `desktop__home.png`, `desktop__courses.png`, `desktop__courses_cbse-class-11-business-studies.png` | Landing, `/courses`, course page | desktop | Copy still sold "programming education" / "job-ready software engineer" after the platform became a five-subject CBSE Class 11 product | Rewrote hero, FAQ, login panel, `metadata`, `/courses` intro and course eyebrow to subject-neutral CBSE wording | Re-shot `desktop__home.png`: "CBSE Class 11, taught properly", catalog cards for Business Studies, Computer Science, Economics, English Core |
| 6 | `journey_practice_result.png` | `/practice/[id]` (Business Studies, numeric) | desktop | None visible; verified grading end-to-end | — | "Passed — 100%", reference-solution link and "Insurance claim payable" check shown |
| 7 | `journey_quiz_result.png` | `/quizzes/[id]` | desktop | None visible; verified submit, score, review answers with explanations | — | "33.3% · 2/6 correct · 2 XP · 0:03", per-question review with correct answers and explanations |
| 8 | `journey_revision.png` | `/revision` | desktop | None visible; verified flashcard create + review | — | Stats update (Total 1, This week 1, Avg ease 2.5), "No cards due" empty state |
| 9 | `journey_ai.png` (first run) | `/ai` | desktop | Fallback reply showed literal `**bold**` markers, collapsed line breaks, and talked about "coding exercises" on a commerce question | `ai/page.tsx`: render `**bold**` and keep line breaks; `api/ai.py`: neutral fallback text that states the live AI service is not connected | Re-shot `journey_ai.png`: bold headings, numbered list, clear fallback wording |
| 10 | `journey_dashboard.png` | `/dashboard` | desktop | Achievement icons render as boxes — emoji glyphs (🐍 📚 🎓) have no emoji font in the QA sandbox | No code change: icons are emoji strings that render on normal devices. Environment limitation (see below) | Recorded as limitation |
| 11 | Flow test (no screenshot) | `/courses/[slug]` | desktop | After "Enroll Now" the button stayed "Enroll Now" until reload (enrollment query not invalidated) | Invalidate `enrollments` and `course` queries after a successful enroll | `journeys.py`: "toast shown, continue button present" |
| 12 | Flow test (no screenshot) | `/bookmarks` | desktop | Bookmark list showed only "Lesson" with no title and no link | `GET /users/me/bookmarks` now returns `title` and `href`; bookmarks page links each item to the lesson/exercise | `journeys.py`: "Business: Meaning, Objectives and Classification — LESSON · 12/27/2026" |

## Student journeys (`artifacts/qa/journeys.py`, fresh account per run)

| Step | Result |
|---|---|
| Sign up a new learner → lands on `/dashboard` | PASS |
| Enroll in CBSE Class 11 Business Studies | PASS |
| Player opens the non-coding lesson without the Python sandbox | PASS |
| Bookmark lesson, then "Mark as Complete" | PASS (bookmark appears on `/bookmarks` with title + link) |
| Submit a numeric practice exercise (₹80,000 under the average clause) | PASS — "Passed — 100%" |
| Take Module 1 Assessment (6 questions) and submit | PASS — score, XP, review with explanations |
| Create a flashcard and rate it "Easy" | PASS |
| AI tutor: start a thread and send a question | PASS — reply received (built-in fallback: no LLM key configured in this environment) |
| Dashboard shows the learner's live state (streak, daily goal, continue learning, recently viewed, skill matrix) | PASS |
| Console/page errors during the journey | none |

## Pages captured (final crawl, `artifacts/qa/report.json`)

Desktop + mobile (390 px): `/`, `/dashboard`, `/courses`, `/courses/cbse-class-11-business-studies`, `/courses/cbse-class-11-business-studies/learn`, `/courses/cbse-class-11-computer-science/learn`, `/practice`, `/quizzes`, `/exams`, `/revision`, `/classroom`, `/assignments`, `/calendar`, `/messages`, `/library`, `/discussions`, `/projects`, `/ai`, `/achievements`, `/leaderboard`, `/bookmarks`, `/profile`, `/settings`, `/notifications`, `/admin`, `/admin/ai`.
Tablet (834 px): `/`, `/courses`, `/dashboard`, `/classroom`, `/assignments`, `/admin`.
Public home `/` was also checked logged out at desktop.

## Environment notes (not product defects)

- The sandbox had no system fonts. Headless Chromium aborted in Skia font fallback until DejaVu fonts were extracted and `FONTCONFIG_FILE` was pointed at them. Real users are unaffected.
- The sandbox has no emoji font, so achievement emoji show as boxes in screenshots only.
- No LLM provider key is configured in this environment; the AI tutor answered with its built-in fallback, which now states that clearly.
- The shared preview URLs (`*.freebuff.site`, `*.agent37.app`) were not reachable from the browser tool (403 private / sign-in required), so QA ran against the local production build at `http://127.0.0.1:3000`.

---

# Follow-up pass — 2026-12-27: English short-answer practice + five-subject catalog

Local production build (`npm start` on `http://127.0.0.1:3000`) proxied to the
real FastAPI backend on `:8010` and PostgreSQL; migration `0013` applied and
`seed_curriculum` re-run (48 English `short_answer` exercises created; retired
courses archived, rows preserved).

## Automated checks

| Check | Result |
|---|---|
| `pytest -q` | 290 passed, 1 skipped |
| `npm run typecheck` | passed |
| `npm run build` | passed |
| `artifacts/qa/run_qa.py` (crawl) | 58 entries in `report.json`, 0 failed, 0 console errors, 0 overflow |
| `artifacts/qa/journeys.py` | 11/11 steps (`journeys.json`); selector updated to `#typed-answer` |
| `artifacts/qa/english_practice.py` | 39/39 checks at 1440 / 834 / 390 (`english_practice.json`) |

## English practice + catalog checks (per viewport)

Exercise `/practice/<id>` for “Although and but” (grammar, English Core):

| Step | Result |
|---|---|
| Exercise page shows SHORT ANSWER badge and “Your written answer” editor, no Python editor / Free Practice | PASS |
| Partial answer `Remove 'but' after although.` → `Failed — 33.3%`, `1/3 KEY TERMS`, MATCHED `remove 'but'`, MISSED `Although it was raining, we played.` and `use only one linker, never both`, model answer shown | PASS |
| Retry with the model answer → `Passed — 100%`, `3/3 KEY TERMS`, all three terms MATCHED, no MISSED, model answer shown | PASS |
| `/courses` shows exactly the five CBSE slugs, no HTML / JavaScript / Python track text | PASS |
| `/courses/html-css-fundamentals` and `/courses/python-programming/learn` → “This course has been archived” + “Browse CBSE courses”, no error state | PASS |
| `/practice` → Short Answer filter returns only short-answer cards | PASS |
| Horizontal overflow (document scrollWidth − innerWidth) on all of the above | 0 px at 1440, 834, 390 |
| Console/page errors | none |

## Real screenshots inspected with vision

| File | What was checked |
|---|---|
| `shots/english_exercise_desktop.png` | Two-pane exercise page: spec + instructions on the left, SHORT ANSWER badge, pen icon, “Your written answer”, Submit Answer button, written-answer placeholder, grading note |
| `shots/english_feedback_desktop.png` | Failed 33.3%, 1/3 key terms, green MATCHED chip, red MISSED chips, feedback sentence, model answer box |
| `shots/english_result_desktop.png` | Passed 100%, 3/3 key terms, three MATCHED chips, no MISSED, model answer, no stale failure toast |
| `shots/english_exercise_mobile.png` | 390 px: spec panel on top, editor bar with send button, textarea, grading note, no overflow |
| `shots/english_feedback_mobile.png` | 390 px: matched/missed chips wrap cleanly inside the panel |
| `shots/english_result_mobile.png` | 390 px: Passed 100%, chips and model answer, no stale toast |
| `shots/english_result_tablet.png` | 834 px: instructions panel, editor and result panel stack cleanly |
| `shots/courses_desktop.png` | Five course cards only (Business, Accountancy, CS, Economics, English), updated hero copy, search placeholder |
| `shots/courses_mobile.png` | Single-column cards, tags wrap, no overflow |
| `shots/archived_course_mobile.png` | Friendly “This course has been archived” + “Browse CBSE courses” button |
| `shots/practice_hub_short_answer_desktop.png` | Short Answer chip selected, pen-icon cards with SHORT ANSWER badge, updated subtitle |

## Fixed after looking at the screenshots

1. Duplicate feedback sentence in the short-answer result panel (raw error line
   plus the same sentence below the chips) — raw line hidden in short-answer mode.
2. A quick retry showed the old “Failed” toast next to the new “Passed” toast and
   covered the Submit button — the submit handler now dismisses older toasts.
3. `/courses` still said “plus flexible tracks for Python and web development” and
   the practice hub said “coding and numerical exercises” — both updated.

## Environment notes

- Emoji render as boxes (no emoji font in the sandbox); the AI tutor uses its
  built-in fallback (no LLM key configured).
- `seed_curriculum` logs Redis connection warnings (no Redis in this sandbox);
  caching fails open and the API works.
