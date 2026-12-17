// Criação idempotente de tarefas. A execução é feita pelo worker em Python (pasta worker/).
import * as repo from '../repositorios/tarefas.js';

export class TipoDesconhecido extends Error {}

// Cria a tarefa. Com a mesma chave de idempotência devolve a existente.
// Devolve { tarefa, criada }.
export async function criar(db, config, { donoId, tipo, parametros, chave }) {
  if (!config.tiposTarefa.has(tipo)) throw new TipoDesconhecido(tipo);
  const criada = await repo.criar(db, { donoId, tipo, parametros, chave });
  if (criada) return { tarefa: criada, criada: true };
  // A chave já existia (ON CONFLICT DO NOTHING não devolveu linha): fica a primeira.
  return { tarefa: await repo.porChave(db, chave), criada: false };
}
