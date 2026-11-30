from __future__ import annotations

from vbconnection_rag.models import SearchHit
from vbconnection_rag.textutil import salient_terms, strip_accents


def rerank(query: str, hits: list[SearchHit], limit: int) -> list[SearchHit]:
    terms = salient_terms(query)
    if not terms:
        return hits[:limit]
    ranked: list[SearchHit] = []
    for hit in hits:
        folded = strip_accents(hit.chunk.text.lower())
        coverage = sum(1 for term in terms if term in folded) / len(terms)
        boosted = hit.model_copy(update={"fused_score": hit.fused_score + coverage})
        ranked.append(boosted)
    ranked.sort(key=lambda item: (-item.fused_score, item.chunk.chunk_id))
    return ranked[:limit]
