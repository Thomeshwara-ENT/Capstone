"""
Builds a minimal Postman collection (v2.1) from the normalized LLM schema returned by parse_openapi.py
"""

import json
from typing import Dict, Any
from uuid import uuid4


def var_name_for(param_name: str) -> str:
    return "{{%s}}" % param_name


def build_postman_collection(schema: Dict[str, Any], collection_name: str = "api-collection") -> Dict[str, Any]:
    coll = {
        "info": {
            "name": collection_name,
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
            "_postman_id": str(uuid4())
        },
        "item": []
    }
    # Build items
    for ep in schema.get("endpoints", []):
        # build url with path variables replaced by Postman-style variables
        path = ep["path"]
        url = {"raw": path, "host": [], "path": []}
        # naive splitting; for a real exporter, include servers and baseUrl
        url["raw"] = path
        request = {
            "method": ep["method"],
            "header": [],
            "body": {},
            "url": url,
            "description": ep.get("description") or ep.get("summary")
        }
        # Add auth header placeholder if bearer is found in security schemes
        coll["item"].append({
            "name": ep.get("operationId") or f"{ep['method']} {ep['path']}",
            "request": request,
            "response": []
        })
    # Optionally add collection-level auth variables
    return coll


def save_collection(coll: Dict[str, Any], path: str):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(coll, f, indent=2)
