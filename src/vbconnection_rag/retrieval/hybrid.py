from __future__ import annotations

from rank_bm25 import BM25Okapi

from vbconnection_rag.models import Chunk, SearchHit
from vbconnection_rag.textutil import tokenize


class LexicalIndex:
    def __init__(self, chunks: list[Chunk]) -> None:
        self.chunks = chunks
        corpus = [tokenize(chunk.text) or ["vazio"] for chunk in chunks]
        self._bm25 = BM25Okapi(corpus) if chunks else None

    def search(self, query: str, limit: int, allowed_ids: set[str] | None = None) -> list[SearchHit]:
        if not self.chunks or self._bm25 is None:
            return []
        scores = self._bm25.get_scores(tokenize(query) or ["vazio"])
        ranked: list[SearchHit] = []
        for chunk, score in zip(self.chunks, scores, strict=True):
            if allowed_ids is not None and chunk.chunk_id not in allowed_ids:
                continue
            ranked.append(SearchHit(chunk=chunk, lexical_score=float(score)))
        ranked.sort(key=lambda item: (-item.lexical_score, item.chunk.chunk_id))
        return ranked[:limit]


def reciprocal_rank_fusion(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    scores: dict[str, float] = {}
    for ranking in rankings:
        for rank, item_id in enumerate(ranking, start=1):
            scores[item_id] = scores.get(item_id, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda item: (-item[1], item[0]))
