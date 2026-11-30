# Segurança

Verificado em 2026-11-30.

## Controles exercitados

| Controle | Resultado |
|---|---|
| `scripts/scan_secrets.py` | Nenhum segredo encontrado. |
| `scripts/scan_prohibited.py` | Nenhum arquivo proibido. |
| API sem `X-API-Key` | HTTP 401. |
| Papel no corpo da requisição | Ignorado. A chave escolhe reader ou admin. |
| Documento `restricted` | Rejeitado na ingestão e ausente da busca. Teste de unidade. |
| Injeção de instrução | Recusa antes da recuperação, sem citação. Caso Q4. |
| Exportação corporativa | Desligada por padrão. |
| Auditoria | `reports/audit.jsonl` guarda hash da consulta, não o texto. O arquivo está no `.gitignore`. |

## O que não foi medido

Não houve varredura de CVE com `pip-audit`. O workflow `security.yml` existe e ainda não rodou no GitHub. A compatibilidade do cliente Qdrant 1.20.0 com o servidor 1.15.4 foi desativada no aviso do cliente; as chamadas de índice, busca e contagem responderam HTTP 200.

## Dados que ficam de fora do Git

Tokens, `.env`, `.venv`, `site/`, armazenamento do Qdrant, modelos baixados, auditoria e evidência não sanitizada.
