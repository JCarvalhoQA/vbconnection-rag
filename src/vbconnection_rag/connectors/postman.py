from __future__ import annotations

import json
from pathlib import Path
from typing import Any


def load_collection(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def summarize_collection(collection: dict[str, Any]) -> list[dict[str, Any]]:
    endpoints: list[dict[str, Any]] = []

    def walk(items: list[dict[str, Any]]) -> None:
        for item in items:
            if "item" in item:
                walk(item["item"])
                continue
            request = item.get("request") or {}
            url = request.get("url")
            if isinstance(url, dict):
                raw_url = url.get("raw", "")
            else:
                raw_url = str(url or "")
            auth = request.get("auth") or {}
            endpoints.append(
                {
                    "name": item.get("name"),
                    "method": request.get("method"),
                    "url": _redact_url(raw_url),
                    "auth_type": auth.get("type"),
                    "has_body": "body" in request,
                    "tests": [
                        event.get("script", {}).get("exec", [])
                        for event in item.get("event", [])
                        if event.get("listen") == "test"
                    ],
                }
            )

    walk(collection.get("item", []))
    return endpoints


def _redact_url(url: str) -> str:
    if "{{" in url:
        return url
    return url.split("?")[0]
