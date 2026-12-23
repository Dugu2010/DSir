"""Tests for authentication utilities (no database required)."""

import os
from datetime import timedelta

import pytest
from jose import jwt

# Set a fixed SECRET_KEY before importing auth module so JWT tests are deterministic
os.environ["ENVIRONMENT"] = "development"
os.environ["SECRET_KEY"] = "test-secret-key-for-jwt-tests-do-not-use-in-production"

from app.api.v1.endpoints.auth import (  # noqa: E402
    verify_password,
    get_password_hash,
    create_access_token,
)

from app.core.config import Settings  # noqa: E402


def test_verify_password_correct():
    """verify_password should return True for matching password/hash."""
    hashed = get_password_hash("testpassword123")
    assert verify_password("testpassword123", hashed) is True


def test_verify_password_incorrect():
    """verify_password should return False for non-matching password."""
    hashed = get_password_hash("testpassword123")
    assert verify_password("wrongpassword", hashed) is False


def test_verify_password_empty_hash():
    """verify_password should raise on empty hash (invalid input)."""
    with pytest.raises(Exception):
        verify_password("password", "")


def test_get_password_hash_produces_different_hashes():
    """Bcrypt should produce different hashes for the same password."""
    h1 = get_password_hash("samepassword")
    h2 = get_password_hash("samepassword")
    assert h1 != h2  # bcrypt salts make each hash unique


def test_create_access_token_structure():
    """create_access_token should produce a valid JWT with expected claims."""
    token = create_access_token(
        data={"sub": "test-user-id"},
        expires_delta=timedelta(minutes=30),
    )

    assert isinstance(token, str)
    assert len(token) > 0

    # Decode without signature verification to check structure
    payload = jwt.decode(
        token,
        "test-secret-key-for-jwt-tests-do-not-use-in-production",
        algorithms=["HS256"],
        options={"verify_signature": False},
    )
    assert payload["sub"] == "test-user-id"
    assert "exp" in payload


def test_create_access_token_default_expiry():
    """create_access_token should use default expiry when none provided."""
    token = create_access_token(data={"sub": "user-1"})
    payload = jwt.decode(
        token,
        "test-secret-key-for-jwt-tests-do-not-use-in-production",
        algorithms=["HS256"],
        options={"verify_signature": False},
    )

    expected_exp_delta = timedelta(minutes=60 * 24 * 7)  # ACCESS_TOKEN_EXPIRE_MINUTES
    import time as time_module
    expected_exp = int(time_module.time()) + int(expected_exp_delta.total_seconds())
    assert abs(payload["exp"] - expected_exp) < 60  # within 1 minute tolerance


def test_password_hash_meets_minimum_length():
    """Password hashing should work with various password lengths."""
    short_hash = get_password_hash("a")
    # bcrypt limits passwords to 72 bytes
    long_pw = "a" * 1000
    long_hash = get_password_hash(long_pw[:72])
    assert verify_password("a", short_hash) is True
    assert verify_password(long_pw[:72], long_hash) is True
