from sqlalchemy import String, Text, ForeignKey, Index, ARRAY, Integer, Boolean, Enum, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid

from app.models.base import Base, TimestampMixin
from app.models.enums import (
    ExaminationType,
    ExaminationStatus,
    SubjectCode,
    DifficultyLevel,
)


class Examination(Base, TimestampMixin):
    __tablename__ = "examinations"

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
    type: Mapped[ExaminationType] = mapped_column(
        Enum(ExaminationType, native_enum=False, validate_strings=True),
        nullable=False,
        index=True,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    subject_codes: Mapped[List[SubjectCode]] = mapped_column(
        ARRAY(Enum(SubjectCode, native_enum=False, validate_strings=True)),
        default=list,
        nullable=False,
    )
    chapter_ids: Mapped[List[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
    )
    topic_ids: Mapped[List[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
    )
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    max_marks: Mapped[int] = mapped_column(Integer, nullable=False)
    question_distribution: Mapped[List[Dict[str, Any]]] = mapped_column(
        JSONB,
        default=list,
        nullable=False,
    )
    difficulty_distribution: Mapped[List[Dict[str, Any]]] = mapped_column(
        JSONB,
        default=list,
        nullable=False,
    )
    status: Mapped[ExaminationStatus] = mapped_column(
        Enum(ExaminationStatus, native_enum=False, validate_strings=True),
        default=ExaminationStatus.DRAFT,
        nullable=False,
        index=True,
    )
    scheduled_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    time_remaining_seconds: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    current_question_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    questions: Mapped[List[Dict[str, Any]]] = mapped_column(JSONB, default=list, nullable=False)
    settings: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)

    # Relationships
    learner: Mapped["LearnerProfile"] = relationship("LearnerProfile", back_populates="examinations")
    results: Mapped[List["ExaminationResult"]] = relationship(
        "ExaminationResult", back_populates="examination", cascade="all, delete-orphan"
    )
    examination_questions: Mapped[List["ExaminationQuestion"]] = relationship(
        "ExaminationQuestion", back_populates="examination", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_examination_learner_id", "learner_id"),
        Index("ix_examination_status", "status"),
        Index("ix_examination_scheduled_at", "scheduled_at"),
        Index("ix_examination_type", "type"),
    )

    def __repr__(self) -> str:
        return f"<Examination(id={self.id}, title={self.title}, status={self.status})>"


class ExaminationQuestion(Base, TimestampMixin):
    __tablename__ = "examination_questions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    examination_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("examinations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_version: Mapped[int] = mapped_column(Integer, nullable=False)
    order: Mapped[int] = mapped_column(Integer, nullable=False)
    marks: Mapped[int] = mapped_column(Integer, nullable=False)
    is_answered: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_marked_for_review: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    response: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    time_spent_seconds: Mapped[int] = mapped_column(Integer, default=0, nullable=False)

    # Relationships
    examination: Mapped["Examination"] = relationship("Examination", back_populates="examination_questions")
    question: Mapped["Question"] = relationship("Question", back_populates="examination_questions")

    __table_args__ = (
        Index("ix_examination_question_examination_id", "examination_id"),
        Index("ix_examination_question_question_id", "question_id"),
    )

    def __repr__(self) -> str:
        return f"<ExaminationQuestion(examination_id={self.examination_id}, question_id={self.question_id})>"


class ExaminationResult(Base, TimestampMixin):
    __tablename__ = "examination_results"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    examination_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("examinations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    learner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("learner_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    score: Mapped[float] = mapped_column(nullable=False)
    max_score: Mapped[int] = mapped_column(Integer, nullable=False)
    percentage: Mapped[float] = mapped_column(nullable=False)
    subject_scores: Mapped[List[Dict[str, Any]]] = mapped_column(JSONB, default=list, nullable=False)
    chapter_scores: Mapped[List[Dict[str, Any]]] = mapped_column(JSONB, default=list, nullable=False)
    topic_scores: Mapped[List[Dict[str, Any]]] = mapped_column(JSONB, default=list, nullable=False)
    time_taken_seconds: Mapped[int] = mapped_column(Integer, nullable=False)
    questions_attempted: Mapped[int] = mapped_column(Integer, nullable=False)
    questions_correct: Mapped[int] = mapped_column(Integer, nullable=False)
    questions_incorrect: Mapped[int] = mapped_column(Integer, nullable=False)
    questions_unattempted: Mapped[int] = mapped_column(Integer, nullable=False)
    marked_for_review: Mapped[int] = mapped_column(Integer, nullable=False)
    difficulty_breakdown: Mapped[List[Dict[str, Any]]] = mapped_column(JSONB, default=list, nullable=False)
    mistake_records: Mapped[List[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
    )
    strengths: Mapped[List[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
    )
    weaknesses: Mapped[List[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
    )
    recommendations: Mapped[List[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
    )
    completed_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(),
        nullable=False,
        index=True,
    )

    # Relationships
    examination: Mapped["Examination"] = relationship("Examination", back_populates="results")
    learner: Mapped["LearnerProfile"] = relationship("LearnerProfile", back_populates="examination_results")

    __table_args__ = (
        Index("ix_examination_result_examination_id", "examination_id"),
        Index("ix_examination_result_learner_id", "learner_id"),
        Index("ix_examination_result_completed_at", "completed_at"),
    )

    def __repr__(self) -> str:
        return f"<ExaminationResult(id={self.id}, examination_id={self.examination_id}, score={self.score})>"