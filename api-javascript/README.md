# API em JavaScript (Fastify)

Variante da API para quem prefere JavaScript. Cumpre o mesmo contrato da API em Python
(ver `../contrato/README.md`): mesmas rotas em `/api/v1`, mesmos campos JSON, mesmos códigos
de resposta e o mesmo esquema da base de dados. O worker que corre o pacote de Data Science é
o mesmo nas duas variantes e está em `../worker`.

## Estrutura

| Pasta ou ficheiro | Papel |
|---|---|
| `src/rotas/` | Rotas HTTP. Validam o pedido, chamam um serviço e formatam a resposta |
| `src/servicos/` | Regras de negócio (palavras-passe, tokens, criação idempotente de tarefas) |
| `src/repositorios/` | Única camada que escreve SQL |
| `src/esquemas.js` | Esquemas JSON de entrada e saída, que também geram a especificação OpenAPI |
| `migrations/` | Migrações com node-pg-migrate. São a única forma de alterar o esquema |
| `test/` | Testes com `node:test` contra uma base de dados PostgreSQL real |

## Comandos

Precisa de Node 22 e de uma base de dados PostgreSQL acessível em `DATABASE_URL`.

```bash
npm ci
export DATABASE_URL=postgresql://projeto:projeto@localhost:5432/projeto
npm run migrar          # aplica as migrações
npm test                # testes (apagam o conteúdo das tabelas, usar uma base de dados de teste)
npm run lint            # ESLint
npm start               # servidor em http://localhost:8000, documentação em /docs
PALAVRA_PASSE=... npm run criar-utilizador -- --email admin@exemplo.pt --papel administrador
```

## Regras

- O esquema muda só por migração nova (`npx node-pg-migrate create nome -m migrations`).
  Uma coluna nova na tabela `tarefas` obriga a atualizar também o worker e o contrato.
- Um tipo de tarefa novo entra primeiro em `../contrato/tipos_tarefa.json` e no registo do
  worker. A API recusa com 422 qualquer tipo que não esteja no contrato.
- As palavras-passe usam scrypt no mesmo formato da variante em Python. Há um teste que o
  confirma com um hash gerado em Python.
