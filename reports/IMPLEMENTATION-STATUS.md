# Status de implementação

Medido em 2026-11-30, no host Windows, com Qdrant em `127.0.0.1:6335`.

## Quality Gates

| Gate | Status | Evidência |
|---|---|---|
| 0 Discovery | PASS | `DISCOVERY-REPORT.md` |
| 1 Docs as Code | PASS | `mkdocs build --strict` concluiu sem exclusão de página. Navegação conferida no navegador. |
| 2 Migração | BLOCKED | 21 páginas descobertas. 0 páginas corporativas gravadas. |
| 3 Ingestão | PASS | 28 documentos, 71 chunks. Reabertura do índice: `embedded=0`, `skipped_unchanged=71`. |
| 4 RAG | PARTIAL | Busca, citação, abstenção e Qdrant persistente funcionam. Ollama ausente. Embeddings ainda não são semânticos. |
| 5 API e interface | PARTIAL | API real respondeu com `DOC-RGR-002`. A página Streamlit abriu com 28 documentos e 71 chunks. O clique no navegador embutido não chegou ao websocket do Streamlit. O `AppTest` executou a mesma consulta e citou `DOC-RGR-002`. |
| 6 MCP | PARTIAL | Cliente MCP por stdio listou 11 ferramentas e `get_business_rule` citou `DOC-RGR-002`. O Cursor ainda precisa recarregar o servidor descrito em `.cursor/mcp.json`. |
| 7 Quality Engineering | PARTIAL | Matriz sintética gerada. O repositório Playwright público não foi copiado. Postman real não foi exportado. |
| 8 Avaliação e CI | PARTIAL | Avaliação local no corpus sintético atingiu as metas declaradas para esse corpus. Os workflows ainda não rodaram no GitHub. Latência P50/P95 não foi medida. |

## Critério de MVP

| Critério | Situação |
|---|---|
| Wiki local e build strict | Atendido |
| Metadados validados | Atendido pelos testes e pelo `vb-rag validate` indireto via pytest |
| Corpus indexado no Qdrant | 28 documentos e 71 chunks |
| Recuperação por similaridade | `query_points` no Qdrant 1.15.4 |
| Resposta com citação verificável | `DOC-RGR-002`, chunk `95e8c8294bf0ed29` |
| Abstenção sem evidência | Pergunta sobre a Bahia: abstenção, sem citação |
| Atualização incremental | 71 chunks reaproveitados na segunda ingestão |
| Remoção de documento | Coberta em `tests/unit/test_retrieval.py` |
| LLM gerando a partir do contexto | Não atendido. O gerador desta execução é `extractive-v1`. |
