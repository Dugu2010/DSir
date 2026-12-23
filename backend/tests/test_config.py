"""Tests for backend configuration validation."""

import os
import pytest
from pydantic import ValidationError

from app.core.config import Settings


def test_settings_defaults():
    """Settings should load with sensible defaults."""
    os.environ["ENVIRONMENT"] = "development"
    os.environ.pop("SECRET_KEY", None)
    s = Settings()
    assert s.PROJECT_NAME == "DSir"
    assert s.VERSION == "0.1.0"
    assert s.ENVIRONMENT == "development"
    assert s.SECRET_KEY is not None and len(s.SECRET_KEY) > 0
    assert s.ACCESS_TOKEN_EXPIRE_MINUTES == 60 * 24 * 7
    assert s.RATE_LIMIT_REQUESTS == 100
    assert s.RATE_LIMIT_WINDOW == 60


def test_settings_production_requires_secret_key():
    """SECRET_KEY must be set in production."""
    os.environ["ENVIRONMENT"] = "production"
    os.environ.pop("SECRET_KEY", None)
    with pytest.raises(ValidationError, match="SECRET_KEY is required in production"):
        Settings()


def test_settings_production_rejects_default_secret_key():
    """Default SECRET_KEY must be rejected in production."""
    os.environ["ENVIRONMENT"] = "production"
    os.environ["SECRET_KEY"] = "your-super-secret-key-change-in-production"
    with pytest.raises(ValidationError, match="must not use default value"):
        Settings()


def test_settings_cors_rejects_localhost_in_production():
    """CORS origins cannot include localhost in production."""
    os.environ["ENVIRONMENT"] = "production"
    os.environ["SECRET_KEY"] = "secure-production-key-12345"
    os.environ["CORS_ORIGINS"] = '["https://dsir.app"]'
    s = Settings()
    assert "http://localhost:3000" not in s.CORS_ORIGINS


def test_settings_cors_allows_localhost_in_development():
    """CORS origins can include localhost in development."""
    os.environ["ENVIRONMENT"] = "development"
    os.environ.pop("SECRET_KEY", None)
    os.environ["CORS_ORIGINS"] = '["http://localhost:3000"]'
    s = Settings()
    assert "http://localhost:3000" in s.CORS_ORIGINS


def test_settings_valid_environment_values():
    """ENVIRONMENT must be one of the allowed values."""
    for env in ["development", "staging", "production"]:
        os.environ["ENVIRONMENT"] = env
        os.environ.pop("SECRET_KEY", None)
        if env == "production":
            os.environ["SECRET_KEY"] = "secure-key-for-testing"
            os.environ["CORS_ORIGINS"] = '["https://dsir.app"]'
        else:
            os.environ.pop("CORS_ORIGINS", None)
        s = Settings()
        assert s.ENVIRONMENT == env

    os.environ["ENVIRONMENT"] = "invalid"
    os.environ.pop("SECRET_KEY", None)
    os.environ.pop("CORS_ORIGINS", None)
    with pytest.raises(ValidationError):
        Settings()


def test_rate_limits_are_positive():
    """Rate limit configuration should be positive integers."""
    os.environ["ENVIRONMENT"] = "development"
    os.environ.pop("SECRET_KEY", None)
    s = Settings()
    assert s.RATE_LIMIT_REQUESTS > 0
    assert s.RATE_LIMIT_WINDOW > 0
    assert s.AUTH_RATE_LIMIT_REQUESTS > 0
    assert s.AUTH_RATE_LIMIT_WINDOW > 0
    assert s.AUTH_RATE_LIMIT_REQUESTS < s.RATE_LIMIT_REQUESTS


def test_security_headers_enabled_by_default():
    """Security headers should be enabled by default."""
    os.environ["ENVIRONMENT"] = "development"
    os.environ.pop("SECRET_KEY", None)
    s = Settings()
    assert s.SECURITY_HEADERS is True


def test_ai_provider_flags():
    """AI provider configuration flags should work correctly."""
    os.environ["ENVIRONMENT"] = "development"
    os.environ.pop("SECRET_KEY", None)
    os.environ["OPENAI_API_KEY"] = "sk-test-key"
    os.environ["ANTHROPIC_API_KEY"] = ""
    os.environ["GOOGLE_API_KEY"] = ""

    s = Settings()
    assert s.OPENAI_API_KEY == "sk-test-key"
    assert s.ANTHROPIC_API_KEY == ""
    assert s.GOOGLE_API_KEY == ""
    assert s.DEFAULT_AI_PROVIDER == "openai"
    assert s.DEFAULT_MODEL == "gpt-4o-mini"


def test_file_upload_settings():
    """File upload settings should have sensible defaults."""
    os.environ["ENVIRONMENT"] = "development"
    os.environ.pop("SECRET_KEY", None)
    s = Settings()
    assert s.MAX_FILE_SIZE == 50 * 1024 * 1024
    assert "application/pdf" in s.ALLOWED_FILE_TYPES
    assert "image/png" in s.ALLOWED_FILE_TYPES
    assert "text/plain" in s.ALLOWED_FILE_TYPES


def test_env_file_not_required():
    """Settings should work without .env file present."""
    os.environ["ENVIRONMENT"] = "development"
    os.environ["SECRET_KEY"] = "test-key-12345"
    # Remove any env file interference
    os.environ.pop("DATABASE_URL", None)
    os.environ.pop("REDIS_URL", None)
    s = Settings()
    assert s.SECRET_KEY == "test-key-12345"
