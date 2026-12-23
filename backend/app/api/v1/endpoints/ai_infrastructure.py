"""
AI Infrastructure endpoints:
- BYOK (Bring Your Own Key) management
- Usage tracking and cost controls
- Provider fallback configuration
"""

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime, timezone, timedelta
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession
from passlib.context import CryptContext

from app.core.database import get_db
from app.api.v1.endpoints.auth import get_current_user_id
from app.models.user import ApiKey
from app.models.learner import LearnerProfile
from app.core.config import settings
from app.services.ai_tutor import (
    AIProviderFactory, get_vision_capability, supports_vision, VisionCapability,
)

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


# ============================================================================
# BYOK Key Management
# ============================================================================

class ApiKeyCreate(BaseModel):
    name: str
    provider: str  # openai, anthropic, google
    api_key: str  # The actual API key (will be hashed before storage)


class ApiKeyResponse(BaseModel):
    id: str
    name: str
    provider: str
    is_active: bool
    last_used_at: Optional[str] = None
    expires_at: Optional[str] = None
    created_at: str


class ApiKeyMasked(BaseModel):
    id: str
    name: str
    provider: str
    key_masked: str  # Only last 4 chars visible
    is_active: bool


def mask_key(key: str) -> str:
    """Mask an API key showing only last 4 characters."""
    if len(key) <= 8:
        return "*" * len(key)
    return "*" * (len(key) - 4) + key[-4:]


@router.post("/ai/keys", response_model=ApiKeyResponse)
async def create_api_key(
    key_data: ApiKeyCreate,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Store a user's AI provider API key (BYOK). Key is hashed before storage."""
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    # Validate provider
    valid_providers = ["openai", "anthropic", "google"]
    if key_data.provider not in valid_providers:
        raise HTTPException(status_code=400, detail=f"Invalid provider. Must be one of: {valid_providers}")

    # Hash the key for storage (we don't store plaintext)
    key_hash = pwd_context.hash(key_data.api_key)

    # Deactivate any existing key with same name+provider for this user
    await db.execute(
        select(ApiKey).where(
            ApiKey.user_id == learner.id,
            ApiKey.name == key_data.name,
            ApiKey.provider == key_data.provider,
        )
    )
    existing = (await db.execute(
        select(ApiKey).where(
            ApiKey.user_id == learner.id,
            ApiKey.name == key_data.name,
            ApiKey.provider == key_data.provider,
        )
    )).scalars().all()
    for ek in existing:
        ek.is_active = False

    api_key = ApiKey(
        user_id=learner.id,
        name=key_data.name,
        key_hash=key_hash,
        provider=key_data.provider,
        is_active=True,
    )
    db.add(api_key)
    await db.commit()
    await db.refresh(api_key)

    return ApiKeyResponse(
        id=str(api_key.id),
        name=api_key.name,
        provider=api_key.provider,
        is_active=api_key.is_active,
        last_used_at=api_key.last_used_at.isoformat() if api_key.last_used_at else None,
        expires_at=api_key.expires_at.isoformat() if api_key.expires_at else None,
        created_at=api_key.created_at.isoformat(),
    )


@router.get("/ai/keys", response_model=List[ApiKeyMasked])
async def list_api_keys(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """List user's stored API keys (masked)."""
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    result = await db.execute(
        select(ApiKey).where(ApiKey.user_id == learner.id).order_by(ApiKey.created_at.desc())
    )
    keys = result.scalars().all()

    return [
        ApiKeyMasked(
            id=str(k.id),
            name=k.name,
            provider=k.provider,
            key_masked=mask_key(k.key_hash),  # Note: key_hash is hashed, mask shows it's stored
            is_active=k.is_active,
        )
        for k in keys
    ]


@router.delete("/ai/keys/{key_id}")
async def delete_api_key(
    key_id: str,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Delete a stored API key."""
    import uuid as uuid_module

    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    result = await db.execute(
        select(ApiKey).where(ApiKey.id == key_id, ApiKey.user_id == learner.id)
    )
    key = result.scalar_one_or_none()
    if not key:
        raise HTTPException(status_code=404, detail="API key not found")

    await db.delete(key)
    await db.commit()

    return {"success": True, "key_id": key_id}


# ============================================================================
# Provider Status & Vision Capabilities
# ============================================================================

class ProviderStatus(BaseModel):
    name: str
    configured: bool
    vision_capability: str
    supports_vision: bool
    default_model: str


@router.get("/ai/providers", response_model=List[ProviderStatus])
async def list_providers():
    """List available AI providers and their configuration status."""
    providers = [
        {
            "name": "openai",
            "configured": bool(settings.OPENAI_API_KEY),
            "vision_capability": VisionCapability.FULL.value,
            "supports_vision": True,
            "default_model": settings.DEFAULT_MODEL,
        },
        {
            "name": "anthropic",
            "configured": bool(settings.ANTHROPIC_API_KEY),
            "vision_capability": VisionCapability.FULL.value,
            "supports_vision": True,
            "default_model": "claude-3-haiku-20240307",
        },
        {
            "name": "google",
            "configured": bool(settings.GOOGLE_API_KEY),
            "vision_capability": VisionCapability.FULL.value,
            "supports_vision": True,
            "default_model": "gemini-1.5-flash",
        },
    ]
    return providers


@router.get("/ai/vision-capabilities")
async def get_ai_vision_capabilities():
    """Return the vision capability of the default provider."""
    provider = settings.DEFAULT_AI_PROVIDER
    capability = get_vision_capability(provider)
    return {
        "provider": provider,
        "supports_vision": supports_vision(provider),
        "capability": capability.value,
    }


# ============================================================================
# Usage Tracking & Cost Controls
# ============================================================================

class UsageStats(BaseModel):
    total_requests: int
    total_tokens_estimated: int
    estimated_cost_usd: float
    requests_today: int
    requests_this_week: int
    requests_this_month: int
    by_provider: dict[str, int]
    by_model: dict[str, int]


# Simple in-memory usage tracking (in production, use a proper metrics store)
_usage_store: dict = {}


def _track_usage(user_id: str, provider: str, model: str, tokens_estimated: int = 0):
    """Track AI usage for cost controls."""
    now = datetime.now(timezone.utc)
    today = now.date().isoformat()
    week = (now - timedelta(days=now.weekday())).date().isoformat()
    month = now.replace(day=1).date().isoformat()

    key = user_id
    if key not in _usage_store:
        _usage_store[key] = []

    _usage_store[key].append({
        "timestamp": now.isoformat(),
        "provider": provider,
        "model": model,
        "tokens_estimated": tokens_estimated,
        "date": today,
        "week": week,
        "month": month,
    })

    # Keep only last 1000 entries per user
    if len(_usage_store[key]) > 1000:
        _usage_store[key] = _usage_store[key][-1000:]


@router.get("/ai/usage", response_model=UsageStats)
async def get_usage_stats(
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Get AI usage statistics for the current user."""
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    user_entries = _usage_store.get(str(learner.id), [])
    now = datetime.now(timezone.utc)
    today = now.date().isoformat()
    week = (now - timedelta(days=now.weekday())).date().isoformat()
    month = now.replace(day=1).date().isoformat()

    total_requests = len(user_entries)
    total_tokens = sum(e.get("tokens_estimated", 0) for e in user_entries)
    # Rough estimate: $0.0015 per 1K tokens for GPT-4o-mini
    estimated_cost = round(total_tokens / 1000 * 0.0015, 4)

    requests_today = sum(1 for e in user_entries if e.get("date") == today)
    requests_week = sum(1 for e in user_entries if e.get("week") == week)
    requests_month = sum(1 for e in user_entries if e.get("month") == month)

    by_provider: dict[str, int] = {}
    by_model: dict[str, int] = {}
    for e in user_entries:
        p = e.get("provider", "unknown")
        m = e.get("model", "unknown")
        by_provider[p] = by_provider.get(p, 0) + 1
        by_model[m] = by_model.get(m, 0) + 1

    return UsageStats(
        total_requests=total_requests,
        total_tokens_estimated=total_tokens,
        estimated_cost_usd=estimated_cost,
        requests_today=requests_today,
        requests_this_week=requests_week,
        requests_this_month=requests_month,
        by_provider=by_provider,
        by_model=by_model,
    )


class CostControl(BaseModel):
    daily_request_limit: int = 100
    monthly_cost_limit_usd: float = 10.0
    cost_per_1k_tokens: float = 0.0015


@router.get("/ai/cost-controls", response_model=CostControl)
async def get_cost_controls():
    """Get current AI cost control limits."""
    return CostControl()


@router.post("/ai/cost-controls")
async def set_cost_controls(
    controls: CostControl,
    user_id: str = Depends(get_current_user_id),
    db: AsyncSession = Depends(get_db),
):
    """Set AI cost control limits for the user."""
    result = await db.execute(
        select(LearnerProfile).where(LearnerProfile.user_id == user_id)
    )
    learner = result.scalar_one_or_none()
    if not learner:
        raise HTTPException(status_code=404, detail="Learner profile not found")

    prefs = learner.preferences or {}
    prefs["ai_cost_controls"] = controls.model_dump()
    learner.preferences = prefs
    await db.commit()

    return {"success": True, "cost_controls": controls.model_dump()}
