from __future__ import annotations

import sys
from pathlib import Path

PROHIBITED = [
    ".env",
    "credentials.json",
    "id_rsa",
    "id_rsa.pub",
]


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    found = [name for name in PROHIBITED if (root / name).exists()]
    if found:
        print("Arquivos proibidos: " + ", ".join(found))
        return 1
    print("Nenhum arquivo proibido.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
