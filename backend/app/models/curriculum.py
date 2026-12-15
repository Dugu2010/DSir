from sqlalchemy import String, Text, ForeignKey, Index, ARRAY, Float, Integer, Boolean, UniqueConstraint, Enum, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid

from app.models.base import Base, TimestampMixin
from app.models.enums import EducationBoard, SubjectCode, CurriculumNodeType, MasteryLevel


class CurriculumNode(Base, TimestampMixin):
    __tablename__ = "curriculum_nodes"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    type: Mapped[CurriculumNodeType] = mapped_column(
        Enum(CurriculumNodeType, native_enum=False, validate_strings=True),
        nullable=False,
    )
    code: Mapped[str] = mapped_column(String(100), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    parent_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("curriculum_nodes.id", ondelete="CASCADE"),
        nullable=True,
        index=True,
    )
    order: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    estimated_hours: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    prerequisites: Mapped[List[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
    )
    learning_objectives: Mapped[List[str]] = mapped_column(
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
    is_optional: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    board: Mapped[EducationBoard] = mapped_column(
        Enum(EducationBoard, native_enum=False, validate_strings=True),
        nullable=False,
    )
    class_level: Mapped[int] = mapped_column(Integer, nullable=False)
    subject_code: Mapped[SubjectCode] = mapped_column(
        Enum(SubjectCode, native_enum=False, validate_strings=True),
        nullable=False,
    )
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    parent: Mapped[Optional["CurriculumNode"]] = relationship(
        "CurriculumNode",
        back_populates="children",
        remote_side="CurriculumNode.id",
    )
    children: Mapped[List["CurriculumNode"]] = relationship(
        "CurriculumNode",
        back_populates="parent",
        cascade="all, delete-orphan",
    )
    mastery_records: Mapped[List["MasteryRecord"]] = relationship(
        "MasteryRecord", back_populates="node", cascade="all, delete-orphan"
    )
    questions: Mapped[List["Question"]] = relationship(
        "Question",
        back_populates="chapter",
        cascade="all, delete-orphan",
        foreign_keys="Question.chapter_id",
    )
    question_topics: Mapped[List["Question"]] = relationship(
        "Question",
        back_populates="topic",
        cascade="all, delete-orphan",
        foreign_keys="Question.topic_id",
    )
    plan_items: Mapped[List["PlanItem"]] = relationship(
        "PlanItem", back_populates="curriculum_node", cascade="all, delete-orphan"
    )
    lessons: Mapped[List["Lesson"]] = relationship(
        "Lesson",
        back_populates="chapter",
        cascade="all, delete-orphan",
        foreign_keys="Lesson.chapter_id",
    )
    lesson_topics: Mapped[List["Lesson"]] = relationship(
        "Lesson",
        back_populates="topic",
        cascade="all, delete-orphan",
        foreign_keys="Lesson.topic_id",
    )

    __table_args__ = (
        UniqueConstraint("code", "board", "class_level", "subject_code", "version", name="uq_curriculum_node_code_board_class_subject_version"),
        Index("ix_curriculum_node_parent_id", "parent_id"),
        Index("ix_curriculum_node_subject_code", "subject_code"),
        Index("ix_curriculum_node_board_class", "board", "class_level"),
    )

    def __repr__(self) -> str:
        return f"<CurriculumNode(id={self.id}, code={self.code}, name={self.name}, type={self.type})>"


class MasteryRecord(Base, TimestampMixin):
    __tablename__ = "mastery_records"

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
    node_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("curriculum_nodes.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    node_type: Mapped[CurriculumNodeType] = mapped_column(
        Enum(CurriculumNodeType, native_enum=False, validate_strings=True),
        nullable=False,
    )
    level: Mapped[MasteryLevel] = mapped_column(
        Enum(MasteryLevel, native_enum=False, validate_strings=True),
        default=MasteryLevel.NOT_STARTED,
        nullable=False,
        index=True,
    )
    score: Mapped[float] = mapped_column(default=0.0, nullable=False)
    evidence_count: Mapped[int] = mapped_column(default=0, nullable=False)
    last_assessed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)
    next_review_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True, index=True)
    streak: Mapped[int] = mapped_column(default=0, nullable=False)

    # Relationships
    learner: Mapped["LearnerProfile"] = relationship("LearnerProfile", back_populates="mastery_records")
    node: Mapped["CurriculumNode"] = relationship("CurriculumNode", back_populates="mastery_records")

    __table_args__ = (
        UniqueConstraint("learner_id", "node_id", name="uq_mastery_learner_node"),
        Index("ix_mastery_learner_id", "learner_id"),
        Index("ix_mastery_node_id", "node_id"),
        Index("ix_mastery_level", "level"),
    )

    def __repr__(self) -> str:
        return f"<MasteryRecord(learner_id={self.learner_id}, node_id={self.node_id}, level={self.level})>"