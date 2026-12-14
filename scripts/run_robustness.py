"""Day 19: leave-one-hub-out and bootstrap checks of the retail-mobility correlations.

Usage
  python scripts/run_robustness.py --year 2024 --month 1

Needs reports/tables/hub_feature_table_YYYY-MM.csv and retail_mobility_correlations_YYYY-MM.csv (Day 10).
Outputs (committed): reports/tables/robustness_YYYY-MM.csv, reports/day19_robustness_YYYY-MM.md
"""
import argparse

import pandas as pd

from geopulse import robustness as rb
from geopulse.config import REPORTS_DIR, ensure_directories


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2024)
    ap.add_argument("--month", type=int, default=1)
    ap.add_argument("--boot", type=int, default=2000)
    a = ap.parse_args()
    ym = f"{a.year}-{a.month:02d}"
    ensure_directories()
    t = REPORTS_DIR / "tables"
    for f in (f"hub_feature_table_{ym}.csv", f"retail_mobility_correlations_{ym}.csv"):
        if not (t / f).exists():
            raise SystemExit(f"{f} not found. Run scripts/retail_vs_mobility.py --year {a.year} --month {a.month} first.")
    feats = pd.read_csv(t / f"hub_feature_table_{ym}.csv")
    corr = pd.read_csv(t / f"retail_mobility_correlations_{ym}.csv")
    pairs = list(zip(corr["retail_feature"], corr["mobility_feature"]))
    res = rb.robustness_table(feats, pairs, n_boot=a.boot)
    res.to_csv(t / f"robustness_{ym}.csv", index=False)
    out = REPORTS_DIR / f"day19_robustness_{ym}.md"
    out.write_text(rb.render_report(ym, res), encoding="utf-8")
    print(f"{int(res['robust'].sum()) if len(res) else 0} of {len(res)} correlations robust. Report: {out}")


if __name__ == "__main__":
    main()
