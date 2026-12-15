from sqlalchemy import String, Text, ForeignKey, Index, Integer, Enum, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
from typing import Optional, Dict, Any, List
import uuid

from app.models.base import Base, TimestampMixin
from app.models.enums import RevisionCardType, DifficultyLevel


class RevisionCard(Base, TimestampMixin):
    __tablename__ = "revision_cards"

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
    question_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
        index=True,
    )
    topic_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        nullable=False,
        index=True,
    )
    type: Mapped[RevisionCardType] = mapped_column(
        Enum(RevisionCardType, native_enum=False, validate_strings=True),
        nullable=False,
    )
    front: Mapped[str] = mapped_column(Text, nullable=False)
    front_html: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    back: Mapped[str] = mapped_column(Text, nullable=False)
    back_html: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    difficulty: Mapped[DifficultyLevel] = mapped_column(
        Enum(DifficultyLevel, native_enum=False, validate_strings=True),
        nullable=False,
    )
    fsrs_state: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)

    # Relationships
    learner: Mapped["LearnerProfile"] = relationship("LearnerProfile", back_populates="revision_cards")
    review_events: Mapped[List["ReviewEvent"]] = relationship(
        "ReviewEvent", back_populates="card", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_revision_card_learner_id", "learner_id"),
        Index("ix_revision_card_topic_id", "topic_id"),
        Index("ix_revision_card_question_id", "question_id"),
    )

    def __repr__(self) -> str:
        return f"<RevisionCard(id={self.id}, learner_id={self.learner_id}, type={self.type})>"


class ReviewEvent(Base, TimestampMixin):
    __tablename__ = "review_events"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    card_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("revision_cards.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    learner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("learner_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    rating: Mapped[int] = mapped_column(Integer, nullable=False)
    reviewed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(),
        nullable=False,
        index=True,
    )
    time_taken_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
    previous_state: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    new_state: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)

    # Relationships
    card: Mapped["RevisionCard"] = relationship("RevisionCard", back_populates="review_events")
    learner: Mapped["LearnerProfile"] = relationship("LearnerProfile", back_populates="review_events")

    __table_args__ = (
        Index("ix_review_event_card_id", "card_id"),
        Index("ix_review_event_learner_id", "learner_id"),
        Index("ix_review_event_reviewed_at", "reviewed_at"),
    )

    def __repr__(self) -> str:
        return f"<ReviewEvent(id={self.id}, card_id={self.card_id}, rating={self.rating})>"