from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.ai_tutor import AIConversation, AIMessage
from app.models.learner import LearnerProfile

router = APIRouter()


class ConversationCreate(BaseModel):
    mode: str
    context: dict
    title: str


class MessageCreate(BaseModel):
    content: str
    mode: Optional[str] = None


@router.post("/conversations")
async def create_conversation(
    conv_data: ConversationCreate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    conversation = AIConversation(
        learner_id=learner.id,
        mode=conv_data.mode,
        context=conv_data.context,
        title=conv_data.title,
    )
    db.add(conversation)
    await db.commit()
    await db.refresh(conversation)

    return {"id": str(conversation.id), "title": conversation.title}


@router.get("/conversations")
async def list_conversations(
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
        select(AIConversation).where(
            AIConversation.learner_id == learner.id
        ).order_by(AIConversation.updated_at.desc()).limit(20)
    )
    conversations = result.scalars().all()

    return [
        {
            "id": str(c.id),
            "mode": c.mode.value,
            "title": c.title,
            "created_at": c.created_at.isoformat(),
            "updated_at": c.updated_at.isoformat(),
        }
        for c in conversations
    ]


@router.get("/conversations/{conversation_id}")
async def get_conversation(
    conversation_id: str,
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
        select(AIConversation).where(AIConversation.id == conversation_id)
    )
    conversation = result.scalar_one_or_none()
    if not conversation or conversation.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # Load messages
    from sqlalchemy.orm import selectinload
    result = await db.execute(
        select(AIConversation).where(
            AIConversation.id == conversation_id
        ).options(selectinload(AIConversation.messages))
    )
    conversation = result.scalar_one_or_none()

    return {
        "id": str(conversation.id),
        "mode": conversation.mode.value,
        "context": conversation.context,
        "title": conversation.title,
        "messages": [
            {
                "id": str(m.id),
                "role": m.role,
                "content": m.content,
                "content_html": m.content_html,
                "mode": m.mode.value if m.mode else None,
                "metadata": m.message_metadata,
                "created_at": m.created_at.isoformat(),
            }
            for m in conversation.messages
        ],
    }


@router.post("/conversations/{conversation_id}/messages")
async def send_message(
    conversation_id: str,
    message_data: MessageCreate,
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
        select(AIConversation).where(AIConversation.id == conversation_id)
    )
    conversation = result.scalar_one_or_none()
    if not conversation or conversation.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Conversation not found")

    user_message = AIMessage(
        conversation_id=conversation_id,
        learner_id=learner.id,
        role="user",
        content=message_data.content,
        mode=message_data.mode or conversation.mode,
    )
    db.add(user_message)

    # Placeholder AI response
    assistant_message = AIMessage(
        conversation_id=conversation_id,
        learner_id=learner.id,
        role="assistant",
        content="This is a placeholder AI response. The actual AI integration will be implemented next.",
        mode=message_data.mode or conversation.mode,
        message_metadata={"provider": "placeholder", "model": "placeholder"},
    )
    db.add(assistant_message)

    conversation.updated_at = datetime.utcnow()
    await db.commit()
    await db.refresh(user_message)
    await db.refresh(assistant_message)

    return {
        "user_message": {"id": str(user_message.id), "content": user_message.content},
        "assistant_message": {"id": str(assistant_message.id), "content": assistant_message.content},
    }