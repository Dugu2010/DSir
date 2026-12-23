from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime, timezone
import json
import base64
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.ai_tutor import AIConversation, AIMessage, AITutorMode
from app.models.learner import LearnerProfile
from app.models.curriculum import CurriculumNode, MasteryRecord
from app.models.lesson import Lesson
from app.models.question import Question
from app.models.mistake import MistakeRecord
from app.services.ai_tutor import (
    get_ai_service, AITutoringService, TutoringContext,
    AITutorMode as ServiceAITutorMode, TutoringMessage, ImageContent, DocumentContent,
    supports_vision, get_vision_capability, VisionCapability,
)

router = APIRouter()


class ConversationCreate(BaseModel):
    mode: str
    context: dict
    title: str


class ImageUpload(BaseModel):
    image_url: Optional[str] = None
    base64_data: Optional[str] = None
    mime_type: str = "image/jpeg"
    description: Optional[str] = None


class DocumentUpload(BaseModel):
    file_url: Optional[str] = None
    file_name: Optional[str] = None
    mime_type: str = "application/pdf"
    extracted_text: Optional[str] = None


class MessageCreate(BaseModel):
    content: str
    mode: Optional[str] = None
    subject_code: Optional[str] = None
    images: List[ImageUpload] = []
    documents: List[DocumentUpload] = []


class PracticeQuestionsRequest(BaseModel):
    count: int = 5
    difficulty: str = "INTERMEDIATE"


class EvaluateRequest(BaseModel):
    question_id: str
    response: Dict[str, Any]


class ImageAnalysisRequest(BaseModel):
    images: List[ImageUpload]
    subject_code: Optional[str] = None
    question_text: Optional[str] = None


class VisionCapabilitiesResponse(BaseModel):
    supports_vision: bool
    capability: str
    provider: str


def map_mode(mode: str) -> ServiceAITutorMode:
    """Map API mode string to service mode."""
    mapping = {
        "TEACH": ServiceAITutorMode.TEACH,
        "ASK": ServiceAITutorMode.ASK,
        "HINT": ServiceAITutorMode.HINT,
        "PRACTICE": ServiceAITutorMode.PRACTICE,
        "EVALUATE": ServiceAITutorMode.EVALUATE,
        "REVISION": ServiceAITutorMode.REVISION,
        "EXAM_MENTOR": ServiceAITutorMode.EXAM_MENTOR,
    }
    return mapping.get(mode.upper(), ServiceAITutorMode.ASK)


async def build_tutoring_context(
    db: AsyncSession,
    learner_id: str,
    mode: str,
    conversation_context: dict = None,
) -> 'TutoringContext':
    """Build tutoring context from conversation context."""
    from app.services.ai_tutor import TutoringContext
    from app.models.curriculum import CurriculumNode
    from app.models.lesson import Lesson
    from app.models.question import Question
    from app.models.mistake import MistakeRecord
    from app.models.learner import LearnerProfile
    
    result = await db.execute(select(LearnerProfile).where(LearnerProfile.id == learner_id))
    learner = result.scalar_one_or_none()
    
    curriculum_node = None
    lesson = None
    current_question = None
    
    if conversation_context:
        if conversation_context.get("curriculum_node_id"):
            result = await db.execute(
                select(CurriculumNode).where(CurriculumNode.id == conversation_context["curriculum_node_id"])
            )
            curriculum_node = result.scalar_one_or_none()
        
        if conversation_context.get("lesson_id"):
            result = await db.execute(select(Lesson).where(Lesson.id == conversation_context["lesson_id"]))
            lesson = result.scalar_one_or_none()
        
        if conversation_context.get("question_id"):
            result = await db.execute(select(Question).where(Question.id == conversation_context["question_id"]))
            current_question = result.scalar_one_or_none()
    
    # Get recent mistakes
    from app.models.mistake import MistakeRecord
    from sqlalchemy import select as sql_select
    recent_mistakes_result = await db.execute(
        select(MistakeRecord).where(
            MistakeRecord.learner_id == learner_id,
            MistakeRecord.is_resolved == False,
        ).order_by(MistakeRecord.created_at.desc()).limit(5)
    )
    recent_mistakes = recent_mistakes_result.scalars().all()
    
    # Get mastery level for current node
    mastery_level = None
    if conversation_context and conversation_context.get("curriculum_node_id"):
        from app.models.curriculum import MasteryRecord
        mastery_result = await db.execute(
            select(MasteryRecord).where(
                MasteryRecord.learner_id == learner_id,
                MasteryRecord.node_id == conversation_context["curriculum_node_id"],
            )
        )
        mastery = mastery_result.scalar_one_or_none()
        if mastery:
            mastery_level = mastery.level.value
    
    return TutoringContext(
        learner=learner,
        curriculum_node=curriculum_node,
        lesson=lesson,
        current_question=current_question,
        recent_mistakes=recent_mistakes,
        mastery_level=mastery_level,
        conversation_history=[],  # Could be populated from conversation history
    )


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
        select(AIConversation)
        .where(AIConversation.id == conversation_id)
        .options(selectinload(AIConversation.messages))
    )
    conversation = result.scalar_one_or_none()
    if not conversation or conversation.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Conversation not found")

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
        select(AIConversation)
        .where(AIConversation.id == conversation_id)
        .options(selectinload(AIConversation.messages))
    )
    conversation = result.scalar_one_or_none()
    if not conversation or conversation.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # Save user message
    user_message = AIMessage(
        conversation_id=conversation_id,
        learner_id=learner.id,
        role="user",
        content=message_data.content,
        mode=message_data.mode or conversation.mode,
        message_metadata={
            "subject_code": message_data.subject_code,
            "images": [img.model_dump() for img in message_data.images],
            "documents": [doc.model_dump() for doc in message_data.documents],
        },
    )
    db.add(user_message)

    # Build tutoring context
    context = await build_tutoring_context(
        db=db,
        learner_id=learner.id,
        mode=message_data.mode or conversation.mode,
        conversation_context=conversation.context,
    )
    context.subject_code = message_data.subject_code

    # Build multimodal user message
    tutoring_user_message = TutoringMessage(
        role="user",
        text=message_data.content,
        images=[
            ImageContent(
                image_url=img.image_url,
                base64_data=img.base64_data,
                mime_type=img.mime_type,
                description=img.description,
            )
            for img in message_data.images
        ],
        documents=[
            DocumentContent(
                file_url=doc.file_url,
                file_name=doc.file_name,
                mime_type=doc.mime_type,
                extracted_text=doc.extracted_text,
            )
            for doc in message_data.documents
        ],
    )

    # Get AI response
    ai_service = get_ai_service()
    
    # Stream the response
    async def generate():
        full_response = ""
        async for chunk in ai_service.tutor(
            mode=map_mode(message_data.mode or conversation.mode),
            context=context,
            user_message=tutoring_user_message,
            stream=True,
        ):
            full_response += chunk
            yield f"data: {json.dumps({'content': chunk, 'done': False})}\n\n"
        
        # Save assistant message after stream completes
        assistant_message = AIMessage(
            conversation_id=conversation_id,
            learner_id=learner.id,
            role="assistant",
            content=full_response,
            mode=map_mode(message_data.mode or conversation.mode),
            message_metadata={"provider": "ai_service", "streamed": True, "subject_code": message_data.subject_code},
        )
        db.add(assistant_message)
        conversation.updated_at = datetime.now(timezone.utc)
        await db.commit()
        
        yield f"data: {json.dumps({'content': '', 'done': True, 'full_response': full_response})}\n\n"

    return StreamingResponse(generate(), media_type="text/event-stream")


@router.post("/conversations/{conversation_id}/messages/sync")
async def send_message_sync(
    conversation_id: str,
    message_data: MessageCreate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Non-streaming version for simpler clients."""
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    result = await db.execute(
        select(AIConversation)
        .where(AIConversation.id == conversation_id)
        .options(selectinload(AIConversation.messages))
    )
    conversation = result.scalar_one_or_none()
    if not conversation or conversation.learner_id != learner.id:
        raise HTTPException(status_code=404, detail="Conversation not found")

    # Save user message
    user_message = AIMessage(
        conversation_id=conversation_id,
        learner_id=learner.id,
        role="user",
        content=message_data.content,
        mode=message_data.mode or conversation.mode,
        message_metadata={
            "subject_code": message_data.subject_code,
            "images": [img.model_dump() for img in message_data.images],
            "documents": [doc.model_dump() for doc in message_data.documents],
        },
    )
    db.add(user_message)

    # Build tutoring context
    context = await build_tutoring_context(
        db=db,
        learner_id=learner.id,
        mode=message_data.mode or conversation.mode,
        conversation_context=conversation.context,
    )
    context.subject_code = message_data.subject_code

    # Build multimodal user message
    tutoring_user_message = TutoringMessage(
        role="user",
        text=message_data.content,
        images=[
            ImageContent(
                image_url=img.image_url,
                base64_data=img.base64_data,
                mime_type=img.mime_type,
                description=img.description,
            )
            for img in message_data.images
        ],
        documents=[
            DocumentContent(
                file_url=doc.file_url,
                file_name=doc.file_name,
                mime_type=doc.mime_type,
                extracted_text=doc.extracted_text,
            )
            for doc in message_data.documents
        ],
    )

    # Get AI response
    ai_service = get_ai_service()
    
    full_response = ""
    async for chunk in ai_service.tutor(
        mode=map_mode(message_data.mode or conversation.mode),
        context=context,
        user_message=tutoring_user_message,
        stream=False,
    ):
        full_response += chunk

    # Save assistant message
    assistant_message = AIMessage(
        conversation_id=conversation_id,
        learner_id=learner.id,
        role="assistant",
        content=full_response,
        mode=map_mode(message_data.mode or conversation.mode),
        message_metadata={"provider": "ai_service", "subject_code": message_data.subject_code},
    )
    db.add(assistant_message)

    conversation.updated_at = datetime.now(timezone.utc)
    await db.commit()
    await db.refresh(user_message)
    await db.refresh(assistant_message)

    return {
        "user_message": {"id": str(user_message.id), "content": user_message.content},
        "assistant_message": {"id": str(assistant_message.id), "content": assistant_message.content},
    }


@router.post("/conversations/{conversation_id}/practice")
async def generate_practice(
    conversation_id: str,
    request: PracticeQuestionsRequest,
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

    context = await build_tutoring_context(
        db=db,
        learner_id=learner.id,
        mode="PRACTICE",
        conversation_context=conversation.context,
    )

    ai_service = get_ai_service()
    questions = await ai_service.generate_practice_questions(
        context=context,
        count=request.count,
        difficulty=request.difficulty,
    )

    return {"questions": questions}


@router.post("/conversations/{conversation_id}/evaluate")
async def evaluate_response(
    conversation_id: str,
    request: EvaluateRequest,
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

    # Load question
    from app.models.question import Question
    question_result = await db.execute(
        select(Question).where(Question.id == request.question_id)
    )
    question = question_result.scalar_one_or_none()
    if not question:
        raise HTTPException(status_code=404, detail="Question not found")

    context = await build_tutoring_context(
        db=db,
        learner_id=learner.id,
        mode="EVALUATE",
        conversation_context=conversation.context,
    )

    ai_service = get_ai_service()
    evaluation = await ai_service.evaluate_response(
        context=context,
        question=question,
        student_response=request.response,
    )

    return evaluation


@router.post("/analyze-image")
async def analyze_image(
    request: ImageAnalysisRequest,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Analyze uploaded images (textbook questions, handwritten solutions, diagrams)."""
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    ai_service = get_ai_service()

    images = [
        ImageContent(
            image_url=img.image_url,
            base64_data=img.base64_data,
            mime_type=img.mime_type,
            description=img.description,
        )
        for img in request.images
    ]

    analysis = await ai_service.analyze_image(
        images=images,
        subject_code=request.subject_code,
        question_text=request.question_text,
    )

    return {"analysis": analysis}


@router.get("/vision-capabilities", response_model=VisionCapabilitiesResponse)
async def get_vision_capabilities():
    """Return the vision capability of the configured AI provider."""
    provider = settings.DEFAULT_AI_PROVIDER
    capability = get_vision_capability(provider)
    return VisionCapabilitiesResponse(
        supports_vision=supports_vision(provider),
        capability=capability.value,
        provider=provider,
    )
