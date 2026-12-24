"""Pytest configuration and fixtures for DSir backend tests."""

import asyncio
import os
import sys
from typing import AsyncGenerator, Generator

import pytest
from httpx import ASGITransport, AsyncClient

# Ensure backend app is on path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.core.config import settings  # noqa: E402

pytestmark = pytest.mark.asyncio


@pytest.fixture(scope="session")
def event_loop() -> Generator:
    """Create an instance of the default event loop for each test session."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


@pytest.fixture
def test_settings() -> dict:
    """Return test-safe settings overrides."""
    return {
        "ENVIRONMENT": "development",
        "SECRET_KEY": "test-secret-key-do-not-use-in-production",
        "DATABASE_URL": "postgresql+asyncpg://dsir:dsir@localhost:5432/dsir_test",
        "CORS_ORIGINS": ["http://localhost:3000"],
        "DEMO_MODE": False,
    }


@pytest.fixture
async def async_client() -> AsyncGenerator[AsyncClient, None]:
    """Create an async HTTP test client for the FastAPI app.

    NOTE: Integration tests against real endpoints require a running PostgreSQL
    database. This fixture provides the client but tests should be written to
    handle connection failures gracefully or use mocked database sessions.
    """
    from app.main import app

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as client:
        yield client
