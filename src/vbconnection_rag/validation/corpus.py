from __future__ import annotations

import json
from pathlib import Path

import frontmatter
import jsonschema
from pydantic import BaseModel, Field, ValidationError

from vbconnection_rag.config import Settings


class DocumentMetadata(BaseModel):
    id: str
    title: str
    product: str
    module: str
    document_type: str
    status: str
    validation_status: str
    owner: str
    environment: str
    classification: str
    source_type: str
    source_url: str | None
    source_id: str | None
    source_version: str | None
    last_review: str | None
    jira_issues: list[str] = Field(default_factory=list)
    related_documents: list[str] = Field(default_factory=list)
    tags: list[str] = Field(default_factory=list)
    rule_ids: list[str] = Field(default_factory=list)
    test_case_ids: list[str] = Field(default_factory=list)
    automation_refs: list[str] = Field(default_factory=list)
    ufs: list[str] = Field(default_factory=list)
    depends_on_mock: bool = False
    executed_in_real_environment: bool = False


class LoadedDocument(BaseModel):
    metadata: DocumentMetadata
    body: str
    path: Path

    model_config = {"arbitrary_types_allowed": True}


class CorpusReport(BaseModel):
    files: int
    valid: int
    errors: list[str]
    duplicate_ids: list[str]


def _stringify_dates(metadata: dict) -> dict:
    for key, value in list(metadata.items()):
        if hasattr(value, "isoformat"):
            metadata[key] = value.isoformat()
    return metadata


def load_schema(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def parse_document(path: Path, schema: dict) -> LoadedDocument:
    post = frontmatter.loads(path.read_text(encoding="utf-8"))
    metadata = _stringify_dates(dict(post.metadata))
    jsonschema.validate(metadata, schema)
    try:
        model = DocumentMetadata.model_validate(metadata)
    except ValidationError as exc:
        raise ValueError(f"{path}: {exc}") from exc
    return LoadedDocument(metadata=model, body=post.content.strip() + "\n", path=path)


def validate_corpus(corpus_path: Path, schema_path: Path) -> CorpusReport:
    schema = load_schema(schema_path)
    errors: list[str] = []
    seen: dict[str, str] = {}
    duplicates: list[str] = []
    files = sorted(corpus_path.rglob("*.md"))
    valid = 0
    for path in files:
        try:
            document = parse_document(path, schema)
        except (jsonschema.ValidationError, ValueError, yaml_error()) as exc:
            errors.append(f"{path}: {exc}")
            continue
        valid += 1
        previous = seen.get(document.metadata.id)
        if previous:
            duplicates.append(f"{document.metadata.id}: {previous} e {path}")
        else:
            seen[document.metadata.id] = str(path)
        errors.extend(_link_errors(path, document.body, corpus_path))
    errors.extend(duplicates)
    return CorpusReport(
        files=len(files),
        valid=valid,
        errors=errors,
        duplicate_ids=duplicates,
    )


def yaml_error() -> type[Exception]:
    import yaml

    return yaml.YAMLError


def _link_errors(path: Path, body: str, corpus_path: Path) -> list[str]:
    import re

    errors: list[str] = []
    for match in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)|\[[^\]]+\]\(([^)]+)\)", body):
        target = match.group(1) or match.group(2)
        if target.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = target.split("#", 1)[0]
        if not target:
            continue
        destination = (path.parent / target).resolve()
        try:
            destination.relative_to(corpus_path.resolve())
        except ValueError:
            errors.append(f"{path}: link fora do corpus {target}")
            continue
        if not destination.exists():
            kind = "imagem" if match.group(1) else "link"
            errors.append(f"{path}: {kind} interno ausente {target}")
    return errors


def default_report(settings: Settings) -> CorpusReport:
    return validate_corpus(settings.corpus_path, settings.schema_path)
