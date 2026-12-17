"""Registo dos tipos de tarefa e da função do pacote de Data Science que cada um executa.

Os nomes têm de coincidir com contrato/tipos_tarefa.json (há um teste que o verifica).
"""

from __future__ import annotations

from collections.abc import Callable

from projeto_ds.experiencias import correr


def _experiencia_exemplo(parametros: dict) -> dict:
    config = {
        "n": int(parametros.get("n", 500)),
        "taxas_falta": list(parametros.get("taxas_falta", [0.1, 0.3])),
        "repeticoes": int(parametros.get("repeticoes", 5)),
        "semente_inicial": int(parametros.get("semente_inicial", 0)),
    }
    return {"linhas": correr(config)}


EXECUTORES: dict[str, Callable[[dict], dict]] = {
    "experiencia_exemplo": _experiencia_exemplo,
}
