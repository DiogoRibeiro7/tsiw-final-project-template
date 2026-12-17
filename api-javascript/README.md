# JavaScript API (Fastify)

API variant for those who prefer JavaScript. It fulfills the same contract as the Python API
(see `../contract/README.md`): same routes under `/api/v1`, same JSON fields, same response
codes and the same database schema. The worker that runs the Data Science package is the same
in both variants and is in `../worker`.

## Structure

| Folder or file | Role |
|---|---|
| `src/routes/` | HTTP routes. They validate the request, call a service and format the response |
| `src/services/` | Business rules (passwords, tokens, idempotent creation of tasks) |
| `src/repositories/` | The only layer that writes SQL |
| `src/schemas.js` | JSON schemas for input and output, which also generate the OpenAPI specification |
| `migrations/` | Migrations with node-pg-migrate. They are the only way to change the schema |
| `test/` | Tests with `node:test` against a real PostgreSQL database |

## Commands

You need Node 22 and a PostgreSQL database reachable at `DATABASE_URL`.

```bash
npm ci
export DATABASE_URL=postgresql://project:project@localhost:5432/project
npm run migrate         # applies the migrations
npm test                # tests (they empty the tables, so use a test database)
npm run lint            # ESLint
npm start               # server at http://localhost:8000, documentation at /docs
USER_PASSWORD=... npm run create-user -- --email admin@example.com --role admin
```

## Rules

- The schema changes only through a new migration (`npx node-pg-migrate create name -m migrations`).
  A new column in the `tasks` table also means updating the worker and the contract.
- A new task type goes first into `../contract/task_types.json` and into the worker's registry.
  The API rejects with 422 any type that is not in the contract.
- Passwords use scrypt in the same format as the Python variant. A test confirms it with a hash
  generated in Python.
