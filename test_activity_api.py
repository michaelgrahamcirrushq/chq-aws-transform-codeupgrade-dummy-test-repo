"""
tests/test_activity_api.py  –  Unit tests for the activity API
Updated to Python 3.13 patterns.
"""
from __future__ import annotations

import json
import os
import unittest
from datetime import datetime
from typing import Any                           # kept for type annotations
from unittest.mock import MagicMock, patch

import pytest

# Set env vars before importing the module under test
os.environ.setdefault("TABLE_NAME", "activities-test")
os.environ.setdefault("AWS_DEFAULT_REGION", "us-east-1")

from lambda_functions.activity_api import (
    create_activity,
    delete_activity,
    get_activity,
    handler,
    list_activities,
)
from lambda_functions.models import ActivityFilter, make_activity
from lambda_functions.utils import (
    build_log_prefix,
    coerce_to_str_list,
    merge_dicts,
    parse_pagination,
    safe_json_loads,
    slugify,
    utc_now_iso,
)


# ── Helpers ───────────────────────────────────────────────────────────────────

def _api_event(
    method: str,
    path: str,
    body: dict[str, Any] | None = None,        # modernized type hints
    path_params: dict[str, str] | None = None,
    query_params: dict[str, str] | None = None,
) -> dict:
    return {
        "httpMethod": method,
        "path": path,
        "body": json.dumps(body) if body else None,
        "pathParameters": path_params or {},
        "queryStringParameters": query_params or {},
    }


# ── Utils tests ───────────────────────────────────────────────────────────────

class TestUtils(unittest.TestCase):

    def test_build_log_prefix(self):
        result = build_log_prefix("activity", "create")
        self.assertEqual(result, "[ACTIVITY] (create)")

    def test_parse_pagination_defaults(self):
        limit, offset = parse_pagination(None)
        self.assertEqual(limit, 20)
        self.assertEqual(offset, 0)

    def test_parse_pagination_custom(self):
        limit, offset = parse_pagination({"limit": "5", "offset": "10"})
        self.assertEqual(limit, 5)
        self.assertEqual(offset, 10)

    def test_parse_pagination_invalid(self):
        limit, offset = parse_pagination({"limit": "abc", "offset": "xyz"})
        self.assertEqual(limit, 20)
        self.assertEqual(offset, 0)

    def test_coerce_to_str_list_none(self):
        self.assertEqual(coerce_to_str_list(None), [])

    def test_coerce_to_str_list_string(self):
        self.assertEqual(coerce_to_str_list("hello"), ["hello"])

    def test_coerce_to_str_list_list(self):
        self.assertEqual(coerce_to_str_list(["a", "b"]), ["a", "b"])

    def test_merge_dicts(self):
        result = merge_dicts({"a": 1, "b": 2}, {"b": 99, "c": 3})
        self.assertEqual(result, {"a": 1, "b": 99, "c": 3})

    def test_slugify(self):
        self.assertEqual(slugify("Hello World!"), "hello-world")

    def test_safe_json_loads_valid(self):
        result = safe_json_loads('{"key": "value"}')
        self.assertEqual(result, {"key": "value"})

    def test_safe_json_loads_invalid(self):
        result = safe_json_loads("not json {{")
        self.assertIsNone(result)

    def test_utc_now_iso_format(self):
        result = utc_now_iso()
        # Basic check: ends with Z
        self.assertTrue(result.endswith("Z"))


# ── Model tests ───────────────────────────────────────────────────────────────

class TestModels(unittest.TestCase):

    def test_make_activity_defaults(self):
        activity = make_activity("Run tests")
        self.assertEqual(activity["name"], "Run tests")
        self.assertEqual(activity["status"], "active")
        self.assertEqual(activity["description"], "")
        self.assertIsNone(activity["updated_at"])

    def test_activity_filter_valid(self):
        f = ActivityFilter(status="active")
        self.assertTrue(f.is_valid())

    def test_activity_filter_invalid_status(self):
        f = ActivityFilter(status="unknown")
        self.assertFalse(f.is_valid())

    def test_activity_filter_no_filters(self):
        f = ActivityFilter()
        self.assertEqual(f.to_filter_expression(), {})


# ── API handler tests (mocked DynamoDB) ───────────────────────────────────────

@patch("lambda_functions.activity_api.dynamodb")
class TestCreateActivity(unittest.TestCase):

    def test_create_missing_id(self, mock_db):
        event = _api_event("POST", "/activities", body={"name": "Walk"})
        response = create_activity(event)
        self.assertEqual(response["statusCode"], 400)

    def test_create_missing_name(self, mock_db):
        event = _api_event("POST", "/activities", body={"id": "abc"})
        response = create_activity(event)
        self.assertEqual(response["statusCode"], 400)

    def test_create_success(self, mock_db):
        mock_table = MagicMock()
        mock_db.Table.return_value = mock_table
        event = _api_event("POST", "/activities", body={"id": "1", "name": "Run"})
        response = create_activity(event)
        self.assertEqual(response["statusCode"], 201)
        body = json.loads(response["body"])
        self.assertEqual(body["id"], "1")
        mock_table.put_item.assert_called_once()


@patch("lambda_functions.activity_api.dynamodb")
class TestGetActivity(unittest.TestCase):

    def test_get_missing_id(self, mock_db):
        event = _api_event("GET", "/activities/", path_params={})
        response = get_activity(event)
        self.assertEqual(response["statusCode"], 400)

    def test_get_not_found(self, mock_db):
        mock_table = MagicMock()
        mock_table.get_item.return_value = {}
        mock_db.Table.return_value = mock_table
        event = _api_event("GET", "/activities/999", path_params={"id": "999"})
        response = get_activity(event)
        self.assertEqual(response["statusCode"], 404)

    def test_get_success(self, mock_db):
        mock_table = MagicMock()
        mock_table.get_item.return_value = {"Item": {"id": "1", "name": "Run"}}
        mock_db.Table.return_value = mock_table
        event = _api_event("GET", "/activities/1", path_params={"id": "1"})
        response = get_activity(event)
        self.assertEqual(response["statusCode"], 200)


@patch("lambda_functions.activity_api.dynamodb")
class TestHandler(unittest.TestCase):

    def test_unsupported_method(self, mock_db):
        event = _api_event("PATCH", "/activities")
        response = handler(event, None)
        self.assertEqual(response["statusCode"], 405)

    def test_routes_post_to_create(self, mock_db):
        mock_table = MagicMock()
        mock_db.Table.return_value = mock_table
        event = _api_event("POST", "/activities", body={"id": "x", "name": "y"})
        response = handler(event, None)
        # Should attempt a create (201 or 400, not 405)
        self.assertNotEqual(response["statusCode"], 405)


if __name__ == "__main__":
    unittest.main()
