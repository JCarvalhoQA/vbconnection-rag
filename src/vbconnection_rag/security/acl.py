from __future__ import annotations

CLEARANCE_ORDER = ["public", "internal", "confidential", "restricted"]


def allowed_classifications(clearance: list[str]) -> set[str]:
    return set(clearance)


def can_read(classification: str, clearance: list[str]) -> bool:
    return classification in allowed_classifications(clearance)
