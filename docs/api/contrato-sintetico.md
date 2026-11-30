---
id: DOC-API-002
title: Contrato sintético de API
product: vbconnection
module: api
document_type: api_contract
status: draft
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
  - DOC-API-001
tags:
  - api
  - sintetico
---

# Contrato sintético de API

## Resumo

Os endpoints sintéticos relacionados ao registro de aditivos são POST /synthetic/v1/addenda. O registro de contrato sintético usa POST /synthetic/v1/contracts. Nenhum dos dois foi observado em ambiente real.

## Operações

| Método | Caminho | Código esperado no exemplo | Autenticação |
| --- | --- | --- | --- |
| POST | /synthetic/v1/contracts | 201 | cabeçalho sem valor de credencial |
| POST | /synthetic/v1/addenda | 201 | cabeçalho sem valor de credencial |
| GET | /synthetic/v1/contracts/{id} | 200 | cabeçalho sem valor de credencial |

## Fora de escopo

Não há schema real, credencial ou URL de homologação neste documento.
