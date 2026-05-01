"""
models.py  –  Data models for the activity API
Updated for Python 3.13 with modern type hints.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, ClassVar, TypedDict, Union


# ── TypedDict ─────────────────────────────────────────────────────────────────

class ActivityRecord(TypedDict):
    id: str
    name: str
    description: str
    status: str
    created_at: str
    updated_at: str | None


class PaginatedResponse(TypedDict):
    items: list[ActivityRecord]
    count: int
    limit: int
    offset: int


# ── Dataclass ─────────────────────────────────────────────────────────────────

@dataclass
class ActivityFilter:
    status: str | None = None
    name_prefix: str | None = None
    created_after: datetime | None = None

    # Class variable
    VALID_STATUSES: ClassVar[list[str]] = ["active", "inactive", "archived"]

    def is_valid(self) -> bool:
        if self.status is not None and self.status not in self.VALID_STATUSES:
            return False
        return True

    def to_filter_expression(self) -> dict[str, Any]:
        """Build a DynamoDB-style filter dict."""
        filters: dict[str, Any] = {}
        if self.status:
            filters["status"] = {"eq": self.status}
        if self.name_prefix:
            filters["name"] = {"begins_with": self.name_prefix}
        if self.created_after:
            # utcnow comparison – deprecated pattern
            filters["created_at"] = {"gte": self.created_after.isoformat()}
        return filters


@dataclass
class ActivityEvent:
    """Represents a mutation event to be written to an audit log."""
    activity_id: str
    operation: str                          # "create" | "update" | "delete"
    actor: str
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()
    )
    metadata: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return {
            "activity_id": self.activity_id,
            "operation": self.operation,
            "actor": self.actor,
            "timestamp": self.timestamp,
            "metadata": self.metadata,
        }


# ── Union types: modern X | Y syntax ─────────────────────────────────────────

ActivityOrError = Union[ActivityRecord, dict[str, str]]


def make_activity(
    name: str,
    description: str | None = None,
    status: str = "active",
) -> ActivityRecord:
    """Factory to create a new ActivityRecord dict."""
    now = datetime.now(timezone.utc).isoformat()
    return ActivityRecord(
        id=str(uuid.uuid4()),
        name=name,
        description=description or "",
        status=status,
        created_at=now,
        updated_at=None,
    )
