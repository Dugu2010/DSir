"""Tests for AI service reliability: timeouts, retries, error handling."""

import asyncio
from unittest.mock import AsyncMock

import pytest

from app.services.ai_tutor import (
    AI_REQUEST_TIMEOUT,
    AI_MAX_RETRIES,
    AI_RETRY_BASE_DELAY,
    is_retryable_error,
    retry_ai_call,
    OpenAIProvider,
    AnthropicProvider,
    GoogleProvider,
    AITutoringService,
    TutoringMessage,
    VisionCapability,
    AIProviderFactory,
    TutoringContext,
)

from openai import APITimeoutError, APIConnectionError, APIError
from app.models.ai_tutor import AITutorMode
from app.models.learner import LearnerProfile


class MockRetryableError(Exception):
    pass


@pytest.mark.asyncio
async def test_is_retryable_rate_limit():
    """RateLimitError should be retryable."""
    from openai import RateLimitError
    exc = RateLimitError("rate limited", response=AsyncMock(), body=None)
    assert is_retryable_error(exc) is True


@pytest.mark.asyncio
async def test_is_retryable_timeout():
    """APITimeoutError should be retryable."""
    exc = APITimeoutError(request=AsyncMock())
    assert is_retryable_error(exc) is True


@pytest.mark.asyncio
async def test_is_retryable_connection_error():
    """APIConnectionError should be retryable."""
    exc = APIConnectionError(request=AsyncMock())
    assert is_retryable_error(exc) is True


@pytest.mark.asyncio
async def test_is_retryable_api_error_5xx():
    """APIError with 5xx status code should be retryable."""
    class MockAPIError5xx:
        status_code = 503
    exc = MockAPIError5xx()
    assert is_retryable_error(exc) is True


@pytest.mark.asyncio
async def test_is_not_retryable_4xx():
    """APIError with 4xx status code (non-429) should not be retryable."""
    class MockAPIError4xx:
        status_code = 400
    exc = MockAPIError4xx()
    assert is_retryable_error(exc) is False


@pytest.mark.asyncio
async def test_is_not_retryable_unknown_exception():
    """Unknown exception types should not be retryable."""
    exc = ValueError("something went wrong")
    assert is_retryable_error(exc) is False


@pytest.mark.asyncio
async def test_retry_ai_call_succeeds_first_try():
    """Function that succeeds on first try should return immediately."""
    call_count = 0

    async def func():
        nonlocal call_count
        call_count += 1
        return "success"

    result = await retry_ai_call(func)
    assert result == "success"
    assert call_count == 1


@pytest.mark.asyncio
async def test_retry_ai_call_retries_on_api_timeout():
    """Function that fails on APITimeoutError then succeeds should retry."""
    call_count = 0

    async def func():
        nonlocal call_count
        call_count += 1
        if call_count < 3:
            raise APITimeoutError(request=AsyncMock())
        return "success"

    result = await retry_ai_call(func, max_retries=3, base_delay=0.01)
    assert result == "success"
    assert call_count == 3


@pytest.mark.asyncio
async def test_retry_ai_call_exhausts_retries():
    """Function that always fails should raise after max retries."""
    call_count = 0

    async def func():
        nonlocal call_count
        call_count += 1
        raise APITimeoutError(request=AsyncMock())

    with pytest.raises(APITimeoutError):
        await retry_ai_call(func, max_retries=2, base_delay=0.01)
    assert call_count == 3  # initial + 2 retries


@pytest.mark.asyncio
async def test_retry_ai_call_no_retry_on_4xx():
    """Non-retryable errors should not trigger retries."""
    call_count = 0

    async def func():
        nonlocal call_count
        call_count += 1
        class MockErr:
            status_code = 400
        raise MockErr()

    with pytest.raises(Exception):
        await retry_ai_call(func, max_retries=3, base_delay=0.01)
    assert call_count == 1  # no retries


def test_ai_request_timeout_is_reasonable():
    """AI request timeout should be sufficient for AI responses."""
    assert AI_REQUEST_TIMEOUT >= 30


def test_ai_max_retries_is_reasonable():
    """Max retries should be at least 2."""
    assert AI_MAX_RETRIES >= 2


def test_ai_retry_base_delay_is_positive():
    """Base delay should be positive."""
    assert AI_RETRY_BASE_DELAY > 0


@pytest.mark.asyncio
async def test_ai_tutor_service_handles_missing_provider():
    """Service should degrade gracefully when no AI provider is configured."""
    service = AITutoringService()
    service.provider = None

    # Create a minimal context
    context = TutoringContext(
        learner=LearnerProfile(
            id="test-id",
            user_id="test-user-id",
            name="Test",
            email="test@example.com",
            board="CBSE",
            current_class=11,
            academic_session="2026-27",
            stream="COMMERCE",
            subjects=[],
            preferences={},
            onboarding_completed=False,
        )
    )

    messages = []
    async for chunk in service.tutor(
        mode=AITutorMode.ASK,
        context=context,
        user_message=TutoringMessage(role="user", text="Hello"),
        stream=True,
    ):
        messages.append(chunk)

    assert len(messages) > 0
    assert "not configured" in messages[0].lower()


@pytest.mark.asyncio
async def test_ai_tutor_service_handles_provider_error():
    """Service should handle provider errors gracefully."""
    service = AITutoringService()

    class FailingProvider:
        vision_capability = VisionCapability.NONE

        async def generate(self, messages, system_prompt, temperature=0.7, max_tokens=2000, stream=False):
            raise APIError("API failure", request=AsyncMock(), body=None)

    service.provider = FailingProvider()

    context = TutoringContext(
        learner=LearnerProfile(
            id="test-id",
            user_id="test-user-id",
            name="Test",
            email="test@example.com",
            board="CBSE",
            current_class=11,
            academic_session="2026-27",
            stream="COMMERCE",
            subjects=[],
            preferences={},
            onboarding_completed=False,
        )
    )

    messages = []
    async for chunk in service.tutor(
        mode=AITutorMode.ASK,
        context=context,
        user_message=TutoringMessage(role="user", text="Hello"),
        stream=True,
    ):
        messages.append(chunk)

    assert len(messages) > 0
    combined = " ".join(messages).lower()
    assert "error" in combined or "apologize" in combined


def test_vision_capability_detection():
    """Vision capability detection should work for all providers."""
    from app.services.ai_tutor import get_vision_capability, supports_vision

    assert get_vision_capability("openai") == VisionCapability.FULL
    assert get_vision_capability("anthropic") == VisionCapability.FULL
    assert get_vision_capability("google") == VisionCapability.FULL
    assert supports_vision("openai") is True
    assert supports_vision("anthropic") is True
    assert supports_vision("google") is True


def test_ai_request_timeout_constant():
    """AI_REQUEST_TIMEOUT should be importable and have a sensible value."""
    assert isinstance(AI_REQUEST_TIMEOUT, float)
    assert AI_REQUEST_TIMEOUT > 0


def test_ai_provider_factory_returns_none_when_unconfigured():
    """Factory should return None for unconfigured providers."""
    original_providers = AIProviderFactory._providers.copy()
    AIProviderFactory._providers = {}

    result = AIProviderFactory.get_provider("nonexistent")
    assert result is None

    AIProviderFactory._providers = original_providers
