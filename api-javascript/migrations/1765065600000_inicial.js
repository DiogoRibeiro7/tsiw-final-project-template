// Tabelas iniciais: utilizadores e tarefas.
// O esquema tem de ser exatamente o descrito em contrato/README.md, porque o worker em Python
// lê e escreve a mesma tabela tarefas.

export const up = (pgm) => {
  pgm.createTable('utilizadores', {
    id: 'id',
    email: { type: 'varchar(255)', notNull: true },
    hash_palavra_passe: { type: 'varchar(255)', notNull: true },
    papel: { type: 'varchar(20)', notNull: true, default: 'utilizador' },
    criado_em: { type: 'timestamptz', notNull: true, default: pgm.func('now()') },
  });
  pgm.createIndex('utilizadores', 'email', { name: 'ix_utilizadores_email', unique: true });

  pgm.createTable('tarefas', {
    id: 'id',
    tipo: { type: 'varchar(100)', notNull: true },
    parametros: { type: 'jsonb', notNull: true, default: pgm.func("'{}'::jsonb") },
    estado: { type: 'varchar(20)', notNull: true, default: 'pendente' },
    tentativas: { type: 'integer', notNull: true, default: 0 },
    max_tentativas: { type: 'integer', notNull: true, default: 3 },
    resultado: { type: 'jsonb' },
    erro: { type: 'text' },
    chave_idempotencia: { type: 'varchar(100)', unique: true },
    dono_id: { type: 'integer', notNull: true, references: 'utilizadores' },
    criada_em: { type: 'timestamptz', notNull: true, default: pgm.func('now()') },
    atualizada_em: { type: 'timestamptz', notNull: true, default: pgm.func('now()') },
  });
  pgm.createIndex('tarefas', 'estado', { name: 'ix_tarefas_estado' });
};

export const down = (pgm) => {
  pgm.dropTable('tarefas');
  pgm.dropTable('utilizadores');
};
