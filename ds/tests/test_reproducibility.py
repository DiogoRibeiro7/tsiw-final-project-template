"""The same configuration and the same seeds must give exactly the same table."""

from project_ds.experiments import run

CONFIG = {"n": 300, "missing_rates": [0.1, 0.3], "repetitions": 5, "initial_seed": 7}


def test_same_config_same_table():
    assert run(CONFIG) == run(CONFIG)


def test_table_has_reference_method_and_intervals():
    rows = run(CONFIG)
    assert {row["method"] for row in rows} == {"median", "mean"}
    for row in rows:
        assert row["ci95_lower"] <= row["mean_rmse"] <= row["ci95_upper"]
