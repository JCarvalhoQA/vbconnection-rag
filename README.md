# VBConnection Knowledge Engineering Platform

Base de conhecimento local do VBConnection. O Markdown versionado é a fonte canônica. A wiki MkDocs e o RAG leem os mesmos arquivos.

O repositório remoto é **público**. O corpus commitado é sintético. Conteúdo de Confluence, Jira, contratos reais e evidências de homologação não é gravado aqui enquanto a visibilidade e a autorização corporativa não mudarem.

## O que já funciona

- Wiki MkDocs Material com navegação, busca, modo claro/escuro e metadados.
- Validação de front matter, links e imagens.
- Ingestão, chunking, embedding substituível, Qdrant ou memória, busca híbrida e resposta com citação.
- Abstenção quando a UF ou o assunto não está no corpus.
- API FastAPI, interface Streamlit e servidor MCP.
- Testes de recuperação, contrato HTTP, migração sintética e avaliação.

## Pré-requisitos

- Python 3.12 ou superior. Esta máquina de desenvolvimento tem Python 3.14; a imagem Docker e o CI usam 3.12.
- Docker, para o Qdrant persistente.
- Ollama é opcional. Sem ele, a resposta é extrativa e cita os trechos recuperados.

## Instalação no Windows

```powershell
Set-Location "C:\Users\Janderson Santos\Documents\GitHub\vbconnection-rag"
py -3 -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev,docs,ui,mcp]"
Copy-Item .env.example .env
```

Preencha `RAG_READER_API_KEY` e `RAG_ADMIN_API_KEY` no `.env` local. Não commite esse arquivo.

## Wiki

```powershell
.\.venv\Scripts\mkdocs build --strict
.\.venv\Scripts\mkdocs serve
```

Abra `http://127.0.0.1:8000`.

## Índice e consulta

```powershell
.\.venv\Scripts\python -m vbconnection_rag.cli validate
.\.venv\Scripts\python -m vbconnection_rag.cli ingest
.\.venv\Scripts\python -m vbconnection_rag.cli query "Qual campo é obrigatório no registro de contrato sintético da UF-EXEMPLO?"
.\.venv\Scripts\python -m vbconnection_rag.cli evaluate
```

Para usar o Qdrant:

```powershell
docker compose up -d qdrant
$env:QDRANT_URL = "http://127.0.0.1:6335"
.\.venv\Scripts\python -m vbconnection_rag.cli ingest
```

## API e interface

```powershell
$env:RAG_READER_API_KEY = "local"
$env:RAG_ADMIN_API_KEY = "admin"
.\.venv\Scripts\python -m uvicorn vbconnection_rag.api.app:app --host 127.0.0.1 --port 8080
.\.venv\Scripts\python -m streamlit run ui/app.py
```

A API sobe em `http://127.0.0.1:8080`. A documentação OpenAPI fica em `/docs`.

## MCP no Cursor

O arquivo `.cursor/mcp.json` aponta para `.venv\Scripts\python.exe` e `mcp_server/server.py`. Não coloque token nesse arquivo. Reinicie o MCP depois de criar o ambiente virtual. O servidor lê o corpus local com permissão de leitura `public` e `internal`.

## Testes

```powershell
.\.venv\Scripts\python -m ruff check src tests mcp_server scripts ui
.\.venv\Scripts\python -m mypy src
.\.venv\Scripts\python -m pytest
```

## Limites atuais

- BGE-M3 ainda não faz parte do FastEmbed Python 0.9.1. O provedor padrão é um hashing determinístico. `EMBEDDING_PROVIDER=fastembed` troca o modelo quando o extra `semantic` está instalado.
- Ollama não está instalado nesta máquina. A geração cai para o extrator citado.
- A migração da Nova UX foi descoberta (21 páginas) e não foi exportada.
