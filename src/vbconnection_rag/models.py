from __future__ import annotations

from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel, Field

DocumentStatus = Literal["draft", "in_review", "approved", "deprecated", "archived"]
ValidationStatus = Literal[
    "not_validated",
    "partially_validated",
    "validated",
    "divergent",
    "blocked",
]
Classification = Literal["public", "internal", "confidential", "restricted"]


class Chunk(BaseModel):
    chunk_id: str
    document_id: str
    title: str
    section_path: str
    text: str
    source_path: str
    module: str
    document_type: str
    status: str
    validation_status: str
    classification: str
    environment: str
    ufs: list[str] = Field(default_factory=list)
    rule_ids: list[str] = Field(default_factory=list)
    test_case_ids: list[str] = Field(default_factory=list)
    source_url: str | None = None
    source_version: str | None = None
    content_hash: str
    chunking_version: str
    token_estimate: int
    wiki_url: str


class IndexRecord(BaseModel):
    chunk: Chunk
    vector: list[float]
    embedding_model: str
    embedding_dimension: int
    embedded_at: str


class SearchHit(BaseModel):
    chunk: Chunk
    dense_score: float = 0.0
    lexical_score: float = 0.0
    fused_score: float = 0.0


class Citation(BaseModel):
    document_id: str
    title: str
    section: str
    source_path: str
    source_url: str | None
    chunk_id: str
    validation_status: str
    document_status: str
    classification: str
    excerpt: str
    wiki_url: str


class Answer(BaseModel):
    query: str
    answer: str
    abstained: bool
    refusal: bool
    citations: list[Citation]
    divergences: list[str]
    limitations: list[str]
    retrieved_chunk_ids: list[str]
    generator: str
    insufficient_evidence: bool


class UserContext(BaseModel):
    role: Literal["reader", "admin"]
    clearance: list[Classification]
    subject: str


class QueryFilters(BaseModel):
    module: str | None = None
    uf: str | None = None
    environment: str | None = None
    document_status: str | None = None
    validation_status: str | None = None
    document_type: str | None = None
    top_k: int = 5


class IngestResult(BaseModel):
    documents: int
    chunks: int
    embedded: int
    skipped_unchanged: int
    deleted: int
    rejected: int
    embedding_model: str
    embedding_dimension: int
    generated_at: str
    chunking_version: str


def utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat().replace("+00:00", "Z")
