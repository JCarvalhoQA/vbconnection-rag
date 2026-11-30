from __future__ import annotations

import re
import unicodedata

TOKEN_WORD_FACTOR = 1.3
RULE_ID_RE = re.compile(r"\bBR-[A-Z0-9]+(?:-[A-Z0-9]+)*\b")
TEST_ID_RE = re.compile(r"\bTC-[A-Z0-9]+(?:-[A-Z0-9]+)*\b")
SYNTHETIC_UF_RE = re.compile(r"\bUF-[A-Z0-9-]+\b", re.IGNORECASE)

STOPWORDS = {
    "para",
    "pela",
    "pelo",
    "como",
    "quais",
    "qual",
    "com",
    "sem",
    "uma",
    "uns",
    "umas",
    "dos",
    "das",
    "que",
    "sao",
    "são",
    "nao",
    "não",
    "por",
    "sobre",
    "entre",
    "este",
    "esta",
    "esse",
    "essa",
    "quando",
    "onde",
    "the",
    "and",
    "from",
}

UF_NAMES = {
    "acre": "AC",
    "alagoas": "AL",
    "amapa": "AP",
    "amazonas": "AM",
    "bahia": "BA",
    "ceara": "CE",
    "distrito federal": "DF",
    "espirito santo": "ES",
    "goias": "GO",
    "maranhao": "MA",
    "mato grosso do sul": "MS",
    "mato grosso": "MT",
    "minas gerais": "MG",
    "paraiba": "PB",
    "parana": "PR",
    "pernambuco": "PE",
    "piaui": "PI",
    "rio de janeiro": "RJ",
    "rio grande do norte": "RN",
    "rio grande do sul": "RS",
    "rondonia": "RO",
    "roraima": "RR",
    "santa catarina": "SC",
    "sao paulo": "SP",
    "sergipe": "SE",
    "tocantins": "TO",
}


def strip_accents(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    return "".join(char for char in normalized if not unicodedata.combining(char))


def tokenize(value: str) -> list[str]:
    text = strip_accents(value.lower().replace("-", " "))
    return re.findall(r"[a-z0-9_]{2,}", text)


def estimate_tokens(value: str) -> int:
    words = re.findall(r"\S+", value)
    if not words:
        return 0
    return max(1, int(len(words) * TOKEN_WORD_FACTOR))


def salient_terms(value: str) -> list[str]:
    terms: list[str] = []
    for token in tokenize(value):
        if len(token) < 5 or token in STOPWORDS:
            continue
        if token not in terms:
            terms.append(token)
    return terms


def requested_places(question: str) -> list[str]:
    folded = strip_accents(question.lower())
    found: list[str] = []
    for name in sorted(UF_NAMES, key=len, reverse=True):
        if name in folded and name not in found:
            found.append(name)
    for match in SYNTHETIC_UF_RE.findall(question):
        token = match.upper()
        if token not in found:
            found.append(token)
    for match in re.findall(r"\b(?:DETRAN|UF)[\s-]?([A-Z]{2})\b", question):
        code = match.upper()
        if code not in found:
            found.append(code)
    return found


def text_contains_place(text: str, place: str) -> bool:
    folded = strip_accents(text.lower())
    needle = strip_accents(place.lower())
    if needle.startswith("uf-"):
        return needle in folded.replace(" ", "")
    if len(needle) == 2 and needle.isalpha():
        return bool(re.search(rf"\b(?:detran|uf)[\s-]?{needle}\b", folded))
    return needle in folded
