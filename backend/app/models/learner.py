from sqlalchemy import String, Boolean, DateTime, Text, ForeignKey, Index, ARRAY, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid

from app.models.base import Base, TimestampMixin
from app.models.enums import EducationBoard, SubjectCode


class LearnerProfile(Base, TimestampMixin):
    __tablename__ = "learner_profiles"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False)
    avatar_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    board: Mapped[EducationBoard] = mapped_column(
        Enum(EducationBoard, native_enum=False, validate_strings=True),
        nullable=False,
        default=EducationBoard.CBSE,
    )
    current_class: Mapped[int] = mapped_column(default=11, nullable=False)
    academic_session: Mapped[str] = mapped_column(String(20), nullable=False)
    stream: Mapped[str] = mapped_column(String(50), default="COMMERCE", nullable=False)
    subjects: Mapped[List[SubjectCode]] = mapped_column(
        ARRAY(Enum(SubjectCode, native_enum=False, validate_strings=True)),
        default=list,
        nullable=False,
    )
    target_examinations: Mapped[List[Dict[str, Any]]] = mapped_column(
        JSONB,
        default=list,
        nullable=False,
    )
    preferences: Mapped[Dict[str, Any]] = mapped_column(
        JSONB,
        default=dict,
        nullable=False,
    )
    onboarding_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    onboarding_completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="learner_profile")
    mastery_records: Mapped[List["MasteryRecord"]] = relationship(
        "MasteryRecord", back_populates="learner", cascade="all, delete-orphan"
    )
    attempts: Mapped[List["Attempt"]] = relationship(
        "Attempt", back_populates="learner", cascade="all, delete-orphan"
    )
    mistake_records: Mapped[List["MistakeRecord"]] = relationship(
        "MistakeRecord", back_populates="learner", cascade="all, delete-orphan"
    )
    revision_cards: Mapped[List["RevisionCard"]] = relationship(
        "RevisionCard", back_populates="learner", cascade="all, delete-orphan"
    )
    review_events: Mapped[List["ReviewEvent"]] = relationship(
        "ReviewEvent", back_populates="learner", cascade="all, delete-orphan"
    )
    examinations: Mapped[List["Examination"]] = relationship(
        "Examination", back_populates="learner", cascade="all, delete-orphan"
    )
    examination_results: Mapped[List["ExaminationResult"]] = relationship(
        "ExaminationResult", back_populates="learner", cascade="all, delete-orphan"
    )
    study_plans: Mapped[List["StudyPlan"]] = relationship(
        "StudyPlan", back_populates="learner", cascade="all, delete-orphan"
    )
    plan_items: Mapped[List["PlanItem"]] = relationship(
        "PlanItem", back_populates="learner", cascade="all, delete-orphan"
    )
    calendar_events: Mapped[List["CalendarEvent"]] = relationship(
        "CalendarEvent", back_populates="learner", cascade="all, delete-orphan"
    )
    ai_conversations: Mapped[List["AIConversation"]] = relationship(
        "AIConversation", back_populates="learner", cascade="all, delete-orphan"
    )
    ai_messages: Mapped[List["AIMessage"]] = relationship(
        "AIMessage", back_populates="learner", cascade="all, delete-orphan"
    )
    resource_documents: Mapped[List["ResourceDocument"]] = relationship(
        "ResourceDocument", back_populates="learner", cascade="all, delete-orphan"
    )
    lesson_progress: Mapped[List["LessonProgress"]] = relationship(
        "LessonProgress", back_populates="learner", cascade="all, delete-orphan"
    )

    def __repr__(self) -> str:
        return f"<LearnerProfile(id={self.id}, user_id={self.user_id}, name={self.name})>"