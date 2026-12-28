"""add revision_sheets table for the Revision area

Revision ID: 0014_revision_sheets
Revises: 0013_short_answer_exercises
Create Date: 2026-12-28 00:00:00.000000

One exam-focused revision sheet per course module, shared by every learner
(no per-user state). ``sections`` holds the sheet body as JSON:
``[{"heading": str, "items": [{"kind": "point" | "formula", "text": str}]}]``.
Rows are written by ``python -m app.seed_revision_sheets``.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0014_revision_sheets"
down_revision: Union[str, None] = "0013_short_answer_exercises"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "revision_sheets",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True, nullable=False),
        sa.Column("course_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("courses.id", ondelete="CASCADE"), nullable=False),
        sa.Column("module_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("modules.id", ondelete="CASCADE"), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False, server_default=""),
        sa.Column("sections", sa.JSON(), nullable=False, server_default="[]"),
        sa.Column("item_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("tags", postgresql.ARRAY(sa.Text()), nullable=False, server_default="{}"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
    )
    op.create_index("ix_revision_sheets_course_id", "revision_sheets", ["course_id"])
    op.create_index("ix_revision_sheets_module_id", "revision_sheets", ["module_id"], unique=True)
    op.create_index("ix_revision_sheets_tags", "revision_sheets", ["tags"], postgresql_using="gin")


def downgrade() -> None:
    op.drop_index("ix_revision_sheets_tags", table_name="revision_sheets")
    op.drop_index("ix_revision_sheets_module_id", table_name="revision_sheets")
    op.drop_index("ix_revision_sheets_course_id", table_name="revision_sheets")
    op.drop_table("revision_sheets")
