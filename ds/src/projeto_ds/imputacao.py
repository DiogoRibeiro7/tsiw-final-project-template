"""Exemplo de método implementado de raiz: imputação pela mediana.

Substituir pelo método central do projeto. O padrão a manter é este:
uma função com contrato explícito (tipos, erros) e um teste que a compara
com a implementação de referência.
"""

from __future__ import annotations

import numpy as np


def ajustar_mediana(x_treino: np.ndarray) -> np.ndarray:
    """Calcula a mediana de cada coluna ignorando valores em falta (NaN).

    Só usa os dados de treino, para não haver fuga de informação.
    Levanta ValueError se alguma coluna não tiver nenhum valor observado.
    """
    x = np.asarray(x_treino, dtype=float)
    if x.ndim != 2:
        raise ValueError("x_treino tem de ser uma matriz (linhas, colunas)")
    observados = ~np.isnan(x)
    if not observados.any(axis=0).all():
        raise ValueError("há colunas sem nenhum valor observado")
    return np.nanmedian(x, axis=0)


def aplicar_imputacao(x: np.ndarray, valores: np.ndarray) -> np.ndarray:
    """Substitui os NaN de cada coluna pelo valor ajustado para essa coluna."""
    x = np.array(x, dtype=float, copy=True)
    linhas, colunas = np.where(np.isnan(x))
    x[linhas, colunas] = np.asarray(valores, dtype=float)[colunas]
    return x


def imputar_mediana(x_treino: np.ndarray, x: np.ndarray | None = None) -> np.ndarray:
    """Ajusta no treino e aplica a x (por omissão, ao próprio treino)."""
    valores = ajustar_mediana(x_treino)
    return aplicar_imputacao(x_treino if x is None else x, valores)
