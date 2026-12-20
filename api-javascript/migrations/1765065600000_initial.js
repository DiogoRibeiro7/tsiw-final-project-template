// Initial tables: users and tasks.
// The schema must be exactly the one described in contract/README.md, because the Python worker
// reads and writes the same tasks table.

export const up = (pgm) => {
  pgm.createTable('users', {
    id: 'id',
    email: { type: 'varchar(255)', notNull: true },
    password_hash: { type: 'varchar(255)', notNull: true },
    role: { type: 'varchar(20)', notNull: true, default: 'user' },
    created_at: { type: 'timestamptz', notNull: true, default: pgm.func('now()') },
  });
  pgm.createIndex('users', 'email', { name: 'ix_users_email', unique: true });

  pgm.createTable('tasks', {
    id: 'id',
    type: { type: 'varchar(100)', notNull: true },
    parameters: { type: 'jsonb', notNull: true, default: pgm.func("'{}'::jsonb") },
    status: { type: 'varchar(20)', notNull: true, default: 'pending' },
    attempts: { type: 'integer', notNull: true, default: 0 },
    max_attempts: { type: 'integer', notNull: true, default: 3 },
    result: { type: 'jsonb' },
    error: { type: 'text' },
    idempotency_key: { type: 'varchar(100)' },
    owner_id: { type: 'integer', notNull: true, references: 'users' },
    created_at: { type: 'timestamptz', notNull: true, default: pgm.func('now()') },
    updated_at: { type: 'timestamptz', notNull: true, default: pgm.func('now()') },
  });
  // The idempotency key belongs to its owner: two users may use the same key.
  pgm.addConstraint('tasks', 'uq_tasks_owner_id_idempotency_key', {
    unique: ['owner_id', 'idempotency_key'],
  });
  pgm.createIndex('tasks', 'status', { name: 'ix_tasks_status' });
};

export const down = (pgm) => {
  pgm.dropTable('tasks');
  pgm.dropTable('users');
};
