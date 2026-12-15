from sqlalchemy import String, Text, ForeignKey, Index, ARRAY, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
from typing import Optional, Dict, Any, List
import uuid

from app.models.base import Base, TimestampMixin
from app.models.enums import AITutorMode


class AIConversation(Base, TimestampMixin):
    __tablename__ = "ai_conversations"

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
    mode: Mapped[AITutorMode] = mapped_column(
        Enum(AITutorMode, native_enum=False, validate_strings=True),
        nullable=False,
        index=True,
    )
    context: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)

    # Relationships
    learner: Mapped["LearnerProfile"] = relationship("LearnerProfile", back_populates="ai_conversations")
    messages: Mapped[List["AIMessage"]] = relationship(
        "AIMessage", back_populates="conversation", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_ai_conversation_learner_id", "learner_id"),
        Index("ix_ai_conversation_mode", "mode"),
    )

    def __repr__(self) -> str:
        return f"<AIConversation(id={self.id}, title={self.title}, mode={self.mode})>"


class AIMessage(Base, TimestampMixin):
    __tablename__ = "ai_messages"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )
    conversation_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("ai_conversations.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    learner_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("learner_profiles.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role: Mapped[str] = mapped_column(String(20), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    content_html: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    mode: Mapped[Optional[AITutorMode]] = mapped_column(
        Enum(AITutorMode, native_enum=False, validate_strings=True),
        nullable=True,
    )
    message_metadata: Mapped[Dict[str, Any]] = mapped_column(JSONB, default=dict, nullable=False)

    # Relationships
    conversation: Mapped["AIConversation"] = relationship("AIConversation", back_populates="messages")
    learner: Mapped["LearnerProfile"] = relationship("LearnerProfile", back_populates="ai_messages")

    __table_args__ = (
        Index("ix_ai_message_conversation_id", "conversation_id"),
        Index("ix_ai_message_learner_id", "learner_id"),
        Index("ix_ai_message_created_at", "created_at"),
    )

    def __repr__(self) -> str:
        return f"<AIMessage(id={self.id}, conversation_id={self.conversation_id}, role={self.role})>"