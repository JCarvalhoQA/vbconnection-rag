from __future__ import annotations

from pathlib import Path

from vbconnection_rag.chunking.semantic import chunk_document
from vbconnection_rag.validation.corpus import load_schema, parse_document, validate_corpus


def test_corpus_has_no_metadata_or_link_errors(repo_root: Path) -> None:
    report = validate_corpus(repo_root / "docs", repo_root / "schemas" / "document-frontmatter.schema.json")
    assert report.errors == []
    assert report.files == report.valid
    assert report.files >= 20


def test_chunk_ids_are_deterministic(repo_root: Path) -> None:
    schema = load_schema(repo_root / "schemas" / "document-frontmatter.schema.json")
    document = parse_document(
        repo_root / "docs" / "regras-de-negocio" / "registro-contrato-sintetico.md",
        schema,
    )
    first = chunk_document(document, max_tokens=800, overlap_tokens=80, hard_max_tokens=1200, wiki_url="http://localhost")
    second = chunk_document(document, max_tokens=800, overlap_tokens=80, hard_max_tokens=1200, wiki_url="http://localhost")
    assert [item.chunk_id for item in first] == [item.chunk_id for item in second]
    assert any("codigo_sintetico_veiculo" in item.text for item in first)


def test_table_stays_in_a_single_chunk(repo_root: Path) -> None:
    schema = load_schema(repo_root / "schemas" / "document-frontmatter.schema.json")
    document = parse_document(
        repo_root / "docs" / "regras-de-negocio" / "registro-contrato-sintetico.md",
        schema,
    )
    chunks = chunk_document(document, max_tokens=800, overlap_tokens=80, hard_max_tokens=1200, wiki_url="http://localhost")
    tables = [chunk for chunk in chunks if "codigo_sintetico_veiculo | sim" in chunk.text]
    assert len(tables) == 1


def test_long_text_is_split(tmp_path: Path, repo_root: Path) -> None:
    body = " ".join(f"palavra{index}" for index in range(2000))
    path = tmp_path / "longo.md"
    path.write_text(
        "---\n"
        "id: DOC-TMP-001\n"
        "title: Texto longo\n"
        "product: vbconnection\n"
        "module: teste\n"
        "document_type: evaluation\n"
        "status: draft\n"
        "validation_status: not_validated\n"
        "owner: quality-engineering\n"
        "environment: SYNTHETIC\n"
        "classification: public\n"
        "source_type: synthetic\n"
        "source_url: null\n"
        "source_id: null\n"
        "source_version: null\n"
        "last_review: 2026-11-30\n"
        "jira_issues: []\n"
        "related_documents: []\n"
        "tags: [teste]\n"
        "---\n\n"
        f"# Bloco\n\n{body}\n",
        encoding="utf-8",
    )
    schema = load_schema(repo_root / "schemas" / "document-frontmatter.schema.json")
    document = parse_document(path, schema)
    chunks = chunk_document(document, max_tokens=400, overlap_tokens=50, hard_max_tokens=500, wiki_url="http://localhost")
    assert len(chunks) > 1
    assert all(chunk.token_estimate <= 500 for chunk in chunks)
