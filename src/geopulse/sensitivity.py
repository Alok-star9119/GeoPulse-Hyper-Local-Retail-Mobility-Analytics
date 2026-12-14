"""Day 26: how much do the rhythm labels depend on the hand-chosen thresholds?

The Day 9 labels use cut-offs such as "30% of weekday volume in rush hours". Here each cut-off is moved
by +-10% and +-20% (one at a time) and the labels are recomputed from the saved shares. A hub whose
label never changes is stable; one that flips is borderline and should be described with care.
"""
from __future__ import annotations

import pandas as pd

from geopulse import eda

SCALES = [0.8, 0.9, 1.1, 1.2]


def relabel(stats: pd.DataFrame, thresholds: dict) -> pd.Series:
    return stats.apply(lambda r: eda.classify_rhythm(r.get("rush_share"), r.get("evening_share"), r.get("midday_share"),
                                                     r.get("weekend_ratio"), thresholds), axis=1)


def sensitivity(stats: pd.DataFrame, scales=SCALES) -> pd.DataFrame:
    """One row per hub x metric x perturbation that changes the label (plus the baseline label)."""
    base_t = eda.default_thresholds()
    s = stats[stats["rhythm"] != "no data"].copy()
    s["baseline"] = relabel(s, base_t)
    rows = []
    for name, val in base_t.items():
        for k in scales:
            lab = relabel(s, {**base_t, name: val * k})
            for i in s.index[lab != s["baseline"]]:
                rows.append({"metric": s.at[i, "metric"], "hub_name": s.at[i, "hub_name"], "baseline": s.at[i, "baseline"],
                             "threshold": name, "scale": k, "new_label": lab[i]})
    return pd.DataFrame(rows, columns=["metric", "hub_name", "baseline", "threshold", "scale", "new_label"])


def stability(stats: pd.DataFrame, changes: pd.DataFrame, scales=SCALES) -> pd.DataFrame:
    s = stats[stats["rhythm"] != "no data"]
    n_tests = len(eda.default_thresholds()) * len(scales)
    out = s[["metric", "hub_name", "rhythm"]].rename(columns={"rhythm": "label"}).copy()
    cnt = changes.groupby(["metric", "hub_name"]).size() if len(changes) else pd.Series(dtype=int)
    out["flips"] = [int(cnt.get((m, h), 0)) for m, h in zip(out["metric"], out["hub_name"])]
    out["tests"] = n_tests
    out["stable"] = out["flips"] == 0
    return out.sort_values(["metric", "flips"], ascending=[True, False]).reset_index(drop=True)


def render(ym: str, st: pd.DataFrame, changes: pd.DataFrame) -> str:
    L = [f"# Day 26: Sensitivity of Rhythm Labels ({ym})", "",
         "Each Day 9 threshold was scaled by 0.8, 0.9, 1.1 and 1.2 (one at a time) and the labels recomputed.", ""]
    if st.empty:
        return "\n".join(L + ["No hubs with data.", ""])
    L += [f"{int(st['stable'].sum())} of {len(st)} hub-metric labels never changed in {int(st['tests'].iloc[0])} perturbations.", "",
          "| Metric | Hub | Label | Flips | Stable |", "|---|---|---|---|---|"]
    L += [f"| {r.metric} | {r.hub_name} | {r.label} | {r.flips}/{r.tests} | {'yes' if r.stable else 'no'} |" for r in st.itertuples()]
    if len(changes):
        L += ["", "## What the flips are", ""]
        top = changes.groupby(["metric", "hub_name", "baseline", "new_label"]).size().reset_index(name="times").sort_values("times", ascending=False).head(8)
        L += [f"- {r.hub_name} ({r.metric}): {r.baseline} -> {r.new_label} in {r.times} perturbation(s)." for r in top.itertuples()]
    L += ["", "Borderline hubs are better described by their numbers (rush share, evening share) than by their label.", ""]
    return "\n".join(L)
