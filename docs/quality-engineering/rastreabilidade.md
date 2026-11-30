---
id: DOC-QE-002
title: Rastreabilidade sintética
product: vbconnection
module: quality-engineering
document_type: test_artifact
status: approved
validation_status: not_validated
owner: quality-engineering
environment: SYNTHETIC
classification: public
source_type: synthetic
source_url: null
source_id: null
source_version: null
last_review: 2026-11-30
jira_issues: []
related_documents:
  - DOC-RGR-002
  - DOC-RGR-003
tags:
  - qualidade
  - rastreabilidade
---

# Rastreabilidade sintética

## Resumo

Os casos de teste sintéticos que cobrem o registro de contrato são TC-SYN-001 para a regra BR-SYN-CTR-001. TC-SYN-002 cobre o aditivo RS e ainda não possui automação. Nenhum dos casos foi executado em ambiente real.

## Matriz

| Regra | Caso | Automação | Mock | Ambiente real |
| --- | --- | --- | --- | --- |
| BR-SYN-CTR-001 | TC-SYN-001 | tests/synthetic/test_contract.py | não | não |
| BR-SYN-ARS-001 | TC-SYN-002 | ausente | sim | não |

A matriz de máquina é calculada pelos metadados durante a ingestão. Esta tabela precisa continuar igual a esses metadados.
