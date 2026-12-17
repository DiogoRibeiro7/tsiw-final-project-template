.PHONY: instalar dados lint testes ponta-a-ponta reproduzir subir admin

# Variante da API: python ou javascript. Exemplo: make testes VARIANTE=javascript
VARIANTE ?= python

ifeq ($(VARIANTE),python)
ADMIN = python -m app.cli
else
ADMIN = node src/cli.js
endif

# Instala o pacote de Data Science, o worker e a API da variante escolhida.
instalar:
	pip install -e "./ds[dev]" -e "./worker[dev]"
ifeq ($(VARIANTE),python)
	pip install -e "./api-python[dev]"
else
	cd api-javascript && npm ci
endif

# Descarrega os dados das fontes listadas em data/fontes.toml.
dados:
	python scripts/descarregar_dados.py

lint:
	ruff check ds worker scripts
	ruff format --check ds worker scripts
ifeq ($(VARIANTE),python)
	ruff check api-python && ruff format --check api-python
else
	cd api-javascript && npm run lint
endif

# A API em JavaScript testa contra DATABASE_URL (base de dados de teste, as tabelas são apagadas).
# A API em Python usa SQLite se DATABASE_URL não estiver definida.
testes:
	cd ds && pytest
	cd worker && pytest
ifeq ($(VARIANTE),python)
	cd api-python && pytest
else
	cd api-javascript && npm run migrar && npm test
endif

# Migrações, API, uma tarefa e o worker, sem Docker (precisa de uma base de dados vazia).
ponta-a-ponta:
	scripts/teste_ponta_a_ponta.sh $(VARIANTE)

# Reproduz todas as tabelas e figuras do relatório.
reproduzir:
	python -m projeto_ds.experiencias --config configs/experiencia.toml --saida results

subir:
	docker compose up --build

# Cria o primeiro administrador: make admin EMAIL=nome@exemplo.pt
admin:
	docker compose exec api-$(VARIANTE) $(ADMIN) --email $(EMAIL) --papel administrador
