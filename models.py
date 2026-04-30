"""
models.py  –  Data models for the activity API
Uses 3.8-compatible patterns; several have cleaner equivalents in 3.10+.
"""
from __future__ import annotations          # required in 3.8 for self-referential hints

import uuid
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, ClassVar, Dict, List, Optional


# ── TypedDict: 3.8 style (functional form) ───────────────────────────────────
# 3.11+ can use Required/NotRequired inline; 3.8 cannot.
from typing import TypedDict


class ActivityRecord(TypedDict):
    id: str
    name: str
    description: str
    status: str
    created_at: str
    updated_at: Optional[str]               # Optional still needed in 3.8


class PaginatedResponse(TypedDict):
    items: List[ActivityRecord]             # List[X] not list[X] — requires 3.9+
    count: int
    limit: int
    offset: int


# ── Dataclass: no slots=True (added in 3.10), no kw_only (added in 3.10) ─────

@dataclass
class ActivityFilter:
    status: Optional[str] = None           # Optional[str] not str | None
    name_prefix: Optional[str] = None
    created_after: Optional[datetime] = None

    # Class variable: old style
    VALID_STATUSES: ClassVar[List[str]] = ["active", "inactive", "archived"]

    def is_valid(self) -> bool:
        if self.status is not None and self.status not in self.VALID_STATUSES:
            return False
        return True

    def to_filter_expression(self) -> Dict[str, Any]:
        """Build a DynamoDB-style filter dict."""
        filters: Dict[str, Any] = {}        # Dict[X,Y] not dict[X,Y]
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
        default_factory=lambda: datetime.utcnow().isoformat()  # utcnow deprecated
    )
    metadata: Dict[str, Any] = field(default_factory=dict)    # Dict not dict

    def to_dict(self) -> Dict[str, Any]:
        return {
            "activity_id": self.activity_id,
            "operation": self.operation,
            "actor": self.actor,
            "timestamp": self.timestamp,
            "metadata": self.metadata,
        }


# ── Union types: old X | Y requires 3.10; must use Union[X, Y] here ──────────
from typing import Union

ActivityOrError = Union[ActivityRecord, Dict[str, str]]   # Union instead of |


def make_activity(
    name: str,
    description: Optional[str] = None,     # Optional[str] not str | None
    status: str = "active",
) -> ActivityRecord:
    """Factory to create a new ActivityRecord dict."""
    now = datetime.utcnow().isoformat()    # utcnow deprecated
    return ActivityRecord(
        id=str(uuid.uuid4()),
        name=name,
        description=description or "",
        status=status,
        created_at=now,
        updated_at=None,
    )
