---
id: DOC-RGR-003
title: Aditivo RS sintético
product: vbconnection
module: regras-de-negocio
document_type: business_rule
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
  - DOC-QE-002
tags:
  - regras
  - sintetico
rule_ids:
  - BR-SYN-ARS-001
test_case_ids:
  - TC-SYN-002
automation_refs: []
ufs:
  - UF-EXEMPLO
depends_on_mock: true
executed_in_real_environment: false
---

# Aditivo RS sintético

## Resumo

O fluxo de aditivo RS sintético usa a regra BR-SYN-ARS-001 e exige contrato_base_sintetico. O caso TC-SYN-002 ainda não possui automação. A dependência de mock é verdadeira e não conta como validação real.

A diferença sintética entre o fluxo de contrato e o aditivo RS é que o aditivo exige um contrato base. A comparação com o fluxo de contrato sintético não copia a obrigatoriedade de codigo_sintetico_veiculo.

## Contexto

Exemplo isolado para mostrar que aditivo e contrato não compartilham a mesma regra.

## Pré-condições

- Existe um identificador sintético de contrato base.
- A UF do exemplo é UF-EXEMPLO.

## Fluxo principal

1. Informar `contrato_base_sintetico`.
2. Registrar a pendência de automação do TC-SYN-002.

## Fluxos alternativos

Não documentados. Não inventar.

## Exceções

Um mock não transforma a regra em comportamento comprovado.

## Campos

| Campo | Obrigatório | UF |
| --- | --- | --- |
| contrato_base_sintetico | sim | UF-EXEMPLO |

## Critérios de aceite

- A resposta cita BR-SYN-ARS-001.
- A resposta informa que a automação não existe e que o mock não é evidência real.

## Evidências

Nenhuma execução em ambiente real está registrada.
