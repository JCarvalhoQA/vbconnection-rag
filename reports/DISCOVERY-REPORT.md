# Discovery

Data da coleta: 2026-11-30. Repositório público `JCarvalhoQA/vbconnection-rag`.

## Repositório

| Item | Evidência |
|---|---|
| Remote | `https://github.com/JCarvalhoQA/vbconnection-rag` |
| Visibilidade | Pública |
| Estado no clone | Sem commits e sem arquivos |
| Branch de trabalho | `feat/knowledge-platform-foundation` |
| Cópia local | `C:\Users\Janderson Santos\Documents\GitHub\vbconnection-rag` |

Como o remoto é público, o corpus versionado ficou restrito a conteúdo sintético e estrutural.

## Ambiente local

| Ferramenta | Resultado |
|---|---|
| Python | 3.14.5 no host. O pacote exige `>=3.12`. CI e Docker usam 3.12. `py -3.12` não está instalado. |
| Docker | 29.8.1. Imagem `qdrant/qdrant:v1.15.4` sobe em `127.0.0.1:6335`. A porta 6333 já estava ocupada. |
| Ollama | Ausente no PATH e nas pastas padrão de instalação. |
| Git | 2.53.0 |

## Fontes

| Fonte | Resultado |
|---|---|
| Confluence, página 4370661378 | Leitura autorizada. A árvore tem 21 páginas: a raiz e 20 filhas. O conteúdo não foi copiado. |
| Espaço VA, pasta QA e templates | Não exportados. O mesmo bloqueio de repositório público se aplica. |
| Jira VA | Não exportado. |
| Postman | Nenhuma collection foi gravada. O conector foi exercitado com fixture sintética. |
| Quality Engineering | O repositório público `JCarvalhoQA/vbconnection-quality-engineering` foi listado. Os testes não foram copiados. |
| Knowledge MCP | `list_projects` retornou o projeto `vbauto`. `query_knowledge` retornou `NO_KEY`. |

## Decisão

A fatia vertical usa o corpus Markdown sintético deste repositório. A migração corporativa permanece bloqueada até o repositório deixar de ser público e a exportação ser autorizada.
