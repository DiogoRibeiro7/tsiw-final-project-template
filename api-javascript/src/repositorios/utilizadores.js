// Acesso a dados dos utilizadores. Só esta camada escreve SQL.

export async function porEmail(db, email) {
  const { rows } = await db.query('SELECT * FROM utilizadores WHERE email = $1', [email]);
  return rows[0] ?? null;
}

export async function porId(db, id) {
  const { rows } = await db.query('SELECT * FROM utilizadores WHERE id = $1', [id]);
  return rows[0] ?? null;
}

export async function criar(db, { email, hashPalavraPasse, papel }) {
  const { rows } = await db.query(
    `INSERT INTO utilizadores (email, hash_palavra_passe, papel)
     VALUES ($1, $2, $3) RETURNING id, email, papel`,
    [email, hashPalavraPasse, papel],
  );
  return rows[0];
}
