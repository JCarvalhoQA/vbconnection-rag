from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

import yaml


def _as_bool(value: str | None, default: bool) -> bool:
    if value is None or value == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True)
class Settings:
    project_root: Path
    corpus_path: Path
    config_path: Path
    schema_path: Path
    embedding_provider: str
    embedding_model: str
    embedding_dimension: int
    fastembed_model: str
    qdrant_url: str | None
    qdrant_collection: str
    chunk_min_tokens: int
    chunk_max_tokens: int
    chunk_overlap_tokens: int
    chunk_hard_max_tokens: int
    retrieval_top_k: int
    retrieval_candidate_k: int
    rrf_k: int
    dense_floor: float
    salient_coverage: float
    reader_api_key: str
    admin_api_key: str
    ollama_base_url: str
    ollama_model: str
    ollama_timeout_seconds: float
    allow_corporate_export: bool
    index_classifications: tuple[str, ...]
    wiki_base_url: str
    audit_path: Path

    @classmethod
    def from_env(cls, root: Path | None = None) -> Settings:
        project_root = (root or Path(__file__)).resolve()
        if root is None:
            project_root = Path(__file__).resolve().parents[2]
        config_path = project_root / "config" / "settings.yaml"
        raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
        chunking = raw["chunking"]
        retrieval = raw["retrieval"]
        embedding = raw["embedding"]
        security = raw["security"]
        qdrant = raw["qdrant"]
        ollama = raw["ollama"]
        corpus_value = os.environ.get("CORPUS_PATH", "docs")
        corpus_path = Path(corpus_value)
        if not corpus_path.is_absolute():
            corpus_path = project_root / corpus_path
        qdrant_url = os.environ.get("QDRANT_URL", "").strip() or None
        return cls(
            project_root=project_root,
            corpus_path=corpus_path,
            config_path=config_path,
            schema_path=project_root / "schemas" / "document-frontmatter.schema.json",
            embedding_provider=os.environ.get("EMBEDDING_PROVIDER", embedding["provider"]),
            embedding_model=embedding["model"],
            embedding_dimension=int(embedding["dimension"]),
            fastembed_model=os.environ.get("FASTEMBED_MODEL", embedding["fastembed_model"]),
            qdrant_url=qdrant_url,
            qdrant_collection=os.environ.get("QDRANT_COLLECTION", qdrant["collection"]),
            chunk_min_tokens=int(chunking["min_tokens"]),
            chunk_max_tokens=int(chunking["max_tokens"]),
            chunk_overlap_tokens=int(chunking["overlap_tokens"]),
            chunk_hard_max_tokens=int(chunking["hard_max_tokens"]),
            retrieval_top_k=int(retrieval["top_k"]),
            retrieval_candidate_k=int(retrieval["candidate_k"]),
            rrf_k=int(retrieval["rrf_k"]),
            dense_floor=float(retrieval["dense_floor"]),
            salient_coverage=float(retrieval["salient_coverage"]),
            reader_api_key=os.environ.get("RAG_READER_API_KEY", ""),
            admin_api_key=os.environ.get("RAG_ADMIN_API_KEY", ""),
            ollama_base_url=os.environ.get("OLLAMA_BASE_URL", ollama["base_url"]),
            ollama_model=os.environ.get("OLLAMA_MODEL", ollama["model"]),
            ollama_timeout_seconds=float(ollama["timeout_seconds"]),
            allow_corporate_export=_as_bool(
                os.environ.get("RAG_ALLOW_CORPORATE_EXPORT"),
                bool(security["allow_corporate_export"]),
            ),
            index_classifications=tuple(raw["index"]["classifications"]),
            wiki_base_url=os.environ.get("WIKI_BASE_URL", raw["wiki"]["base_url"]).rstrip("/"),
            audit_path=project_root / "reports" / "audit.jsonl",
        )
