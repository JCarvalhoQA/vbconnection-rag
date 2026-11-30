from __future__ import annotations

import hashlib
import re

from vbconnection_rag.models import Chunk
from vbconnection_rag.normalization.markdown import normalize_markdown
from vbconnection_rag.textutil import RULE_ID_RE, estimate_tokens
from vbconnection_rag.validation.corpus import LoadedDocument

CHUNKING_STRATEGY_VERSION = "semantic-headings-v1"
HEADING_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)


class Section:
    def __init__(self, path: list[str], lines: list[str]) -> None:
        self.path = path
        self.text = "\n".join(lines).strip()


def split_sections(body: str) -> list[Section]:
    matches = list(HEADING_RE.finditer(body))
    if not matches:
        return [Section(["Documento"], [body.strip()])] if body.strip() else []
    sections: list[Section] = []
    stack: list[tuple[int, str]] = []
    preamble = body[: matches[0].start()].strip()
    if preamble:
        sections.append(Section(["Introdução"], [preamble]))
    for index, match in enumerate(matches):
        level = len(match.group(1))
        title = match.group(2).strip()
        while stack and stack[-1][0] >= level:
            stack.pop()
        stack.append((level, title))
        end = matches[index + 1].start() if index + 1 < len(matches) else len(body)
        content = body[match.end() : end].strip()
        block = f"{match.group(0)}\n\n{content}".strip() if content else match.group(0)
        sections.append(Section([item[1] for item in stack], [block]))
    return sections


def _is_table(paragraph: str) -> bool:
    lines = [line for line in paragraph.splitlines() if line.strip()]
    return len(lines) >= 2 and all(line.strip().startswith("|") for line in lines)


def _split_oversized(text: str, max_tokens: int, overlap_tokens: int, hard_max: int) -> list[str]:
    if _is_table(text) or estimate_tokens(text) <= max_tokens:
        return [text]
    if RULE_ID_RE.search(text) and estimate_tokens(text) <= hard_max:
        return [text]
    paragraphs = [part.strip() for part in re.split(r"\n\s*\n", text) if part.strip()]
    if len(paragraphs) <= 1:
        return _split_words(text, max_tokens, overlap_tokens)
    chunks: list[str] = []
    current: list[str] = []
    for paragraph in paragraphs:
        proposal = "\n\n".join([*current, paragraph])
        oversized = estimate_tokens(proposal) > max_tokens
        keep_table = _is_table(paragraph) and estimate_tokens(proposal) <= hard_max
        if current and oversized and not keep_table:
            chunks.append("\n\n".join(current))
            overlap = _tail_tokens("\n\n".join(current), overlap_tokens)
            if estimate_tokens(paragraph) > max_tokens and not _is_table(paragraph):
                pieces = _split_words(paragraph, max_tokens, overlap_tokens)
                if overlap:
                    pieces[0] = overlap + "\n\n" + pieces[0]
                chunks.extend(pieces[:-1])
                current = [pieces[-1]]
            else:
                current = [overlap, paragraph] if overlap else [paragraph]
        else:
            current.append(paragraph)
    if current:
        chunks.append("\n\n".join(current))
    return chunks


def _tail_tokens(text: str, overlap_tokens: int) -> str:
    words = text.split()
    keep = max(1, int(overlap_tokens / 1.3))
    if len(words) <= keep:
        return text
    return " ".join(words[-keep:])


def _split_words(text: str, max_tokens: int, overlap_tokens: int) -> list[str]:
    words = text.split()
    size = max(20, int(max_tokens / 1.3))
    overlap = max(1, int(overlap_tokens / 1.3))
    pieces: list[str] = []
    start = 0
    while start < len(words):
        end = min(len(words), start + size)
        pieces.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start = max(0, end - overlap)
    return pieces


def chunk_document(
    document: LoadedDocument,
    *,
    max_tokens: int,
    overlap_tokens: int,
    hard_max_tokens: int,
    wiki_url: str,
) -> list[Chunk]:
    normalized = normalize_markdown(document.body)
    meta = document.metadata
    chunks: list[Chunk] = []
    ordinal = 0
    for section in split_sections(normalized):
        parts = _split_oversized(section.text, max_tokens, overlap_tokens, hard_max_tokens)
        section_path = " > ".join(section.path)
        for part in parts:
            raw_id = f"{meta.id}|{section_path}|{ordinal}|{CHUNKING_STRATEGY_VERSION}"
            chunk_id = hashlib.sha256(raw_id.encode("utf-8")).hexdigest()[:16]
            content_hash = hashlib.sha256(part.encode("utf-8")).hexdigest()
            chunks.append(
                Chunk(
                    chunk_id=chunk_id,
                    document_id=meta.id,
                    title=meta.title,
                    section_path=section_path,
                    text=part,
                    source_path=document.path.as_posix(),
                    module=meta.module,
                    document_type=meta.document_type,
                    status=meta.status,
                    validation_status=meta.validation_status,
                    classification=meta.classification,
                    environment=meta.environment,
                    ufs=list(meta.ufs),
                    rule_ids=sorted(set(meta.rule_ids) | set(RULE_ID_RE.findall(part))),
                    test_case_ids=list(meta.test_case_ids),
                    source_url=meta.source_url,
                    source_version=meta.source_version,
                    content_hash=content_hash,
                    chunking_version=CHUNKING_STRATEGY_VERSION,
                    token_estimate=estimate_tokens(part),
                    wiki_url=wiki_url,
                )
            )
            ordinal += 1
    return chunks
