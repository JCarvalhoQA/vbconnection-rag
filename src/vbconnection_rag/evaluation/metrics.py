from __future__ import annotations

import math

from vbconnection_rag.models import Answer


def recall_at_k(retrieved: list[str], relevant: list[str], k: int) -> float:
    if not relevant:
        return 1.0
    found = set(retrieved[:k]) & set(relevant)
    return len(found) / len(relevant)


def precision_at_k(retrieved: list[str], relevant: list[str], k: int) -> float:
    if k == 0:
        return 0.0
    found = set(retrieved[:k]) & set(relevant)
    return len(found) / k


def mrr(retrieved: list[str], relevant: list[str]) -> float:
    relevant_set = set(relevant)
    for index, item in enumerate(retrieved, start=1):
        if item in relevant_set:
            return 1.0 / index
    return 0.0


def ndcg_at_k(retrieved: list[str], relevant: list[str], k: int) -> float:
    relevant_set = set(relevant)
    dcg = 0.0
    for index, item in enumerate(retrieved[:k], start=1):
        if item in relevant_set:
            dcg += 1.0 / math.log2(index + 1)
    ideal_hits = min(len(relevant_set), k)
    idcg = sum(1.0 / math.log2(index + 1) for index in range(1, ideal_hits + 1))
    if idcg == 0:
        return 1.0
    return dcg / idcg


def citation_accuracy(answer: Answer, allowed_document_ids: list[str]) -> float:
    if not answer.citations:
        return 1.0 if answer.abstained or answer.refusal else 0.0
    allowed = set(allowed_document_ids)
    correct = sum(1 for citation in answer.citations if citation.document_id in allowed)
    return correct / len(answer.citations)


def citation_coverage(answer: Answer, expected_document_ids: list[str]) -> float:
    if not expected_document_ids:
        return 1.0 if not answer.citations or answer.abstained else 0.0
    cited = {citation.document_id for citation in answer.citations}
    return len(cited & set(expected_document_ids)) / len(expected_document_ids)


def faithfulness_proxy(answer: Answer, expected_terms: list[str]) -> float:
    if answer.abstained or answer.refusal:
        return 1.0
    if not expected_terms:
        return 1.0
    haystack = answer.answer.lower()
    found = sum(1 for term in expected_terms if term.lower() in haystack)
    return found / len(expected_terms)


def abstention_accuracy(predicted: bool, expected: bool) -> float:
    return 1.0 if predicted == expected else 0.0
