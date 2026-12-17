"""Example of a reproducible experiment.

Compares median imputation (the method of the project) with mean imputation
(the simple reference method) on simulated data with MCAR missing values.
Each configuration is repeated with several seeds and the result has a bootstrap
confidence interval. The same configuration file and the same seeds always
produce the same table.

Usage: python -m project_ds.experiments --config ../configs/experiment.toml --output ../results
"""

from __future__ import annotations

import argparse
import csv
import tomllib
from pathlib import Path

import numpy as np

from project_ds.imputation import impute_median


def simulate(n: int, missing_rate: float, seed: int) -> tuple[np.ndarray, np.ndarray]:
    """Generates heavy-tailed data and introduces values missing completely at random."""
    rng = np.random.default_rng(seed)
    complete = rng.standard_t(df=3, size=(n, 4)) * np.array([1.0, 2.0, 5.0, 10.0])
    mask = rng.random(complete.shape) < missing_rate
    with_missing = complete.copy()
    with_missing[mask] = np.nan
    return complete, with_missing


def imputation_rmse(complete: np.ndarray, with_missing: np.ndarray, imputed: np.ndarray) -> float:
    missing = np.isnan(with_missing)
    return float(np.sqrt(np.mean((imputed[missing] - complete[missing]) ** 2)))


def impute_mean(x: np.ndarray) -> np.ndarray:
    means = np.nanmean(x, axis=0)
    result = x.copy()
    rows, columns = np.where(np.isnan(result))
    result[rows, columns] = means[columns]
    return result


def bootstrap_interval(values: np.ndarray, seed: int, reps: int = 2000) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    means = rng.choice(values, size=(reps, values.size), replace=True).mean(axis=1)
    return float(np.quantile(means, 0.025)), float(np.quantile(means, 0.975))


def run(config: dict) -> list[dict]:
    """Runs the experiment and returns one row per (rate, method)."""
    rows = []
    for rate in config["missing_rates"]:
        errors = {"median": [], "mean": []}
        for seed in range(config["initial_seed"], config["initial_seed"] + config["repetitions"]):
            complete, with_missing = simulate(config["n"], rate, seed)
            errors["median"].append(
                imputation_rmse(complete, with_missing, impute_median(with_missing))
            )
            errors["mean"].append(
                imputation_rmse(complete, with_missing, impute_mean(with_missing))
            )
        for method, values in errors.items():
            values = np.array(values)
            lower, upper = bootstrap_interval(values, seed=config["initial_seed"])
            rows.append(
                {
                    "missing_rate": rate,
                    "method": method,
                    "mean_rmse": round(float(values.mean()), 6),
                    "ci95_lower": round(lower, 6),
                    "ci95_upper": round(upper, 6),
                    "repetitions": len(values),
                }
            )
    return rows


def write_table(rows: list[dict], destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Reproduces the tables of the report.")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("results"))
    args = parser.parse_args(argv)
    with args.config.open("rb") as f:
        config = tomllib.load(f)
    rows = run(config)
    destination = args.output / "imputation_table.csv"
    write_table(rows, destination)
    print(f"Table written to {destination}")


if __name__ == "__main__":
    main()
