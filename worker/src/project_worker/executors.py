"""Registry of the task types and of the Data Science function that each one runs.

The names must match contract/task_types.json (a test checks this).
"""

from __future__ import annotations

from collections.abc import Callable

from project_ds.experiments import run


def _example_experiment(parameters: dict) -> dict:
    config = {
        "n": int(parameters.get("n", 500)),
        "missing_rates": list(parameters.get("missing_rates", [0.1, 0.3])),
        "repetitions": int(parameters.get("repetitions", 5)),
        "initial_seed": int(parameters.get("initial_seed", 0)),
    }
    return {"rows": run(config)}


EXECUTORS: dict[str, Callable[[dict], dict]] = {
    "example_experiment": _example_experiment,
}
