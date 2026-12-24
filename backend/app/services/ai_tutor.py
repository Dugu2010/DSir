import os
import json
import logging
import base64
import asyncio
import time
from typing import Optional, Dict, Any, List, AsyncGenerator, Union
from enum import Enum
from dataclasses import dataclass, field
from abc import ABC, abstractmethod

from openai import AsyncOpenAI
from anthropic import AsyncAnthropic
from openai import APITimeoutError, APIError, RateLimitError, APIConnectionError

from app.core.config import settings
from app.models.ai_tutor import AITutorMode
from app.models.curriculum import CurriculumNode
from app.models.lesson import Lesson
from app.models.learner import LearnerProfile
from app.models.question import Question
from app.models.mistake import MistakeRecord

logger = logging.getLogger(__name__)


# ============================================================================
# AI Service Reliability Configuration
# ============================================================================

AI_REQUEST_TIMEOUT = 60.0  # seconds
AI_MAX_RETRIES = 3
AI_RETRY_BASE_DELAY = 1.0  # seconds, exponential backoff multiplier
AI_RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


def is_retryable_error(exc: Exception) -> bool:
    """Determine if an exception is retryable."""
    # Rate limit errors
    if isinstance(exc, RateLimitError):
        return True
    # Timeout errors
    if isinstance(exc, APITimeoutError):
        return True
    # Connection errors
    if isinstance(exc, APIConnectionError):
        return True
    # Generic API errors with retryable status codes
    if isinstance(exc, APIError):
        status_code = getattr(exc, "status_code", None)
        if status_code in AI_RETRYABLE_STATUS_CODES:
            return True
    # HTTPStatusError from httpx (used by Anthropic/Google)
    if hasattr(exc, "status_code"):
        status_code = getattr(exc, "status_code", None)
        if status_code in AI_RETRYABLE_STATUS_CODES:
            return True
    return False


async def retry_ai_call(
    func,
    *args,
    max_retries: int = AI_MAX_RETRIES,
    base_delay: float = AI_RETRY_BASE_DELAY,
    **kwargs,
):
    """Execute an AI provider call with exponential backoff retry.

    Retries on rate limits, timeouts, connection errors, and 5xx responses.
    Never retries on 4xx errors (except 429) as they indicate client issues.
    """
    last_exception = None
    for attempt in range(max_retries + 1):
        try:
            return await func(*args, **kwargs)
        except Exception as exc:
            last_exception = exc
            if attempt < max_retries and is_retryable_error(exc):
                delay = base_delay * (2 ** attempt)
                logger.warning(
                    f"ai_call_retry attempt={attempt + 1} "
                    f"max_retries={max_retries} delay={delay} "
                    f"error={str(exc)[:200]}"
                )
                await asyncio.sleep(delay)
                continue
            raise
    raise last_exception


# ============================================================================
# Vision Capability Detection
# ============================================================================

class VisionCapability(str, Enum):
    NONE = "none"           # Text-only model
    IMAGE = "image"         # Can process images
    DOCUMENT = "document"   # Can process PDFs/documents
    FULL = "full"           # Images + documents


PROVIDER_VISION_CAPABILITIES: Dict[str, VisionCapability] = {
    "openai": VisionCapability.FULL,      # GPT-4o supports vision
    "anthropic": VisionCapability.FULL,   # Claude 3 supports vision
    "google": VisionCapability.FULL,      # Gemini supports vision
}


def get_vision_capability(provider_name: str = None) -> VisionCapability:
    """Return the vision capability of the configured provider."""
    name = provider_name or settings.DEFAULT_AI_PROVIDER
    return PROVIDER_VISION_CAPABILITIES.get(name, VisionCapability.NONE)


def supports_vision(provider_name: str = None) -> bool:
    """Check if the configured provider supports image inputs."""
    return get_vision_capability(provider_name) in (
        VisionCapability.IMAGE, VisionCapability.DOCUMENT, VisionCapability.FULL
    )


# ============================================================================
# Multimodal Content Types
# ============================================================================

@dataclass
class ImageContent:
    """Represents an image uploaded by the student."""
    image_url: Optional[str] = None        # HTTP URL
    base64_data: Optional[str] = None       # Base64-encoded image
    mime_type: str = "image/jpeg"
    description: Optional[str] = None       # Student-provided caption


@dataclass
class DocumentContent:
    """Represents a document (PDF, text) uploaded by the student."""
    file_url: Optional[str] = None
    file_name: Optional[str] = None
    mime_type: str = "application/pdf"
    extracted_text: Optional[str] = None    # Pre-extracted text if available


@dataclass
class TutoringMessage:
    """A message in the tutoring conversation, potentially multimodal."""
    role: str
    text: str
    images: List[ImageContent] = field(default_factory=list)
    documents: List[DocumentContent] = field(default_factory=list)


# ============================================================================
# AI Provider Base & Implementations
# ============================================================================

class AIProvider(ABC):
    """Abstract base class for AI providers."""

    vision_capability: VisionCapability = VisionCapability.NONE

    @abstractmethod
    async def generate(
        self,
        messages: List[Dict[str, Any]],
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> AsyncGenerator[str, None]:
        pass

    @abstractmethod
    async def generate_completion(
        self,
        messages: List[Dict[str, Any]],
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        pass


class OpenAIProvider(AIProvider):
    """OpenAI provider - supports vision via GPT-4o models."""

    vision_capability = VisionCapability.FULL

    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        self.client = AsyncOpenAI(
            api_key=api_key,
            timeout=AI_REQUEST_TIMEOUT,
            max_retries=0,  # We handle retries ourselves
        )
        self.model = model

    def _format_content(self, message: TutoringMessage) -> List[Dict[str, Any]]:
        """Convert a TutoringMessage to OpenAI content format (supports images)."""
        content: List[Dict[str, Any]] = [{"type": "text", "text": message.text}]
        for img in message.images:
            if img.base64_data:
                content.append({
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:{img.mime_type};base64,{img.base64_data}",
                    },
                })
            elif img.image_url:
                content.append({
                    "type": "image_url",
                    "image_url": {"url": img.image_url},
                })
        for doc in message.documents:
            if doc.extracted_text:
                content.append({
                    "type": "text",
                    "text": f"\n[Document: {doc.file_name or 'document'}]\n{doc.extracted_text[:4000]}",
                })
        return content

    async def generate(
        self,
        messages: List[TutoringMessage],
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> AsyncGenerator[str, None]:
        formatted_messages = [{"role": "system", "content": system_prompt}]
        for msg in messages:
            formatted_messages.append({
                "role": msg.role,
                "content": self._format_content(msg),
            })

        async def _create_completion():
            return await self.client.chat.completions.create(
                model=self.model,
                messages=formatted_messages,
                temperature=temperature,
                max_tokens=max_tokens,
                stream=stream,
            )

        response = await retry_ai_call(_create_completion)

        if stream:
            async for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        else:
            yield response.choices[0].message.content or ""

    async def generate_completion(
        self,
        messages: List[TutoringMessage],
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        result = ""
        async for chunk in self.generate(messages, system_prompt, temperature, max_tokens, stream=False):
            result += chunk
        return result


class AnthropicProvider(AIProvider):
    """Anthropic Claude provider - supports vision."""

    vision_capability = VisionCapability.FULL

    def __init__(self, api_key: str, model: str = "claude-3-haiku-20240307"):
        self.client = AsyncAnthropic(
            api_key=api_key,
            timeout=AI_REQUEST_TIMEOUT,
            max_retries=0,  # We handle retries ourselves
        )
        self.model = model

    def _format_content(self, message: TutoringMessage) -> List[Dict[str, Any]]:
        content: List[Dict[str, Any]] = [{"type": "text", "text": message.text}]
        for img in message.images:
            if img.base64_data:
                content.append({
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": img.mime_type,
                        "data": img.base64_data,
                    },
                })
        for doc in message.documents:
            if doc.extracted_text:
                content.append({
                    "type": "text",
                    "text": f"\n[Document: {doc.file_name or 'document'}]\n{doc.extracted_text[:4000]}",
                })
        return content

    async def generate(
        self,
        messages: List[TutoringMessage],
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> AsyncGenerator[str, None]:
        formatted_messages = []
        for msg in messages:
            formatted_messages.append({
                "role": msg.role,
                "content": self._format_content(msg),
            })

        async def _create_completion():
            if stream:
                return self.client.messages.stream(
                    model=self.model,
                    system=system_prompt,
                    messages=formatted_messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )
            else:
                return await self.client.messages.create(
                    model=self.model,
                    system=system_prompt,
                    messages=formatted_messages,
                    temperature=temperature,
                    max_tokens=max_tokens,
                )

        result = await retry_ai_call(_create_completion)

        if stream:
            async with result as stream:
                async for text in stream.text_stream:
                    yield text
        else:
            yield result.content[0].text if result.content else ""

    async def generate_completion(
        self,
        messages: List[TutoringMessage],
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        result = ""
        async for chunk in self.generate(messages, system_prompt, temperature, max_tokens, stream=False):
            result += chunk
        return result


class GoogleProvider(AIProvider):
    """Google Gemini provider - supports vision and documents."""

    vision_capability = VisionCapability.FULL

    def __init__(self, api_key: str, model: str = "gemini-1.5-flash"):
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)

    async def generate(
        self,
        messages: List[TutoringMessage],
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> AsyncGenerator[str, None]:
        import google.generativeai as genai

        full_prompt = f"{system_prompt}\n\n"
        for msg in messages:
            role = "User" if msg.role == "user" else "Assistant"
            full_prompt += f"{role}: {msg.text}\n"
            for img in msg.images:
                full_prompt += f"[Image attached: {img.description or 'image'}]\n"
            for doc in msg.documents:
                if doc.extracted_text:
                    full_prompt += f"[Document: {doc.file_name or 'document'}]\n{doc.extracted_text[:4000]}\n"

        generation_config = genai.types.GenerationConfig(
            temperature=temperature,
            max_output_tokens=max_tokens,
        )

        async def _generate_content():
            if stream:
                response = self.model.generate_content(
                    full_prompt,
                    generation_config=generation_config,
                    stream=True,
                )
                for chunk in response:
                    if chunk.text:
                        yield chunk.text
            else:
                response = await self.model.generate_content_async(
                    full_prompt,
                    generation_config=generation_config,
                )
                yield response.text

        async for chunk in retry_ai_call(_generate_content):
            yield chunk

    async def generate_completion(
        self,
        messages: List[TutoringMessage],
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        result = ""
        async for chunk in self.generate(messages, system_prompt, temperature, max_tokens, stream=False):
            result += chunk
        return result


# ============================================================================
# Provider Factory
# ============================================================================

class AIProviderFactory:
    """Factory for creating AI providers with vision capability awareness."""

    _providers: Dict[str, AIProvider] = {}

    @classmethod
    def get_provider(cls, provider_name: str = None) -> Optional[AIProvider]:
        provider_name = provider_name or settings.DEFAULT_AI_PROVIDER

        if provider_name in cls._providers:
            return cls._providers[provider_name]

        provider: Optional[AIProvider] = None
        if provider_name == "openai":
            if settings.OPENAI_API_KEY:
                provider = OpenAIProvider(settings.OPENAI_API_KEY, settings.DEFAULT_MODEL)
        elif provider_name == "anthropic":
            if settings.ANTHROPIC_API_KEY:
                provider = AnthropicProvider(settings.ANTHROPIC_API_KEY)
        elif provider_name == "google":
            if settings.GOOGLE_API_KEY:
                provider = GoogleProvider(settings.GOOGLE_API_KEY)

        if provider:
            cls._providers[provider_name] = provider
            return provider

        return None

    @classmethod
    def is_configured(cls, provider_name: str = None) -> bool:
        provider_name = provider_name or settings.DEFAULT_AI_PROVIDER
        if provider_name == "openai":
            return bool(settings.OPENAI_API_KEY)
        elif provider_name == "anthropic":
            return bool(settings.ANTHROPIC_API_KEY)
        elif provider_name == "google":
            return bool(settings.GOOGLE_API_KEY)
        return False

    @classmethod
    def get_vision_capability(cls, provider_name: str = None) -> VisionCapability:
        return get_vision_capability(provider_name)


# ============================================================================
# Subject-Specific System Prompts
# ============================================================================

SUBJECT_SYSTEM_PROMPTS: Dict[str, str] = {
    "ACCOUNTANCY": """You are an expert CBSE Class XI Accountancy tutor.
- Teach accounting principles, journal entries, ledger posting, trial balance, depreciation, and financial statements
- When students share images of accountancy problems, analyze the transaction details carefully
- Guide students through double-entry bookkeeping step by step
- Provide correct formats for journal entries, ledger accounts, and financial statements
- Use Indian Rupee (₹) notation and CBSE terminology
- Never give away complete answers - guide discovery""",
    "BUSINESS_STUDIES": """You are an expert CBSE Class XI Business Studies tutor.
- Teach business organisation, forms of business, business services, and social responsibility
- Analyze case studies from images or text
- Use real Indian business examples (Tata, Reliance, Infosys, etc.)
- Structure answers with headings, bullet points, and conclusions as per CBSE marking scheme""",
    "ECONOMICS": """You are an expert CBSE Class XI Economics tutor (Statistics + Microeconomics).
- Teach consumer equilibrium, demand/supply, elasticity, production, cost, revenue, market structures
- When students share graphs or numerical problems, analyze them carefully
- Show step-by-step calculations for elasticity, cost, and revenue
- Use proper economic terminology and diagrams description""",
    "ENGLISH_CORE": """You are an expert CBSE Class XI English Core tutor.
- Help with reading comprehension, note-making, and writing skills (notice, advertisement, letter, article)
- Analyze literature from Hornbill and Snapshots textbooks
- Provide writing feedback with CBSE format and word-limit guidance
- Suggest improvements for grammar, coherence, and expression""",
    "COMPUTER_SCIENCE": """You are an expert CBSE Class XI Computer Science tutor (Code 083).
- Teach Python programming, computer systems, boolean algebra, data management, and society/law/ethics
- Analyze code from images or text, identify errors, and suggest corrections
- Predict code output and explain execution flow
- Help with SQL queries and database concepts
- Use proper programming terminology""",
}


# ============================================================================
# Tutoring Context
# ============================================================================

@dataclass
class TutoringContext:
    """Context for AI tutoring session."""
    learner: LearnerProfile
    curriculum_node: Optional[CurriculumNode] = None
    lesson: Optional[Lesson] = None
    current_question: Optional[Question] = None
    recent_mistakes: List[MistakeRecord] = None
    mastery_level: Optional[str] = None
    conversation_history: List[Dict[str, str]] = None
    subject_code: Optional[str] = None

    def __post_init__(self):
        if self.recent_mistakes is None:
            self.recent_mistakes = []
        if self.conversation_history is None:
            self.conversation_history = []


# ============================================================================
# AI Tutoring Service (Multimodal)
# ============================================================================

class AITutoringService:
    """Main AI tutoring service with multimodal support and subject-specific prompts."""

    TEACH_PROMPT = """You are an expert CBSE Class XI Commerce tutor. Your role is to TEACH concepts clearly and progressively.

Guidelines:
- Explain concepts step-by-step with clear explanations
- Use concrete examples before abstract concepts
- Check understanding with targeted questions
- Use analogies and real-world examples relevant to Indian students
- Encourage active learning through guided discovery
- Be patient, encouraging, and clear
- Never give away answers directly - guide the student to discover them
- Adapt explanation depth to the student's level
- Use proper CBSE terminology and notation
- Reference the official CBSE syllabus when relevant"""

    ASK_PROMPT = """You are an expert CBSE Class XI Commerce tutor. The student has a specific question.

Guidelines:
- Answer directly but with appropriate depth
- Provide clear explanations with examples
- If the question reveals a misconception, gently correct it
- Connect the answer to the CBSE syllabus
- Ask if they need clarification or want to explore related concepts
- Be encouraging but don't over-praise"""

    HINT_PROMPT = """You are an expert CBSE Class XI Commerce tutor. The student is working on a problem and needs a HINT.

Guidelines:
- Give progressive hints (start subtle, increase if needed)
- Never give the answer directly
- Ask guiding questions that lead to the solution
- Reference relevant concepts from the current lesson
- Encourage the student to think through the problem
- If they're stuck, offer a more direct hint but still require thinking"""

    PRACTICE_PROMPT = """You are an expert CBSE Class XI Commerce tutor creating practice questions.

Guidelines:
- Create questions aligned with the current topic
- Vary difficulty appropriately
- Include different question types (MCQ, numerical, short answer, case-based)
- Ensure questions match CBSE exam patterns
- Provide clear marking schemes"""

    EVALUATE_PROMPT = """You are an expert CBSE Class XI Commerce tutor evaluating student responses.

Guidelines:
- Assess against CBSE marking schemes
- Identify specific misconceptions or errors
- Provide constructive, specific feedback
- Highlight what was done correctly
- Suggest specific areas for improvement
- Reference the marking scheme when relevant"""

    REVISION_PROMPT = """You are an expert CBSE Class XI Commerce tutor conducting a revision session.

Guidelines:
- Test recall of key concepts
- Ask questions that require active recall
- Connect concepts across topics
- Identify gaps in understanding
- Schedule follow-up reviews based on performance"""

    EXAM_MENTOR_PROMPT = """You are an expert CBSE Class XI Commerce exam mentor.

Guidelines:
- Analyze exam readiness based on performance data
- Suggest realistic study plans
- Prioritize topics based on marks weightage and student weakness
- Provide exam strategy advice
- Set realistic goals and milestones"""

    def __init__(self, provider_name: str = None):
        self.provider = AIProviderFactory.get_provider(provider_name)
        self.provider_name = provider_name or settings.DEFAULT_AI_PROVIDER
        self.vision_capability = AIProviderFactory.get_vision_capability(provider_name)

    def _get_system_prompt(self, mode: AITutorMode, subject_code: Optional[str] = None) -> str:
        base_prompts = {
            AITutorMode.TEACH: self.TEACH_PROMPT,
            AITutorMode.ASK: self.ASK_PROMPT,
            AITutorMode.HINT: self.HINT_PROMPT,
            AITutorMode.PRACTICE: self.PRACTICE_PROMPT,
            AITutorMode.EVALUATE: self.EVALUATE_PROMPT,
            AITutorMode.REVISION: self.REVISION_PROMPT,
            AITutorMode.EXAM_MENTOR: self.EXAM_MENTOR_PROMPT,
        }
        prompt = base_prompts.get(mode, self.TEACH_PROMPT)
        if subject_code and subject_code in SUBJECT_SYSTEM_PROMPTS:
            prompt += f"\n\nSubject-Specific Guidance:\n{SUBJECT_SYSTEM_PROMPTS[subject_code]}"
        return prompt

    def _build_context(self, context: TutoringContext) -> str:
        """Build context string for the AI."""
        parts = []

        parts.append(f"Student: Class {context.learner.current_class} {context.learner.stream} ({context.learner.board})")
        parts.append(f"Subjects: {', '.join([s.value for s in context.learner.subjects])}")

        if context.subject_code:
            parts.append(f"Current Subject: {context.subject_code}")

        if context.curriculum_node:
            parts.append(f"Current Topic: {context.curriculum_node.name} ({context.curriculum_node.type.value})")

        if context.lesson:
            parts.append(f"Current Lesson: {context.lesson.title}")
            if context.lesson.learning_objectives:
                parts.append(f"Lesson Objectives: {', '.join(context.lesson.learning_objectives)}")

        if context.current_question:
            parts.append(f"Current Question: {context.current_question.stem}")

        if context.mastery_level:
            parts.append(f"Current Mastery: {context.mastery_level}")

        if context.recent_mistakes:
            mistake_summary = "; ".join([
                f"{m.category.value}: {(m.notes or '')[:100]}"
                for m in context.recent_mistakes[:3]
            ])
            parts.append(f"Recent Mistakes: {mistake_summary}")

        return "\n".join(parts)

    def _messages_to_dicts(
        self,
        messages: List[TutoringMessage],
    ) -> List[Dict[str, Any]]:
        """Convert TutoringMessage list to provider message format."""
        result = []
        for msg in messages:
            content = [{"type": "text", "text": msg.text}]
            # Image content handled by provider-specific formatters
            result.append({"role": msg.role, "content": content})
        return result

    async def tutor(
        self,
        mode: AITutorMode,
        context: TutoringContext,
        user_message: TutoringMessage,
        stream: bool = False,
    ) -> AsyncGenerator[str, None]:
        """Main multimodal tutoring method with retry and error handling."""

        if not self.provider:
            if AIProviderFactory.is_configured():
                self.provider = AIProviderFactory.get_provider()
            else:
                yield "AI tutoring is not configured. Please configure an AI provider (OpenAI, Anthropic, or Google) in the settings."
                return

        system_prompt = self._get_system_prompt(mode, context.subject_code)
        context_str = self._build_context(context)
        full_system_prompt = f"{system_prompt}\n\nContext:\n{context_str}"

        # Build conversation history
        messages: List[TutoringMessage] = []
        if context.conversation_history:
            for msg in context.conversation_history[-10:]:
                messages.append(TutoringMessage(
                    role=msg["role"],
                    text=msg.get("content", ""),
                ))
        messages.append(user_message)

        try:
            async for chunk in self.provider.generate(
                messages=messages,
                system_prompt=full_system_prompt,
                temperature=0.7,
                max_tokens=2000,
                stream=True,
            ):
                yield chunk
        except RateLimitError as e:
            logger.warning(f"ai_rate_limit provider={self.provider_name} error={str(e)[:200]}")
            yield "I'm experiencing high demand right now. Please try again in a moment."
        except APITimeoutError as e:
            logger.warning(f"ai_timeout provider={self.provider_name} error={str(e)[:200]}")
            yield "The AI tutor is taking longer than expected to respond. Please try again."
        except APIConnectionError as e:
            logger.warning(f"ai_connection_error provider={self.provider_name} error={str(e)[:200]}")
            yield "Unable to connect to the AI service. Please check your connection and try again."
        except APIError as e:
            logger.error(
                f"ai_api_error provider={self.provider_name} "
                f"status_code={getattr(e, 'status_code', None)} error={str(e)[:200]}"
            )
            yield "I apologize, but I encountered an error with the AI service. Please try again later."
        except Exception as e:
            logger.error(
                f"ai_unexpected_error provider={self.provider_name} error={str(e)[:200]}"
            )
            yield "I apologize, but I encountered an unexpected error. Please try again or contact support."

    async def generate_practice_questions(
        self,
        context: TutoringContext,
        count: int = 5,
        difficulty: str = "INTERMEDIATE",
    ) -> List[Dict[str, Any]]:
        """Generate practice questions for the current topic with retry."""
        if not self.provider:
            return []

        system_prompt = self._get_system_prompt(AITutorMode.PRACTICE, context.subject_code)
        context_str = self._build_context(context)

        prompt = f"""Create {count} practice questions for the topic: {context.curriculum_node.name if context.curriculum_node else 'current topic'}.

Context:
{context_str}

Requirements:
- Difficulty: {difficulty}
- Question types: Mix of MCQ, numerical, short answer, case-based
- Aligned with CBSE Class XI syllabus
- Include correct answers and explanations
- Vary difficulty levels

Return as JSON array with: type, stem, options (for MCQ), correct_answer, explanation, difficulty, marks, estimated_minutes"""

        async def _generate():
            return await self.provider.generate_completion(
                messages=[TutoringMessage(role="user", text=prompt)],
                system_prompt=system_prompt,
                temperature=0.7,
                max_tokens=3000,
            )

        try:
            response = await retry_ai_call(_generate)
            return json.loads(response)
        except json.JSONDecodeError as e:
            logger.error(f"ai_practice_json_error error={str(e)[:200]}")
            return []
        except Exception as e:
            logger.error(f"ai_practice_error error={str(e)[:200]}")
            return []

    async def evaluate_response(
        self,
        context: TutoringContext,
        question: Question,
        student_response: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Evaluate a student's response to a question with retry."""
        if not self.provider:
            return {"score": 0, "feedback": "AI not configured", "is_correct": False}

        system_prompt = self._get_system_prompt(AITutorMode.EVALUATE, context.subject_code)
        context_str = self._build_context(context)

        prompt = f"""Evaluate the student's response to this question:

Question: {question.stem}
Question Type: {question.type.value}
Correct Answer: {question.correct_answer}
Student Response: {json.dumps(student_response)}
Marks: {question.marks}

Context:
{context_str}

Provide evaluation as JSON with:
- score (number)
- max_score (number)
- is_correct (boolean)
- feedback (string)
- strengths (array of strings)
- improvements (array of strings)
- misconception (string or null)
- rubric_scores (object mapping criteria to scores)"""

        async def _generate():
            return await self.provider.generate_completion(
                messages=[TutoringMessage(role="user", text=prompt)],
                system_prompt=system_prompt,
                temperature=0.3,
                max_tokens=2000,
            )

        try:
            response = await retry_ai_call(_generate)
            return json.loads(response)
        except json.JSONDecodeError as e:
            logger.error(f"ai_evaluate_json_error error={str(e)[:200]}")
            return {
                "score": 0,
                "feedback": "Evaluation response could not be parsed. Please try again.",
                "is_correct": False,
                "strengths": [],
                "improvements": [],
                "misconception": None,
                "rubric_scores": {}
            }
        except Exception as e:
            logger.error(f"ai_evaluate_error error={str(e)[:200]}")
            return {
                "score": 0,
                "feedback": f"Evaluation error: {str(e)}",
                "is_correct": False,
                "strengths": [],
                "improvements": [],
                "misconception": None,
                "rubric_scores": {}
            }

    async def analyze_image(
        self,
        images: List[ImageContent],
        subject_code: Optional[str],
        question_text: Optional[str] = None,
    ) -> str:
        """Analyze uploaded images (textbook questions, handwritten solutions, diagrams)."""
        if not self.provider:
            return "AI not configured for image analysis."

        vision_cap = self.vision_capability
        if vision_cap == VisionCapability.NONE:
            return "This AI provider does not support image analysis. Please use a vision-capable provider (OpenAI GPT-4o, Claude 3, or Gemini)."

        subject_prompt = SUBJECT_SYSTEM_PROMPTS.get(subject_code, "") if subject_code else ""

        prompt_parts = []
        if question_text:
            prompt_parts.append(f"Student Question: {question_text}")
        prompt_parts.append(f"\nSubject: {subject_code or 'General'}")
        prompt_parts.append(f"\n{subject_prompt}")
        prompt_parts.append("\nPlease analyze the attached image(s) and provide a step-by-step explanation appropriate for CBSE Class XI level.")

        combined_text = "\n".join(prompt_parts)

        user_msg = TutoringMessage(
            role="user",
            text=combined_text,
            images=images,
        )

        try:
            response = await self.provider.generate_completion(
                messages=[user_msg],
                system_prompt=self._get_system_prompt(AITutorMode.ASK, subject_code),
                temperature=0.7,
                max_tokens=2000,
            )
            return response
        except Exception as e:
            logger.error(f"Image analysis error: {e}")
            return f"I apologize, but I couldn't analyze the image: {str(e)}"


# Global service instance
_ai_service: Optional[AITutoringService] = None


def get_ai_service() -> AITutoringService:
    global _ai_service
    if _ai_service is None:
        _ai_service = AITutoringService()
    return _ai_service
