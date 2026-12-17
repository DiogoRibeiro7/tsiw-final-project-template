// Idempotent creation of tasks. The Python worker (worker/ folder) runs them.
import * as repo from '../repositories/tasks.js';

export class UnknownTaskType extends Error {}

// Creates the task. With the same idempotency key it returns the existing one.
// Returns { task, created }.
export async function create(db, config, { ownerId, type, parameters, key }) {
  if (!config.taskTypes.has(type)) throw new UnknownTaskType(type);
  const task = await repo.create(db, { ownerId, type, parameters, key });
  if (task) return { task, created: true };
  // The key already existed (ON CONFLICT DO NOTHING returned no row): the first one stays.
  return { task: await repo.byKey(db, key), created: false };
}
