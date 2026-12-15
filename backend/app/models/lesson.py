import uuid
from datetime import datetime
from typing import Optional, List, Dict, Any

from sqlalchemy import String, Text, ForeignKey, Index, Integer, Boolean, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB

from app.models.base import Base, TimestampMixin
from app.models.enums import LessonBlockType, LessonDifficulty


class Lesson(Base, TimestampMixin):
    __tablename__ = "lessons"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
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
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    learning_objectives: Mapped[List[str]] = mapped_column(
        JSONB,
        default=list,
        nullable=False,
    )
    prerequisites: Mapped[List[str]] = mapped_column(
        JSONB,
        default=list,
        nullable=False,
    )
    estimated_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    difficulty: Mapped[LessonDifficulty] = mapped_column(
        Enum(LessonDifficulty, native_enum=False, validate_strings=True),
        nullable=False,
    )
    is_published: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)

    # Relationships
    chapter: Mapped["CurriculumNode"] = relationship(
        "CurriculumNode",
        back_populates="lessons",
        foreign_keys="Lesson.chapter_id",
    )
    topic: Mapped[Optional["CurriculumNode"]] = relationship(
        "CurriculumNode",
        back_populates="lesson_topics",
        foreign_keys="Lesson.topic_id",
    )
    blocks: Mapped[List["LessonBlock"]] = relationship(
        "LessonBlock", back_populates="lesson", cascade="all, delete-orphan", order_by="LessonBlock.order"
    )
    progress_records: Mapped[List["LessonProgress"]] = relationship(
        "LessonProgress", back_populates="lesson", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_lesson_chapter_id", "chapter_id"),
        Index("ix_lesson_topic_id", "topic_id"),
        Index("ix_lesson_published", "is_published"),
    )

    def __repr__(self) -> str:
        return f"<Lesson(id={self.id}, title={self.title}, chapter_id={self.chapter_id})>"


class LessonBlock(Base, TimestampMixin):
    __tablename__ = "lesson_blocks"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    lesson_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("lessons.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    type: Mapped[LessonBlockType] = mapped_column(
        Enum(LessonBlockType, native_enum=False, validate_strings=True),
        nullable=False,
    )
    title: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    content_html: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    block_metadata: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)

    # Relationships
    lesson: Mapped["Lesson"] = relationship("Lesson", back_populates="blocks")

    __table_args__ = (
        Index("ix_lesson_block_lesson_id", "lesson_id"),
        Index("ix_lesson_block_order", "lesson_id", "order"),
    )

    def __repr__(self) -> str:
        return f"<LessonBlock(id={self.id}, lesson_id={self.lesson_id}, type={self.type})>"


class LessonProgress(Base, TimestampMixin):
    __tablename__ = "lesson_progress"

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
    lesson_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("lessons.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    current_block_index: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    completed_blocks: Mapped[List[str]] = mapped_column(
        JSONB,
        default=list,
        nullable=False,
    )
    time_spent_seconds: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)

    # Relationships
    learner: Mapped["LearnerProfile"] = relationship("LearnerProfile", back_populates="lesson_progress")
    lesson: Mapped["Lesson"] = relationship("Lesson", back_populates="progress_records")

    __table_args__ = (
        Index("ix_lesson_progress_learner_id", "learner_id"),
        Index("ix_lesson_progress_lesson_id", "lesson_id"),
        Index("ix_lesson_progress_learner_lesson", "learner_id", "lesson_id", unique=True),
    )

    def __repr__(self) -> str:
        return f"<LessonProgress(learner_id={self.learner_id}, lesson_id={self.lesson_id}, completed={self.is_completed})>"