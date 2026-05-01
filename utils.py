"""
utils.py  –  Shared utility helpers
Updated to Python 3.13 idioms.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
from datetime import datetime, timezone
from typing import Any


# ── String formatting: old % style and .format() instead of f-strings ────────

def build_log_prefix(service: str, operation: str) -> str:
    # Old %-style formatting
    return "[%s] (%s)" % (service.upper(), operation)


def format_error_message(code: int, detail: str) -> str:
    # .format() style
    return "Error {code}: {detail}".format(code=code, detail=detail)


# ── Type hints: modernized with built-in generics and X | None syntax ────────

def parse_pagination(params: dict[str, str] | None) -> tuple[int, int]:
    """Return (limit, offset) from query string params."""
    if params is None:
        return (20, 0)
    # Must use int() explicitly; no walrus operator
    limit_raw = params.get("limit", "20")
    offset_raw = params.get("offset", "0")
    try:
        limit = int(limit_raw)
    except ValueError:
        limit = 20
    try:
        offset = int(offset_raw)
    except ValueError:
        offset = 0
    return (limit, offset)


def coerce_to_str_list(value: str | list[str] | None) -> list[str]:
    """Normalise a value that might be a string or list into a list of strings."""
    # 3.8 style: no match/case, manual isinstance chain
    if value is None:
        return []
    elif isinstance(value, list):
        return [str(v) for v in value]
    elif isinstance(value, str):
        return [value]
    else:
        return [str(value)]


# ── datetime: fixed utcnow() deprecation (deprecated from 3.12) ──────────────

def utc_now_iso() -> str:
    """Return current UTC time as ISO-8601 string."""
    return datetime.now(timezone.utc).isoformat() + "Z"


def utc_timestamp() -> float:
    """Return current UTC unix timestamp."""
    return datetime.now(timezone.utc).timestamp()


# ── Exception handling: replaced bare except with except Exception ────────────

def safe_json_loads(raw: str) -> dict[str, Any] | None:
    try:
        return json.loads(raw)
    except Exception:                              # replaced bare except
        return None


def safe_int(value: Any, default: int = 0) -> int:
    try:
        return int(value)
    except (TypeError, ValueError):
        return default


# ── Regex: compiled but uses deprecated re.template flag ─────────────────────

SLUG_RE = re.compile(r"[^a-z0-9\-_]", re.IGNORECASE)


def slugify(text: str) -> str:
    return SLUG_RE.sub("-", text.lower()).strip("-")


# ── Dict merge: 3.8 uses {**a, **b} instead of a | b (requires 3.9) ─────────

def merge_dicts(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    # 3.9+ would be:  return base | override
    return {**base, **override}


# ── hashlib: md5 with usedforsecurity=False (available since 3.9) ─────────────

def checksum(data: str) -> str:
    return hashlib.md5(data.encode(), usedforsecurity=False).hexdigest()   # noqa: S324


# ── os.path instead of pathlib (older style) ─────────────────────────────────

def resolve_config_path(filename: str) -> str:
    base = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(base, "..", "config", filename)
