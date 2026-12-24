"""
Row Level Security context management.

Provides a context variable for the current user ID that is set by middleware
and read by database sessions to enforce RLS policies.
"""

import contextvars
from typing import Optional
from uuid import UUID, UUID as UUIDType

# Context variable holding the current authenticated user's ID
current_user_id_var: contextvars.ContextVar[Optional[UUID]] = contextvars.ContextVar(
    "current_user_id", default=None
)


def set_current_user_id(user_id: Optional[UUID]) -> None:
    """Set the current user ID for RLS context."""
    current_user_id_var.set(user_id)


def get_current_user_id() -> Optional[UUID]:
    """Get the current user ID from RLS context."""
    return current_user_id_var.get()


def clear_current_user_id() -> None:
    """Clear the current user ID from RLS context."""
    current_user_id_var.set(None)
