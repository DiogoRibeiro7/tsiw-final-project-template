// Testes da API contra uma base de dados PostgreSQL real (DATABASE_URL), já migrada.
// Cada teste começa com as tabelas vazias.
import assert from 'node:assert/strict';
import { after, before, beforeEach, test } from 'node:test';

import { criarApp } from '../src/app.js';
import { config } from '../src/config.js';
import { criarPool } from '../src/db.js';
import * as repoUtilizadores from '../src/repositorios/utilizadores.js';
import { gerarHash } from '../src/servicos/seguranca.js';

let db;
let app;

before(async () => {
  db = criarPool(config.databaseUrl);
  app = await criarApp({ db, config });
});

after(async () => {
  await app.close();
  await db.end();
});

beforeEach(async () => {
  await db.query('TRUNCATE tarefas, utilizadores RESTART IDENTITY CASCADE');
});

async function criarUtilizador(email, papel = 'utilizador') {
  await repoUtilizadores.criar(db, {
    email,
    hashPalavraPasse: gerarHash('palavra-secreta'),
    papel,
  });
}

async function token(email) {
  const resposta = await app.inject({
    method: 'POST',
    url: '/api/v1/auth/token',
    payload: { email, palavra_passe: 'palavra-secreta' },
  });
  assert.equal(resposta.statusCode, 200);
  return { authorization: `Bearer ${resposta.json().access_token}` };
}

test('saúde responde sem autenticação', async () => {
  const resposta = await app.inject({ method: 'GET', url: '/api/v1/saude' });
  assert.equal(resposta.statusCode, 200);
  assert.deepEqual(resposta.json(), { estado: 'ok' });
});

test('credenciais erradas dão 401 e pedido sem token dá 401', async () => {
  await criarUtilizador('ana@exemplo.pt');
  const errada = await app.inject({
    method: 'POST',
    url: '/api/v1/auth/token',
    payload: { email: 'ana@exemplo.pt', palavra_passe: 'errada' },
  });
  assert.equal(errada.statusCode, 401);
  const semToken = await app.inject({ method: 'GET', url: '/api/v1/utilizadores/eu' });
  assert.equal(semToken.statusCode, 401);
  assert.ok(semToken.json().detail);
});

test('só o administrador cria utilizadores, e o email repetido dá 409', async () => {
  await criarUtilizador('admin@exemplo.pt', 'administrador');
  await criarUtilizador('ana@exemplo.pt');
  const novo = { email: 'rui@exemplo.pt', palavra_passe: 'palavra-secreta' };

  const comum = await app.inject({
    method: 'POST',
    url: '/api/v1/utilizadores',
    headers: await token('ana@exemplo.pt'),
    payload: novo,
  });
  assert.equal(comum.statusCode, 403);

  const cabecalhos = await token('admin@exemplo.pt');
  const criado = await app.inject({
    method: 'POST',
    url: '/api/v1/utilizadores',
    headers: cabecalhos,
    payload: novo,
  });
  assert.equal(criado.statusCode, 201);
  assert.deepEqual(criado.json(), { id: 3, email: 'rui@exemplo.pt', papel: 'utilizador' });

  const repetido = await app.inject({
    method: 'POST',
    url: '/api/v1/utilizadores',
    headers: cabecalhos,
    payload: novo,
  });
  assert.equal(repetido.statusCode, 409);
});

test('pedido inválido dá 422', async () => {
  await criarUtilizador('admin@exemplo.pt', 'administrador');
  const resposta = await app.inject({
    method: 'POST',
    url: '/api/v1/utilizadores',
    headers: await token('admin@exemplo.pt'),
    payload: { email: 'curta@exemplo.pt', palavra_passe: 'curta' },
  });
  assert.equal(resposta.statusCode, 422);
});

test('criar tarefa é idempotente e tipo desconhecido dá 422', async () => {
  await criarUtilizador('ana@exemplo.pt');
  const cabecalhos = await token('ana@exemplo.pt');
  const pedido = {
    tipo: 'experiencia_exemplo',
    parametros: { repeticoes: 2 },
    chave_idempotencia: 'abc',
  };

  const primeira = await app.inject({
    method: 'POST',
    url: '/api/v1/tarefas',
    headers: cabecalhos,
    payload: pedido,
  });
  assert.equal(primeira.statusCode, 201);
  const tarefa = primeira.json();
  assert.equal(tarefa.estado, 'pendente');
  assert.equal(tarefa.tentativas, 0);
  assert.deepEqual(tarefa.parametros, { repeticoes: 2 });
  assert.equal(tarefa.resultado, null);

  const segunda = await app.inject({
    method: 'POST',
    url: '/api/v1/tarefas',
    headers: cabecalhos,
    payload: pedido,
  });
  assert.equal(segunda.statusCode, 200);
  assert.equal(segunda.json().id, tarefa.id);

  const desconhecida = await app.inject({
    method: 'POST',
    url: '/api/v1/tarefas',
    headers: cabecalhos,
    payload: { tipo: 'nao_existe' },
  });
  assert.equal(desconhecida.statusCode, 422);
});

test('cada utilizador só vê as suas tarefas e o administrador vê todas', async () => {
  await criarUtilizador('admin@exemplo.pt', 'administrador');
  await criarUtilizador('ana@exemplo.pt');
  await criarUtilizador('rui@exemplo.pt');
  const ana = await token('ana@exemplo.pt');
  const rui = await token('rui@exemplo.pt');

  const criada = await app.inject({
    method: 'POST',
    url: '/api/v1/tarefas',
    headers: ana,
    payload: { tipo: 'experiencia_exemplo' },
  });
  const id = criada.json().id;

  const alheia = await app.inject({ method: 'GET', url: `/api/v1/tarefas/${id}`, headers: rui });
  assert.equal(alheia.statusCode, 404);
  const propria = await app.inject({ method: 'GET', url: `/api/v1/tarefas/${id}`, headers: ana });
  assert.equal(propria.statusCode, 200);

  const listaRui = await app.inject({ method: 'GET', url: '/api/v1/tarefas', headers: rui });
  assert.deepEqual(listaRui.json(), []);
  const listaAdmin = await app.inject({
    method: 'GET',
    url: '/api/v1/tarefas',
    headers: await token('admin@exemplo.pt'),
  });
  assert.equal(listaAdmin.json().length, 1);
});

test('a especificação OpenAPI lista as rotas', async () => {
  const resposta = await app.inject({ method: 'GET', url: '/openapi.json' });
  assert.equal(resposta.statusCode, 200);
  const caminhos = Object.keys(resposta.json().paths);
  for (const caminho of ['/api/v1/auth/token', '/api/v1/tarefas', '/api/v1/tarefas/{tarefaId}']) {
    assert.ok(caminhos.includes(caminho), caminho);
  }
});
