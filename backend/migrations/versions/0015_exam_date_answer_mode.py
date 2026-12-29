"""add users.exam_date and ai_messages.mode

Revision ID: 0015_exam_date_answer_mode
Revises: 0014_revision_sheets
Create Date: 2026-12-30 00:00:00.000000

``users.exam_date`` stores the student's first exam date; NULL means the
default of 14 February 2027. ``ai_messages.mode`` records where an assistant
answer came from: ``local`` (built from the course notes, no network call) or
``ai`` (an AI provider). Existing messages keep NULL.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa

revision: str = "0015_exam_date_answer_mode"
down_revision: Union[str, None] = "0014_revision_sheets"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("users", sa.Column("exam_date", sa.Date(), nullable=True))
    op.add_column("ai_messages", sa.Column("mode", sa.String(length=20), nullable=True))


def downgrade() -> None:
    op.drop_column("ai_messages", "mode")
    op.drop_column("users", "exam_date")
