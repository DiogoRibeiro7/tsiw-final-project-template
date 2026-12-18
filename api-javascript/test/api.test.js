// API tests against a real PostgreSQL database (DATABASE_URL), already migrated.
// Each test starts with empty tables.
import assert from 'node:assert/strict';
import { after, before, beforeEach, test } from 'node:test';

import { createApp } from '../src/app.js';
import { config } from '../src/config.js';
import { createPool } from '../src/db.js';
import * as usersRepo from '../src/repositories/users.js';
import { hashPassword } from '../src/services/security.js';

let db;
let app;

before(async () => {
  db = createPool(config.databaseUrl);
  app = await createApp({ db, config });
});

after(async () => {
  await app.close();
  await db.end();
});

beforeEach(async () => {
  await db.query('TRUNCATE tasks, users RESTART IDENTITY CASCADE');
});

async function createUser(email, role = 'user') {
  await usersRepo.create(db, { email, passwordHash: hashPassword('secret-password'), role });
}

async function token(email) {
  const response = await app.inject({
    method: 'POST',
    url: '/api/v1/auth/token',
    payload: { email, password: 'secret-password' },
  });
  assert.equal(response.statusCode, 200);
  return { authorization: `Bearer ${response.json().access_token}` };
}

test('health answers without authentication', async () => {
  const response = await app.inject({ method: 'GET', url: '/api/v1/health' });
  assert.equal(response.statusCode, 200);
  assert.deepEqual(response.json(), { status: 'ok' });
});

test('wrong credentials give 401 and a request without a token gives 401', async () => {
  await createUser('ana@example.com');
  const wrong = await app.inject({
    method: 'POST',
    url: '/api/v1/auth/token',
    payload: { email: 'ana@example.com', password: 'wrong' },
  });
  assert.equal(wrong.statusCode, 401);
  const withoutToken = await app.inject({ method: 'GET', url: '/api/v1/users/me' });
  assert.equal(withoutToken.statusCode, 401);
  assert.ok(withoutToken.json().detail);
});

test('only the administrator creates users, and a repeated email gives 409', async () => {
  await createUser('admin@example.com', 'admin');
  await createUser('ana@example.com');
  const newUser = { email: 'rui@example.com', password: 'secret-password' };

  const regular = await app.inject({
    method: 'POST',
    url: '/api/v1/users',
    headers: await token('ana@example.com'),
    payload: newUser,
  });
  assert.equal(regular.statusCode, 403);

  const headers = await token('admin@example.com');
  const created = await app.inject({
    method: 'POST',
    url: '/api/v1/users',
    headers,
    payload: newUser,
  });
  assert.equal(created.statusCode, 201);
  assert.deepEqual(created.json(), { id: 3, email: 'rui@example.com', role: 'user' });

  const repeated = await app.inject({
    method: 'POST',
    url: '/api/v1/users',
    headers,
    payload: newUser,
  });
  assert.equal(repeated.statusCode, 409);
});

test('an invalid request gives 422', async () => {
  await createUser('admin@example.com', 'admin');
  const response = await app.inject({
    method: 'POST',
    url: '/api/v1/users',
    headers: await token('admin@example.com'),
    payload: { email: 'short@example.com', password: 'short' },
  });
  assert.equal(response.statusCode, 422);
});

test('task creation is idempotent and an unknown type gives 422', async () => {
  await createUser('ana@example.com');
  const headers = await token('ana@example.com');
  const request = {
    type: 'example_experiment',
    parameters: { repetitions: 2 },
    idempotency_key: 'abc',
  };

  const first = await app.inject({
    method: 'POST',
    url: '/api/v1/tasks',
    headers,
    payload: request,
  });
  assert.equal(first.statusCode, 201);
  const task = first.json();
  assert.equal(task.status, 'pending');
  assert.equal(task.attempts, 0);
  assert.deepEqual(task.parameters, { repetitions: 2 });
  assert.equal(task.result, null);

  const second = await app.inject({
    method: 'POST',
    url: '/api/v1/tasks',
    headers,
    payload: request,
  });
  assert.equal(second.statusCode, 200);
  assert.equal(second.json().id, task.id);

  const unknown = await app.inject({
    method: 'POST',
    url: '/api/v1/tasks',
    headers,
    payload: { type: 'does_not_exist' },
  });
  assert.equal(unknown.statusCode, 422);
});

test('an idempotency key belongs to its owner', async () => {
  await createUser('ana@example.com');
  await createUser('rui@example.com');
  const payload = { type: 'example_experiment', idempotency_key: 'shared' };

  const first = await app.inject({
    method: 'POST',
    url: '/api/v1/tasks',
    headers: await token('ana@example.com'),
    payload,
  });
  const second = await app.inject({
    method: 'POST',
    url: '/api/v1/tasks',
    headers: await token('rui@example.com'),
    payload,
  });
  assert.equal(first.statusCode, 201);
  assert.equal(second.statusCode, 201);
  assert.notEqual(first.json().id, second.json().id);
});

test('each user sees only their own tasks and the administrator sees all of them', async () => {
  await createUser('admin@example.com', 'admin');
  await createUser('ana@example.com');
  await createUser('rui@example.com');
  const ana = await token('ana@example.com');
  const rui = await token('rui@example.com');

  const created = await app.inject({
    method: 'POST',
    url: '/api/v1/tasks',
    headers: ana,
    payload: { type: 'example_experiment' },
  });
  const id = created.json().id;

  const foreign = await app.inject({ method: 'GET', url: `/api/v1/tasks/${id}`, headers: rui });
  assert.equal(foreign.statusCode, 404);
  const own = await app.inject({ method: 'GET', url: `/api/v1/tasks/${id}`, headers: ana });
  assert.equal(own.statusCode, 200);

  const ruiList = await app.inject({ method: 'GET', url: '/api/v1/tasks', headers: rui });
  assert.deepEqual(ruiList.json(), []);
  const adminList = await app.inject({
    method: 'GET',
    url: '/api/v1/tasks',
    headers: await token('admin@example.com'),
  });
  assert.equal(adminList.json().length, 1);
});

test('the OpenAPI specification lists the routes', async () => {
  const response = await app.inject({ method: 'GET', url: '/openapi.json' });
  assert.equal(response.statusCode, 200);
  const paths = Object.keys(response.json().paths);
  for (const path of ['/api/v1/auth/token', '/api/v1/tasks', '/api/v1/tasks/{taskId}']) {
    assert.ok(paths.includes(path), path);
  }
});
