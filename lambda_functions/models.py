"""
models.py  –  Data models for the activity API
Updated to Python 3.13 idioms.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, ClassVar


# ── TypedDict: modernized with built-in generics ─────────────────────────────
from typing import TypedDict


class ActivityRecord(TypedDict):
    id: str
    name: str
    description: str
    status: str
    created_at: str
    updated_at: str | None                      # str | None instead of Optional[str]


class PaginatedResponse(TypedDict):
    items: list[ActivityRecord]                 # list[X] instead of List[X]
    count: int
    limit: int
    offset: int


# ── Dataclass: modernized with Python 3.13 type hints ────────────────────────

@dataclass
class ActivityFilter:
    status: str | None = None                   # str | None instead of Optional[str]
    name_prefix: str | None = None
    created_after: datetime | None = None

    # Class variable: modernized
    VALID_STATUSES: ClassVar[list[str]] = ["active", "inactive", "archived"]

    def is_valid(self) -> bool:
        if self.status is not None and self.status not in self.VALID_STATUSES:
            return False
        return True

    def to_filter_expression(self) -> dict[str, Any]:
        """Build a DynamoDB-style filter dict."""
        filters: dict[str, Any] = {}            # dict[X,Y] instead of Dict[X,Y]
        if self.status:
            filters["status"] = {"eq": self.status}
        if self.name_prefix:
            filters["name"] = {"begins_with": self.name_prefix}
        if self.created_after:
            filters["created_at"] = {"gte": self.created_after.isoformat()}
        return filters


@dataclass
class ActivityEvent:
    """Represents a mutation event to be written to an audit log."""
    activity_id: str
    operation: str                              # "create" | "update" | "delete"
    actor: str
    timestamp: str = field(
        default_factory=lambda: datetime.now(timezone.utc).isoformat()  # fixed utcnow deprecation
    )
    metadata: dict[str, Any] = field(default_factory=dict)    # dict instead of Dict

    def to_dict(self) -> dict[str, Any]:
        return {
            "activity_id": self.activity_id,
            "operation": self.operation,
            "actor": self.actor,
            "timestamp": self.timestamp,
            "metadata": self.metadata,
        }


# ── Union types: modernized with X | Y syntax ────────────────────────────────
from typing import Union

ActivityOrError = Union[ActivityRecord, dict[str, str]]   # Union for runtime type alias compatibility


def make_activity(
    name: str,
    description: str | None = None,            # str | None instead of Optional[str]
    status: str = "active",
) -> ActivityRecord:
    """Factory to create a new ActivityRecord dict."""
    now = datetime.now(timezone.utc).isoformat()    # fixed utcnow deprecation
    return ActivityRecord(
        id=str(uuid.uuid4()),
        name=name,
        description=description or "",
        status=status,
        created_at=now,
        updated_at=None,
    )
