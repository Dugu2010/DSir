"""add questions.module_id and questions.lesson_id

Revision ID: 0016_question_chapter_links
Revises: 0015_exam_date_answer_mode
Create Date: 2026-12-30 00:00:00.000000

A question can point at the chapter (module + lesson) it came from. Copied
mock-exam questions keep that link so the result screen can offer a way back
to the chapter. Existing rows keep NULL and fall back to their quiz's chapter.
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = "0016_question_chapter_links"
down_revision: Union[str, None] = "0015_exam_date_answer_mode"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "questions",
        sa.Column(
            "module_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("modules.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    op.add_column(
        "questions",
        sa.Column(
            "lesson_id",
            postgresql.UUID(as_uuid=True),
            sa.ForeignKey("lessons.id", ondelete="SET NULL"),
            nullable=True,
        ),
    )
    op.create_index("ix_questions_module_id", "questions", ["module_id"])
    op.create_index("ix_questions_lesson_id", "questions", ["lesson_id"])


def downgrade() -> None:
    op.drop_index("ix_questions_lesson_id", table_name="questions")
    op.drop_index("ix_questions_module_id", table_name="questions")
    op.drop_column("questions", "lesson_id")
    op.drop_column("questions", "module_id")
