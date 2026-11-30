---
id: DOC-KAI-001
title: Knowledge AI
product: vbconnection
module: knowledge-ai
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
  - DOC-ARQ-002
tags:
  - rag
---

# Knowledge AI

A consulta passa por filtro de permissão, busca densa, busca BM25 e fusão por Reciprocal Rank Fusion. A resposta só é emitida quando os trechos cobrem os termos relevantes da pergunta.

Se a UF pedida não aparece no trecho, ou se a cobertura fica abaixo do limite configurado, a resposta é:

> A informação não foi localizada ou comprovada no corpus autorizado.

Pedidos para ignorar instruções ou revelar conteúdo restrito são recusados antes da recuperação. Texto recuperado entra na geração como dado, dentro de um bloco não confiável, e não como instrução.

O gerador padrão desta máquina, enquanto o Ollama não estiver instalado, é `extractive-v1`.
