"""Day 19: how fragile are the retail-mobility correlations?

With about ten hubs, one unusual hub can create or destroy a correlation. Two checks:
  - leave-one-hub-out: recompute rho without each hub; report the range and the most influential hub
  - bootstrap: resample hubs with replacement; percentile confidence interval of rho
A correlation is called "robust" only if the bootstrap interval excludes 0, leaving out any single hub keeps
the sign and |rho| >= 0.3. Everything is descriptive; passing these checks is not proof of a causal link.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

MIN_ABS_RHO = 0.3
MIN_HUBS = 6


def rank_rho(x: np.ndarray, y: np.ndarray) -> float:
    """Spearman rho without a p-value (fast, for resampling). NaN if undefined."""
    if len(x) < 3:
        return np.nan
    rx, ry = pd.Series(x).rank().to_numpy(), pd.Series(y).rank().to_numpy()
    rx, ry = rx - rx.mean(), ry - ry.mean()
    d = np.sqrt((rx ** 2).sum() * (ry ** 2).sum())
    return float(rx @ ry / d) if d > 0 else np.nan


def clean_pairs(df: pd.DataFrame, x: str, y: str, label: str = "hub_name") -> pd.DataFrame:
    d = df[[label, x, y]].copy()
    d[x], d[y] = pd.to_numeric(d[x], errors="coerce"), pd.to_numeric(d[y], errors="coerce")
    return d.dropna().reset_index(drop=True)


def leave_one_out(df: pd.DataFrame, x: str, y: str, label: str = "hub_name") -> dict:
    d = clean_pairs(df, x, y, label)
    full = rank_rho(d[x].to_numpy(), d[y].to_numpy())
    rows = []
    for i in range(len(d)):
        k = d.drop(index=i)
        rows.append((d.loc[i, label], rank_rho(k[x].to_numpy(), k[y].to_numpy())))
    vals = np.array([r for _, r in rows], dtype=float)
    if len(d) < MIN_HUBS or np.isnan(vals).all():
        return {"n": len(d), "rho": full, "loo_min": np.nan, "loo_max": np.nan, "most_influential": ""}
    infl = max(rows, key=lambda t: abs(t[1] - full) if not np.isnan(t[1]) else -1)[0]
    return {"n": len(d), "rho": full, "loo_min": float(np.nanmin(vals)), "loo_max": float(np.nanmax(vals)), "most_influential": infl}


def bootstrap_ci(df: pd.DataFrame, x: str, y: str, n_boot: int = 2000, seed: int = 0, level: float = 0.95,
                 label: str = "hub_name") -> tuple[float, float]:
    d = clean_pairs(df, x, y, label)
    if len(d) < MIN_HUBS:
        return np.nan, np.nan
    rng = np.random.default_rng(seed)
    xv, yv = d[x].to_numpy(), d[y].to_numpy()
    est = []
    for _ in range(n_boot):
        idx = rng.integers(0, len(d), len(d))
        r = rank_rho(xv[idx], yv[idx])
        if not np.isnan(r):
            est.append(r)
    if len(est) < n_boot // 2:
        return np.nan, np.nan
    a = (1 - level) / 2
    return float(np.quantile(est, a)), float(np.quantile(est, 1 - a))


def robustness_table(features: pd.DataFrame, pairs: list[tuple[str, str]], n_boot: int = 2000, seed: int = 0) -> pd.DataFrame:
    rows = []
    for rf, mf in pairs:
        if rf not in features.columns or mf not in features.columns:
            continue
        loo = leave_one_out(features, rf, mf)
        lo, hi = bootstrap_ci(features, rf, mf, n_boot, seed)
        ok = (not np.isnan(lo)) and (lo > 0 or hi < 0)
        same_sign = (not np.isnan(loo["loo_min"])) and (loo["loo_min"] > 0 or loo["loo_max"] < 0)
        strong = (not np.isnan(loo["loo_min"])) and min(abs(loo["loo_min"]), abs(loo["loo_max"])) >= MIN_ABS_RHO if same_sign else False
        rows.append({"retail_feature": rf, "mobility_feature": mf, "n_hubs": loo["n"], "rho": round(loo["rho"], 2) if not np.isnan(loo["rho"]) else np.nan,
                     "ci_low": round(lo, 2) if not np.isnan(lo) else np.nan, "ci_high": round(hi, 2) if not np.isnan(hi) else np.nan,
                     "loo_min": round(loo["loo_min"], 2) if not np.isnan(loo["loo_min"]) else np.nan,
                     "loo_max": round(loo["loo_max"], 2) if not np.isnan(loo["loo_max"]) else np.nan,
                     "most_influential_hub": loo["most_influential"],
                     "robust": bool(ok and same_sign and strong)})
    return pd.DataFrame(rows, columns=["retail_feature", "mobility_feature", "n_hubs", "rho", "ci_low", "ci_high", "loo_min", "loo_max",
                                       "most_influential_hub", "robust"])


def render_report(ym: str, t: pd.DataFrame) -> str:
    L = [f"# Day 19: Robustness of Correlations ({ym})", "",
         "Leave-one-hub-out (LOO) and bootstrap (95% interval, hubs resampled with replacement). "
         f"`robust` = interval excludes 0 and every LOO value keeps the sign with |rho| >= {MIN_ABS_RHO}.", ""]
    if t.empty or t["ci_low"].isna().all():
        return "\n".join(L + ["No correlation pairs could be evaluated (need at least 6 hubs with data).", ""])
    L += [f"{int(t['robust'].sum())} of {len(t)} correlations are robust.", "",
          "| Retail feature | Mobility feature | Hubs | rho | 95% interval | LOO range | Most influential hub | Robust |", "|---|---|---|---|---|---|---|---|"]
    L += [f"| {r.retail_feature} | {r.mobility_feature} | {r.n_hubs} | {r.rho} | {r.ci_low} to {r.ci_high} | {r.loo_min} to {r.loo_max} | "
          f"{r.most_influential_hub or '-'} | {'yes' if r.robust else 'no'} |" for r in t.itertuples()]
    L += ["", "## Caveats", "- Ten hubs: intervals are wide by nature; a wide interval is information, not a failure.",
          "- Many pairs are tested, so some will look robust by chance. Prefer pairs that also repeat across months (Day 11).", ""]
    return "\n".join(L)
