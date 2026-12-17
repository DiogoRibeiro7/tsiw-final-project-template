// Rotas HTTP. Só validam pedidos, chamam serviços e formatam respostas.
import * as esquemas from '../esquemas.js';
import * as repoTarefas from '../repositorios/tarefas.js';
import * as repoUtilizadores from '../repositorios/utilizadores.js';
import { emitirToken, gerarHash, verificar } from '../servicos/seguranca.js';
import * as servicoTarefas from '../servicos/tarefas.js';
import { ErroHttp, criarAutenticacao } from './autenticacao.js';

export function rotasV1(db, config) {
  const { utilizadorAtual, exigirPapel } = criarAutenticacao(db, config);
  const comToken = [{ bearerAuth: [] }];

  return async function (app) {
    app.get('/saude', async () => ({ estado: 'ok' }));

    app.post(
      '/auth/token',
      { schema: { body: esquemas.pedidoToken, response: { 200: esquemas.respostaToken } } },
      async (request) => {
        const { email, palavra_passe: palavraPasse } = request.body;
        const utilizador = await repoUtilizadores.porEmail(db, email);
        if (!utilizador || !verificar(palavraPasse, utilizador.hash_palavra_passe)) {
          throw new ErroHttp(401, 'Credenciais inválidas');
        }
        return {
          access_token: emitirToken(utilizador.id, utilizador.papel, config),
          token_type: 'bearer',
        };
      },
    );

    app.get(
      '/utilizadores/eu',
      {
        preHandler: utilizadorAtual,
        schema: { security: comToken, response: { 200: esquemas.utilizadorSaida } },
      },
      async (request) => request.utilizador,
    );

    app.post(
      '/utilizadores',
      {
        preHandler: exigirPapel('administrador'),
        schema: {
          security: comToken,
          body: esquemas.novoUtilizador,
          response: { 201: esquemas.utilizadorSaida },
        },
      },
      async (request, reply) => {
        const { email, palavra_passe: palavraPasse, papel } = request.body;
        if (await repoUtilizadores.porEmail(db, email)) throw new ErroHttp(409, 'Email já registado');
        const utilizador = await repoUtilizadores.criar(db, {
          email,
          hashPalavraPasse: gerarHash(palavraPasse),
          papel,
        });
        return reply.code(201).send(utilizador);
      },
    );

    app.post(
      '/tarefas',
      {
        preHandler: utilizadorAtual,
        schema: {
          security: comToken,
          body: esquemas.novaTarefa,
          response: { 200: esquemas.tarefaSaida, 201: esquemas.tarefaSaida },
        },
      },
      async (request, reply) => {
        const { tipo, parametros, chave_idempotencia: chave } = request.body;
        try {
          const { tarefa, criada } = await servicoTarefas.criar(db, config, {
            donoId: request.utilizador.id,
            tipo,
            parametros,
            chave,
          });
          return reply.code(criada ? 201 : 200).send(tarefa);
        } catch (erro) {
          if (erro instanceof servicoTarefas.TipoDesconhecido) {
            throw new ErroHttp(422, `Tipo desconhecido: ${tipo}`);
          }
          throw erro;
        }
      },
    );

    app.get(
      '/tarefas',
      {
        preHandler: utilizadorAtual,
        schema: {
          security: comToken,
          response: { 200: { type: 'array', items: esquemas.tarefaSaida } },
        },
      },
      async (request) => {
        const { id, papel } = request.utilizador;
        return repoTarefas.listar(db, papel === 'administrador' ? null : id);
      },
    );

    app.get(
      '/tarefas/:tarefaId',
      {
        preHandler: utilizadorAtual,
        schema: {
          security: comToken,
          params: {
            type: 'object',
            properties: { tarefaId: { type: 'integer' } },
            required: ['tarefaId'],
          },
          response: { 200: esquemas.tarefaSaida },
        },
      },
      async (request) => {
        const tarefa = await repoTarefas.porId(db, request.params.tarefaId);
        const { id, papel } = request.utilizador;
        if (!tarefa || (papel !== 'administrador' && tarefa.dono_id !== id)) {
          throw new ErroHttp(404, 'Tarefa não encontrada');
        }
        return tarefa;
      },
    );
  };
}
