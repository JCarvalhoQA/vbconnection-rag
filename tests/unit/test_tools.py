from vbconnection_rag.agents import tools
from vbconnection_rag.generation.grounded import ExtractiveGenerator
from vbconnection_rag.service import KnowledgeService


def test_mcp_tools_return_sources(settings, reader) -> None:
    service = KnowledgeService(settings, generator=ExtractiveGenerator())
    service.ingest_path(settings.corpus_path)
    result = tools.search_knowledge(
        service,
        reader,
        "Qual campo é obrigatório no registro de contrato sintético da UF-EXEMPLO?",
    )
    assert result["citations"][0]["document_id"] == "DOC-RGR-002"
    rule = tools.get_business_rule(service, reader, "BR-SYN-CTR-001")
    assert "BR-SYN-CTR-001" in rule["answer"]
    gaps = tools.find_documentation_gaps(service, reader)
    assert any(item["id"] == "BR-SYN-ARS-001" for item in gaps["gaps"])
    impact = tools.analyze_change_impact(service, reader, "chassi_sintetico")
    assert impact["insufficient_evidence"] is False
    assert "DOC-DTR-002" in impact["documents"]
