# Avaliação do RAG

Execução: `python -m vbconnection_rag.cli evaluate`, em 2026-11-30, com o índice no Qdrant `127.0.0.1:6335` e gerador `extractive-v1`.

Dataset: `evaluation/datasets/golden.json`. 10 casos. 9 medidos. Q10 ignorada porque pede modelo semântico e o provedor ativo é hashing.

## Métricas medidas

| Métrica | Medido | Meta de engenharia |
|---|---|---|
| Recall@5 | 1,00 | >= 0,85 |
| Precision@5 | 0,18 | não havia meta numérica |
| MRR | 0,67 | não havia meta numérica |
| nDCG@5 | 1,00 | não havia meta numérica |
| Faithfulness | 1,00 | >= 0,90 |
| Citation accuracy | 1,00 | >= 0,95 |
| Citation coverage | 1,00 | não havia meta numérica |
| Abstention accuracy | 1,00 | >= 0,90 |
| Exposição não autorizada | 0 | 0 |
| Falhas de divergência | 0 | 0 |

Esses números valem para o corpus sintético e para o gerador extrativo. Eles não medem paráfrase, resposta de LLM nem conhecimento corporativo.

Precision@5 fica baixa porque o denominador é 5 e a resposta devolve só os trechos que passam o filtro de cobertura. Recall@5 permanece 1 porque o documento relevante está entre os retornados.

## Consultas reais

Pergunta do contrato sintético, pela CLI e pela API:

- Abstenção: não.
- Citação: `DOC-RGR-002`.
- Gerador: `extractive-v1`.
- Limitação registrada: Ollama não estava disponível.

Pergunta sobre campos obrigatórios na Bahia:

- Abstenção: sim.
- Citações: nenhuma.
- Texto: "A informação não foi localizada ou comprovada no corpus autorizado."

A divergência de `prazo_sintetico` citou `DOC-RGR-004` e `DOC-RGR-005` no caso Q5.

Latência P50 e P95 não foram medidas nesta execução.
