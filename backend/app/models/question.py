from sqlalchemy import String, Text, ForeignKey, Index, ARRAY, Integer, Boolean, Enum, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid

from app.models.base import Base, TimestampMixin
from app.models.enums import SubjectCode, QuestionType, DifficultyLevel, AttemptStatus


class Question(Base, TimestampMixin):
    __tablename__ = "questions"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    type: Mapped[QuestionType] = mapped_column(
        Enum(QuestionType, native_enum=False, validate_strings=True),
        nullable=False,
        index=True,
    )
    subject_code: Mapped[SubjectCode] = mapped_column(
        Enum(SubjectCode, native_enum=False, validate_strings=True),
        nullable=False,
        index=True,
    )
    chapter_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("curriculum_nodes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    topic_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("curriculum_nodes.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    skill_ids: Mapped[List[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
    )
    difficulty: Mapped[DifficultyLevel] = mapped_column(
        Enum(DifficultyLevel, native_enum=False, validate_strings=True),
        nullable=False,
        index=True,
    )
    marks: Mapped[int] = mapped_column(Integer, nullable=False)
    estimated_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    stem: Mapped[str] = mapped_column(Text, nullable=False)
    stem_html: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    options: Mapped[List[Dict[str, Any]]] = mapped_column(
        JSONB,
        default=list,
        nullable=False,
    )
    correct_answer: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    answer_specification: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    rubric: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    explanation: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    explanation_html: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    hints: Mapped[List[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
    )
    tags: Mapped[List[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
    )
    source_ref: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)

    # Relationships
    chapter: Mapped["CurriculumNode"] = relationship(
        "CurriculumNode",
        back_populates="questions",
        foreign_keys=[chapter_id],
    )
    topic: Mapped[Optional["CurriculumNode"]] = relationship(
        "CurriculumNode",
        back_populates="question_topics",
        foreign_keys=[topic_id],
    )
    attempts: Mapped[List["Attempt"]] = relationship(
        "Attempt", back_populates="question", cascade="all, delete-orphan"
    )
    examination_questions: Mapped[List["ExaminationQuestion"]] = relationship(
        "ExaminationQuestion", back_populates="question", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_question_subject_code", "subject_code"),
        Index("ix_question_chapter_id", "chapter_id"),
        Index("ix_question_topic_id", "topic_id"),
        Index("ix_question_difficulty", "difficulty"),
        Index("ix_question_type", "type"),
        Index("ix_question_is_verified", "is_verified"),
    )

    def __repr__(self) -> str:
        return f"<Question(id={self.id}, type={self.type}, subject={self.subject_code})>"


class Attempt(Base, TimestampMixin):
    __tablename__ = "attempts"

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
    question_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("questions.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    question_version: Mapped[int] = mapped_column(Integer, nullable=False)
    status: Mapped[AttemptStatus] = mapped_column(
        Enum(AttemptStatus, native_enum=False, validate_strings=True),
        default=AttemptStatus.IN_PROGRESS,
        nullable=False,
        index=True,
    )
    response: Mapped[Dict[str, Any]] = mapped_column(JSONB, nullable=False)
    score: Mapped[Optional[float]] = mapped_column(nullable=True)
    max_score: Mapped[int] = mapped_column(Integer, nullable=False)
    evaluation: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    time_spent_seconds: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    started_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(),
        nullable=False,
    )
    submitted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    evaluated_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    hints_used: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    attempt_number: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # Relationships
    learner: Mapped["LearnerProfile"] = relationship("LearnerProfile", back_populates="attempts")
    question: Mapped["Question"] = relationship("Question", back_populates="attempts")
    mistake_records: Mapped[List["MistakeRecord"]] = relationship(
        "MistakeRecord", back_populates="attempt", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_attempt_learner_id", "learner_id"),
        Index("ix_attempt_question_id", "question_id"),
        Index("ix_attempt_status", "status"),
        Index("ix_attempt_submitted_at", "submitted_at"),
    )

    def __repr__(self) -> str:
        return f"<Attempt(id={self.id}, learner_id={self.learner_id}, question_id={self.question_id})>"