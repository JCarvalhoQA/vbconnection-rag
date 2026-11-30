from __future__ import annotations

import re

CPF_RE = re.compile(r"\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b")
EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
BEARER_RE = re.compile(r"(?i)\bbearer\s+[a-z0-9\-\._~\+\/]+=*")
SECRET_ASSIGNMENT_RE = re.compile(
    r"(?i)\b(api[_-]?key|token|password|secret)\b\s*[:=]\s*\S+"
)


def sanitize(value: str) -> str:
    redacted = CPF_RE.sub("[REDACTED]", value)
    redacted = EMAIL_RE.sub("[REDACTED]", redacted)
    redacted = BEARER_RE.sub("Bearer [REDACTED]", redacted)
    redacted = SECRET_ASSIGNMENT_RE.sub(r"\1=[REDACTED]", redacted)
    return redacted
