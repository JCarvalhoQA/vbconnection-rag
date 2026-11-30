from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vbconnection_rag.agents import tools  # noqa: E402
from vbconnection_rag.config import Settings  # noqa: E402
from vbconnection_rag.models import UserContext  # noqa: E402
from vbconnection_rag.service import KnowledgeService  # noqa: E402


def build_service() -> tuple[KnowledgeService, UserContext]:
    settings = Settings.from_env(ROOT)
    service = KnowledgeService(settings)
    if settings.corpus_path.exists():
        service.ingest_path(settings.corpus_path)
    user = UserContext(role="reader", clearance=["public", "internal"], subject="mcp-local")
    return service, user


def main() -> None:
    from mcp.server.mcpserver import MCPServer

    service, user = build_service()
    mcp = MCPServer("vbconnection-knowledge")

    @mcp.tool()
    def search_knowledge(query: str, module: str | None = None) -> dict:
        """Busca conhecimento autorizado e devolve resposta com citações."""
        return tools.search_knowledge(service, user, query, module)

    @mcp.tool()
    def get_business_rule(rule_id: str) -> dict:
        """Recupera uma regra de negócio pelo identificador."""
        return tools.get_business_rule(service, user, rule_id)

    @mcp.tool()
    def get_document(document_id: str) -> dict:
        """Consulta os metadados de um documento autorizado."""
        return tools.get_document(service, user, document_id)

    @mcp.tool()
    def get_detran_rules(uf: str) -> dict:
        """Recupera regras do corpus para uma UF. Não copia regra de outra UF."""
        return tools.get_detran_rules(service, user, uf)

    @mcp.tool()
    def get_module_documentation(module: str) -> dict:
        """Lista documentos autorizados de um módulo."""
        return tools.get_module_documentation(service, user, module)

    @mcp.tool()
    def get_test_cases(rule_id: str | None = None) -> dict:
        """Lista casos de teste sintéticos e a regra relacionada."""
        return tools.get_test_cases(service, user, rule_id)

    @mcp.tool()
    def get_automation_coverage() -> dict:
        """Mostra a matriz de rastreabilidade e lacunas do corpus carregado."""
        return tools.get_automation_coverage(service, user)

    @mcp.tool()
    def get_api_contract(term: str) -> dict:
        """Busca contratos de API no corpus autorizado."""
        return tools.get_api_contract(service, user, term)

    @mcp.tool()
    def get_related_requirements(document_id: str) -> dict:
        """Lista documentos e regras relacionados a um documento."""
        return tools.get_related_requirements(service, user, document_id)

    @mcp.tool()
    def find_documentation_gaps() -> dict:
        """Aponta regras sem teste ou sem automação no corpus carregado."""
        return tools.find_documentation_gaps(service, user)

    @mcp.tool()
    def analyze_change_impact(field_name: str) -> dict:
        """Indica documentos do corpus que citam um campo. Não infere impacto fora da evidência."""
        return tools.analyze_change_impact(service, user, field_name)

    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
