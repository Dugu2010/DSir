"""add short_answer exercise type for language subjects

Revision ID: 0013_short_answer_exercises
Revises: 0012_classroom
Create Date: 2026-12-27 00:00:00.000000

English Core and other language subjects are graded from a typed answer against
expected key terms stored in ``exercises.answer_spec``. They need their own
exercise type so the practice hub can filter and label them without inspecting
the language field.
"""
from typing import Sequence, Union

from alembic import op

revision: str = "0013_short_answer_exercises"
down_revision: Union[str, None] = "0012_classroom"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Adding an enum value cannot run inside the migration transaction, so
    # Alembic's autocommit block is required (same pattern as 0010).
    with op.get_context().autocommit_block():
        op.execute("ALTER TYPE exercise_type ADD VALUE IF NOT EXISTS 'short_answer'")


def downgrade() -> None:
    # PostgreSQL cannot remove a value from an enum type. Existing rows keep
    # their type; no schema change is needed to roll back application code.
    pass
