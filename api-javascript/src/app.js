// Aplicação Fastify. A especificação OpenAPI fica em /openapi.json e a documentação em /docs.
import swagger from '@fastify/swagger';
import swaggerUi from '@fastify/swagger-ui';
import Fastify from 'fastify';

import { rotasV1 } from './rotas/v1.js';

export async function criarApp({ db, config, logger = false }) {
  const app = Fastify({ logger });

  await app.register(swagger, {
    openapi: {
      info: { title: 'Projeto final TSIW', version: '0.1.0' },
      components: {
        securitySchemes: { bearerAuth: { type: 'http', scheme: 'bearer', bearerFormat: 'JWT' } },
      },
    },
  });
  await app.register(swaggerUi, { routePrefix: '/docs' });

  // Erros com o mesmo formato da API em Python: {"detail": ...}, e 422 nas validações.
  app.setErrorHandler((erro, request, reply) => {
    if (erro.validation) return reply.code(422).send({ detail: erro.validation });
    const codigo = erro.statusCode ?? 500;
    if (codigo >= 500) request.log.error(erro);
    return reply.code(codigo).send({ detail: codigo >= 500 ? 'Erro interno' : erro.message });
  });

  await app.register(rotasV1(db, config), { prefix: '/api/v1' });
  app.get('/openapi.json', { schema: { hide: true } }, async () => app.swagger());

  return app;
}
