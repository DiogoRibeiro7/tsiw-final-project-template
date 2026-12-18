// Data access for tasks. Only this layer writes SQL.

const COLUMNS =
  'id, type, parameters, status, attempts, result, error, created_at, updated_at, owner_id';

export async function byId(db, id) {
  const { rows } = await db.query(`SELECT ${COLUMNS} FROM tasks WHERE id = $1`, [id]);
  return rows[0] ?? null;
}

// The task that this owner created with this idempotency key, if there is one.
export async function byKey(db, ownerId, key) {
  const { rows } = await db.query(
    `SELECT ${COLUMNS} FROM tasks WHERE owner_id = $1 AND idempotency_key = $2`,
    [ownerId, key],
  );
  return rows[0] ?? null;
}

export async function listAll(db, ownerId = null) {
  const { rows } =
    ownerId === null
      ? await db.query(`SELECT ${COLUMNS} FROM tasks ORDER BY id`)
      : await db.query(`SELECT ${COLUMNS} FROM tasks WHERE owner_id = $1 ORDER BY id`, [ownerId]);
  return rows;
}

// Returns the created task, or null if this owner already had a task with the same key.
export async function create(db, { ownerId, type, parameters, key }) {
  const { rows } = await db.query(
    `INSERT INTO tasks (type, parameters, idempotency_key, owner_id)
     VALUES ($1, $2, $3, $4)
     ON CONFLICT (owner_id, idempotency_key) DO NOTHING
     RETURNING ${COLUMNS}`,
    [type, JSON.stringify(parameters), key ?? null, ownerId],
  );
  return rows[0] ?? null;
}
