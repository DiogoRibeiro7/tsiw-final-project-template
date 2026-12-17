// Configuration read from environment variables (see .env.example in the root).
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));

// Contract shared with the worker. By default, contract/task_types.json in the repository root.
const taskTypesFile =
  process.env.TASK_TYPES_FILE ?? path.resolve(here, '../../contract/task_types.json');

export const config = Object.freeze({
  databaseUrl: process.env.DATABASE_URL ?? 'postgresql://project:project@localhost:5432/project',
  secretKey: process.env.SECRET_KEY ?? 'for-local-development-only-change-me',
  tokenMinutes: Number(process.env.TOKEN_MINUTES ?? 60),
  port: Number(process.env.PORT ?? 8000),
  taskTypes: new Set(JSON.parse(readFileSync(taskTypesFile, 'utf8')).types),
});
