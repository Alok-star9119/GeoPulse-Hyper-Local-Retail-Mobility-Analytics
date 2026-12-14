"""Day 22: build one scorecard per hub from the earlier analyses.

Usage
  python scripts/build_scorecards.py --year 2024 --month 1

Needs the Day 9 rhythm stats; uses (if present) the Day 10 feature table, the hub panel and Day 13 hub forecasts.
Outputs (committed): reports/tables/hub_scorecards_YYYY-MM.csv, reports/day22_hub_scorecards_YYYY-MM.md
"""
import argparse

import pandas as pd

from geopulse import scorecard as sc
from geopulse.config import REPORTS_DIR, ensure_directories


def read_if(path, **kw):
    return pd.read_csv(path, **kw) if path.exists() else None


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2024)
    ap.add_argument("--month", type=int, default=1)
    a = ap.parse_args()
    ym = f"{a.year}-{a.month:02d}"
    ensure_directories()
    t = REPORTS_DIR / "tables"
    stats = read_if(t / f"hub_rhythm_stats_{ym}.csv")
    if stats is None:
        raise SystemExit(f"hub_rhythm_stats_{ym}.csv not found. Run scripts/eda_hub_rhythm.py first.")
    cards = sc.build_scorecards(stats, read_if(t / f"hub_feature_table_{ym}.csv"),
                                read_if(t / f"hub_hourly_panel_{ym}.csv", parse_dates=["datetime"]),
                                read_if(t / f"forecast_hub_metrics_{ym}.csv"))
    cards.to_csv(t / f"hub_scorecards_{ym}.csv", index=False)
    out = REPORTS_DIR / f"day22_hub_scorecards_{ym}.md"
    out.write_text(sc.render(ym, cards), encoding="utf-8")
    print(f"{len(cards)} scorecards. Report: {out}")


if __name__ == "__main__":
    main()
