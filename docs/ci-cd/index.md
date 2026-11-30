---
id: DOC-CICD-001
title: CI/CD
product: vbconnection
module: ci-cd
document_type: runbook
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
  - cicd
---

# CI/CD

Os workflows em `.github/workflows` cobrem documentação, código, avaliação e segurança. A execução usa o corpus sintético. Não há publicação em GitHub Pages.

Um workflow verde não comprova comportamento de DETRAN. Ele comprova que o repositório constrói e que os testes locais passaram.
