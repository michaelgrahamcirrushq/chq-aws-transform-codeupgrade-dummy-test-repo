"""
activity_api.py  –  Simple CRUD API for activity records
Runtime: python3.8  (intentionally outdated)
"""
import json
import logging
import os
import boto3
from typing import Dict, List, Optional
from datetime import datetime

logger = logging.getLogger()
logger.setLevel(logging.INFO)

dynamodb = boto3.resource("dynamodb", region_name=os.environ.get("AWS_REGION", "us-east-1"))
TABLE_NAME = os.environ.get("TABLE_NAME", "activities")


def _response(status_code: int, body: dict) -> dict:
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }


# ── Python 3.8: no walrus operator, no match/case, f-strings fine ────────────

def create_activity(event: dict) -> dict:
    body = json.loads(event.get("body") or "{}")

    # Old-style None check instead of walrus operator
    activity_id = body.get("id")
    if activity_id is None:
        return _response(400, {"error": "Missing required field: id"})

    name = body.get("name")
    if name is None:
        return _response(400, {"error": "Missing required field: name"})

    item = {
        "id": activity_id,
        "name": name,
        "description": body.get("description", ""),
        "created_at": datetime.utcnow().isoformat(),   # utcnow() deprecated in 3.12
        "status": "active",
    }

    table = dynamodb.Table(TABLE_NAME)
    table.put_item(Item=item)
    logger.info("Created activity: %s", activity_id)
    return _response(201, item)


def get_activity(event: dict) -> dict:
    path_params = event.get("pathParameters") or {}
    activity_id = path_params.get("id")
    if not activity_id:
        return _response(400, {"error": "Missing path parameter: id"})

    table = dynamodb.Table(TABLE_NAME)
    result = table.get_item(Key={"id": activity_id})
    item = result.get("Item")

    if item is None:
        return _response(404, {"error": f"Activity {activity_id} not found"})

    return _response(200, item)


def list_activities(event: dict) -> dict:
    table = dynamodb.Table(TABLE_NAME)
    result = table.scan()
    items = result.get("Items", [])

    # Python 3.8 style – no structural pattern matching
    query_params = event.get("queryStringParameters") or {}
    status_filter = query_params.get("status")
    if status_filter is not None:
        items = [i for i in items if i.get("status") == status_filter]

    return _response(200, {"items": items, "count": len(items)})


def delete_activity(event: dict) -> dict:
    path_params = event.get("pathParameters") or {}
    activity_id = path_params.get("id")
    if not activity_id:
        return _response(400, {"error": "Missing path parameter: id"})

    table = dynamodb.Table(TABLE_NAME)
    table.delete_item(Key={"id": activity_id})
    logger.info("Deleted activity: %s", activity_id)
    return _response(200, {"deleted": activity_id})


def handler(event: dict, context) -> dict:
    method = event.get("httpMethod", "")
    path = event.get("path", "")

    # Old-style dispatch – no match/case
    if method == "POST" and path == "/activities":
        return create_activity(event)
    elif method == "GET" and "/activities/" in path:
        return get_activity(event)
    elif method == "GET" and path == "/activities":
        return list_activities(event)
    elif method == "DELETE" and "/activities/" in path:
        return delete_activity(event)
    else:
        return _response(405, {"error": f"Method {method} not allowed"})
