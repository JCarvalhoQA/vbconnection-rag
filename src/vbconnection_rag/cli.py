from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from vbconnection_rag.config import Settings
from vbconnection_rag.evaluation.runner import run_dataset
from vbconnection_rag.models import UserContext
from vbconnection_rag.service import KnowledgeService
from vbconnection_rag.validation.corpus import validate_corpus


def local_reader() -> UserContext:
    return UserContext(role="reader", clearance=["public", "internal"], subject="local-cli")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="vb-rag")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("validate")
    ingest = sub.add_parser("ingest")
    ingest.add_argument("--path", default="docs")
    query = sub.add_parser("query")
    query.add_argument("question")
    evaluate = sub.add_parser("evaluate")
    evaluate.add_argument("--dataset", default="evaluation/datasets/golden.json")
    args = parser.parse_args(argv)
    settings = Settings.from_env()

    if args.command == "validate":
        report = validate_corpus(settings.corpus_path, settings.schema_path)
        print(json.dumps(report.model_dump(), ensure_ascii=False, indent=2))
        return 1 if report.errors else 0

    service = KnowledgeService(settings)
    if args.command == "ingest":
        result = service.ingest_path((settings.project_root / args.path).resolve())
        print(json.dumps(result.model_dump(), ensure_ascii=False, indent=2))
        return 0
    service.ingest_path(settings.corpus_path)
    if args.command == "query":
        answer = service.query(args.question, local_reader())
        print(json.dumps(answer.model_dump(), ensure_ascii=False, indent=2))
        return 0
    if args.command == "evaluate":
        dataset = Path(args.dataset)
        if not dataset.is_absolute():
            dataset = settings.project_root / dataset
        summary = run_dataset(service, dataset, local_reader())
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        failed = (
            summary["unauthorized_exposures"] > 0
            or summary["divergence_failures"] > 0
            or summary["abstention_accuracy"] < 1
        )
        return 1 if failed else 0
    return 2


if __name__ == "__main__":
    sys.exit(main())
