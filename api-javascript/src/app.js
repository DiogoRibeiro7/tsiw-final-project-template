// Fastify application. The OpenAPI specification is at /openapi.json and the docs at /docs.
import swagger from '@fastify/swagger';
import swaggerUi from '@fastify/swagger-ui';
import Fastify from 'fastify';

import { routesV1 } from './routes/v1.js';

export async function createApp({ db, config, logger = false }) {
  const app = Fastify({ logger });

  await app.register(swagger, {
    openapi: {
      info: { title: 'TSIW final project', version: '0.1.0' },
      components: {
        securitySchemes: { bearerAuth: { type: 'http', scheme: 'bearer', bearerFormat: 'JWT' } },
      },
    },
  });
  await app.register(swaggerUi, { routePrefix: '/docs' });

  // Errors in the same format as the Python API: {"detail": ...}, and 422 for validation.
  app.setErrorHandler((error, request, reply) => {
    if (error.validation) return reply.code(422).send({ detail: error.validation });
    const code = error.statusCode ?? 500;
    if (code >= 500) request.log.error(error);
    return reply.code(code).send({ detail: code >= 500 ? 'Internal error' : error.message });
  });

  await app.register(routesV1(db, config), { prefix: '/api/v1' });
  app.get('/openapi.json', { schema: { hide: true } }, async () => app.swagger());

  return app;
}
