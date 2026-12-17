// Acesso a dados das tarefas. Só esta camada escreve SQL.

const COLUNAS =
  'id, tipo, parametros, estado, tentativas, resultado, erro, criada_em, atualizada_em, dono_id';

export async function porId(db, id) {
  const { rows } = await db.query(`SELECT ${COLUNAS} FROM tarefas WHERE id = $1`, [id]);
  return rows[0] ?? null;
}

export async function porChave(db, chave) {
  const { rows } = await db.query(
    `SELECT ${COLUNAS} FROM tarefas WHERE chave_idempotencia = $1`,
    [chave],
  );
  return rows[0] ?? null;
}

export async function listar(db, donoId = null) {
  const { rows } =
    donoId === null
      ? await db.query(`SELECT ${COLUNAS} FROM tarefas ORDER BY id`)
      : await db.query(`SELECT ${COLUNAS} FROM tarefas WHERE dono_id = $1 ORDER BY id`, [donoId]);
  return rows;
}

// Devolve a tarefa criada, ou null se já existia uma tarefa com a mesma chave.
export async function criar(db, { donoId, tipo, parametros, chave }) {
  const { rows } = await db.query(
    `INSERT INTO tarefas (tipo, parametros, chave_idempotencia, dono_id)
     VALUES ($1, $2, $3, $4)
     ON CONFLICT (chave_idempotencia) DO NOTHING
     RETURNING ${COLUNAS}`,
    [tipo, JSON.stringify(parametros), chave ?? null, donoId],
  );
  return rows[0] ?? null;
}
