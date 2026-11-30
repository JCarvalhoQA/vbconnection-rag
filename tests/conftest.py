from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest

from vbconnection_rag.config import Settings
from vbconnection_rag.models import UserContext

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def repo_root() -> Path:
    return ROOT


@pytest.fixture
def settings(tmp_path: Path, repo_root: Path) -> Settings:
    base = Settings.from_env(repo_root)
    return replace(
        base,
        project_root=repo_root,
        corpus_path=repo_root / "docs",
        qdrant_url=None,
        audit_path=tmp_path / "audit.jsonl",
        reader_api_key="reader",
        admin_api_key="admin",
        allow_corporate_export=False,
    )


@pytest.fixture
def reader() -> UserContext:
    return UserContext(role="reader", clearance=["public", "internal"], subject="tester")


@pytest.fixture
def admin() -> UserContext:
    return UserContext(
        role="admin",
        clearance=["public", "internal", "confidential", "restricted"],
        subject="admin-tester",
    )
