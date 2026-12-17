"""Exemplo de experiência reprodutível.

Compara a imputação pela mediana (método do projeto) com a imputação pela média
(método de referência simples) em dados simulados com valores em falta MCAR.
Cada configuração é repetida com várias sementes e o resultado tem intervalo de
confiança por bootstrap. O mesmo ficheiro de configuração e as mesmas sementes
produzem sempre a mesma tabela.

Uso: python -m projeto_ds.experiencias --config ../configs/experiencia.toml --saida ../results
"""

from __future__ import annotations

import argparse
import csv
import tomllib
from pathlib import Path

import numpy as np

from projeto_ds.imputacao import imputar_mediana


def simular(n: int, taxa_falta: float, semente: int) -> tuple[np.ndarray, np.ndarray]:
    """Gera dados com caudas pesadas e introduz valores em falta completamente ao acaso."""
    rng = np.random.default_rng(semente)
    completos = rng.standard_t(df=3, size=(n, 4)) * np.array([1.0, 2.0, 5.0, 10.0])
    mascara = rng.random(completos.shape) < taxa_falta
    com_falta = completos.copy()
    com_falta[mascara] = np.nan
    return completos, com_falta


def rmse_imputacao(completos: np.ndarray, com_falta: np.ndarray, imputados: np.ndarray) -> float:
    falta = np.isnan(com_falta)
    return float(np.sqrt(np.mean((imputados[falta] - completos[falta]) ** 2)))


def imputar_media(x: np.ndarray) -> np.ndarray:
    medias = np.nanmean(x, axis=0)
    resultado = x.copy()
    linhas, colunas = np.where(np.isnan(resultado))
    resultado[linhas, colunas] = medias[colunas]
    return resultado


def intervalo_bootstrap(valores: np.ndarray, semente: int, reps: int = 2000) -> tuple[float, float]:
    rng = np.random.default_rng(semente)
    medias = rng.choice(valores, size=(reps, valores.size), replace=True).mean(axis=1)
    return float(np.quantile(medias, 0.025)), float(np.quantile(medias, 0.975))


def correr(config: dict) -> list[dict]:
    """Executa a experiência e devolve uma linha por (taxa, método)."""
    linhas = []
    for taxa in config["taxas_falta"]:
        erros = {"mediana": [], "media": []}
        for semente in range(
            config["semente_inicial"], config["semente_inicial"] + config["repeticoes"]
        ):
            completos, com_falta = simular(config["n"], taxa, semente)
            erros["mediana"].append(
                rmse_imputacao(completos, com_falta, imputar_mediana(com_falta))
            )
            erros["media"].append(rmse_imputacao(completos, com_falta, imputar_media(com_falta)))
        for metodo, valores in erros.items():
            valores = np.array(valores)
            baixo, alto = intervalo_bootstrap(valores, semente=config["semente_inicial"])
            linhas.append(
                {
                    "taxa_falta": taxa,
                    "metodo": metodo,
                    "rmse_medio": round(float(valores.mean()), 6),
                    "ic95_inferior": round(baixo, 6),
                    "ic95_superior": round(alto, 6),
                    "repeticoes": len(valores),
                }
            )
    return linhas


def escrever_tabela(linhas: list[dict], destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    with destino.open("w", newline="", encoding="utf-8") as f:
        escritor = csv.DictWriter(f, fieldnames=list(linhas[0]))
        escritor.writeheader()
        escritor.writerows(linhas)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Reproduz as tabelas do relatório.")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--saida", type=Path, default=Path("results"))
    args = parser.parse_args(argv)
    with args.config.open("rb") as f:
        config = tomllib.load(f)
    linhas = correr(config)
    destino = args.saida / "tabela_imputacao.csv"
    escrever_tabela(linhas, destino)
    print(f"Tabela escrita em {destino}")


if __name__ == "__main__":
    main()
