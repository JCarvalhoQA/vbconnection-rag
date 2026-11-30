# Limitações conhecidas

- O gerador desta máquina é `extractive-v1`. Ele copia trechos recuperados e não redige com um LLM. Ollama não está instalado.
- O embedding padrão é hashing determinístico. Consulta por sinônimo não está coberta. Q10 fica de fora da métrica.
- FastEmbed 0.9.1 não publica BGE-M3. LlamaIndex não é dependência, para não puxar cliente de provedor externo.
- O cliente Qdrant 1.20.0 avisa incompatibilidade com o servidor 1.15.4. O aviso foi silenciado. As operações usadas responderam, e a combinação ainda precisa ser alinhada.
- A segunda ingestão no mesmo processo já reaproveitava hashes. A reabertura do processo passou a ler os hashes persistidos em 2026-11-30. Uma troca de modelo ou de dimensão força a reindexação.
- Precision@5 do dataset sintético é 0,18. A meta publicada não incluía esse número. A causa está em `RAG-EVALUATION.md`.
- A busca por identificador curto, como em `get_business_rule("BR-SYN-CTR-001")`, também citou `DOC-QE-002`, `DOC-AUT-001`, `DOC-TPL-002` e `DOC-DTR-002`, além de `DOC-RGR-002`.
- O navegador embutido abriu a Wiki e a interface, mas o clique em Consultar não disparou o evento do Streamlit. O `AppTest` do Streamlit percorreu o mesmo código e citou `DOC-RGR-002`.
- O servidor MCP responde por stdio. Esta sessão não o chamou pelo host MCP do Cursor.
- A migração corporativa não começou. Vinte e uma páginas foram apenas contadas.
- Material for MkDocs 9.8.2 avisa fim de suporte em 5 de maio de 2027. O build strict passou.
- Python local é 3.14.5. A declaração do projeto e o CI usam 3.12.
- Latência, CVE de dependência e execução remota dos workflows não foram medidos.
