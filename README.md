# Repositório modelo dos projetos finais TSIW

Ponto de partida comum para todos os projetos finais. Traz a infraestrutura inicial já montada, para que o tempo do projeto vá para o problema e não para a montagem. Não cumpre, por si só, os requisitos mínimos de nenhum projeto: o modelo de dados do domínio, os serviços, as transações, as consultas e os testes específicos são trabalho do aluno.

## Escolher a variante da API

A API existe em duas variantes com o mesmo contrato: mesmas rotas, mesmos campos JSON, mesmos códigos de resposta e o mesmo esquema da base de dados.

| Variante | Pasta | Pilha | CI |
|---|---|---|---|
| Python | `api-python/` | FastAPI, SQLAlchemy, Alembic, pytest | `.github/workflows/ci-python.yml` |
| JavaScript | `api-javascript/` | Node 22, Fastify, pg, node-pg-migrate, node:test | `.github/workflows/ci-javascript.yml` |

O pacote de Data Science (`ds/`) e o worker (`worker/`) são sempre em Python, porque é aí que está o ecossistema científico e a implementação de referência de cada método. A API e o worker não se chamam diretamente: comunicam pela tabela `tarefas`, descrita em `contrato/README.md`.

Depois de escolher, apagar a pasta e o ficheiro de CI da outra variante e mudar `COMPOSE_PROFILES` no `.env`. A aplicação web (`web/`) é livre e fala só com a API, por isso não depende desta escolha.

## Como começar

1. Criar o repositório do projeto a partir deste modelo e escolher uma licença para o código.
2. `cp .env.example .env`, escolher a variante em `COMPOSE_PROFILES` (`python` ou `javascript`) e mudar a palavra-passe e a chave secreta.
3. `docker compose up --build` sobe a base de dados, a API escolhida e o worker. A documentação da API fica em <http://localhost:8000/docs>.
4. `make admin VARIANTE=python EMAIL=nome@exemplo.pt` (ou `VARIANTE=javascript`) cria o primeiro administrador.
5. Para trabalhar fora do Docker: `make instalar VARIANTE=...`, depois `make testes VARIANTE=...` e `make reproduzir`.

## Estrutura

```
ds/              pacote de Data Science: métodos, experiências e testes contra a referência
worker/          executa as tarefas pendentes chamando o pacote ds (registo em executores.py)
contrato/        esquema partilhado e lista dos tipos de tarefa aceites
api-python/      variante Python: FastAPI, SQLAlchemy, migrações Alembic
  app/api/           rotas: validam pedidos e formatam respostas
  app/services/      regras do domínio
  app/repositories/  único sítio que fala com a base de dados
api-javascript/  variante JavaScript: Fastify, pg, migrações node-pg-migrate
  src/rotas/         rotas: validam pedidos e formatam respostas
  src/servicos/      regras do domínio
  src/repositorios/  único sítio que fala com a base de dados
web/             aplicação web (framework livre, ver web/README.md)
configs/         configurações das experiências (as tabelas do relatório saem daqui)
data/            fontes.toml com as ligações e licenças. Os dados nunca entram no repositório
docs/            ficha de dados e documentação
scripts/         descarga dos dados e teste de ponta a ponta
```

## O que já está feito

| Requisito | Onde |
|---|---|
| Backend em camadas | rotas, serviços e repositórios em qualquer das duas variantes |
| API REST com OpenAPI, versionada | `/api/v1`, especificação em `/openapi.json` e documentação em `/docs` |
| PostgreSQL com migrações | Alembic (a CI confirma que as migrações batem certo com os modelos) ou node-pg-migrate, com o mesmo esquema |
| Processamento assíncrono | tabela `tarefas` e `python -m projeto_worker`, com idempotência e retries |
| Autenticação com dois papéis | JWT, papéis `administrador` e `utilizador`, hash scrypt igual nas duas variantes |
| Testes | `ds/tests` (contra a referência e de reprodutibilidade), `worker/tests`, testes de integração da API e `scripts/teste_ponta_a_ponta.sh` |
| Docker | `docker compose up`, com um perfil por variante |
| CI | `ci-comum.yml` (ds, worker, reprodução pequena) e o ficheiro da variante (lint, testes com PostgreSQL, ponta a ponta e imagens Docker) |
| Reprodução | `make reproduzir` gera as tabelas a partir de `configs/experiencia.toml` |

O exemplo científico (imputação pela mediana) e o tipo de tarefa `experiencia_exemplo` servem só para mostrar o padrão. Substituir pelo método do projeto.

## Regras do projeto

- **O código científico fica no pacote `ds`.** A API nunca contém ciência. O worker chama o pacote através dos tipos de tarefa registados em `worker/src/projeto_worker/executores.py` e listados em `contrato/tipos_tarefa.json`.
- **Cada método implementado de raiz tem um teste contra a implementação de referência**, com a tolerância escrita no teste (ver `ds/tests/test_imputacao.py`).
- **Nenhum ajuste usa dados de teste.** Imputação, normalização, reamostragem e seleção de variáveis ajustam-se só no treino, e há um teste que o confirma.
- **Os dados nunca entram no repositório.** `make dados` descarrega-os a partir de `data/fontes.toml`, com a licença e o SHA-256 de cada ficheiro.
- **Um comando reproduz todas as tabelas e figuras do relatório**, com as mesmas sementes.
- **Comparações sempre com um método de referência simples, várias sementes e intervalos de confiança.**
- **Mudar a base de dados obriga a uma migração nova**, revista antes do commit (`alembic revision --autogenerate -m "descrição"` em Python, `npx node-pg-migrate create descrição -m migrations` em JavaScript). Uma mudança na tabela `tarefas` obriga também a atualizar o worker e o contrato.

## Comandos

`VARIANTE` é `python` (por omissão) ou `javascript`.

| Comando | O que faz |
|---|---|
| `make instalar VARIANTE=...` | instala o pacote ds, o worker e a API da variante |
| `make dados` | descarrega os dados |
| `make lint VARIANTE=...` | verifica o estilo do código |
| `make testes VARIANTE=...` | corre os testes (a variante JavaScript precisa de `DATABASE_URL` para uma base de dados de teste) |
| `make ponta-a-ponta VARIANTE=...` | migrações, API, uma tarefa e o worker contra uma base de dados vazia em `DATABASE_URL` |
| `make reproduzir` | gera as tabelas do relatório |
| `make subir` | sobe o sistema com Docker, na variante de `COMPOSE_PROFILES` |
