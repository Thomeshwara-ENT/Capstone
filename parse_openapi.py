"""
Minimal OpenAPI/Swagger -> LLM-consumable schema parser.

Usage:
  python -m parse_openapi path/to/openapi.yml -o out_schema.json
"""

import json
import sys
from typing import Any, Dict, List, Optional
import yaml
import argparse
from pathlib import Path


def load_spec(path: str) -> Dict[str, Any]:
    text = Path(path).read_text(encoding="utf-8")
    try:
        spec = json.loads(text)
    except Exception:
        spec = yaml.safe_load(text)
    return spec


def get_schema_for_media(content: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    # Prefer application/json if present
    if not content:
        return None
    if "application/json" in content:
        return content["application/json"].get("schema")
    # fallback to first media type
    for v in content.values():
        return v.get("schema")
    return None


def normalize_parameters(param_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    normalized = []
    for p in param_list or []:
        schema = p.get("schema") or {}
        normalized.append({
            "name": p.get("name"),
            "in": p.get("in"),
            "required": bool(p.get("required")),
            "description": p.get("description"),
            "schema": schema
        })
    return normalized


def normalize_paths(spec: Dict[str, Any]) -> List[Dict[str, Any]]:
    paths = spec.get("paths", {})
    norm = []
    for path, methods in paths.items():
        for method, op in methods.items():
            if method.lower() not in ("get", "post", "put", "patch", "delete", "head", "options"):
                continue
            # combine path-level and operation-level params
            path_params = methods.get("parameters", []) or []
            op_params = op.get("parameters", []) or []
            params = normalize_parameters(path_params + op_params)
            request_body = None
            if op.get("requestBody"):
                request_body = get_schema_for_media(op["requestBody"].get("content", {}))
            responses = {}
            for code, resp in (op.get("responses") or {}).items():
                responses[code] = {
                    "description": resp.get("description"),
                    "schema": get_schema_for_media(resp.get("content", {}))
                }
            norm.append({
                "path": path,
                "method": method.upper(),
                "operationId": op.get("operationId"),
                "summary": op.get("summary"),
                "description": op.get("description"),
                "parameters": params,
                "requestBody": request_body,
                "responses": responses,
                "security": op.get("security")
            })
    return norm


def extract_security(spec: Dict[str, Any]) -> Dict[str, Any]:
    components = spec.get("components", {})
    schemes = components.get("securitySchemes", {}) or {}
    return schemes


def to_llm_schema(spec: Dict[str, Any]) -> Dict[str, Any]:
    schema = {
        "openapi": spec.get("openapi") or spec.get("swagger"),
        "info": spec.get("info", {}),
        "servers": spec.get("servers", []),
        "securitySchemes": extract_security(spec),
        "endpoints": normalize_paths(spec)
    }
    return schema


def save_schema(schema: Dict[str, Any], out_path: str):
    Path(out_path).write_text(json.dumps(schema, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", help="OpenAPI JSON or YAML file path")
    parser.add_argument("-o", "--output", default="llm_schema.json")
    args = parser.parse_args()
    spec = load_spec(args.input)
    schema = to_llm_schema(spec)
    save_schema(schema, args.output)
    print("Saved LLM schema to", args.output)


if __name__ == "__main__":
    main()
