from __future__ import annotations


def public_metrics(metrics: dict[str, int]) -> dict[str, int]:
    return {
        "queries": int(metrics.get("queries", 0)),
        "abstentions": int(metrics.get("abstentions", 0)),
        "refusals": int(metrics.get("refusals", 0)),
        "ingested_documents": int(metrics.get("ingested_documents", 0)),
        "ingested_chunks": int(metrics.get("ingested_chunks", 0)),
    }
