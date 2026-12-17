"""Descarrega os dados das fontes listadas em data/fontes.toml para data/raw/.

Os dados nunca entram no repositório. Este script é a única forma de os obter,
e verifica o SHA-256 de cada ficheiro quando o valor está indicado.

Uso: python scripts/descarregar_dados.py
"""

from __future__ import annotations

import hashlib
import sys
import tomllib
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
FONTES = RAIZ / "data" / "fontes.toml"
DESTINO = RAIZ / "data" / "raw"


def sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def descarregar(fonte: dict) -> None:
    ficheiro = DESTINO / fonte["ficheiro"]
    if ficheiro.exists():
        print(f"{fonte['nome']}: já existe, não descarrego de novo.")
    else:
        print(f"{fonte['nome']}: a descarregar de {fonte['url']}")
        urllib.request.urlretrieve(fonte["url"], ficheiro)
    esperado = fonte.get("sha256")
    obtido = sha256(ficheiro)
    if esperado and obtido != esperado:
        sys.exit(f"{fonte['nome']}: o SHA-256 não confere. Apagar {ficheiro} e repetir.")
    if not esperado:
        print(f'{fonte["nome"]}: acrescentar sha256 = "{obtido}" em data/fontes.toml.')
    print(f"{fonte['nome']}: licença {fonte['licenca']}.")


def main() -> None:
    with FONTES.open("rb") as f:
        fontes = tomllib.load(f).get("fonte", [])
    if not fontes:
        print("Não há fontes em data/fontes.toml. Acrescentar uma entrada [[fonte]] por dataset.")
        return
    DESTINO.mkdir(parents=True, exist_ok=True)
    for fonte in fontes:
        descarregar(fonte)


if __name__ == "__main__":
    main()
