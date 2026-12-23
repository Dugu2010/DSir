"""Tests for AI tutor service (no external API required)."""

import os
from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from app.core.config import Settings  # noqa: E402
from app.services.ai_tutor import (  # noqa: E402
    AIProviderFactory,
    AITutoringService,
    TutoringContext,
    OpenAIProvider,
    AnthropicProvider,
    GoogleProvider,
)
from app.models.ai_tutor import AITutorMode
from app.models.learner import LearnerProfile
from app.models.enums import EducationBoard, SubjectCode


def test_ai_provider_factory_returns_none_when_unconfigured():
    """Factory should return None when no API keys are configured."""
    s = Settings(ENVIRONMENT="development", SECRET_KEY="test-key")
    assert s.OPENAI_API_KEY is None
    assert s.ANTHROPIC_API_KEY is None
    assert s.GOOGLE_API_KEY is None

    AIProviderFactory._providers = {}

    provider = AIProviderFactory.get_provider("openai")
    assert provider is None

    provider = AIProviderFactory.get_provider("anthropic")
    assert provider is None

    provider = AIProviderFactory.get_provider("google")
    assert provider is None


def test_ai_provider_factory_is_configured():
    """is_configured should reflect API key presence."""
    s = Settings(
        ENVIRONMENT="development",
        SECRET_KEY="test-key",
        OPENAI_API_KEY="sk-test-key",
        ANTHROPIC_API_KEY="",
        GOOGLE_API_KEY="",
    )

    # Temporarily patch the module-level settings
    import app.services.ai_tutor as ai_service_module
    original_settings = ai_service_module.settings
    ai_service_module.settings = s
    AIProviderFactory._providers = {}

    try:
        assert AIProviderFactory.is_configured("openai") is True
        assert AIProviderFactory.is_configured("anthropic") is False
        assert AIProviderFactory.is_configured("google") is False
    finally:
        ai_service_module.settings = original_settings
        AIProviderFactory._providers = {}


def test_tutoring_context_defaults():
    """TutoringContext should have sensible defaults."""
    learner = LearnerProfile(
        id="test-id",
        user_id="user-id",
        name="Test Student",
        email="test@example.com",
        board=EducationBoard.CBSE,
        current_class=11,
        academic_session="2026-27",
        stream="COMMERCE",
        subjects=[SubjectCode.ACCOUNTANCY],
        preferences={},
        onboarding_completed=False,
    )

    context = TutoringContext(learner=learner)
    assert context.learner == learner
    assert context.curriculum_node is None
    assert context.lesson is None
    assert context.current_question is None
    assert context.recent_mistakes == []
    assert context.mastery_level is None
    assert context.conversation_history == []


def test_tutoring_context_with_optional_fields():
    """TutoringContext should accept optional fields."""
    learner = LearnerProfile(
        id="test-id",
        user_id="user-id",
        name="Test Student",
        email="test@example.com",
        board=EducationBoard.CBSE,
        current_class=11,
        academic_session="2026-27",
        stream="COMMERCE",
        subjects=[SubjectCode.ACCOUNTANCY],
        preferences={},
        onboarding_completed=False,
    )

    context = TutoringContext(
        learner=learner,
        mastery_level="PROFICIENT",
        conversation_history=[{"role": "user", "content": "Hello"}],
    )
    assert context.mastery_level == "PROFICIENT"
    assert len(context.conversation_history) == 1


def test_ai_tutor_service_modes():
    """AITutoringService should have all mode prompts defined."""
    os.environ["ENVIRONMENT"] = "development"
    os.environ.pop("SECRET_KEY", None)
    os.environ["OPENAI_API_KEY"] = ""
    os.environ["ANTHROPIC_API_KEY"] = ""
    os.environ["GOOGLE_API_KEY"] = ""

    service = AITutoringService()

    assert service.provider is None

    # Check all modes have prompts
    for mode in AITutorMode:
        prompt = service._get_system_prompt(mode)
        assert isinstance(prompt, str)
        assert len(prompt) > 0


def test_build_context_includes_learner_info():
    """_build_context should include learner information."""
    learner = LearnerProfile(
        id="test-id",
        user_id="user-id",
        name="Test Student",
        email="test@example.com",
        board=EducationBoard.CBSE,
        current_class=11,
        academic_session="2026-27",
        stream="COMMERCE",
        subjects=[SubjectCode.ACCOUNTANCY, SubjectCode.ECONOMICS],
        preferences={},
        onboarding_completed=False,
    )

    service = AITutoringService()
    context = TutoringContext(learner=learner)
    context_str = service._build_context(context)

    assert "Class 11" in context_str
    assert "COMMERCE" in context_str
    assert "CBSE" in context_str
    assert "ACCOUNTANCY" in context_str
    assert "ECONOMICS" in context_str


def test_map_mode_function():
    """map_mode should correctly map strings to service modes."""
    from app.api.v1.endpoints.ai_tutor import map_mode

    assert map_mode("TEACH") == AITutorMode.TEACH
    assert map_mode("ASK") == AITutorMode.ASK
    assert map_mode("HINT") == AITutorMode.HINT
    assert map_mode("PRACTICE") == AITutorMode.PRACTICE
    assert map_mode("EVALUATE") == AITutorMode.EVALUATE
    assert map_mode("REVISION") == AITutorMode.REVISION
    assert map_mode("EXAM_MENTOR") == AITutorMode.EXAM_MENTOR
    assert map_mode("invalid") == AITutorMode.ASK  # default fallback
    assert map_mode("teach") == AITutorMode.TEACH  # case insensitive via .upper()
