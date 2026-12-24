"""Add Row Level Security (RLS) policies for user data isolation.

This migration enables RLS on all user-owned tables and creates policies
that ensure users can only access their own records. Since DSir uses JWT
authentication (not PostgreSQL auth), policies use
current_setting('app.current_user_id', true) to identify the current user.
The application sets this setting on each database session.

IMPORTANT: Policies use TO PUBLIC (not TO authenticated) because the
application connects to PostgreSQL as a single database user (dsir), not
as PostgreSQL's authenticated role. FORCE ROW LEVEL SECURITY is enabled
so even the table owner is subject to RLS policies.

Tables with RLS enabled (user-owned):
- learner_profiles, sessions, api_keys
- mastery_records, attempts, mistake_records
- revision_cards, review_events
- examinations, examination_questions, examination_results
- study_plans, plan_items, calendar_events
- ai_conversations, ai_messages
- resource_documents, lesson_progress
- audit_logs

Public tables (readable by all authenticated users):
- curriculum_nodes (SELECT for authenticated, INSERT/UPDATE/DELETE for service role only)
- questions (SELECT for authenticated for verified questions, write for service role only)

System tables (service role only):
- system_configs, users
"""

from typing import Sequence, Union

from alembic import op

# revision identifiers, used by Alembic.
revision: str = 'a1b2c3d4e5f6'
down_revision: Union[str, Sequence[str], None] = 'f6e517507f65_add_lesson_tables'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Helper: current_user_id() expression for RLS policies
CURRENT_USER_ID = "NULLIF(current_setting('app.current_user_id', true), '')::uuid"

# User-owned tables that need RLS isolation policies
USER_OWNED_TABLES = [
    'learner_profiles',
    'sessions',
    'api_keys',
    'mastery_records',
    'attempts',
    'mistake_records',
    'revision_cards',
    'review_events',
    'examinations',
    'examination_questions',
    'examination_results',
    'study_plans',
    'plan_items',
    'calendar_events',
    'ai_conversations',
    'ai_messages',
    'resource_documents',
    'lesson_progress',
    'audit_logs',
]

# Publicly readable tables (curriculum content)
PUBLIC_READ_TABLES = [
    'curriculum_nodes',
    'questions',
]

# Service-role-only tables
SERVICE_ONLY_TABLES = [
    'system_configs',
    'users',
]


def upgrade() -> None:
    # Enable RLS on user-owned tables
    for table in USER_OWNED_TABLES:
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;")
        # FORCE ensures even the table owner is subject to RLS policies
        op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY;")

    # Create RLS policies for user-owned tables using current_setting.
    # TO PUBLIC means the policies apply to all database roles, including
    # the application's dsir user. TO authenticated would not work because
    # the app does not connect as PostgreSQL's authenticated role.
    for table in USER_OWNED_TABLES:
        # Users can SELECT their own records
        op.execute(f"""
            CREATE POLICY {table}_user_select ON {table}
            FOR SELECT
            TO PUBLIC
            USING (
                {table}.learner_id IN (
                    SELECT lp.id FROM learner_profiles lp
                    WHERE lp.user_id = {CURRENT_USER_ID}
                )
                OR {table}.user_id = {CURRENT_USER_ID}
            );
        """)

        # Users can INSERT their own records (learner_id/user_id must match current user)
        if table == 'learner_profiles':
            op.execute(f"""
                CREATE POLICY {table}_user_insert ON {table}
                FOR INSERT
                TO PUBLIC
                WITH CHECK (user_id = {CURRENT_USER_ID});
            """)
        elif table == 'sessions':
            op.execute(f"""
                CREATE POLICY {table}_user_insert ON {table}
                FOR INSERT
                TO PUBLIC
                WITH CHECK (user_id = {CURRENT_USER_ID});
            """)
        elif table == 'api_keys':
            op.execute(f"""
                CREATE POLICY {table}_user_insert ON {table}
                FOR INSERT
                TO PUBLIC
                WITH CHECK (user_id = {CURRENT_USER_ID});
            """)
        elif table in ('mastery_records', 'attempts', 'mistake_records', 'revision_cards',
                       'review_events', 'examinations', 'examination_results',
                       'study_plans', 'plan_items', 'calendar_events',
                       'ai_conversations', 'ai_messages', 'resource_documents',
                       'lesson_progress', 'audit_logs'):
            op.execute(f"""
                CREATE POLICY {table}_user_insert ON {table}
                FOR INSERT
                TO PUBLIC
                WITH CHECK (
                    learner_id IN (
                        SELECT lp.id FROM learner_profiles lp
                        WHERE lp.user_id = {CURRENT_USER_ID}
                    )
                );
            """)
        elif table == 'examination_questions':
            # Access controlled through parent examination (learner ownership)
            op.execute(f"""
                CREATE POLICY {table}_user_select ON {table}
                FOR SELECT
                TO PUBLIC
                USING (
                    EXISTS (
                        SELECT 1 FROM examinations e
                        WHERE e.id = {table}.examination_id
                        AND e.learner_id IN (
                            SELECT lp.id FROM learner_profiles lp
                            WHERE lp.user_id = {CURRENT_USER_ID}
                        )
                    )
                );
            """)
            op.execute(f"""
                CREATE POLICY {table}_user_insert ON {table}
                FOR INSERT
                TO PUBLIC
                WITH CHECK (
                    EXISTS (
                        SELECT 1 FROM examinations e
                        WHERE e.id = {table}.examination_id
                        AND e.learner_id IN (
                            SELECT lp.id FROM learner_profiles lp
                            WHERE lp.user_id = {CURRENT_USER_ID}
                        )
                    )
                );
            """)

        # Users can UPDATE their own records (skip examination_questions - no learner_id directly)
        if table not in ('examination_questions',):
            op.execute(f"""
                CREATE POLICY {table}_user_update ON {table}
                FOR UPDATE
                TO PUBLIC
                USING (
                    {table}.learner_id IN (
                        SELECT lp.id FROM learner_profiles lp
                        WHERE lp.user_id = {CURRENT_USER_ID}
                    )
                    OR {table}.user_id = {CURRENT_USER_ID}
                );
            """)

        # Users can DELETE their own records
        if table not in ('examination_questions',):
            op.execute(f"""
                CREATE POLICY {table}_user_delete ON {table}
                FOR DELETE
                TO PUBLIC
                USING (
                    {table}.learner_id IN (
                        SELECT lp.id FROM learner_profiles lp
                        WHERE lp.user_id = {CURRENT_USER_ID}
                    )
                    OR {table}.user_id = {CURRENT_USER_ID}
                );
            """)

    # Enable RLS on public read tables
    for table in PUBLIC_READ_TABLES:
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;")
        op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY;")

    # Public read policy for curriculum_nodes (all authenticated users can read active nodes)
    op.execute("""
        CREATE POLICY curriculum_nodes_public_select ON curriculum_nodes
        FOR SELECT
        TO PUBLIC
        USING (is_active = true);
    """)

    # Public read policy for questions (only verified questions)
    op.execute("""
        CREATE POLICY questions_public_select ON questions
        FOR SELECT
        TO PUBLIC
        USING (is_verified = true);
    """)

    # Enable RLS on service-only tables
    for table in SERVICE_ONLY_TABLES:
        op.execute(f"ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;")
        op.execute(f"ALTER TABLE {table} FORCE ROW LEVEL SECURITY;")

    # Users can read their own user record (for auth lookups)
    op.execute(f"""
        CREATE POLICY users_own_select ON users
        FOR SELECT
        TO PUBLIC
        USING (id = {CURRENT_USER_ID});
    """)

    # Create service role that bypasses RLS for admin/migration operations
    op.execute("DO $$ BEGIN"
        " IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'dsir_service') THEN"
        "   CREATE ROLE dsir_service;"
        " END IF;"
    "END $$;")
    op.execute("ALTER ROLE dsir_service BYPASSRLS;")

    # Grant service role full access
    for table in USER_OWNED_TABLES + PUBLIC_READ_TABLES + SERVICE_ONLY_TABLES:
        op.execute(f"GRANT ALL ON {table} TO dsir_service;")

    # Grant the application user (dsir) access to all tables
    for table in USER_OWNED_TABLES + PUBLIC_READ_TABLES + SERVICE_ONLY_TABLES:
        op.execute(f"GRANT ALL ON {table} TO dsir;")

    # Grant read access to public tables for the application user
    for table in PUBLIC_READ_TABLES:
        op.execute(f"GRANT SELECT ON {table} TO dsir;")


def downgrade() -> None:
    # Drop all RLS policies
    for table in USER_OWNED_TABLES:
        op.execute(f"DROP POLICY IF EXISTS {table}_user_select ON {table};")
        op.execute(f"DROP POLICY IF EXISTS {table}_user_insert ON {table};")
        op.execute(f"DROP POLICY IF EXISTS {table}_user_update ON {table};")
        op.execute(f"DROP POLICY IF EXISTS {table}_user_delete ON {table};")

    op.execute("DROP POLICY IF EXISTS examination_questions_user_select ON examination_questions;")
    op.execute("DROP POLICY IF EXISTS examination_questions_user_insert ON examination_questions;")

    op.execute("DROP POLICY IF EXISTS curriculum_nodes_public_select ON curriculum_nodes;")
    op.execute("DROP POLICY IF EXISTS questions_public_select ON questions;")
    op.execute("DROP POLICY IF EXISTS users_own_select ON users;")

    # Disable RLS
    for table in USER_OWNED_TABLES + PUBLIC_READ_TABLES + SERVICE_ONLY_TABLES:
        op.execute(f"ALTER TABLE {table} DISABLE ROW LEVEL SECURITY;")
        op.execute(f"ALTER TABLE {table} NO FORCE ROW LEVEL SECURITY;")

    # Drop service role
    op.execute("DROP ROLE IF EXISTS dsir_service;")
