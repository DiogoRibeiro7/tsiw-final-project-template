// Data access for users. Only this layer writes SQL.

export async function byEmail(db, email) {
  const { rows } = await db.query('SELECT * FROM users WHERE email = $1', [email]);
  return rows[0] ?? null;
}

export async function byId(db, id) {
  const { rows } = await db.query('SELECT * FROM users WHERE id = $1', [id]);
  return rows[0] ?? null;
}

export async function create(db, { email, passwordHash, role }) {
  const { rows } = await db.query(
    `INSERT INTO users (email, password_hash, role)
     VALUES ($1, $2, $3) RETURNING id, email, role`,
    [email, passwordHash, role],
  );
  return rows[0];
}
