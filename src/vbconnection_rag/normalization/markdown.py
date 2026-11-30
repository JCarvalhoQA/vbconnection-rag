from __future__ import annotations

import re


def normalize_markdown(text: str) -> str:
    without_comments = re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL)
    lines = [line.rstrip() for line in without_comments.replace("\r\n", "\n").split("\n")]
    compact = "\n".join(lines).strip()
    return compact + "\n"
