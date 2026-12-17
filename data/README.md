# Data

The data never goes into the repository, even when the license would allow it. There are three reasons: some licenses forbid redistribution, large files make the repository slow, and this way it is always clear where the data came from.

- `sources.toml` lists each source with its link, file, license and SHA-256.
- `make data` (or `python scripts/download_data.py`) downloads everything to `data/raw/`, which is in `.gitignore`.
- The data sheet of each source is in `docs/data_sheet.md`.
