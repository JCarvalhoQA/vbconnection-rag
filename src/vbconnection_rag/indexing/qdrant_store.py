from __future__ import annotations

from uuid import UUID, uuid5

from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    FieldCondition,
    Filter,
    MatchAny,
    PointIdsList,
    PointStruct,
    VectorParams,
)

from vbconnection_rag.models import Chunk, IndexRecord, SearchHit

NAMESPACE = UUID("6f0c1b7e-1a4a-4d4e-9b1a-9c5e2a7b8d11")


def _point_id(chunk_id: str) -> str:
    return str(uuid5(NAMESPACE, chunk_id))


class QdrantVectorStore:
    def __init__(self, url: str, collection: str, dimension: int) -> None:
        if url == ":memory:":
            self._client = QdrantClient(location=":memory:")
        else:
            self._client = QdrantClient(url=url, timeout=10, check_compatibility=False)
        self.collection = collection
        self.dimension = dimension
        self._ensure_collection()

    def health(self) -> bool:
        self._client.get_collections()
        return True

    def _ensure_collection(self) -> None:
        exists = self._client.collection_exists(self.collection)
        if exists:
            info = self._client.get_collection(self.collection)
            size = info.config.params.vectors.size  # type: ignore[union-attr]
            if size != self.dimension:
                self._client.delete_collection(self.collection)
                exists = False
        if not exists:
            self._client.create_collection(
                collection_name=self.collection,
                vectors_config=VectorParams(size=self.dimension, distance=Distance.COSINE),
            )

    def upsert(self, records: list[IndexRecord]) -> None:
        if not records:
            return
        points = [
            PointStruct(
                id=_point_id(record.chunk.chunk_id),
                vector=record.vector,
                payload=record.model_dump(),
            )
            for record in records
        ]
        self._client.upsert(collection_name=self.collection, points=points)

    def delete_missing(self, active_chunk_ids: set[str]) -> int:
        stale: list[int | str | UUID] = []
        offset = None
        while True:
            points, offset = self._client.scroll(
                collection_name=self.collection,
                limit=256,
                offset=offset,
                with_payload=True,
            )
            for point in points:
                payload = point.payload or {}
                chunk_id = payload.get("chunk", {}).get("chunk_id")
                if chunk_id and chunk_id not in active_chunk_ids:
                    stale.append(str(point.id))
            if offset is None:
                break
        if stale:
            self._client.delete(
                collection_name=self.collection,
                points_selector=PointIdsList(points=stale),
            )
        return len(stale)

    def count(self) -> int:
        result = self._client.count(self.collection, exact=True)
        return int(result.count)

    def all_chunks(self) -> list[Chunk]:
        chunks: list[Chunk] = []
        offset = None
        while True:
            points, offset = self._client.scroll(
                collection_name=self.collection,
                limit=256,
                offset=offset,
                with_payload=True,
            )
            for point in points:
                payload = point.payload or {}
                if "chunk" in payload:
                    chunks.append(Chunk.model_validate(payload["chunk"]))
            if offset is None:
                break
        return chunks

    def search(
        self,
        vector: list[float],
        limit: int,
        allowed_ids: set[str] | None = None,
    ) -> list[SearchHit]:
        query_filter = None
        if allowed_ids is not None:
            if not allowed_ids:
                return []
            query_filter = Filter(
                must=[
                    FieldCondition(
                        key="chunk.chunk_id",
                        match=MatchAny(any=list(allowed_ids)),
                    )
                ]
            )
        response = self._client.query_points(
            collection_name=self.collection,
            query=vector,
            limit=limit,
            query_filter=query_filter,
            with_payload=True,
        )
        hits: list[SearchHit] = []
        for point in response.points:
            payload = point.payload or {}
            hits.append(
                SearchHit(
                    chunk=Chunk.model_validate(payload["chunk"]),
                    dense_score=float(point.score),
                )
            )
        return hits

    def export_records(self) -> list[dict]:
        payload: list[dict] = []
        offset = None
        while True:
            points, offset = self._client.scroll(
                collection_name=self.collection,
                limit=256,
                offset=offset,
                with_payload=True,
            )
            payload.extend(point.payload or {} for point in points)
            if offset is None:
                break
        return payload

    def clear(self) -> None:
        self._client.delete_collection(self.collection)
        self._ensure_collection()
