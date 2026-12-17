// HTTP routes. They only validate requests, call services and format responses.
import * as schemas from '../schemas.js';
import * as tasksRepo from '../repositories/tasks.js';
import * as usersRepo from '../repositories/users.js';
import { hashPassword, issueToken, verifyPassword } from '../services/security.js';
import * as tasksService from '../services/tasks.js';
import { HttpError, createAuth } from './auth.js';

export function routesV1(db, config) {
  const { currentUser, requireRole } = createAuth(db, config);
  const withToken = [{ bearerAuth: [] }];

  return async function (app) {
    app.get('/health', async () => ({ status: 'ok' }));

    app.post(
      '/auth/token',
      { schema: { body: schemas.tokenRequest, response: { 200: schemas.tokenResponse } } },
      async (request) => {
        const { email, password } = request.body;
        const user = await usersRepo.byEmail(db, email);
        if (!user || !verifyPassword(password, user.password_hash)) {
          throw new HttpError(401, 'Invalid credentials');
        }
        return { access_token: issueToken(user.id, user.role, config), token_type: 'bearer' };
      },
    );

    app.get(
      '/users/me',
      {
        preHandler: currentUser,
        schema: { security: withToken, response: { 200: schemas.userOut } },
      },
      async (request) => request.user,
    );

    app.post(
      '/users',
      {
        preHandler: requireRole('admin'),
        schema: {
          security: withToken,
          body: schemas.newUser,
          response: { 201: schemas.userOut },
        },
      },
      async (request, reply) => {
        const { email, password, role } = request.body;
        if (await usersRepo.byEmail(db, email)) throw new HttpError(409, 'Email already registered');
        const user = await usersRepo.create(db, {
          email,
          passwordHash: hashPassword(password),
          role,
        });
        return reply.code(201).send(user);
      },
    );

    app.post(
      '/tasks',
      {
        preHandler: currentUser,
        schema: {
          security: withToken,
          body: schemas.newTask,
          response: { 200: schemas.taskOut, 201: schemas.taskOut },
        },
      },
      async (request, reply) => {
        const { type, parameters, idempotency_key: key } = request.body;
        try {
          const { task, created } = await tasksService.create(db, config, {
            ownerId: request.user.id,
            type,
            parameters,
            key,
          });
          return reply.code(created ? 201 : 200).send(task);
        } catch (error) {
          if (error instanceof tasksService.UnknownTaskType) {
            throw new HttpError(422, `Unknown type: ${type}`);
          }
          throw error;
        }
      },
    );

    app.get(
      '/tasks',
      {
        preHandler: currentUser,
        schema: {
          security: withToken,
          response: { 200: { type: 'array', items: schemas.taskOut } },
        },
      },
      async (request) => {
        const { id, role } = request.user;
        return tasksRepo.listAll(db, role === 'admin' ? null : id);
      },
    );

    app.get(
      '/tasks/:taskId',
      {
        preHandler: currentUser,
        schema: {
          security: withToken,
          params: {
            type: 'object',
            properties: { taskId: { type: 'integer' } },
            required: ['taskId'],
          },
          response: { 200: schemas.taskOut },
        },
      },
      async (request) => {
        const task = await tasksRepo.byId(db, request.params.taskId);
        const { id, role } = request.user;
        if (!task || (role !== 'admin' && task.owner_id !== id)) {
          throw new HttpError(404, 'Task not found');
        }
        return task;
      },
    );
  };
}
