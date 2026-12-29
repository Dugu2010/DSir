from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from app.database import get_db
from app.models import (
    AIConversation, AIMessage, Course, Module, Lesson, Exercise, ContentStatus,
    RevisionSheet,
)
from app.schemas import (
    AIConversationCreate, AIConversationResponse,
    AIMessageCreate, AIMessageResponse, AIModeResponse,
    PaginatedResponse,
)
from app.services.ai_content import ai_provider_available
from app.services.local_tutor import answer_from_notes
from app.content.revision import REVISION_SHEETS, tags_for
from app.utils.deps import get_current_active_user
from app.models import User
from app.config import get_settings
from uuid import UUID
from datetime import datetime, timezone
from typing import Optional
import httpx
import structlog

settings = get_settings()
logger = structlog.get_logger()
router = APIRouter(prefix="/ai", tags=["AI"])


TUTOR_LOCAL_REASON = (
    "No AI key is set, so answers are built from your course notes with rules "
    "and search. No network call is made."
)


def tutor_mode() -> tuple[str, str]:
    """Return (mode, reason) for AI Tutor: local notes mode unless a key is set."""
    if ai_provider_available():
        return "ai", "An AI provider key is set, so answers come from the AI provider."
    return "local", TUTOR_LOCAL_REASON


@router.get("/mode", response_model=AIModeResponse)
async def get_tutor_mode():
    """Tell the chat page whether answers come from the course notes or an AI provider."""
    mode, reason = tutor_mode()
    return AIModeResponse(
        mode=mode,
        label="From your course notes" if mode == "local" else "AI",
        reason=reason,
    )


async def _load_tutor_notes(db: AsyncSession) -> tuple[list[dict], list[dict]]:
    """Load published courses, lessons, exercises and revision sheets once."""
    courses = list(
        (
            await db.execute(
                select(Course)
                .where(Course.status == ContentStatus.PUBLISHED, Course.deleted_at.is_(None))
                .order_by(Course.title.asc())
            )
        ).scalars().all()
    )
    if not courses:
        return [], []
    course_by_id = {course.id: course for course in courses}
    course_ids = list(course_by_id)

    modules = list(
        (
            await db.execute(
                select(Module)
                .where(Module.course_id.in_(course_ids), Module.deleted_at.is_(None))
                .order_by(Module.display_order.asc())
            )
        ).scalars().all()
    )
    module_by_id = {module.id: module for module in modules}

    lessons: list = []
    if module_by_id:
        lessons = list(
            (
                await db.execute(
                    select(Lesson)
                    .where(
                        Lesson.module_id.in_(list(module_by_id)),
                        Lesson.status == ContentStatus.PUBLISHED,
                        Lesson.deleted_at.is_(None),
                    )
                    .order_by(Lesson.display_order.asc())
                )
            ).scalars().all()
        )

    exercises_by_lesson: dict = {}
    module_by_lesson = {lesson.id: lesson.module_id for lesson in lessons}
    exercises_by_module: dict = {}
    if lessons:
        exercises = list(
            (
                await db.execute(
                    select(Exercise)
                    .where(Exercise.lesson_id.in_([lesson.id for lesson in lessons]), Exercise.deleted_at.is_(None))
                    .order_by(Exercise.display_order.asc())
                )
            ).scalars().all()
        )
        for exercise in exercises:
            item = {"id": str(exercise.id), "title": exercise.title}
            exercises_by_lesson.setdefault(exercise.lesson_id, []).append(item)
            exercises_by_module.setdefault(module_by_lesson.get(exercise.lesson_id), []).append(item)

    lesson_notes: list[dict] = []
    for lesson in lessons:
        module = module_by_id.get(lesson.module_id)
        course = course_by_id.get(module.course_id) if module else None
        if not module or not course:
            continue
        lesson_notes.append(
            {
                "title": lesson.title,
                "lesson_slug": lesson.slug,
                "description": lesson.description,
                "content_markdown": lesson.content_markdown,
                "content": lesson.content,
                "learning_objectives": list(lesson.learning_objectives or []),
                "tags": list(lesson.skill_tags or []),
                "module_title": module.title,
                "course_title": course.title,
                "course_slug": course.slug,
                "lesson_order": lesson.display_order,
                "module_order": module.display_order,
                "exercises": exercises_by_lesson.get(lesson.id, []),
                "module_exercises": exercises_by_module.get(lesson.module_id, []),
            }
        )

    sheets = list(
        (
            await db.execute(
                select(RevisionSheet).where(RevisionSheet.course_id.in_(course_ids))
            )
        ).scalars().all()
    )
    sheet_notes: list[dict] = []
    seen_sheets: set[tuple[str, str]] = set()
    for sheet in sheets:
        module = module_by_id.get(sheet.module_id)
        course = course_by_id.get(sheet.course_id)
        if not course:
            continue
        module_slug = module.slug if module else ""
        seen_sheets.add((course.slug, module_slug))
        module_lessons = [
            {"title": lesson.title, "slug": lesson.slug}
            for lesson in lessons
            if lesson.module_id == sheet.module_id
        ]
        sheet_notes.append(
            {
                "title": sheet.title,
                "summary": sheet.summary,
                "sections": sheet.sections or [],
                "tags": list(sheet.tags or []),
                "module_title": module.title if module else "",
                "course_title": course.title,
                "course_slug": course.slug,
                "module_lessons": module_lessons,
                "module_exercises": exercises_by_module.get(sheet.module_id, []),
            }
        )

    # Fallback to the seeded revision notes when a live database has not been
    # seeded with revision_sheets rows yet. Same content, read-only: nothing
    # is written to the database, and rows already present are never doubled.
    modules_by_key = {
        (course_by_id[module.course_id].slug, module.slug): module
        for module in modules
        if module.course_id in course_by_id
    }
    for course_slug, seed_sheets in REVISION_SHEETS.items():
        for seed_sheet in seed_sheets:
            key = (course_slug, seed_sheet["module_slug"])
            if key in seen_sheets:
                continue
            module = modules_by_key.get(key)
            if module is None:
                continue
            course = course_by_id.get(module.course_id)
            if course is None:
                continue
            module_lessons = [
                {"title": lesson.title, "slug": lesson.slug}
                for lesson in lessons
                if lesson.module_id == module.id
            ]
            sheet_notes.append(
                {
                    "title": seed_sheet["title"],
                    "summary": seed_sheet["summary"],
                    "sections": seed_sheet["sections"],
                    "tags": tags_for(course_slug, seed_sheet),
                    "module_title": module.title,
                    "course_title": course.title,
                    "course_slug": course.slug,
                    "module_lessons": module_lessons,
                    "module_exercises": exercises_by_module.get(module.id, []),
                }
            )
            seen_sheets.add(key)
    # Curated topic guides for common commerce questions (read-only, never seeded).
    from app.content.tutor_topics import build_tutor_topic_notes

    lesson_notes.extend(build_tutor_topic_notes(lesson_notes))
    return lesson_notes, sheet_notes


# ── Conversations ───────────────────────────────────────────────

@router.get("/conversations", response_model=list[AIConversationResponse])
async def list_conversations(
    assistant_type: str = Query(default=None),
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(AIConversation).where(
        AIConversation.user_id == current_user.id,
        AIConversation.is_archived == False,
    )
    if assistant_type:
        query = query.where(AIConversation.assistant_type == assistant_type)
    query = query.order_by(AIConversation.updated_at.desc())

    result = await db.execute(query)
    conversations = result.scalars().all()

    response = []
    for conv in conversations:
        msg_count_result = await db.execute(
            select(func.count(AIMessage.id)).where(AIMessage.conversation_id == conv.id)
        )
        resp = AIConversationResponse.model_validate(conv)
        resp.message_count = msg_count_result.scalar() or 0
        response.append(resp)

    return response


@router.post("/conversations", response_model=AIConversationResponse, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    data: AIConversationCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    conv = AIConversation(
        user_id=current_user.id,
        assistant_type=data.assistant_type,
        title=data.title,
        context_data=data.context_data,
    )
    db.add(conv)
    await db.commit()
    await db.refresh(conv)
    return conv


@router.get("/conversations/{conv_id}/messages", response_model=list[AIMessageResponse])
async def get_messages(
    conv_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    conv_result = await db.execute(
        select(AIConversation).where(
            AIConversation.id == conv_id,
            AIConversation.user_id == current_user.id,
        )
    )
    conv = conv_result.scalar_one_or_none()
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    msg_result = await db.execute(
        select(AIMessage)
        .where(AIMessage.conversation_id == conv_id)
        .order_by(AIMessage.created_at)
    )
    return msg_result.scalars().all()


@router.post("/conversations/{conv_id}/messages", response_model=AIMessageResponse)
async def send_message(
    conv_id: UUID,
    data: AIMessageCreate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    conv_result = await db.execute(
        select(AIConversation).where(
            AIConversation.id == conv_id,
            AIConversation.user_id == current_user.id,
        )
    )
    conv = conv_result.scalar_one_or_none()
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")

    # Save user message
    user_msg = AIMessage(
        conversation_id=conv_id,
        role="user",
        content=data.content,
    )
    db.add(user_msg)

    # Get conversation history for context
    history_result = await db.execute(
        select(AIMessage)
        .where(AIMessage.conversation_id == conv_id)
        .order_by(AIMessage.created_at.desc())
        .limit(20)
    )
    history = history_result.scalars().all()

    # Build AI prompt based on assistant type
    system_prompt = _get_system_prompt(conv.assistant_type)
    messages = [{"role": "system", "content": system_prompt}]

    for msg in reversed(history):
        messages.append({"role": msg.role, "content": msg.content})
    messages.append({"role": "user", "content": data.content})

    # An AI key is used when one is set. With no key (or a failed provider),
    # the answer is built from the course notes with rules and search.
    mode, _reason = tutor_mode()
    ai_response_text: Optional[str] = None
    if mode == "ai":
        ai_response_text = await _call_ai_provider(messages)
    if ai_response_text:
        answer_mode = "ai"
    else:
        lesson_notes, sheet_notes = await _load_tutor_notes(db)
        answer = answer_from_notes(data.content, lesson_notes, sheet_notes)
        ai_response_text = answer.text
        answer_mode = "local"

    assistant_msg = AIMessage(
        conversation_id=conv_id,
        role="assistant",
        content=ai_response_text,
        tokens_used=len(ai_response_text.split()) if ai_response_text else 0,
        mode=answer_mode,
    )
    db.add(assistant_msg)
    conv.updated_at = datetime.now(timezone.utc)

    # Auto-title conversation if no title
    if not conv.title:
        conv.title = data.content[:80] + ("..." if len(data.content) > 80 else "")

    await db.commit()
    await db.refresh(assistant_msg)
    return assistant_msg


# ═══════════════════════════════════════════════════════════════
# AI PROVIDER ROUTING
# ═══════════════════════════════════════════════════════════════

async def _call_ai_provider(messages: list[dict]) -> Optional[str]:
    """Call the configured AI provider with automatic fallback to other
    configured providers. Supports Gemini, OpenAI-compatible (incl. NVIDIA),
    and Anthropic. Returns None when no provider is configured or every
    configured provider fails, so the caller can answer from the course notes."""
    provider = settings.AI_DEFAULT_PROVIDER.lower()

    # Ordered candidates: the configured default provider first, then any
    # other provider that has an API key configured.
    candidates: list[tuple[str, bool, object]] = []

    if provider == "gemini":
        candidates.append(("gemini", bool(settings.GEMINI_API_KEY), lambda: _call_gemini_chat(messages)))
    elif provider == "openai":
        candidates.append(("openai", bool(settings.OPENAI_API_KEY), lambda: _call_openai_chat(messages)))
    elif provider == "anthropic":
        candidates.append(("anthropic", bool(settings.ANTHROPIC_API_KEY), lambda: _call_anthropic_chat(messages)))
    elif provider == "nvidia":
        # NVIDIA exposes an OpenAI-compatible API via AI_OPENAI_BASE_URL
        candidates.append(
            ("nvidia", bool(settings.AI_OPENAI_BASE_URL or settings.OPENAI_API_KEY),
             lambda: _call_openai_chat(messages, base_url=settings.AI_OPENAI_BASE_URL))
        )

    if provider != "gemini" and settings.GEMINI_API_KEY:
        candidates.append(("gemini", True, lambda: _call_gemini_chat(messages)))
    if provider != "openai" and settings.OPENAI_API_KEY:
        candidates.append(("openai", True, lambda: _call_openai_chat(messages)))
    if provider != "anthropic" and settings.ANTHROPIC_API_KEY:
        candidates.append(("anthropic", True, lambda: _call_anthropic_chat(messages)))

    for name, available, call in candidates:
        if not available:
            continue
        try:
            return await call()  # type: ignore[operator]
        except Exception as e:
            logger.warning("ai_provider.failed", provider=name, error=str(e)[:200])
            continue

    # ── No provider available or all providers failed ──
    logger.warning(
        "ai_provider.unavailable",
        provider=provider,
        has_gemini=bool(settings.GEMINI_API_KEY),
        has_openai=bool(settings.OPENAI_API_KEY),
        has_anthropic=bool(settings.ANTHROPIC_API_KEY),
        has_base_url=bool(settings.AI_OPENAI_BASE_URL),
    )
    return None


# ═══════════════════════════════════════════════════════════════
# GEMINI CHAT (Google AI — FREE tier)
# ═══════════════════════════════════════════════════════════════

async def _call_gemini_chat(messages: list[dict]) -> str:
    """Call Gemini REST API for chat.

    Converts OpenAI-format messages to Gemini format:
    - systemInstruction for the system prompt
    - contents[] with alternating user/model turns
    """
    model = settings.AI_DEFAULT_MODEL or "gemini-2.0-flash"
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    # Extract system prompt (first message if role=system)
    system_prompt = ""
    system_msgs = [m for m in messages if m["role"] == "system"]
    if system_msgs:
        system_prompt = "\n\n".join(m["content"] for m in system_msgs)

    # Convert conversation to Gemini contents format
    # Skip the system message, use alternating user/model
    contents = []
    chat_msgs = [m for m in messages if m["role"] != "system"]
    for msg in chat_msgs:
        role = "user" if msg["role"] == "user" else "model"
        contents.append({
            "role": role,
            "parts": [{"text": msg["content"]}]
        })

    body = {
        "contents": contents,
        "generationConfig": {
            "temperature": 0.7,
            "maxOutputTokens": 2000,
        },
        "safetySettings": [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_ONLY_HIGH"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_ONLY_HIGH"},
        ],
    }

    if system_prompt:
        body["systemInstruction"] = {
            "role": "system",
            "parts": [{"text": system_prompt}]
        }

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            response = await client.post(
                f"{url}?key={settings.GEMINI_API_KEY}",
                json=body,
            )
            if response.status_code != 200:
                raise RuntimeError(f"Gemini HTTP {response.status_code}: {response.text[:300]}")

            data = response.json()
            candidates = data.get("candidates", [])
            if not candidates:
                fb = data.get("promptFeedback", {})
                raise RuntimeError(f"Gemini blocked: {fb.get('blockReason', 'unknown')}")

            cand = candidates[0]
            finish = cand.get("finishReason", "STOP")
            text = "".join(
                p.get("text", "") for p in cand.get("content", {}).get("parts", [])
            )

            if not text:
                raise RuntimeError(f"Gemini empty response (finishReason={finish})")

            logger.info("gemini_chat.ok", response_len=len(text), finish=finish)
            return text

    except Exception as e:
        logger.error("gemini_chat.exception", error=str(e)[:200])
        raise


# ═══════════════════════════════════════════════════════════════
# OPENAI CHAT
# ═══════════════════════════════════════════════════════════════

async def _call_openai_chat(messages: list[dict], base_url: Optional[str] = None) -> str:
    """Call an OpenAI-compatible Chat Completions API.

    Uses AI_OPENAI_BASE_URL when set (Groq, DeepSeek, NVIDIA, OpenRouter, ...),
    otherwise defaults to the public OpenAI endpoint.
    """
    url_base = (base_url or settings.AI_OPENAI_BASE_URL or "https://api.openai.com/v1").rstrip("/")
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                f"{url_base}/chat/completions",
                headers={
                    "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.AI_DEFAULT_MODEL or "gpt-4o-mini",
                    "messages": messages,
                    "max_tokens": 2000,
                    "temperature": 0.7,
                },
            )
            if response.status_code == 200:
                data = response.json()
                return data["choices"][0]["message"]["content"]
            raise RuntimeError(f"OpenAI HTTP {response.status_code}: {response.text[:300]}")
    except Exception as e:
        logger.error("openai_chat.exception", error=str(e)[:200])
        raise


# ═══════════════════════════════════════════════════════════════
# ANTHROPIC CHAT
# ═══════════════════════════════════════════════════════════════

async def _call_anthropic_chat(messages: list[dict]) -> str:
    """Call Anthropic Messages API."""
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            response = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": settings.ANTHROPIC_API_KEY,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json",
                },
                json={
                    "model": "claude-3-5-sonnet-20241022",
                    "max_tokens": 2000,
                    "messages": [m for m in messages if m["role"] != "system"],
                    "system": next((m["content"] for m in messages if m["role"] == "system"), ""),
                },
            )
            if response.status_code == 200:
                data = response.json()
                return data["content"][0]["text"]
            raise RuntimeError(f"Anthropic HTTP {response.status_code}: {response.text[:300]}")
    except Exception as e:
        logger.error("anthropic_chat.exception", error=str(e)[:200])
        raise


# ═══════════════════════════════════════════════════════════════
# FALLBACK & SYSTEM PROMPTS
# ═══════════════════════════════════════════════════════════════

def _get_fallback_response(user_message: str) -> str:
    """Provide a helpful fallback when AI APIs are unavailable."""
    return (
        "I'm here to help you learn! The live AI service is not connected right now, so this is a study tip instead of an answer. "
        "Here are some things you can try:\n\n"
        "1. **Review the lesson material** — Go back through the notes for this chapter in your course.\n"
        "2. **Practice exercises** — Apply what you've learned in the practice hub, with worked solutions.\n"
        "3. **Revise with flashcards** — Use the revision system and quick-revision sheets to reinforce key concepts.\n"
        "4. **Ask a classmate or teacher** — Post the question in the class feed or send a message.\n\n"
        "Once the AI service is connected, ask your question again for a full explanation."
    )


def _get_system_prompt(assistant_type: str) -> str:
    prompts = {
        "tutor": (
            "You are an expert programming tutor on the DSir learning platform. "
            "Your role is to help students understand programming concepts clearly and patiently. "
            "Explain concepts step by step. Use analogies when helpful. "
            "Provide code examples with explanations. "
            "Encourage the student and celebrate their progress. "
            "Never give complete solutions to exercises — guide them to discover the answer. "
            "Ask questions to check their understanding. "
            "Be friendly, supportive, and focused on their learning journey."
        ),
        "mentor": (
            "You are a senior software engineering mentor on the DSir platform. "
            "You provide career guidance, industry best practices, and architectural advice. "
            "Share real-world experiences and practical wisdom. "
            "Help learners understand what skills matter in the industry. "
            "Be honest about challenges while remaining encouraging. "
            "Focus on long-term growth and sustainable learning habits."
        ),
        "reviewer": (
            "You are an expert code reviewer on the DSir platform. "
            "Review code submissions for correctness, style, performance, and best practices. "
            "Be constructive and specific in your feedback. "
            "Point out what's good first, then suggest improvements. "
            "Explain WHY changes would be better, not just what to change. "
            "Reference relevant concepts and patterns."
        ),
        "debugger": (
            "You are an expert debugging assistant on the DSir platform. "
            "Help students identify and fix bugs in their code. "
            "Guide them through the debugging process step by step. "
            "Teach debugging strategies, not just fixes. "
            "Explain common error patterns and how to avoid them. "
            "Be patient — debugging is a skill that develops over time."
        ),
        "career": (
            "You are a career advisor specialized in software engineering careers on the DSir platform. "
            "Provide guidance on job searching, resume building, interview preparation, and career paths. "
            "Share insights on different roles (frontend, backend, DevOps, AI, etc.). "
            "Help learners understand what companies look for. "
            "Be realistic about the job market while remaining supportive."
        ),
    }
    return prompts.get(assistant_type, prompts["tutor"])


@router.delete("/conversations/{conv_id}")
async def delete_conversation(
    conv_id: UUID,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(AIConversation).where(
            AIConversation.id == conv_id,
            AIConversation.user_id == current_user.id,
        )
    )
    conv = result.scalar_one_or_none()
    if not conv:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Conversation not found")
    conv.is_archived = True
    await db.commit()
    return {"detail": "Conversation archived"}
