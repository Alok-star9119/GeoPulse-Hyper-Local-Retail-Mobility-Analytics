import numpy as np
import pandas as pd
import pytest

from geopulse import robustness as rb


def table(n=10, seed=0, strong=True, outlier=False):
    rng = np.random.default_rng(seed)
    x = np.arange(n, dtype=float)
    y = x + rng.normal(0, 0.5, n) if strong else rng.normal(0, 1, n)
    if outlier:                                   # one hub drives the whole correlation
        x, y = rng.normal(0, 1, n), rng.normal(0, 1, n)
        x[0], y[0] = 100.0, 100.0
    return pd.DataFrame({"hub_name": [f"H{i}" for i in range(n)], "poi": x, "trips": y})


def test_rank_rho_basics():
    assert rb.rank_rho(np.arange(5.0), np.arange(5.0)) == pytest.approx(1.0)
    assert rb.rank_rho(np.arange(5.0), -np.arange(5.0)) == pytest.approx(-1.0)
    assert np.isnan(rb.rank_rho(np.ones(5), np.arange(5.0))) and np.isnan(rb.rank_rho(np.arange(2.0), np.arange(2.0)))


def test_strong_relationship_is_robust():
    t = rb.robustness_table(table(), [("poi", "trips")], n_boot=500)
    r = t.iloc[0]
    assert r["robust"] and r["rho"] > 0.9 and r["ci_low"] > 0.5 and r["loo_min"] > 0.8


def test_noise_is_not_robust():
    assert not rb.robustness_table(table(strong=False, seed=3), [("poi", "trips")], n_boot=500).iloc[0]["robust"]


def test_single_outlier_hub_is_identified_and_not_robust():
    d = table(outlier=True, seed=1)
    loo = rb.leave_one_out(d, "poi", "trips")
    assert loo["most_influential"] == "H0"
    full_rho = rb.rank_rho(d["poi"].to_numpy(), d["trips"].to_numpy())
    assert abs(loo["rho"] - full_rho) < 1e-9


def test_missing_data_and_small_n():
    d = table()
    d.loc[:4, "trips"] = np.nan                                    # only 5 hubs left
    assert rb.bootstrap_ci(d, "poi", "trips") == (pytest.approx(np.nan, nan_ok=True), pytest.approx(np.nan, nan_ok=True))
    t = rb.robustness_table(d, [("poi", "trips"), ("nope", "trips")], n_boot=200)
    assert len(t) == 1 and not t.iloc[0]["robust"] and t.iloc[0]["n_hubs"] == 5


def test_bootstrap_is_reproducible():
    d = table()
    assert rb.bootstrap_ci(d, "poi", "trips", 300, seed=4) == rb.bootstrap_ci(d, "poi", "trips", 300, seed=4)


def test_report():
    md = rb.render_report("2024-01", rb.robustness_table(table(), [("poi", "trips")], n_boot=300))
    assert md.startswith("# Day 19") and "1 of 1 correlations are robust" in md and "| poi | trips | 10 |" in md
    assert "need at least 6 hubs" in rb.render_report("2024-01", rb.robustness_table(table().head(4), [("poi", "trips")]))
