// Database connection. Only the repositories layer uses the pool directly.
import pg from 'pg';

export function createPool(databaseUrl) {
  return new pg.Pool({ connectionString: databaseUrl });
}
