---
id: DOC-RGR-002
title: Registro de contrato sintético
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
  - DOC-RGR-003
  - DOC-DTR-002
  - DOC-QE-002
tags:
  - regras
  - sintetico
rule_ids:
  - BR-SYN-CTR-001
test_case_ids:
  - TC-SYN-001
automation_refs:
  - tests/synthetic/test_contract.py
ufs:
  - UF-EXEMPLO
depends_on_mock: false
executed_in_real_environment: false
---

# Registro de contrato sintético

## Resumo

O campo obrigatório no registro de contrato sintético da UF-EXEMPLO é codigo_sintetico_veiculo. A regra é BR-SYN-CTR-001. O caso de teste sintético TC-SYN-001 cobre esta regra. Este texto é sintético e não descreve um DETRAN real.

A diferença sintética entre o fluxo de contrato e o aditivo RS é que o contrato nasce sem contrato base. A comparação com o aditivo RS sintético usa a regra BR-SYN-ARS-001 apenas como referência cruzada.

## Contexto

O exemplo existe para exercitar identificação de regra, citação e rastreabilidade.

## Pré-condições

- O corpus carregado é o corpus sintético deste repositório.
- A UF do exemplo é UF-EXEMPLO.

## Fluxo principal

1. Informar `codigo_sintetico_veiculo`.
2. Confirmar que a regra BR-SYN-CTR-001 permanece com validação `not_validated`.

## Fluxos alternativos

Não há fluxo alternativo comprovado. A ausência não autoriza inventar um.

## Exceções

Se a UF pedida não estiver no texto recuperado, a plataforma se abstém.

## Campos

| Campo | Obrigatório | UF |
| --- | --- | --- |
| codigo_sintetico_veiculo | sim | UF-EXEMPLO |

## Perfis

O perfil sintético `operador-exemplo` é o único citado. Ele não corresponde a um perfil real.

## Dependências

Depende da página [UF exemplo](../detrans/uf-exemplo.md).

## Critérios de aceite

- A resposta cita BR-SYN-CTR-001 e `codigo_sintetico_veiculo`.
- A resposta não apresenta a regra como validada em homologação.

## Evidências

Não há evidência de ambiente real. `executed_in_real_environment` é falso.
