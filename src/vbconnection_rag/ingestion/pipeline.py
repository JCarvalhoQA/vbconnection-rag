from __future__ import annotations

from pathlib import Path


def discover_markdown(path: Path) -> list[Path]:
    if not path.exists():
        return []
    return sorted(item for item in path.rglob("*.md") if item.is_file())
