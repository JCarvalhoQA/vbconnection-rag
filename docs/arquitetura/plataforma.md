---
id: DOC-ARQ-002
title: Plataforma de conhecimento
product: vbconnection
module: arquitetura
document_type: architecture
status: approved
validation_status: not_validated
owner: quality-engineering
environment: LOCAL
classification: public
source_type: manual
source_url: null
source_id: null
source_version: null
last_review: 2026-11-30
jira_issues: []
related_documents:
  - DOC-ARQ-001
  - DOC-KAI-001
tags:
  - arquitetura
---

# Plataforma de conhecimento

## Fluxo

```mermaid
flowchart LR
    fontes[Fontes] --> markdown[Markdown]
    markdown --> wiki[MkDocs]
    markdown --> chunks[Chunks]
    chunks --> vetor[Qdrant]
    vetor --> busca[Busca hibrida]
    busca --> resposta[Resposta citada]
```

## Decisões

| Peça | Escolha desta entrega | Motivo |
| --- | --- | --- |
| Embedding padrão | hashing-sha256-v1 | Roda sem download e é determinístico no CI |
| Embedding desejado | BGE-M3 | Multilíngue; ainda ausente no FastEmbed Python 0.9.1 |
| Vetor | Qdrant | Persistência local e filtro por metadado |
| Geração | Ollama quando disponível; extrativa quando não | Não inventar fato e não enviar corpus a provedor externo |
| Orquestração | Pipeline próprio | O pacote llama-index metapacote puxa cliente OpenAI |

## Substituição

`EMBEDDING_PROVIDER=fastembed` troca o vetor sem alterar a API. `QDRANT_URL` troca a memória local pelo Qdrant. `OLLAMA_BASE_URL` liga o modelo local.
