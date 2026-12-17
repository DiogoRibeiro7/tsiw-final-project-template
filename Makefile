.PHONY: install data lint test end-to-end reproduce up admin

# API variant: python or javascript. Example: make test VARIANT=javascript
VARIANT ?= python

ifeq ($(VARIANT),python)
ADMIN = python -m app.cli
else
ADMIN = node src/cli.js
endif

# Installs the Data Science package, the worker and the API of the chosen variant.
install:
	pip install -e "./ds[dev]" -e "./worker[dev]"
ifeq ($(VARIANT),python)
	pip install -e "./api-python[dev]"
else
	cd api-javascript && npm ci
endif

# Downloads the data from the sources listed in data/sources.toml.
data:
	python scripts/download_data.py

lint:
	ruff check ds worker scripts
	ruff format --check ds worker scripts
ifeq ($(VARIANT),python)
	ruff check api-python && ruff format --check api-python
else
	cd api-javascript && npm run lint
endif

# The JavaScript API is tested against DATABASE_URL (a test database: the tables are emptied).
# The Python API uses SQLite when DATABASE_URL is not set.
test:
	cd ds && pytest
	cd worker && pytest
ifeq ($(VARIANT),python)
	cd api-python && pytest
else
	cd api-javascript && npm run migrate && npm test
endif

# Migrations, API, one task and the worker, without Docker (needs an empty database).
end-to-end:
	scripts/end_to_end_test.sh $(VARIANT)

# Reproduces every table and figure of the report.
reproduce:
	python -m project_ds.experiments --config configs/experiment.toml --output results

up:
	docker compose up --build

# Creates the first administrator: make admin EMAIL=name@example.com
admin:
	docker compose exec api-$(VARIANT) $(ADMIN) --email $(EMAIL) --role admin
