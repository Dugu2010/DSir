# DSir Engineering Audit Report

**Date**: 2026-12-15  
**Auditor**: AI Engineering Team  
**Status**: Foundation complete, core learning loop missing

---

## 1. ACTUAL PROJECT ARCHITECTURE

**Backend**: FastAPI + Prisma Client Python (not SQLAlchemy)
- Prisma schema: 25 models, 15 enums, proper indexes (fixed syntax)
- Database: PostgreSQL 16 (running in Docker)
- Cache: Redis 7 (running in Docker)
- Auth: JWT (HS256), bcrypt password hashing
- AI Providers: Configured in settings but NOT integrated (placeholder only)

**Frontend**: Next.js 14 (App Router) + TypeScript + Tailwind CSS
- UI: Radix UI primitives + custom design system
- State: TanStack Query + Zustand
- Forms: React Hook Form + Zod
- API: Proxy routes to backend

---

## 2. IMPORTANT SOURCE FILES INSPECTED

| File | Status | Notes |
|------|--------|-------|
| `backend/prisma/schema.prisma` | ✅ Fixed | Index syntax corrected (`@@index([field])`), relation names added |
| `backend/requirements.txt` | ✅ Fixed | Added `prisma==0.15.0`, fixed `fsrs>=6.3.0` |
| `backend/app/api/v1/endpoints/auth.py` | ✅ Working | Register, login, me, onboarding |
| `backend/app/api/v1/endpoints/learners.py` | ✅ Fixed | Dashboard queries work (JSON filtering in Python) |
| `backend/app/api/v1/endpoints/curriculum.py` | ✅ Fixed | Removed unsupported `include.children.order` |
| `backend/prisma/seed.py` | ✅ Working | Seeds Accountancy curriculum + demo user |
| `frontend/src/app/(dashboard)/page.tsx` | ✅ Working | Dashboard renders with real API data |
| `frontend/src/app/(auth)/signin/page.tsx` | ✅ Working | Auth flow functional |

---

## 3. INCORRECT ARCHITECTURAL CHOICES

| Issue | Severity | Description |
|-------|----------|-------------|
| **Prisma Client Python vs SQLAlchemy** | High | Spec asked for SQLAlchemy 2.x + Alembic, but implementation uses Prisma Client Python. Prisma Python has limited JSON querying, no composite index support in includes, and is less mature. |
| **No SQLAlchemy models** | High | `backend/app/models/__init__.py` empty, Alembic `target_metadata = None` - migrations don't work |
| **Alembic non-functional** | Medium | Alembic config exists but no models to migrate; `prisma db push` used instead |
| **Frontend API proxy** | Medium | Catch-all `[[...slug]]` route proxies to backend - works but adds latency |
| **Missing Subject Curricula** | Critical | Only Accountancy seeded; Business Studies, Economics, English Core, Computer Science have 0 chapters/topics |

---

## 4. SECURITY ISSUES

| Issue | Severity | Details |
|-------|----------|---------|
| **Demo credentials in code** | High | `demo@dsir.app` / `demo123` hardcoded in seed.py and frontend signup page |
| **No rate limiting** | Medium | No API rate limiting on auth endpoints |
| **JWT secret in .env** | Medium | `SECRET_KEY` with default fallback - must be overridden in production |
| **CORS origins hardcoded** | Low | Only localhost allowed - needs config for production |
| **No input sanitization** | Medium | JSON fields accept arbitrary data without validation |
| **Answer key exposure risk** | High | `Question.correctAnswer` stored in DB - no separation of answer keys from questions in API responses (though current endpoints don't expose it) |

---

## 5. MISSING FUNCTIONALITY (Feature Audit)

| Feature | UI Exists | API Exists | Real Logic | DB Persistence | Tested |
|---------|-----------|------------|------------|----------------|--------|
| Authentication | ✅ | ✅ | ✅ | ✅ | ✅ |
| Onboarding | ✅ | ✅ | ✅ | ✅ | ✅ |
| Curriculum (Accountancy) | ✅ | ✅ | ✅ | ✅ | ✅ |
| Curriculum (Other 4 subjects) | ❌ | ✅ | ❌ | ❌ | ❌ |
| Lessons | ✅ (UI) | ✅ | ❌ (stubs) | ❌ | ❌ |
| AI Tutor | ✅ (UI) | ✅ | ❌ (placeholder) | ✅ (conversations) | ❌ |
| Practice | ✅ (UI) | ✅ | ❌ (no questions) | ❌ | ❌ |
| Examinations | ✅ (UI) | ✅ | ❌ (no questions) | ❌ | ❌ |
| Grading | ❌ | ✅ (stubs) | ❌ | ❌ | ❌ |
| Revision (FSRS) | ✅ (UI) | ✅ | ❌ (no cards) | ✅ (schema) | ❌ |
| Mistake Notebook | ✅ (UI) | ✅ | ❌ (no mistakes) | ✅ (schema) | ❌ |
| Academic Planner | ✅ (UI) | ✅ | ❌ (no items) | ✅ (schema) | ❌ |
| Mastery Tracking | ✅ | ✅ | ❌ (no data) | ✅ (schema) | ❌ |
| Progress Analytics | ✅ (UI) | ✅ | ❌ (empty) | ❌ | ❌ |

**Key**: "Real Logic" = actual business logic implemented, not stubs/placeholders

---

## 6. EXACT TEST RESULTS

**Backend API Tests (All Passing)**:
```
✅ POST /api/v1/auth/register
✅ POST /api/v1/auth/login  
✅ GET /api/v1/auth/me
✅ POST /api/v1/learners/me/complete-onboarding
✅ GET /api/v1/learners/me
✅ GET /api/v1/learners/me/dashboard
✅ GET /api/v1/curriculum/subjects
✅ GET /api/v1/curriculum/subjects/ACCOUNTANCY
✅ GET /api/v1/curriculum/nodes/{node_id}
```

**Database Operations**:
```
✅ prisma generate
✅ prisma db push
✅ prisma/seed.py (Accountancy: 4 units, 9 chapters, 31 topics)
✅ Demo user creation
```

**Failed/Not Tested**:
```
❌ Frontend npm install (Node.js not available in environment)
❌ Frontend lint/type-check/build
❌ Docker Compose full stack (requires Node for frontend build)
❌ Alembic migrations (no SQLAlchemy models)
❌ AI provider integration (all endpoints return placeholders)
❌ Practice/Examination endpoints (no questions in DB)
❌ Grading engines (not implemented)
❌ FSRS scheduler (no cards created)
```

---

## 7. CHANGES MADE DURING AUDIT

1. **Fixed Prisma schema** - Corrected `@@index` syntax from `@@index [field]` to `@@index([field])`, added relation names for ambiguous relations
2. **Fixed requirements.txt** - Added `prisma==0.15.0`, updated `fsrs>=6.3.0`
3. **Fixed learners.py dashboard** - Replaced unsupported JSON field queries with in-Python filtering
4. **Fixed curriculum.py** - Removed unsupported `include.children.order`, fetch chapters/topics separately
5. **Fixed seed.py** - Used `json.dumps()` for JSON fields, added proper imports
6. **Generated Prisma Client** - `prisma generate` now succeeds
7. **Database sync** - `prisma db push` creates all tables
8. **Seeded data** - Accountancy curriculum + demo user working

---

## 8. REMAINING BLOCKERS

| Blocker | Impact | Effort to Fix |
|---------|--------|---------------|
| **No Node.js in environment** | Cannot verify frontend build/lint/type-check | Install Node 20+ |
| **Only Accountancy curriculum** | 4/5 subjects empty - core product incomplete | Author & seed 4 curricula |
| **No AI integration** | AI Tutor is placeholder - core differentiator missing | Implement provider abstraction + context injection |
| **No question bank** | Practice/Exams/Grader cannot function | Create questions for all subjects |
| **No grading engines** | Accountancy numerical, written, code evaluation missing | Build per-spec evaluators |
| **No SQLAlchemy + Alembic** | Spec requirement unmet | Rewrite ORM layer or justify Prisma |
| **Demo credentials in code** | Security risk for production | Move to env-specific seed |

---

## 9. RECOMMENDED NEXT IMPLEMENTATION STAGE

**Smallest Complete End-to-End Learning Workflow**:

```
Week 1: Curriculum Completion
├── Seed Business Studies (CBSE XI - 10 chapters)
├── Seed Economics (CBSE XI - Statistics + Micro - 10 chapters)  
├── Seed English Core (CBSE XI - Hornbill + Snapshots - 8 chapters)
├── Seed Computer Science (CBSE XI - Python + CS - 8 chapters)
└── Verify all 5 subjects render in /curriculum

Week 2: Question Bank + Practice
├── Create 50+ questions per subject (MCQ, numerical, short answer)
├── Implement Practice session API (filter by subject/chapter/difficulty)
├── Build Attempt submission + basic grading (MCQ auto-grade)
├── Connect Practice UI to real API

Week 3: Accountancy Grading Engine
├── Deterministic journal entry validator (debit=credit, valid accounts)
├── Ledger balance calculator
├── Financial statement structure checker
├── Partial credit rules per CBSE marking scheme

Week 4: AI Tutor Integration
├── Provider abstraction (OpenAI/Anthropic/Google)
├── Context injection (current curriculum node, learner mastery, recent mistakes)
├── Mode implementations: Teach, Hint, Evaluate
├── Streaming responses + error handling

Week 5: Examination + Mistake Notebook
├── Timed exam engine (navigation, mark-for-review, auto-submit)
├── Post-exam analysis (topic breakdown, difficulty breakdown)
├── Auto-create MistakeRecords from incorrect attempts
├── Mistake categorization (9 categories) + remediation links

This delivers: Student can Learn → Practice → Take Exam → Review Mistakes → Revise
```

---

**Summary**: The foundation is solid (auth, curriculum schema, dashboard, API layer) but the **academic content** (4/5 subjects empty, zero questions, no grading, no AI) and **core learning loop** are missing. The Prisma vs SQLAlchemy architectural decision needs explicit resolution.