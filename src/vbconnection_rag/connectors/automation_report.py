from __future__ import annotations

import json
from pathlib import Path


def classify_execution(report_path: Path) -> list[dict[str, str]]:
    payload = json.loads(report_path.read_text(encoding="utf-8"))
    classified: list[dict[str, str]] = []
    for test in payload.get("tests", []):
        uses_mock = bool(test.get("uses_mock"))
        real_environment = bool(test.get("real_environment"))
        if uses_mock and not real_environment:
            evidence = "mock"
        elif real_environment and not uses_mock:
            evidence = "real_environment"
        elif real_environment and uses_mock:
            evidence = "mixed"
        else:
            evidence = "not_executed"
        classified.append(
            {
                "id": str(test["id"]),
                "outcome": str(test.get("outcome", "unknown")),
                "evidence_level": evidence,
            }
        )
    return classified
