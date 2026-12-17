# TSIW final project template

Common starting point for all TSIW final projects. The basic infrastructure is already set up, so that your time goes into the problem and not into the setup. On its own it does not meet the minimum requirements of any project: the domain data model, the services, the transactions, the queries and the specific tests are your work.

## Choose the API variant

The API comes in two variants with the same contract: same routes, same JSON fields, same response codes and the same database schema.

| Variant | Folder | Stack | CI |
|---|---|---|---|
| Python | `api-python/` | FastAPI, SQLAlchemy, Alembic, pytest | `.github/workflows/ci-python.yml` |
| JavaScript | `api-javascript/` | Node 22, Fastify, pg, node-pg-migrate, node:test | `.github/workflows/ci-javascript.yml` |

The Data Science package (`ds/`) and the worker (`worker/`) are always in Python, because that is where the scientific ecosystem and the reference implementation of each method are. The API and the worker never call each other directly: they communicate through the `tasks` table, described in `contract/README.md`.

Once you have chosen, delete the folder and the CI file of the other variant, delete `.github/workflows/ci-schema.yml` (it compares the two variants) and set `COMPOSE_PROFILES` in `.env`. The web application (`web/`) is free and talks only to the API, so it does not depend on this choice.

## Getting started

1. Create your project repository with the "Use this template" button and choose a license for your code.
2. Run `cp .env.example .env`, choose the variant in `COMPOSE_PROFILES` (`python` or `javascript`) and change the password (in `POSTGRES_PASSWORD` and `DATABASE_URL`) and the secret key.
3. `docker compose up --build` starts the database, the chosen API and the worker. The API documentation is at <http://localhost:8000/docs>.
4. `make admin VARIANT=python EMAIL=name@example.com` (or `VARIANT=javascript`) creates the first administrator.
5. To work outside Docker: `make install VARIANT=...`, then `make test VARIANT=...` and `make reproduce`.

## Structure

```
ds/              Data Science package: methods, experiments and tests against the reference
worker/          runs the pending tasks by calling the ds package (registry in executors.py)
contract/        shared schema and list of the accepted task types
api-python/      Python variant: FastAPI, SQLAlchemy, Alembic migrations
  app/api/           routes: validate requests and format responses
  app/services/      domain rules
  app/repositories/  the only place that talks to the database
api-javascript/  JavaScript variant: Fastify, pg, node-pg-migrate migrations
  src/routes/        routes: validate requests and format responses
  src/services/      domain rules
  src/repositories/  the only place that talks to the database
web/             web application (any framework, see web/README.md)
configs/         configurations of the experiments (the tables of the report come from here)
data/            sources.toml with the links and licenses. The data never goes into the repository
docs/            data sheet and documentation
scripts/         data download, end-to-end test and schema description
```

## What is already done

| Requirement | Where |
|---|---|
| Layered backend | routes, services and repositories in both variants |
| REST API with OpenAPI, versioned | `/api/v1`, specification at `/openapi.json` and documentation at `/docs` |
| PostgreSQL with migrations | Alembic (CI confirms that the migrations match the models) or node-pg-migrate, with the same schema |
| Asynchronous processing | `tasks` table and `python -m project_worker`, with idempotency and retries |
| Authentication with two roles | JWT, roles `admin` and `user`, the same scrypt hash in both variants |
| Tests | `ds/tests` (against the reference and for reproducibility), `worker/tests`, API integration tests and `scripts/end_to_end_test.sh` |
| Docker | `docker compose up`, with one profile per variant |
| CI | `ci-common.yml` (ds, worker, small reproduction), the file of the variant (lint, tests with PostgreSQL, end to end and Docker images) and `ci-schema.yml` (same schema in both variants) |
| Reproduction | `make reproduce` generates the tables from `configs/experiment.toml` |

The scientific example (median imputation) and the `example_experiment` task type only show the pattern. Replace them with the method of your project.

## Project rules

- **The scientific code stays in the `ds` package.** The API never contains science. The worker calls the package through the task types registered in `worker/src/project_worker/executors.py` and listed in `contract/task_types.json`.
- **Each method implemented from scratch has a test against the reference implementation**, with the tolerance written in the test (see `ds/tests/test_imputation.py`).
- **No fitting uses test data.** Imputation, normalization, resampling and variable selection are fitted on the training data only, and a test confirms it.
- **The data never goes into the repository.** `make data` downloads it from `data/sources.toml`, with the license and the SHA-256 of each file.
- **One command reproduces every table and figure of the report**, with the same seeds.
- **Comparisons always include a simple reference method, several seeds and confidence intervals.**
- **Changing the database requires a new migration**, reviewed before the commit (`alembic revision --autogenerate -m "description"` in Python, `npx node-pg-migrate create description -m migrations` in JavaScript). A change in the `tasks` table also means updating the worker and the contract.

## Commands

`VARIANT` is `python` (default) or `javascript`.

| Command | What it does |
|---|---|
| `make install VARIANT=...` | installs the ds package, the worker and the API of the variant |
| `make data` | downloads the data |
| `make lint VARIANT=...` | checks the code style |
| `make test VARIANT=...` | runs the tests (the JavaScript variant needs `DATABASE_URL` for a test database) |
| `make end-to-end VARIANT=...` | migrations, API, one task and the worker against an empty database in `DATABASE_URL` |
| `make reproduce` | generates the tables of the report |
| `make up` | starts the system with Docker, in the variant set in `COMPOSE_PROFILES` |

## License

This template is released under the MIT license (see `LICENSE`). If you choose another license for your own code, keep this notice for the parts that come from the template.
