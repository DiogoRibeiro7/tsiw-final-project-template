"""Example of a method implemented from scratch: median imputation.

Replace it with the central method of your project. The pattern to keep is this one:
a function with an explicit contract (types, errors) and a test that compares it
with the reference implementation.
"""

from __future__ import annotations

import numpy as np


def fit_median(x_train: np.ndarray) -> np.ndarray:
    """Computes the median of each column, ignoring missing values (NaN).

    Uses the training data only, so that no information leaks.
    Raises ValueError if any column has no observed values.
    """
    x = np.asarray(x_train, dtype=float)
    if x.ndim != 2:
        raise ValueError("x_train must be a matrix (rows, columns)")
    observed = ~np.isnan(x)
    if not observed.any(axis=0).all():
        raise ValueError("some columns have no observed values")
    return np.nanmedian(x, axis=0)


def apply_imputation(x: np.ndarray, values: np.ndarray) -> np.ndarray:
    """Replaces the NaN in each column with the value fitted for that column."""
    x = np.array(x, dtype=float, copy=True)
    rows, columns = np.where(np.isnan(x))
    x[rows, columns] = np.asarray(values, dtype=float)[columns]
    return x


def impute_median(x_train: np.ndarray, x: np.ndarray | None = None) -> np.ndarray:
    """Fits on the training data and applies to x (by default, to the training data itself)."""
    values = fit_median(x_train)
    return apply_imputation(x_train if x is None else x, values)
