"""A mesma configuração e as mesmas sementes têm de dar exatamente a mesma tabela."""

from projeto_ds.experiencias import correr

CONFIG = {"n": 300, "taxas_falta": [0.1, 0.3], "repeticoes": 5, "semente_inicial": 7}


def test_mesma_config_mesma_tabela():
    assert correr(CONFIG) == correr(CONFIG)


def test_tabela_tem_metodo_de_referencia_e_intervalos():
    linhas = correr(CONFIG)
    assert {linha["metodo"] for linha in linhas} == {"mediana", "media"}
    for linha in linhas:
        assert linha["ic95_inferior"] <= linha["rmse_medio"] <= linha["ic95_superior"]
