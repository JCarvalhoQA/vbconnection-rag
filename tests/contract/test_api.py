from fastapi.testclient import TestClient

from vbconnection_rag.api.app import create_app
from vbconnection_rag.generation.grounded import ExtractiveGenerator
from vbconnection_rag.service import KnowledgeService


def test_api_contract_and_authorization(settings, reader) -> None:
    del reader
    service = KnowledgeService(settings, generator=ExtractiveGenerator())
    service.ingest_path(settings.corpus_path)
    app = create_app(settings, service)
    client = TestClient(app)

    assert client.get("/health").json()["status"] == "ok"
    ready = client.get("/ready")
    assert ready.status_code == 200
    assert ready.json()["generator"] == "extractive-v1"

    question = "Qual campo é obrigatório no registro de contrato sintético da UF-EXEMPLO?"
    denied = client.post("/v1/query", json={"query": question})
    assert denied.status_code == 401

    headers = {"X-API-Key": "reader"}
    found = client.post(
        "/v1/query",
        headers=headers,
        json={"query": "Qual campo é obrigatório no registro de contrato sintético da UF-EXEMPLO?"},
    )
    assert found.status_code == 200
    body = found.json()
    assert body["abstained"] is False
    assert body["citations"][0]["document_id"] == "DOC-RGR-002"

    missing = client.get("/v1/documents/DOC-NAO-EXISTE", headers=headers)
    assert missing.status_code == 404

    forbidden = client.post("/v1/ingest", headers=headers, json={"path": "docs"})
    assert forbidden.status_code == 403

    admin_headers = {"X-API-Key": "admin"}
    metrics = client.get("/v1/metrics", headers=admin_headers)
    assert metrics.status_code == 200
    assert metrics.json()["queries"] >= 1

    schema = client.get("/openapi.json")
    paths = schema.json()["paths"]
    for path in [
        "/health",
        "/ready",
        "/v1/query",
        "/v1/search",
        "/v1/ingest",
        "/v1/documents",
        "/v1/documents/{document_id}",
        "/v1/index/status",
        "/v1/metrics",
    ]:
        assert path in paths
