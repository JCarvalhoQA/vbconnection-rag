# Próximas etapas

1. Tornar o repositório privado, ou criar um remoto privado, antes de qualquer exportação do Confluence, do Jira ou do Postman.
2. Instalar o Ollama local e repetir as consultas com `llama3.2:3b`, mantendo a checagem de identificadores que não estejam no contexto.
3. Trocar o hashing por um modelo multilíngue que caiba na RTX 3060. BGE-M3 continua a primeira opção quando o provedor pinado passar a publicá-lo. Até lá, medir Q10 de novo.
4. Alinhar a imagem do Qdrant à linha 1.20 do cliente, ou fixar o cliente na linha 1.15, e remover `check_compatibility=False`.
5. Recarregar o MCP no Cursor e repetir `search_knowledge` a partir do agente da IDE.
6. Medir latência P50 e P95 da consulta com o índice persistente.
7. Deixar o GitHub Actions executar os quatro workflows neste pull request.
8. Só então migrar as 21 páginas da Nova UX, com relatório de imagem, tabela e macro.
