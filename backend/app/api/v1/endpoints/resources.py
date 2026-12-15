from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
import os
import uuid
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.resource import ResourceDocument
from app.models.learner import LearnerProfile
from app.core.config import settings

router = APIRouter()


class ResourceDocumentResponse(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    file_name: str
    file_size: int
    mime_type: str
    file_url: str
    thumbnail_url: Optional[str] = None
    status: str
    source_type: str
    tags: list[str] = []
    created_at: datetime


@router.post("/upload", response_model=ResourceDocumentResponse)
async def upload_resource(
    file: UploadFile = File(...),
    title: str = Form(...),
    description: Optional[str] = Form(None),
    tags: str = Form(""),
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

    file_ext = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = os.path.join(settings.UPLOAD_DIR, unique_filename)

    content = await file.read()
    if len(content) > settings.MAX_FILE_SIZE:
        raise HTTPException(status_code=400, detail="File too large")

    # Validate MIME type
    mime_type = file.content_type or "application/octet-stream"
    if mime_type not in settings.ALLOWED_FILE_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"File type not allowed. Allowed types: {', '.join(settings.ALLOWED_FILE_TYPES)}"
        )

    # Validate file extension matches MIME type
    file_ext = os.path.splitext(file.filename)[1].lower()
    expected_extensions = {
        "application/pdf": [".pdf"],
        "image/png": [".png"],
        "image/jpeg": [".jpg", ".jpeg"],
        "image/gif": [".gif"],
        "application/msword": [".doc"],
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document": [".docx"],
        "application/vnd.openxmlformats-officedocument.presentationml.presentation": [".pptx"],
        "text/plain": [".txt"],
        "text/markdown": [".md"],
    }
    if mime_type in expected_extensions:
        if file_ext not in expected_extensions[mime_type]:
            raise HTTPException(
                status_code=400,
                detail=f"File extension {file_ext} does not match MIME type {mime_type}"
            )

    with open(file_path, "wb") as f:
        f.write(content)

    mime_type = file.content_type or "application/octet-stream"
    source_type = "PDF"
    if mime_type.startswith("image/"):
        source_type = "IMAGE"
    elif mime_type in ["application/vnd.openxmlformats-officedocument.wordprocessingml.document"]:
        source_type = "DOCX"
    elif mime_type in ["application/vnd.openxmlformats-officedocument.presentationml.presentation"]:
        source_type = "PPTX"
    elif mime_type == "text/plain":
        source_type = "TXT"

    doc = ResourceDocument(
        learner_id=learner.id,
        title=title,
        description=description,
        file_name=file.filename,
        file_size=len(content),
        mime_type=mime_type,
        file_url=f"/uploads/{unique_filename}",
        status="PROCESSING",
        source_type=source_type,
        tags=[t.strip() for t in tags.split(",") if t.strip()],
    )
    db.add(doc)
    await db.commit()
    await db.refresh(doc)

    return ResourceDocumentResponse(
        id=str(doc.id),
        title=doc.title,
        description=doc.description,
        file_name=doc.file_name,
        file_size=doc.file_size,
        mime_type=doc.mime_type,
        file_url=doc.file_url,
        thumbnail_url=doc.thumbnail_url,
        status=doc.status.value,
        source_type=doc.source_type.value,
        tags=doc.tags,
        created_at=doc.created_at,
    )


@router.get("", response_model=list[ResourceDocumentResponse])
async def list_resources(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    result = await db.execute(
        select(ResourceDocument).where(ResourceDocument.learner_id == learner.id).order_by(ResourceDocument.created_at.desc())
    )
    docs = result.scalars().all()

    return [
        ResourceDocumentResponse(
            id=str(d.id),
            title=d.title,
            description=d.description,
            file_name=d.file_name,
            file_size=d.file_size,
            mime_type=d.mime_type,
            file_url=d.file_url,
            thumbnail_url=d.thumbnail_url,
            status=d.status.value,
            source_type=d.source_type.value,
            tags=d.tags,
            created_at=d.created_at,
        )
        for d in docs
    ]


@router.get("/{doc_id}", response_model=ResourceDocumentResponse)
async def get_resource(
    doc_id: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    result = await db.execute(
        select(ResourceDocument).where(ResourceDocument.id == doc_id)
    )
    doc = result.scalar_one_or_none()
    if not doc or doc.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Resource not found")

    return ResourceDocumentResponse(
        id=str(doc.id),
        title=doc.title,
        description=doc.description,
        file_name=doc.file_name,
        file_size=doc.file_size,
        mime_type=doc.mime_type,
        file_url=doc.file_url,
        thumbnail_url=doc.thumbnail_url,
        status=doc.status.value,
        source_type=doc.source_type.value,
        tags=doc.tags,
        created_at=doc.created_at,
    )