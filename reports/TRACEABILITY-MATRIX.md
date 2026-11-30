# Matriz de rastreabilidade

Origem: front matter do corpus sintético, agregada por `KnowledgeService.traceability()` em 2026-11-30. A versão para máquina está em `reports/traceability.json` e `reports/traceability.csv`.

| Regra | Documento | Teste | Automação | UF | Validação |
|---|---|---|---|---|---|
| BR-SYN-CTR-001 | DOC-RGR-002 | TC-SYN-001 | `tests/synthetic/test_contract.py` | UF-EXEMPLO | not_validated |
| BR-SYN-ARS-001 | DOC-RGR-003 | TC-SYN-002 | nenhuma | UF-EXEMPLO | not_validated |
| BR-SYN-UF-001 | DOC-DTR-002 | nenhum | nenhuma | UF-EXEMPLO | not_validated |
| BR-SYN-PRZ-001 | DOC-RGR-004 | nenhum | nenhuma | UF-EXEMPLO | divergent |
| BR-SYN-PRZ-002 | DOC-RGR-005 | nenhum | nenhuma | UF-EXEMPLO | divergent |

## Lacunas encontradas

- `BR-SYN-UF-001`, `BR-SYN-PRZ-001` e `BR-SYN-PRZ-002` não têm caso de teste.
- `BR-SYN-ARS-001`, `BR-SYN-UF-001`, `BR-SYN-PRZ-001` e `BR-SYN-PRZ-002` não têm automação.
- `TC-SYN-002` depende de mock e não tem automação. `depends_on_mock` é verdadeiro e `executed_in_real_environment` é falso.
- `TC-SYN-001` tem referência de automação sintética e também não declara execução em ambiente real.

Esta matriz não descreve cobertura de DETRAN real.
