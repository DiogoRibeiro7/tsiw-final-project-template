# Dados

Os dados nunca entram no repositório, mesmo quando a licença o permitiria. Há três razões: algumas licenças proíbem a redistribuição, os ficheiros grandes tornam o repositório lento, e assim fica sempre claro de onde vieram os dados.

- `fontes.toml` lista cada fonte com a ligação, o ficheiro, a licença e o SHA-256.
- `make dados` (ou `python scripts/descarregar_dados.py`) descarrega tudo para `data/raw/`, que está no `.gitignore`.
- A ficha de cada fonte fica em `docs/ficha_de_dados.md`.
