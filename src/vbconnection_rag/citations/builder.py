from __future__ import annotations

from vbconnection_rag.models import Citation, SearchHit
from vbconnection_rag.security.sanitize import sanitize


def build_citations(hits: list[SearchHit], limit: int = 5) -> list[Citation]:
    citations: list[Citation] = []
    seen: set[str] = set()
    for hit in hits:
        if hit.chunk.chunk_id in seen:
            continue
        seen.add(hit.chunk.chunk_id)
        excerpt = sanitize(" ".join(hit.chunk.text.split()))
        citations.append(
            Citation(
                document_id=hit.chunk.document_id,
                title=hit.chunk.title,
                section=hit.chunk.section_path,
                source_path=hit.chunk.source_path,
                source_url=hit.chunk.source_url,
                chunk_id=hit.chunk.chunk_id,
                validation_status=hit.chunk.validation_status,
                document_status=hit.chunk.status,
                classification=hit.chunk.classification,
                excerpt=excerpt[:500],
                wiki_url=hit.chunk.wiki_url,
            )
        )
        if len(citations) >= limit:
            break
    return citations
