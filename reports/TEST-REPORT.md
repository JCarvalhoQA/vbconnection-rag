# Testes

Data: 2026-11-30. Interpretador local: Python 3.14.5. Ambiente: `.venv`.

| Comando | Resultado |
|---|---|
| `ruff check src tests mcp_server scripts ui` | All checks passed |
| `mypy src` | Success: no issues found in 47 source files |
| `pytest` | 20 passed |
| `mkdocs build --strict` | Exit 0. Build em 0,68 s, sem aviso de página excluída |
| `scan_secrets.py` | Nenhum segredo encontrado |
| `scan_prohibited.py` | Nenhum arquivo proibido |

Os 20 testes cobrem metadados, chunking, recuperação híbrida, abstenção, divergência, ingestão incremental inclusive depois de reabrir o store, documento restrito, conectores com fixture sintética, contrato da API, Qdrant em memória, dataset de avaliação, ferramentas do MCP e o scanner de segredos.

O CI do GitHub ainda não executou estes workflows. O resultado acima é local.
