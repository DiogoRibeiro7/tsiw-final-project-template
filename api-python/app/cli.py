"""Cria um utilizador a partir da linha de comandos (por exemplo, o primeiro administrador).

Uso: python -m app.cli --email admin@exemplo.pt --papel administrador
A palavra-passe é pedida no terminal ou lida da variável PALAVRA_PASSE.
"""

from __future__ import annotations

import argparse
import getpass
import os

from app.db import SessaoLocal
from app.repositories import utilizadores as repo
from app.services.seguranca import gerar_hash


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--email", required=True)
    parser.add_argument("--papel", choices=["administrador", "utilizador"], default="utilizador")
    args = parser.parse_args()
    palavra_passe = os.environ.get("PALAVRA_PASSE") or getpass.getpass("Palavra-passe: ")
    with SessaoLocal() as sessao:
        if repo.por_email(sessao, args.email) is not None:
            print("Já existe um utilizador com esse email.")
            return
        repo.criar(sessao, args.email, gerar_hash(palavra_passe), args.papel)
    print(f"Utilizador {args.email} criado com o papel {args.papel}.")


if __name__ == "__main__":
    main()
