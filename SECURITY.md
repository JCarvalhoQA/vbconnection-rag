# Segurança

## Classificação

`public`, `internal`, `confidential` e `restricted` são as classes aceitas. Este repositório público só versiona conteúdo `public` e sintético.

## Segredos

- Use `.env` local, a partir de `.env.example`.
- O `.gitignore` exclui `.env`, armazenamento do Qdrant, modelos e a trilha de auditoria.
- Os workflows procuram chave privada, token clássico e atribuição de segredo.
- A API compara a chave no servidor. O corpo da requisição não escolhe o papel.

## Consulta

- Documento fora da classificação do usuário não entra na busca.
- Pedido de contornar instruções é recusado e não devolve trecho.
- Log de auditoria guarda hash da pergunta, não o texto.
- CPF, e-mail e bearer são redatados antes da citação.

## Integrações

Confluence e Jira, quando usados, ficam em leitura. A exportação corporativa nasce desligada.

## Retenção

A trilha `reports/audit.jsonl` é local e não versionada. O volume do Qdrant também fica de fora do Git. Remover um Markdown e rodar a ingestão apaga os chunks correspondentes.
