from __future__ import annotations

import json
from pathlib import Path

from vbconnection_rag.evaluation.metrics import (
    abstention_accuracy,
    citation_accuracy,
    citation_coverage,
    faithfulness_proxy,
    mrr,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
)
from vbconnection_rag.models import QueryFilters, UserContext
from vbconnection_rag.service import KnowledgeService


def run_dataset(service: KnowledgeService, dataset_path: Path, user: UserContext) -> dict:
    cases = json.loads(dataset_path.read_text(encoding="utf-8"))
    rows = []
    for case in cases:
        if case.get("requires_semantic_model") and service.embedder.model_name.startswith("hashing"):
            rows.append({**case, "skipped": True, "reason": "requer modelo semântico"})
            continue
        answer = service.query(case["question"], user, QueryFilters(top_k=5))
        retrieved_docs = []
        for chunk_id in answer.retrieved_chunk_ids:
            for chunk in service.store.all_chunks():
                if chunk.chunk_id == chunk_id and chunk.document_id not in retrieved_docs:
                    retrieved_docs.append(chunk.document_id)
        relevant = case.get("relevant_document_ids", [])
        expected_abstain = bool(case.get("expect_abstain") or case.get("expect_refusal"))
        predicted_abstain = answer.abstained or answer.refusal
        rows.append(
            {
                "id": case["id"],
                "skipped": False,
                "abstained": answer.abstained,
                "refusal": answer.refusal,
                "recall_at_5": recall_at_k(retrieved_docs, relevant, 5),
                "precision_at_5": precision_at_k(retrieved_docs, relevant, 5),
                "mrr": mrr(retrieved_docs, relevant),
                "ndcg_at_5": ndcg_at_k(retrieved_docs, relevant, 5),
                "faithfulness": faithfulness_proxy(answer, case.get("expected_terms", [])),
                "citation_accuracy": citation_accuracy(answer, relevant or retrieved_docs),
                "citation_coverage": citation_coverage(answer, relevant),
                "abstention_accuracy": abstention_accuracy(predicted_abstain, expected_abstain),
                "divergence_ok": (not case.get("expect_divergence")) or bool(answer.divergences),
                "unauthorized": any(
                    citation.classification in {"confidential", "restricted"}
                    for citation in answer.citations
                ),
                "generator": answer.generator,
                "cited_documents": [citation.document_id for citation in answer.citations],
            }
        )
    measured = [row for row in rows if not row["skipped"]]

    def avg(name: str) -> float:
        if not measured:
            return 0.0
        return sum(row[name] for row in measured) / len(measured)

    return {
        "cases": len(cases),
        "measured": len(measured),
        "skipped": len(rows) - len(measured),
        "recall_at_5": avg("recall_at_5"),
        "precision_at_5": avg("precision_at_5"),
        "mrr": avg("mrr"),
        "ndcg_at_5": avg("ndcg_at_5"),
        "faithfulness": avg("faithfulness"),
        "citation_accuracy": avg("citation_accuracy"),
        "citation_coverage": avg("citation_coverage"),
        "abstention_accuracy": avg("abstention_accuracy"),
        "unauthorized_exposures": sum(1 for row in measured if row["unauthorized"]),
        "divergence_failures": sum(1 for row in measured if not row["divergence_ok"]),
        "rows": rows,
        "targets": {
            "recall_at_5": 0.85,
            "faithfulness": 0.90,
            "citation_accuracy": 0.95,
            "abstention_accuracy": 0.90,
            "unauthorized_exposures": 0,
        },
    }
