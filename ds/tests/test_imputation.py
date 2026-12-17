"""Tests against the reference implementation.

Project rule: each method implemented from scratch has a test like this one, with the
numerical tolerance written in the test itself.
"""

import numpy as np
import pytest
from sklearn.impute import SimpleImputer

from project_ds.imputation import fit_median, impute_median

TOLERANCE = 1e-12


def data_with_missing(seed: int) -> np.ndarray:
    rng = np.random.default_rng(seed)
    x = rng.normal(size=(200, 5))
    x[rng.random(x.shape) < 0.2] = np.nan
    return x


@pytest.mark.parametrize("seed", range(10))
def test_matches_scikit_learn(seed):
    train = data_with_missing(seed)
    test = data_with_missing(seed + 100)
    reference = SimpleImputer(strategy="median").fit(train)
    np.testing.assert_allclose(
        impute_median(train, test), reference.transform(test), atol=TOLERANCE
    )


def test_fits_on_training_data_only():
    """Changing the test data must not change the fitted values (no information leakage)."""
    train = data_with_missing(1)
    test = data_with_missing(2)
    before = impute_median(train, test)
    changed_test = test.copy()
    changed_test[~np.isnan(changed_test)] += 1000.0
    after = impute_median(train, changed_test)
    missing = np.isnan(test)
    np.testing.assert_array_equal(before[missing], after[missing])


def test_column_without_observed_values():
    x = np.array([[1.0, np.nan], [2.0, np.nan]])
    with pytest.raises(ValueError):
        fit_median(x)
