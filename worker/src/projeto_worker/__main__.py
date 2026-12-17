"""Uso:
python -m projeto_worker            corre sem parar (em produção e no docker compose)
python -m projeto_worker --uma-vez  processa as tarefas pendentes e termina (testes e CI)
"""

from __future__ import annotations

import argparse
import logging
import os
import time

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from projeto_worker.tarefas import processar_uma

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
registo = logging.getLogger("worker")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--uma-vez", action="store_true")
    args = parser.parse_args()
    url = os.environ["DATABASE_URL"]
    if url.startswith("postgresql://"):
        url = "postgresql+psycopg://" + url[len("postgresql://") :]
    motor = create_engine(url, pool_pre_ping=True)
    Sessao = sessionmaker(bind=motor, expire_on_commit=False)
    intervalo = float(os.environ.get("INTERVALO_WORKER", "2"))
    registo.info("Worker iniciado")
    while True:
        with Sessao() as sessao:
            trabalhou = processar_uma(sessao)
        if not trabalhou:
            if args.uma_vez:
                registo.info("Sem tarefas pendentes, a terminar")
                return
            time.sleep(intervalo)


if __name__ == "__main__":
    main()
