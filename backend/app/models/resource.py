from sqlalchemy import String, Text, ForeignKey, Index, ARRAY, Integer, Boolean, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB
from datetime import datetime
from typing import Optional, List, Dict, Any
import uuid

from app.models.base import Base, TimestampMixin
from app.models.enums import ResourceDocumentStatus, SourceDocumentType


class ResourceDocument(Base, TimestampMixin):
    __tablename__ = "resource_documents"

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
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_size: Mapped[int] = mapped_column(Integer, nullable=False)
    mime_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_url: Mapped[str] = mapped_column(String(500), nullable=False)
    thumbnail_url: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    status: Mapped[ResourceDocumentStatus] = mapped_column(
        Enum(ResourceDocumentStatus, native_enum=False, validate_strings=True),
        default=ResourceDocumentStatus.UPLOADING,
        nullable=False,
        index=True,
    )
    extracted_text: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    structure: Mapped[Optional[Dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    curriculum_mapping: Mapped[List[Dict[str, Any]]] = mapped_column(
        JSONB,
        default=list,
        nullable=False,
    )
    generated_content_ids: Mapped[List[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
    )
    source_type: Mapped[SourceDocumentType] = mapped_column(
        Enum(SourceDocumentType, native_enum=False, validate_strings=True),
        nullable=False,
    )
    tags: Mapped[List[str]] = mapped_column(
        ARRAY(String),
        default=list,
        nullable=False,
    )

    # Relationships
    learner: Mapped["LearnerProfile"] = relationship("LearnerProfile", back_populates="resource_documents")

    __table_args__ = (
        Index("ix_resource_document_learner_id", "learner_id"),
        Index("ix_resource_document_status", "status"),
        Index("ix_resource_document_source_type", "source_type"),
    )

    def __repr__(self) -> str:
        return f"<ResourceDocument(id={self.id}, title={self.title}, status={self.status})>"