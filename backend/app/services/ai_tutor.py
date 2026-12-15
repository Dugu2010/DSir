import os
import json
import logging
from typing import Optional, Dict, Any, List, AsyncGenerator
from enum import Enum
from dataclasses import dataclass
from abc import ABC, abstractmethod

from openai import AsyncOpenAI
from anthropic import AsyncAnthropic
import google.generativeai as genai

from app.core.config import settings
from app.models.ai_tutor import AITutorMode
from app.models.curriculum import CurriculumNode
from app.models.lesson import Lesson
from app.models.learner import LearnerProfile
from app.models.question import Question
from app.models.mistake import MistakeRecord

logger = logging.getLogger(__name__)


class AIProvider(ABC):
    """Abstract base class for AI providers."""
    
    @abstractmethod
    async def generate(
        self,
        messages: List[Dict[str, str]],
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> AsyncGenerator[str, None]:
        pass
    
    @abstractmethod
    async def generate_completion(
        self,
        messages: List[Dict[str, str]],
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        pass


class OpenAIProvider(AIProvider):
    """OpenAI provider implementation."""
    
    def __init__(self, api_key: str, model: str = "gpt-4o-mini"):
        self.client = AsyncOpenAI(api_key=api_key)
        self.model = model
    
    async def generate(
        self,
        messages: List[Dict[str, str]],
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> AsyncGenerator[str, None]:
        formatted_messages = [{"role": "system", "content": system_prompt}] + messages
        
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=formatted_messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=stream,
        )
        
        if stream:
            async for chunk in response:
                if chunk.choices[0].delta.content:
                    yield chunk.choices[0].delta.content
        else:
            yield response.choices[0].message.content or ""
    
    async def generate_completion(
        self,
        messages: List[Dict[str, str]],
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        result = ""
        async for chunk in self.generate(messages, system_prompt, temperature, max_tokens, stream=False):
            result += chunk
        return result


class AnthropicProvider(AIProvider):
    """Anthropic Claude provider implementation."""
    
    def __init__(self, api_key: str, model: str = "claude-3-haiku-20240307"):
        self.client = AsyncAnthropic(api_key=api_key)
        self.model = model
    
    async def generate(
        self,
        messages: List[Dict[str, str]],
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> AsyncGenerator[str, None]:
        formatted_messages = []
        for msg in messages:
            formatted_messages.append({
                "role": msg["role"],
                "content": msg["content"]
            })
        
        if stream:
            async with self.client.messages.stream(
                model=self.model,
                system=system_prompt,
                messages=formatted_messages,
                temperature=temperature,
                max_tokens=max_tokens,
            ) as stream:
                async for text in stream.text_stream:
                    yield text
        else:
            response = await self.client.messages.create(
                model=self.model,
                system=system_prompt,
                messages=formatted_messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            yield response.content[0].text if response.content else ""
    
    async def generate_completion(
        self,
        messages: List[Dict[str, str]],
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        result = ""
        async for chunk in self.generate(messages, system_prompt, temperature, max_tokens, stream=False):
            result += chunk
        return result


class GoogleProvider(AIProvider):
    """Google Gemini provider implementation."""
    
    def __init__(self, api_key: str, model: str = "gemini-1.5-flash"):
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)
    
    async def generate(
        self,
        messages: List[Dict[str, str]],
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
        stream: bool = False,
    ) -> AsyncGenerator[str, None]:
        # Combine system prompt with first user message
        full_prompt = f"{system_prompt}\n\n"
        for msg in messages:
            role = "User" if msg["role"] == "user" else "Assistant"
            full_prompt += f"{role}: {msg['content']}\n"
        
        generation_config = genai.types.GenerationConfig(
            temperature=temperature,
            max_output_tokens=max_tokens,
        )
        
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
    
    async def generate_completion(
        self,
        messages: List[Dict[str, str]],
        system_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 2000,
    ) -> str:
        result = ""
        async for chunk in self.generate(messages, system_prompt, temperature, max_tokens, stream=False):
            result += chunk
        return result


class AIProviderFactory:
    """Factory for creating AI providers."""
    
    _providers: Dict[str, AIProvider] = {}
    
    @classmethod
    def get_provider(cls, provider_name: str = None) -> Optional[AIProvider]:
        provider_name = provider_name or settings.DEFAULT_AI_PROVIDER
        
        if provider_name in cls._providers:
            return cls._providers[provider_name]
        
        provider = None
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
    
    def __post_init__(self):
        if self.recent_mistakes is None:
            self.recent_mistakes = []
        if self.conversation_history is None:
            self.conversation_history = []


class AITutoringService:
    """Main AI tutoring service with multiple modes."""
    
    # System prompts for different modes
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
    
    def _get_system_prompt(self, mode: AITutorMode) -> str:
        prompts = {
            AITutorMode.TEACH: self.TEACH_PROMPT,
            AITutorMode.ASK: self.ASK_PROMPT,
            AITutorMode.HINT: self.HINT_PROMPT,
            AITutorMode.PRACTICE: self.PRACTICE_PROMPT,
            AITutorMode.EVALUATE: self.EVALUATE_PROMPT,
            AITutorMode.REVISION: self.REVISION_PROMPT,
            AITutorMode.EXAM_MENTOR: self.EXAM_MENTOR_PROMPT,
        }
        return prompts.get(mode, self.TEACH_PROMPT)
    
    def _build_context(self, context: TutoringContext) -> str:
        """Build context string for the AI."""
        parts = []
        
        parts.append(f"Student: Class {context.learner.current_class} {context.learner.stream} ({context.learner.board})")
        parts.append(f"Subjects: {', '.join([s.value for s in context.learner.subjects])}")
        
        if context.curriculum_node:
            parts.append(f"Current Topic: {context.curriculum_node.name} ({context.curriculum_node.type.value})")
            parts.append(f"Chapter: {context.curriculum_node.name}")
        
        if context.lesson:
            parts.append(f"Current Lesson: {context.lesson.title}")
            parts.append(f"Lesson Objectives: {', '.join(context.lesson.learning_objectives)}")
        
        if context.current_question:
            parts.append(f"Current Question: {context.current_question.stem}")
        
        if context.mastery_level:
            parts.append(f"Current Mastery: {context.mastery_level}")
        
        if context.recent_mistakes:
            mistake_summary = "; ".join([
                f"{m.category.value}: {m.explanation[:100]}"
                for m in context.recent_mistakes[:3]
            ])
            parts.append(f"Recent Mistakes: {mistake_summary}")
        
        return "\n".join(parts)
    
    async def tutor(
        self,
        mode: AITutorMode,
        context: TutoringContext,
        user_message: str,
        stream: bool = False,
    ) -> AsyncGenerator[str, None]:
        """Main tutoring method."""
        
        if not self.provider:
            if AIProviderFactory.is_configured():
                self.provider = AIProviderFactory.get_provider()
            else:
                yield "AI tutoring is not configured. Please configure an AI provider (OpenAI, Anthropic, or Google) in the settings."
                return
        
        system_prompt = self._get_system_prompt(mode)
        context_str = self._build_context(context)
        
        full_system_prompt = f"{system_prompt}\n\nContext:\n{context_str}"
        
        # Build conversation history
        messages = []
        if context.conversation_history:
            for msg in context.conversation_history[-10:]:  # Last 10 messages
                messages.append({"role": msg["role"], "content": msg["content"]})
        
        messages.append({"role": "user", "content": user_message})
        
        try:
            async for chunk in self.provider.generate(
                messages=messages,
                system_prompt=full_system_prompt,
                temperature=0.7,
                max_tokens=2000,
                stream=True,
            ):
                yield chunk
        except Exception as e:
            logger.error(f"AI provider error: {e}")
            yield f"I apologize, but I encountered an error: {str(e)}. Please try again or contact support."
    
    async def generate_practice_questions(
        self,
        context: TutoringContext,
        count: int = 5,
        difficulty: str = "INTERMEDIATE",
    ) -> List[Dict[str, Any]]:
        """Generate practice questions for the current topic."""
        if not self.provider:
            return []
        
        system_prompt = self.PRACTICE_PROMPT
        context_str = self._build_context(context)
        
        prompt = f"""Create {count} practice questions for the topic: {context.curriculum_node.name if context.curriculum_node else 'current topic'}.
        
Context:
{self._build_context(context)}

Requirements:
- Difficulty: {difficulty}
- Question types: Mix of MCQ, numerical, short answer, case-based
- Aligned with CBSE Class XI syllabus
- Include correct answers and explanations
- Vary difficulty levels

Return as JSON array with: type, stem, options (for MCQ), correct_answer, explanation, difficulty, marks, estimated_minutes"""
        
        try:
            response = await self.provider.generate_completion(
                messages=[{"role": "user", "content": prompt}],
                system_prompt=system_prompt,
                temperature=0.7,
                max_tokens=3000,
            )
            
            # Parse JSON response
            import json
            return json.loads(response)
        except Exception as e:
            logger.error(f"Error generating practice questions: {e}")
            return []
    
    async def evaluate_response(
        self,
        context: TutoringContext,
        question: Question,
        student_response: Dict[str, Any],
    ) -> Dict[str, Any]:
        """Evaluate a student's response to a question."""
        if not self.provider:
            return {"score": 0, "feedback": "AI not configured", "is_correct": False}
        
        system_prompt = self.EVALUATE_PROMPT
        context_str = self._build_context(context)
        
        prompt = f"""Evaluate the student's response to this question:

Question: {question.stem}
Question Type: {question.type.value}
Correct Answer: {question.correct_answer}
Student Response: {json.dumps(student_response)}
Marks: {question.marks}

Context:
{self._build_context(context)}

Provide evaluation as JSON with:
- score (number)
- max_score (number)
- is_correct (boolean)
- feedback (string)
- strengths (array of strings)
- improvements (array of strings)
- misconception (string or null)
- rubric_scores (object mapping criteria to scores)"""
        
        try:
            response = await self.provider.generate_completion(
                messages=[{"role": "user", "content": prompt}],
                system_prompt=system_prompt,
                temperature=0.3,
                max_tokens=2000,
            )
            
            import json
            return json.loads(response)
        except Exception as e:
            logger.error(f"Error evaluating response: {e}")
            return {
                "score": 0,
                "feedback": f"Evaluation error: {str(e)}",
                "is_correct": False,
                "strengths": [],
                "improvements": [],
                "misconception": None,
                "rubric_scores": {}
            }


# Global service instance
_ai_service: Optional[AITutoringService] = None


def get_ai_service() -> AITutoringService:
    global _ai_service
    if _ai_service is None:
        _ai_service = AITutoringService()
    return _ai_service


# Global service instance
_ai_service: Optional[AITutoringService] = None


def get_ai_service() -> AITutoringService:
    global _ai_service
    if _ai_service is None:
        _ai_service = AITutoringService()
    return _ai_service