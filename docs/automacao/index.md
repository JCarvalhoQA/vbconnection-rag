---
id: DOC-AUT-001
title: Automação
product: vbconnection
module: automacao
document_type: index
status: draft
validation_status: not_validated
owner: quality-engineering
environment: SYNTHETIC
classification: public
source_type: git
source_url: https://github.com/JCarvalhoQA/vbconnection-quality-engineering
source_id: null
source_version: null
last_review: 2026-11-30
jira_issues: []
related_documents:
  - DOC-QE-002
tags:
  - automacao
---

# Automação

O repositório público `vbconnection-quality-engineering` contém pastas como `e2e`, `pages`, `fixtures` e `tests`, além de workflow em `.github`. Esta página não copia cenários, seletores ou dados de execução.

Mock e ambiente real ficam em campos separados. Um teste com `depends_on_mock: true` não é registrado como validação de homologação.

O exemplo sintético TC-SYN-001 aponta para `tests/synthetic/test_contract.py`, um caminho ilustrativo que não existe naquele repositório.
