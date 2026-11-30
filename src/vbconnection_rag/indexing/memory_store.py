from __future__ import annotations

from vbconnection_rag.embeddings.hashing import cosine
from vbconnection_rag.models import Chunk, IndexRecord, SearchHit


class MemoryVectorStore:
    def __init__(self) -> None:
        self._records: dict[str, IndexRecord] = {}

    def health(self) -> bool:
        return True

    def upsert(self, records: list[IndexRecord]) -> None:
        for record in records:
            self._records[record.chunk.chunk_id] = record

    def delete_missing(self, active_chunk_ids: set[str]) -> int:
        stale = [chunk_id for chunk_id in self._records if chunk_id not in active_chunk_ids]
        for chunk_id in stale:
            del self._records[chunk_id]
        return len(stale)

    def count(self) -> int:
        return len(self._records)

    def all_chunks(self) -> list[Chunk]:
        return [record.chunk for record in self._records.values()]

    def search(
        self,
        vector: list[float],
        limit: int,
        allowed_ids: set[str] | None = None,
    ) -> list[SearchHit]:
        hits: list[SearchHit] = []
        for record in self._records.values():
            if allowed_ids is not None and record.chunk.chunk_id not in allowed_ids:
                continue
            hits.append(
                SearchHit(
                    chunk=record.chunk,
                    dense_score=cosine(vector, record.vector),
                )
            )
        hits.sort(key=lambda item: (-item.dense_score, item.chunk.chunk_id))
        return hits[:limit]

    def export_records(self) -> list[dict]:
        return [record.model_dump() for record in self._records.values()]

    def import_records(self, payload: list[dict]) -> None:
        self._records = {}
        for item in payload:
            record = IndexRecord.model_validate(item)
            self._records[record.chunk.chunk_id] = record

    def clear(self) -> None:
        self._records.clear()
