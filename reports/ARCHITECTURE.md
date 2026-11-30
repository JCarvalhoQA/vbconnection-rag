# Arquitetura implementada

O Markdown em `docs/` é a fonte canônica. O MkDocs e o pipeline RAG leem esses mesmos arquivos.

```mermaid
flowchart LR
  docs[Markdown versionado] --> mkdocs[MkDocs Material]
  docs --> ingest[Ingestão e validação]
  ingest --> chunks[Chunking por heading]
  chunks --> embed[Embeddings substituíveis]
  embed --> qdrant[Qdrant ou memória]
  qdrant --> hybrid[Denso + BM25 + RRF]
  hybrid --> answer[Geração fundamentada]
  answer --> api[FastAPI]
  answer --> ui[Streamlit]
  answer --> mcp[MCP]
```

## Substituição de provedores

| Peça | Implementação atual | Troca prevista |
|---|---|---|
| Embeddings | `hashing-sha256-v1`, 384 dimensões | `EMBEDDING_PROVIDER=fastembed` |
| Vetor | Qdrant quando `QDRANT_URL` existe; memória no pytest | URL do Qdrant |
| Geração | Ollama se `GET /api/tags` responder em 2 segundos; senão `extractive-v1` | `OLLAMA_BASE_URL` e `OLLAMA_MODEL` |
| Orquestração | Pipeline próprio | LlamaIndex não entrou nas dependências porque o metapacote puxa cliente OpenAI |

## Segurança no fluxo

A classificação `restricted` é rejeitada na ingestão e não volta na busca. O papel do chamador vem da chave de API no servidor, não do corpo da requisição. Documentos recuperados entram na geração como dados, entre marcações de conteúdo não confiável. Consulta com padrão de injeção é recusada antes da busca.

## Desvio consciente

BGE-M3 não está no FastEmbed 0.9.1. O padrão local é o hashing determinístico, para o CI não baixar modelo. Ele não recupera paráfrase. A pergunta Q10 do dataset fica fora da medição enquanto o provedor começar com `hashing`.
