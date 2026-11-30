from __future__ import annotations

from vbconnection_rag.models import QueryFilters, UserContext
from vbconnection_rag.service import KnowledgeService


def search_knowledge(service: KnowledgeService, user: UserContext, query: str, module: str | None = None) -> dict:
    filters = QueryFilters(module=module) if module else QueryFilters()
    answer = service.query(query, user, filters)
    return answer.model_dump()


def get_business_rule(service: KnowledgeService, user: UserContext, rule_id: str) -> dict:
    filters = QueryFilters(top_k=5)
    answer = service.query(rule_id, user, filters)
    return answer.model_dump()


def get_document(service: KnowledgeService, user: UserContext, document_id: str) -> dict:
    document = service.document(document_id, user)
    if document is None:
        return {"found": False, "document_id": document_id}
    meta = document.metadata
    return {
        "found": True,
        "id": meta.id,
        "title": meta.title,
        "status": meta.status,
        "validation_status": meta.validation_status,
        "classification": meta.classification,
        "source_type": meta.source_type,
        "module": meta.module,
    }


def get_detran_rules(service: KnowledgeService, user: UserContext, uf: str) -> dict:
    answer = service.query(f"regras aplicáveis {uf}", user, QueryFilters(uf=uf))
    return answer.model_dump()


def get_module_documentation(service: KnowledgeService, user: UserContext, module: str) -> dict:
    documents = [item for item in service.list_documents(user) if item["module"] == module]
    return {"module": module, "documents": documents}


def get_test_cases(service: KnowledgeService, user: UserContext, rule_id: str | None = None) -> dict:
    matrix = service.traceability()
    if rule_id:
        rules = [item for item in matrix["rules"] if item["rule_id"] == rule_id]
        return {"rules": rules}
    return {"tests": matrix["tests"]}


def get_automation_coverage(service: KnowledgeService, user: UserContext) -> dict:
    del user
    return service.traceability()


def get_api_contract(service: KnowledgeService, user: UserContext, term: str) -> dict:
    answer = service.query(term, user, QueryFilters(document_type="api_contract"))
    return answer.model_dump()


def get_related_requirements(service: KnowledgeService, user: UserContext, document_id: str) -> dict:
    document = service.document(document_id, user)
    if document is None:
        return {"found": False, "document_id": document_id}
    return {
        "found": True,
        "document_id": document_id,
        "related_documents": document.metadata.related_documents,
        "jira_issues": document.metadata.jira_issues,
        "rule_ids": document.metadata.rule_ids,
    }


def find_documentation_gaps(service: KnowledgeService, user: UserContext) -> dict:
    del user
    return {"gaps": service.traceability()["gaps"]}


def analyze_change_impact(service: KnowledgeService, user: UserContext, field_name: str) -> dict:
    answer = service.query(field_name, user, QueryFilters(top_k=8))
    modules = sorted({citation.document_id for citation in answer.citations})
    return {
        "field_name": field_name,
        "insufficient_evidence": answer.insufficient_evidence,
        "documents": modules,
        "limitations": answer.limitations,
        "citations": [citation.model_dump() for citation in answer.citations],
    }
