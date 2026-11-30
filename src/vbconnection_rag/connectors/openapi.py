from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def summarize_openapi(path: Path) -> list[dict[str, Any]]:
    document = yaml.safe_load(path.read_text(encoding="utf-8"))
    endpoints: list[dict[str, Any]] = []
    for route, operations in (document.get("paths") or {}).items():
        for method, operation in operations.items():
            if method.lower() not in {"get", "post", "put", "patch", "delete"}:
                continue
            responses = operation.get("responses") or {}
            endpoints.append(
                {
                    "method": method.upper(),
                    "path": route,
                    "operation_id": operation.get("operationId"),
                    "status_codes": sorted(responses),
                    "requires_auth": "security" in operation or "security" in document,
                }
            )
    return endpoints
