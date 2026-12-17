// Ligação à base de dados. Só a camada de repositórios usa o pool diretamente.
import pg from 'pg';

export function criarPool(databaseUrl) {
  return new pg.Pool({ connectionString: databaseUrl });
}
