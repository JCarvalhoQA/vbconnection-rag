from vbconnection_rag.generation.grounded import ExtractiveGenerator
from vbconnection_rag.indexing.qdrant_store import QdrantVectorStore
from vbconnection_rag.service import KnowledgeService


def test_qdrant_memory_roundtrip_and_backup(settings, reader) -> None:
    store = QdrantVectorStore(":memory:", "vbconnection_test", 384)
    service = KnowledgeService(settings, store=store, generator=ExtractiveGenerator())
    result = service.ingest_path(settings.corpus_path)
    assert result.chunks == store.count()
    assert store.health()
    answer = service.query(
        "Qual campo é obrigatório no registro de contrato sintético da UF-EXEMPLO?",
        reader,
    )
    assert answer.citations[0].document_id == "DOC-RGR-002"
    exported = store.export_records()
    assert exported
    store.clear()
    assert store.count() == 0
