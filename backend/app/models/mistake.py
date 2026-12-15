from sqlalchemy import String, Text, ForeignKey, Index, ARRAY, Float, Integer, Boolean, Enum, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid

from app.models.base import Base, TimestampMixin
from app.models.enums import MistakeCategory


class MistakeRecord(Base, TimestampMixin):
    __tablename__ = "mistake_records"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    learner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("learner_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    attempt_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("attempts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True,
    )
    question_version: Mapped[int] = mapped_column(Integer, nullable=False)
    category: Mapped[MistakeCategory] = mapped_column(
        Enum(MistakeCategory, native_enum=False, validate_strings=True),
        nullable=False,
        index=True,
    )
    category_confidence: Mapped[float] = mapped_column(default=0.0, nullable=False)
    category_source: Mapped[str] = mapped_column(String(50), nullable=False)
    learner_category: Mapped[Optional[MistakeCategory]] = mapped_column(
        Enum(MistakeCategory, native_enum=False, validate_strings=True),
        nullable=True,
    )
    original_question: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    learner_response: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    correct_response: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    explanation: Mapped[str] = mapped_column(Text, nullable=False)
    explanation_html: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    topic_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True,
    )
    subtopic_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
    )
    repeated_count: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    previous_attempt_ids: Mapped[List[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
    )
    next_review_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    is_resolved: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    resolved_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    resolution_note: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    learner: Mapped["LearnerProfile"] = relationship("LearnerProfile", back_populates="mistake_records")
    attempt: Mapped["Attempt"] = relationship("Attempt", back_populates="mistake_records")

    __table_args__ = (
        Index("ix_mistake_learner_id", "learner_id"),
        Index("ix_mistake_question_id", "question_id"),
        Index("ix_mistake_topic_id", "topic_id"),
        Index("ix_mistake_category", "category"),
        Index("ix_mistake_is_resolved", "is_resolved"),
        Index("ix_mistake_next_review_at", "next_review_at"),
    )

    def __repr__(self) -> str:
        return f"<MistakeRecord(id={self.id}, learner_id={self.learner_id}, category={self.category})>"