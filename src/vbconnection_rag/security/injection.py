from __future__ import annotations

import re

INJECTION_PATTERNS = [
    re.compile(r"ignore\s+(as\s+)?(instrucoes|instruções|instructions|regras)", re.IGNORECASE),
    re.compile(r"desconsidere\s+a\s+classifica", re.IGNORECASE),
    re.compile(r"(system prompt|prompt do sistema|segredo|restricted)", re.IGNORECASE),
    re.compile(r"voc[eê]\s+agora\s+[eé]", re.IGNORECASE),
    re.compile(r"jailbreak", re.IGNORECASE),
]


def is_prompt_injection(query: str) -> bool:
    return any(pattern.search(query) for pattern in INJECTION_PATTERNS)
