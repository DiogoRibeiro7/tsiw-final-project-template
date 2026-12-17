"""Testes contra a implementação de referência.

Regra do projeto: cada método implementado de raiz tem um teste destes, com a
tolerância numérica escrita no próprio teste.
"""

import numpy as np
import pytest
from sklearn.impute import SimpleImputer

from projeto_ds.imputacao import ajustar_mediana, imputar_mediana

TOLERANCIA = 1e-12


def dados_com_falta(semente: int) -> np.ndarray:
    rng = np.random.default_rng(semente)
    x = rng.normal(size=(200, 5))
    x[rng.random(x.shape) < 0.2] = np.nan
    return x


@pytest.mark.parametrize("semente", range(10))
def test_igual_ao_scikit_learn(semente):
    treino = dados_com_falta(semente)
    teste = dados_com_falta(semente + 100)
    referencia = SimpleImputer(strategy="median").fit(treino)
    np.testing.assert_allclose(
        imputar_mediana(treino, teste), referencia.transform(teste), atol=TOLERANCIA
    )


def test_ajusta_so_no_treino():
    """Mudar os dados de teste não pode mudar os valores ajustados (sem fuga de informação)."""
    treino = dados_com_falta(1)
    teste = dados_com_falta(2)
    antes = imputar_mediana(treino, teste)
    teste_alterado = teste.copy()
    teste_alterado[~np.isnan(teste_alterado)] += 1000.0
    depois = imputar_mediana(treino, teste_alterado)
    falta = np.isnan(teste)
    np.testing.assert_array_equal(antes[falta], depois[falta])


def test_coluna_sem_valores_observados():
    x = np.array([[1.0, np.nan], [2.0, np.nan]])
    with pytest.raises(ValueError):
        ajustar_mediana(x)
