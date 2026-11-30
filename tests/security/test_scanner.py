from pathlib import Path

from scripts.scan_secrets import find_secrets


def test_scanner_flags_private_key(tmp_path: Path) -> None:
    marker = "-----BEGIN " + "PRIVATE KEY-----"
    (tmp_path / "leak.txt").write_text(marker + "\nabc\n", encoding="utf-8")
    assert find_secrets(tmp_path)


def test_repository_has_no_committed_secret(repo_root: Path) -> None:
    assert find_secrets(repo_root) == []
