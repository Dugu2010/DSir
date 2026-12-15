from sqlalchemy import String, Text, ForeignKey, Index, ARRAY, Integer, Boolean, Enum, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid

from app.models.base import Base, TimestampMixin
from app.models.enums import (
    PlanItemType,
    PlanItemStatus,
    CalendarEventType,
    SubjectCode,
    RecurrenceFrequency,
)


class StudyPlan(Base, TimestampMixin):
    __tablename__ = "study_plans"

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
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    target_examination_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
    )
    start_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    end_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="ACTIVE", nullable=False)

    # Relationships
    learner: Mapped["LearnerProfile"] = relationship("LearnerProfile", back_populates="study_plans")
    items: Mapped[List["PlanItem"]] = relationship(
        "PlanItem", back_populates="plan", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_study_plan_learner_id", "learner_id"),
        Index("ix_study_plan_status", "status"),
    )

    def __repr__(self) -> str:
        return f"<StudyPlan(id={self.id}, title={self.title}, status={self.status})>"


class PlanItem(Base, TimestampMixin):
    __tablename__ = "plan_items"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    plan_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("study_plans.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    learner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("learner_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    type: Mapped[PlanItemType] = mapped_column(
        Enum(PlanItemType, native_enum=False, validate_strings=True),
        nullable=False,
    )
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    subject_code: Mapped[Optional[SubjectCode]] = mapped_column(
        Enum(SubjectCode, native_enum=False, validate_strings=True),
        nullable=True,
    )
    chapter_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("curriculum_nodes.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    topic_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
    )
    scheduled_date: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    scheduled_start_time: Mapped[Optional[str]] = mapped_column(String(5), nullable=True)
    estimated_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    actual_minutes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    status: Mapped[PlanItemStatus] = mapped_column(
        Enum(PlanItemStatus, native_enum=False, validate_strings=True),
        default=PlanItemStatus.PENDING,
        nullable=False,
        index=True,
    )
    priority: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    depends_on: Mapped[List[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
    )
    item_metadata: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    plan: Mapped["StudyPlan"] = relationship("StudyPlan", back_populates="items")
    learner: Mapped["LearnerProfile"] = relationship("LearnerProfile", back_populates="plan_items")
    curriculum_node: Mapped[Optional["CurriculumNode"]] = relationship("CurriculumNode", back_populates="plan_items")

    __table_args__ = (
        Index("ix_plan_item_plan_id", "plan_id"),
        Index("ix_plan_item_learner_id", "learner_id"),
        Index("ix_plan_item_scheduled_date", "scheduled_date"),
        Index("ix_plan_item_status", "status"),
        Index("ix_plan_item_chapter_id", "chapter_id"),
    )

    def __repr__(self) -> str:
        return f"<PlanItem(id={self.id}, title={self.title}, status={self.status})>"


class CalendarEvent(Base, TimestampMixin):
    __tablename__ = "calendar_events"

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
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    type: Mapped[CalendarEventType] = mapped_column(
        Enum(CalendarEventType, native_enum=False, validate_strings=True),
        nullable=False,
        index=True,
    )
    subject_code: Mapped[Optional[SubjectCode]] = mapped_column(
        Enum(SubjectCode, native_enum=False, validate_strings=True),
        nullable=True,
    )
    chapter_id: Mapped[Optional[uuid.UUID]] = mapped_column(
        UUID(as_uuid=True),
        nullable=True,
    )
    start_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    end_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    all_day: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    recurrence: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    color: Mapped[Optional[str]] = mapped_column(String(7), nullable=True)
    is_external: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    external_id: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    event_metadata: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)

    # Relationships
    learner: Mapped["LearnerProfile"] = relationship("LearnerProfile", back_populates="calendar_events")

    __table_args__ = (
        Index("ix_calendar_event_learner_id", "learner_id"),
        Index("ix_calendar_event_start_at", "start_at"),
        Index("ix_calendar_event_type", "type"),
        Index("ix_calendar_event_subject_code", "subject_code"),
    )

    def __repr__(self) -> str:
        return f"<CalendarEvent(id={self.id}, title={self.title}, type={self.type})>"