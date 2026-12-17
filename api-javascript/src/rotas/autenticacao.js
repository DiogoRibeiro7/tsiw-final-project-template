// Autenticação: verificação do token e dos papéis, usada como preHandler nas rotas.
import * as repoUtilizadores from '../repositorios/utilizadores.js';
import { lerToken } from '../servicos/seguranca.js';

export class ErroHttp extends Error {
  constructor(codigo, detalhe) {
    super(detalhe);
    this.statusCode = codigo;
  }
}

export function criarAutenticacao(db, config) {
  async function utilizadorAtual(request) {
    const cabecalho = request.headers.authorization ?? '';
    const [esquema, token] = cabecalho.split(' ');
    if (esquema !== 'Bearer' || !token) throw new ErroHttp(401, 'Token em falta ou inválido');
    let dados;
    try {
      dados = lerToken(token, config.chaveSecreta);
    } catch {
      throw new ErroHttp(401, 'Token em falta ou inválido');
    }
    const utilizador = await repoUtilizadores.porId(db, Number(dados.sub));
    if (!utilizador) throw new ErroHttp(401, 'Token em falta ou inválido');
    request.utilizador = utilizador;
  }

  function exigirPapel(papel) {
    return async (request) => {
      await utilizadorAtual(request);
      if (request.utilizador.papel !== papel) throw new ErroHttp(403, 'Sem permissão');
    };
  }

  return { utilizadorAtual, exigirPapel };
}
