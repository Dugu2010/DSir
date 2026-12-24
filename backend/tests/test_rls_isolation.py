"""
Row Level Security isolation tests.

These tests verify that PostgreSQL RLS policies correctly enforce user data
isolation. Two independent users are created and cross-user access is
attempted and verified to fail.

Requires a running PostgreSQL instance with the dsir_test database
and the RLS tables/policies set up.
"""

import os
import uuid

import pytest
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

TEST_DB_URL = os.getenv(
    "DSIR_TEST_DATABASE_URL",
    "postgresql+asyncpg://dsir_test:dsir_test@localhost:5432/dsir_test",
)


async def cleanup_test_data(sess: AsyncSession):
    """Remove all test data from previous runs.
    Uses TRUNCATE which bypasses RLS policies."""
    await sess.execute(
        text("TRUNCATE mistake_records, attempts, learner_profiles, users CASCADE;")
    )
    await sess.commit()


async def create_user_with_rls(sess: AsyncSession, email: str, name: str, user_id: uuid.UUID):
    """Create a user with proper RLS context (simulating application registration flow)."""
    await sess.execute(text(f"SET app.current_user_id = '{user_id}'"))
    await sess.execute(
        text("""
            INSERT INTO users (id, email, password_hash, name, is_active, is_verified)
            VALUES (:id, :email, :hash, :name, true, true)
        """),
        {"id": str(user_id), "email": email, "hash": "$2b$12$hash", "name": name},
    )
    await sess.execute(
        text("""
            INSERT INTO learner_profiles (id, user_id, name, email, board, current_class,
                                          academic_session, stream, subjects, preferences,
                                          onboarding_completed)
            VALUES (gen_random_uuid(), :user_id, :name, :email, 'CBSE', 11,
                    '2026-27', 'COMMERCE', '{}', '{}', true)
        """),
        {"user_id": str(user_id), "name": name, "email": email},
    )
    await sess.commit()


async def get_profile_id_with_context(sess: AsyncSession, user_id: uuid.UUID) -> uuid.UUID:
    """Get a profile ID using the target user's RLS context (system-level read)."""
    await sess.execute(text(f"SET app.current_user_id = '{user_id}'"))
    result = await sess.execute(
        text("SELECT id FROM learner_profiles WHERE user_id = :uid"),
        {"uid": str(user_id)},
    )
    return result.scalar()


@pytest.mark.asyncio
async def test_rls_context_set_and_read():
    """Verify that SET app.current_user_id works and can be read back."""
    eng = create_async_engine(TEST_DB_URL, echo=False)
    session_maker = async_sessionmaker(eng, class_=AsyncSession, expire_on_commit=False)
    async with session_maker() as sess:
        await cleanup_test_data(sess)
        user_id = uuid.uuid4()
        await sess.execute(text(f"SET app.current_user_id = '{user_id}'"))
        result = await sess.execute(
            text("SELECT current_setting('app.current_user_id', true)::uuid")
        )
        read_back = result.scalar()
        assert read_back == user_id
    await eng.dispose()


@pytest.mark.asyncio
async def test_rls_user_can_read_own_profile():
    """User A should be able to read their own learner profile."""
    eng = create_async_engine(TEST_DB_URL, echo=False)
    session_maker = async_sessionmaker(eng, class_=AsyncSession, expire_on_commit=False)
    async with session_maker() as sess:
        await cleanup_test_data(sess)
        user_a_id = uuid.uuid4()
        await create_user_with_rls(sess, "usera@example.com", "User A", user_a_id)

        await sess.execute(text(f"SET app.current_user_id = '{user_a_id}'"))

        result = await sess.execute(
            text("SELECT count(*) FROM learner_profiles WHERE user_id = :uid"),
            {"uid": str(user_a_id)},
        )
        count = result.scalar()
        assert count == 1, f"User A should see 1 profile, saw {count}"
    await eng.dispose()


@pytest.mark.asyncio
async def test_rls_user_cannot_read_other_user_profile():
    """User A should NOT be able to read User B's learner profile."""
    eng = create_async_engine(TEST_DB_URL, echo=False)
    session_maker = async_sessionmaker(eng, class_=AsyncSession, expire_on_commit=False)
    async with session_maker() as sess:
        await cleanup_test_data(sess)
        user_a_id = uuid.uuid4()
        user_b_id = uuid.uuid4()
        await create_user_with_rls(sess, "usera@example.com", "User A", user_a_id)
        await create_user_with_rls(sess, "userb@example.com", "User B", user_b_id)

        await sess.execute(text(f"SET app.current_user_id = '{user_a_id}'"))

        result = await sess.execute(text("SELECT count(*) FROM learner_profiles"))
        count = result.scalar()
        assert count == 1, f"User A should only see their own profile, saw {count}"
    await eng.dispose()


@pytest.mark.asyncio
async def test_rls_user_cannot_update_other_user_profile():
    """User A should NOT be able to update User B's profile."""
    eng = create_async_engine(TEST_DB_URL, echo=False)
    session_maker = async_sessionmaker(eng, class_=AsyncSession, expire_on_commit=False)
    async with session_maker() as sess:
        await cleanup_test_data(sess)
        user_a_id = uuid.uuid4()
        user_b_id = uuid.uuid4()
        await create_user_with_rls(sess, "usera@example.com", "User A", user_a_id)
        await create_user_with_rls(sess, "userb@example.com", "User B", user_b_id)

        # Get User B's profile ID with User B's RLS context (system-level read)
        user_b_profile_id = await get_profile_id_with_context(sess, user_b_id)

        # Set RLS context to User A - UPDATE should affect 0 rows
        await sess.execute(text(f"SET app.current_user_id = '{user_a_id}'"))
        result = await sess.execute(
            text("UPDATE learner_profiles SET name = 'Hacked' WHERE id = :pid"),
            {"pid": str(user_b_profile_id)},
        )
        await sess.commit()
        assert result.rowcount == 0, "User A should not be able to update User B's profile"
    await eng.dispose()


@pytest.mark.asyncio
async def test_rls_user_cannot_delete_other_user_profile():
    """User A should NOT be able to delete User B's profile."""
    eng = create_async_engine(TEST_DB_URL, echo=False)
    session_maker = async_sessionmaker(eng, class_=AsyncSession, expire_on_commit=False)
    async with session_maker() as sess:
        await cleanup_test_data(sess)
        user_a_id = uuid.uuid4()
        user_b_id = uuid.uuid4()
        await create_user_with_rls(sess, "usera@example.com", "User A", user_a_id)
        await create_user_with_rls(sess, "userb@example.com", "User B", user_b_id)

        # Get User B's profile ID with User B's RLS context
        user_b_profile_id = await get_profile_id_with_context(sess, user_b_id)

        # Set RLS context to User A - DELETE should affect 0 rows
        await sess.execute(text(f"SET app.current_user_id = '{user_a_id}'"))
        result = await sess.execute(
            text("DELETE FROM learner_profiles WHERE id = :pid"),
            {"pid": str(user_b_profile_id)},
        )
        await sess.commit()
        assert result.rowcount == 0, "User A should not be able to delete User B's profile"
    await eng.dispose()


@pytest.mark.asyncio
async def test_rls_user_can_update_own_profile():
    """User A should be able to update their own profile."""
    eng = create_async_engine(TEST_DB_URL, echo=False)
    session_maker = async_sessionmaker(eng, class_=AsyncSession, expire_on_commit=False)
    async with session_maker() as sess:
        await cleanup_test_data(sess)
        user_a_id = uuid.uuid4()
        await create_user_with_rls(sess, "usera@example.com", "User A", user_a_id)

        await sess.execute(text(f"SET app.current_user_id = '{user_a_id}'"))

        result = await sess.execute(
            text("SELECT id FROM learner_profiles WHERE user_id = :uid"),
            {"uid": str(user_a_id)},
        )
        user_a_profile_id = result.scalar()

        result = await sess.execute(
            text("UPDATE learner_profiles SET name = 'User A Updated' WHERE id = :pid"),
            {"pid": str(user_a_profile_id)},
        )
        await sess.commit()
        assert result.rowcount == 1, "User A should be able to update their own profile"
    await eng.dispose()


@pytest.mark.asyncio
async def test_rls_no_context_means_no_data():
    """Without RLS context set, no user data should be visible."""
    eng = create_async_engine(TEST_DB_URL, echo=False)
    session_maker = async_sessionmaker(eng, class_=AsyncSession, expire_on_commit=False)
    async with session_maker() as sess:
        await cleanup_test_data(sess)
        user_a_id = uuid.uuid4()
        await create_user_with_rls(sess, "usera@example.com", "User A", user_a_id)

        # No RLS context - reset to empty (NULLIF handles this)
        await sess.execute(text("SET app.current_user_id = ''"))

        result = await sess.execute(text("SELECT count(*) FROM learner_profiles"))
        count = result.scalar()
        assert count == 0, f"Without RLS context, should see 0 profiles, saw {count}"
    await eng.dispose()


@pytest.mark.asyncio
async def test_rls_attempts_isolation():
    """User A should not see User B's attempts."""
    eng = create_async_engine(TEST_DB_URL, echo=False)
    session_maker = async_sessionmaker(eng, class_=AsyncSession, expire_on_commit=False)
    async with session_maker() as sess:
        await cleanup_test_data(sess)
        user_a_id = uuid.uuid4()
        user_b_id = uuid.uuid4()
        await create_user_with_rls(sess, "usera@example.com", "User A", user_a_id)
        await create_user_with_rls(sess, "userb@example.com", "User B", user_b_id)

        # Get User B's profile ID with User B's RLS context
        user_b_profile_id = await get_profile_id_with_context(sess, user_b_id)

        # Insert attempt for User B with User B's RLS context
        await sess.execute(text(f"SET app.current_user_id = '{user_b_id}'"))
        await sess.execute(
            text("""
                INSERT INTO attempts (id, learner_id, question_id, question_version,
                                      status, response, score, max_score, time_spent_seconds,
                                      started_at, attempt_number)
                VALUES (gen_random_uuid(), :learner_id, gen_random_uuid(), 1,
                        'SUBMITTED', '{}', 0, 10, 0, NOW(), 1)
            """),
            {"learner_id": str(user_b_profile_id)},
        )
        await sess.commit()

        # Now set RLS context to User A and try to read attempts
        await sess.execute(text(f"SET app.current_user_id = '{user_a_id}'"))

        result = await sess.execute(text("SELECT count(*) FROM attempts"))
        count = result.scalar()
        assert count == 0, f"User A should not see User B's attempts, saw {count}"
    await eng.dispose()


@pytest.mark.asyncio
async def test_rls_invalid_user_id_means_no_data():
    """Setting RLS context to a non-existent user ID should yield no data."""
    eng = create_async_engine(TEST_DB_URL, echo=False)
    session_maker = async_sessionmaker(eng, class_=AsyncSession, expire_on_commit=False)
    async with session_maker() as sess:
        await cleanup_test_data(sess)
        user_a_id = uuid.uuid4()
        await create_user_with_rls(sess, "usera@example.com", "User A", user_a_id)

        fake_user_id = str(uuid.uuid4())
        await sess.execute(text(f"SET app.current_user_id = '{fake_user_id}'"))

        result = await sess.execute(text("SELECT count(*) FROM learner_profiles"))
        count = result.scalar()
        assert count == 0, f"Non-existent user ID should see 0 profiles, saw {count}"
    await eng.dispose()


@pytest.mark.asyncio
async def test_rls_mistake_records_isolation():
    """User A should not see User B's mistake records."""
    eng = create_async_engine(TEST_DB_URL, echo=False)
    session_maker = async_sessionmaker(eng, class_=AsyncSession, expire_on_commit=False)
    async with session_maker() as sess:
        await cleanup_test_data(sess)
        user_a_id = uuid.uuid4()
        user_b_id = uuid.uuid4()
        await create_user_with_rls(sess, "usera@example.com", "User A", user_a_id)
        await create_user_with_rls(sess, "userb@example.com", "User B", user_b_id)

        # Get User B's profile ID with User B's RLS context
        user_b_profile_id = await get_profile_id_with_context(sess, user_b_id)

        # Insert attempt and mistake for User B with User B's RLS context
        await sess.execute(text(f"SET app.current_user_id = '{user_b_id}'"))
        result = await sess.execute(
            text("""
                INSERT INTO attempts (id, learner_id, question_id, question_version,
                                      status, response, score, max_score, time_spent_seconds,
                                      started_at, attempt_number)
                VALUES (gen_random_uuid(), :learner_id, gen_random_uuid(), 1,
                        'SUBMITTED', '{}', 0, 10, 0, NOW(), 1)
                RETURNING id
            """),
            {"learner_id": str(user_b_profile_id)},
        )
        attempt_id = result.scalar()

        await sess.execute(
            text("""
                INSERT INTO mistake_records (id, learner_id, attempt_id, question_id,
                                             question_version, category, category_confidence,
                                             next_review_at, is_resolved)
                VALUES (gen_random_uuid(), :learner_id, :attempt_id, gen_random_uuid(), 1,
                        'CONCEPTUAL', 0.8, NOW(), false)
            """),
            {"learner_id": str(user_b_profile_id), "attempt_id": str(attempt_id)},
        )
        await sess.commit()

        # Now set RLS context to User A and try to read mistake records
        await sess.execute(text(f"SET app.current_user_id = '{user_a_id}'"))

        result = await sess.execute(text("SELECT count(*) FROM mistake_records"))
        count = result.scalar()
        assert count == 0, f"User A should not see User B's mistake records, saw {count}"
    await eng.dispose()
