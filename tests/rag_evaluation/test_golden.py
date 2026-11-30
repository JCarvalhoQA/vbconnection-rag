from pathlib import Path

from vbconnection_rag.evaluation.runner import run_dataset
from vbconnection_rag.generation.grounded import ExtractiveGenerator
from vbconnection_rag.service import KnowledgeService


def test_golden_dataset(settings, reader, repo_root: Path) -> None:
    service = KnowledgeService(settings, generator=ExtractiveGenerator())
    service.ingest_path(settings.corpus_path)
    summary = run_dataset(service, repo_root / "evaluation" / "datasets" / "golden.json", reader)
    assert summary["unauthorized_exposures"] == 0
    assert summary["divergence_failures"] == 0
    assert summary["abstention_accuracy"] == 1
    assert summary["faithfulness"] >= 0.9
    assert summary["citation_accuracy"] >= 0.95
    assert summary["recall_at_5"] >= 0.85
    assert summary["skipped"] == 1
