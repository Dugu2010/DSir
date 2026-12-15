# DSir Post-Migration Quality Audit

**Date**: 2026-12-15  
**Auditor**: Engineering Team  
**Status**: In Progress

---

## 1. Database Table Inventory

### Actual PostgreSQL Tables (23 including alembic_version)

| Table | In SQLAlchemy | In Prisma Schema | Status |
|-------|--------------|------------------|--------|
| ai_conversations | ✅ | ✅ | Migrated |
| ai_messages | ✅ | ✅ | Migrated |
| alembic_version | N/A | N/A | Migration tracking |
| api_keys | ✅ | ✅ | Migrated |
| attempts | ✅ | ✅ | Migrated |
| audit_logs | ✅ | ✅ | Migrated |
| calendar_events | ✅ | ✅ | Migrated |
| curriculum_nodes | ✅ | ✅ | Migrated |
| examination_questions | ✅ | ✅ | Migrated |
| examination_results | ✅ | ✅ | Migrated |
| examinations | ✅ | ✅ | Migrated |
| learner_profiles | ✅ | ✅ | Migrated |
| lesson_blocks | ✅ | ❌ | New in SQLAlchemy |
| lesson_progress | ✅ | ❌ | New in SQLAlchemy |
| lessons | ✅ | ❌ | New in SQLAlchemy |
| mastery_records | ✅ | ✅ | Migrated |
| mistake_records | ✅ | ✅ | Migrated |
| plan_items | ✅ | ✅ | Migrated |
| questions | ✅ | ✅ | Migrated |
| resource_documents | ✅ | ✅ | Migrated |
| review_events | ✅ | ✅ | Migrated |
| revision_cards | ✅ | ✅ | Migrated |
| sessions | ✅ | ✅ | Migrated |
| study_plans | ✅ | ✅ | Migrated |
| system_configs | ✅ | ✅ | Migrated |
| users | ✅ | ✅ | Migrated |

**Total**: 22 application tables + 1 alembic_version = 23 tables  
**SQLAlchemy metadata tables**: 22 (all tables defined in models)

---

## 2. Prisma References Remaining

### Endpoint Groups Still Using Prisma (6 groups, 19 files)

| Endpoint Group | Files | Prisma Imports |
|----------------|-------|----------------|
| ~~Lessons~~ | 1 | ~~3~~ ✅ Migrated |
| ~~Practice~~ | 1 | ~~3~~ ✅ Migrated |
| ~~Examinations~~ | 1 | ~~5~~ ✅ Migrated |
| Revision | 1 | 3 |
| Mistakes | 1 | 4 |
| Planner | 1 | 4 |
| AI Tutor | 1 | 4 |
| Progress | 1 | 4 |
| Resources | 1 | 3 |
| **Total** | **6** | **19** |

### Prisma Schema & Client
- `backend/prisma/schema.prisma` - Still exists (for reference)
- `backend/prisma/seed.py` - Uses Prisma (needs replacement)
- `backend/requirements.txt` - Contains `prisma==0.15.0` (should be removed after full migration)

---

## 3. Accountancy Curriculum Audit

### Current Seeded Structure (4 Units, 9 Chapters, 31 Topics)

| Unit | Chapter | Topics | Official Status |
|------|---------|--------|-----------------|
| **Unit 1: Theoretical Framework** | | | ✅ Official |
| | CH_1: Introduction to Accounting | 4 topics | ✅ |
| | CH_2: Theory Base of Accounting | 4 topics | ✅ |
| **Unit 2: Accounting Process** | | | ✅ Official |
| | CH_3: Recording of Business Transactions | 4 topics | ✅ |
| | CH_4: Bank Reconciliation Statement | 3 topics | ✅ |
| | CH_5: Depreciation, Provisions and Reserves | 3 topics | ✅ |
| | CH_6: **Bills of Exchange** | 3 topics | ❌ **NOT in official syllabus** |
| **Unit 3: Financial Statements** | | | ✅ Official |
| | CH_7: Financial Statements | 4 topics | ✅ |
| | CH_8: Accounts from Incomplete Records | 3 topics | ✅ |
| **Unit 4: Computers in Accounting** | | | ⚠️ Supplementary |
| | CH_9: Computerised Accounting System | 3 topics | ✅ Compulsory per syllabus |

### Official CBSE Class XI 2026-27 Syllabus (from PDF)

**Theory Units (Total 80 marks):**
1. **Theoretical Framework** (12 marks) - 25 periods
2. **Accounting Process** (44 marks) - 95 periods  
3. **Financial Statements of Sole Proprietorship** (24 marks) - 50 periods

**Project Work**: 20 marks

**Key Discrepancies Found:**
1. **Bills of Exchange (CH_6)** - NOT in official Class XI syllabus (moved to Class XII)
2. **Computerised Accounting** - Listed as compulsory project component, not separate unit
3. **Marks Distribution**: Official is 12+44+24=80 theory + 20 project = 100 total
4. **GST**: Must be covered appropriately in relevant chapters

### Required Corrections
1. Remove "Bills of Exchange" chapter (or mark as supplementary/legacy)
2. Reposition Computerised Accounting as project work component
3. Update marks distribution metadata
4. Add GST coverage markers to relevant topics

---

## 4. Five Subjects Audit

### Subject Completion Status

| Subject | Units | Chapters | Topics | Lessons | Exercises | Assessments | Source Refs | Status |
|---------|-------|----------|--------|---------|-----------|-------------|-------------|--------|
| **Accountancy** | 4 | 9 | 31 | 0 | 0 | 0 | Partial | ❌ Incomplete |
| **Business Studies** | 0 | 0 | 0 | 0 | 0 | 0 | None | ❌ Empty |
| **Economics** | 0 | 0 | 0 | 0 | 0 | 0 | None | ❌ Empty |
| **English Core** | 0 | 0 | 0 | 0 | 0 | 0 | None | ❌ Empty |
| **Computer Science** | 0 | 0 | 0 | 0 | 0 | 0 | None | ❌ Empty |

**Only Accountancy has curriculum structure seeded.** All other subjects exist only as subject rows with no units/chapters/topics.

---

## 5. Frontend Status

### Current Version
- **Next.js**: 14.2.15 (unsupported, EOL)
- **React**: 18.3.1
- **Node.js**: Not installed in environment

### Upgrade Path to Next.js 16
| Check | Status |
|-------|--------|
| Node.js compatibility | ❌ Not verified (Node not installed) |
| React 18 compatibility | ✅ Compatible |
| App Router | ✅ Already using |
| API proxy | ✅ Working |
| Tailwind CSS | ✅ Compatible |
| Radix UI | ✅ Compatible |
| TypeScript | ✅ 5.6.2 |

### Required Actions
1. Install Node.js 20+ LTS
2. Update `package.json` dependencies
3. Test build and lint
4. Verify API proxy behavior

---

## 6. Security Issues

| Issue | Severity | Status |
|-------|----------|--------|
| Hardcoded demo credentials (`demo@dsir.app` / `demo123`) | High | ❌ Present in seed |
| JWT secret default fallback | High | ❌ `settings.SECRET_KEY` has default |
| No authentication rate limiting | Medium | ❌ Not implemented |
| Production CORS origins hardcoded | Medium | ❌ Only localhost |
| No input validation on file upload | Medium | ❌ Basic only |
| Answer-key exposure risk | High | ⚠️ `correct_answer` in Question model |
| Demo users in production | High | ❌ No env guard |

### Required Fixes
1. Remove demo credentials from seed; create via env-only script
2. Require `SECRET_KEY` in production (fail startup if default)
3. Add rate limiting middleware (slowapi)
4. Configure CORS from environment
5. Add file upload validation (type, size, sanitization)
6. Separate answer keys from question retrieval
7. Add `DEMO_MODE` env flag for demo users

---

## 7. Test Suite Status

### Current Coverage: 0%

| Test Category | Unit Tests | Integration Tests |
|---------------|------------|-------------------|
| Authentication | 0 | 0 |
| Curriculum hierarchy | 0 | 0 |
| Database relationships | 0 | 0 |
| Lesson retrieval | 0 | 0 |
| Practice submissions | 0 | 0 |
| Numerical grading | 0 | 0 |
| Examination attempts | 0 | 0 |
| Revision scheduling (FSRS) | 0 | 0 |
| Mistake creation/resolution | 0 | 0 |
| Mastery updates | 0 | 0 |
| API permissions | 0 | 0 |

### Required Test Infrastructure
- pytest + pytest-asyncio configured
- Test database fixture (transactional rollback)
- Factory fixtures for all models
- Integration test for complete learner workflow

---

## 8. Migration Completion Percentage

| Component | Total | Migrated | Remaining | % Complete |
|-----------|-------|----------|-----------|------------|
| Database schema | 25 tables | 25 | 0 | 100% |
| Auth endpoints | 4 | 4 | 0 | 100% |
| Curriculum endpoints | 3 | 3 | 0 | 100% |
| Learner endpoints | 3 | 3 | 0 | 100% |
| Lessons endpoints | ~5 | 5 | 0 | 100% |
| Practice endpoints | ~4 | 4 | 0 | 100% |
| Examination endpoints | ~6 | 6 | 0 | 100% |
| Revision endpoints | ~3 | 0 | 3 | 0% |
| Mistakes endpoints | ~4 | 0 | 4 | 0% |
| Planner endpoints | ~4 | 0 | 4 | 0% |
| AI Tutor endpoints | ~4 | 0 | 4 | 0% |
| Progress endpoints | ~4 | 0 | 4 | 0% |
| Resources endpoints | ~3 | 0 | 3 | 0% |
| **Total endpoints** | **~40** | **25** | **15** | **62.5%** |

### Prisma References Remaining: 19 imports across 6 files

---

## 9. Recent Accomplishments (This Session)

### Completed Migrations
1. ✅ **Lessons endpoints** - Created Lesson, LessonBlock, LessonProgress models; migrated `/lessons/chapter/{id}`, `GET /{lesson_id}`, `POST /{lesson_id}/progress`
2. ✅ **Practice endpoints** - Migrated `POST /session`, `POST /attempt`, `GET /attempts/{id}`
3. ✅ **Examinations endpoints** - Migrated `POST /`, `GET /`, `GET /{id}`, `POST /{id}/start`, `POST /{id}/submit`
4. ✅ **Lesson models** - Created Lesson, LessonBlock, LessonProgress with proper relationships
5. ✅ **Order column** - Added `order` column to Lesson model with migration
6. ✅ **Curriculum relationships** - Added `lessons` and `lesson_topics` relationships to CurriculumNode
7. ✅ **Learner progress relationship** - Added `lesson_progress` to LearnerProfile

### Database Schema Updates
- Added 3 new tables: `lessons`, `lesson_blocks`, `lesson_progress`
- Added `order` column to `lessons` table
- Added proper foreign key relationships with cascading

---

## 9. Remaining Blockers

1. **Prisma dependencies** - 6 endpoint groups still use Prisma (Revision, Mistakes, Planner, AI Tutor, Progress, Resources)
2. **Curriculum data** - Only Accountancy seeded; 4 subjects empty
3. **Accountancy curriculum** - Contains non-official chapter (Bills of Exchange)
4. **No tests** - Zero test coverage
5. **Frontend** - Next.js 14 unsupported, Node.js not installed
6. **Security** - Multiple high-severity issues
7. **No CI/CD** - No automated testing or deployment

---

## 10. Next Actions (Priority Order)

### Immediate (Next Session)
1. ⬜ Migrate remaining 6 endpoint groups to SQLAlchemy (Revision, Mistakes, Planner, AI Tutor, Progress, Resources)
2. ⬜ Remove Prisma dependencies entirely (requirements.txt, schema.prisma, seed.py)
3. ⬜ Correct Accountancy curriculum per official syllabus (remove Bills of Exchange, fix Computerised Accounting)
4. ⬜ Seed remaining 4 subjects (Business Studies, Economics, English Core, Computer Science)

### Short Term
1. ⬜ Frontend Node.js install + Next.js 16 upgrade
2. ⬜ Security fixes (rate limiting, secrets, CORS)
3. ⬜ Test suite implementation
4. ⬜ CI/CD pipeline

### Medium Term
1. ⬜ Remaining curriculum content (lessons, exercises, assessments)
2. ⬜ AI Tutor provider integration
3. ⬜ Practice/Examination grading engines
4. ⬜ FSRS revision scheduler
5. ⬜ Mistake notebook → Mastery pipeline

---

## Appendix: Verification Commands

```bash
# Verify database tables
cd /home/amd/dsir/backend
python3 -c "
import asyncio
from sqlalchemy.ext.asyncio import create_async_engine
from sqlalchemy import text

async def check():
    engine = create_async_engine('postgresql+asyncpg://dsir:dsir@localhost:5432/dsir')
    async with engine.connect() as conn:
        result = await conn.execute(text('SELECT table_name FROM information_schema.tables WHERE table_schema = \"public\" ORDER BY table_name'))
        for row in result:
            print(row[0])
    await engine.dispose()

asyncio.run(check())
"

# Check remaining Prisma references
grep -r "from prisma import Prisma" backend/app/api/v1/endpoints/

# Verify SQLAlchemy models
python3 -c "from app.models import *; from app.models.base import Base; print(len(Base.metadata.sorted_tables))"

# Run tests (when implemented)
pytest backend/tests/ -v
```