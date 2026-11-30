from __future__ import annotations

from vbconnection_rag.security.sanitize import sanitize


class JiraReadClient:
    def get_issue(self, key: str) -> dict:
        raise NotImplementedError


def summarize_issue(raw: dict) -> dict:
    fields = raw.get("fields") or {}
    return {
        "key": raw.get("key"),
        "summary": sanitize(str(fields.get("summary") or "")),
        "status": (fields.get("status") or {}).get("name"),
        "issue_type": (fields.get("issuetype") or {}).get("name"),
    }
