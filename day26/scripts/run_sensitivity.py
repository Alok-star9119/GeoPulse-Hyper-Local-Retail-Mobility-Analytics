"""Day 26: test how sensitive the rhythm labels are to the hand-chosen thresholds.

Usage
  python scripts/run_sensitivity.py --year 2024 --month 1

Needs reports/tables/hub_rhythm_stats_YYYY-MM.csv (Day 9). Outputs (committed):
  reports/tables/label_sensitivity_YYYY-MM.csv, label_stability_YYYY-MM.csv, reports/day26_label_sensitivity_YYYY-MM.md
"""
import argparse

import pandas as pd

from geopulse import sensitivity as sn
from geopulse.config import REPORTS_DIR, ensure_directories


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2024)
    ap.add_argument("--month", type=int, default=1)
    a = ap.parse_args()
    ym = f"{a.year}-{a.month:02d}"
    ensure_directories()
    t = REPORTS_DIR / "tables"
    f = t / f"hub_rhythm_stats_{ym}.csv"
    if not f.exists():
        raise SystemExit(f"{f.name} not found. Run scripts/eda_hub_rhythm.py first.")
    stats = pd.read_csv(f)
    changes = sn.sensitivity(stats)
    st = sn.stability(stats, changes)
    changes.to_csv(t / f"label_sensitivity_{ym}.csv", index=False)
    st.to_csv(t / f"label_stability_{ym}.csv", index=False)
    out = REPORTS_DIR / f"day26_label_sensitivity_{ym}.md"
    out.write_text(sn.render(ym, st, changes), encoding="utf-8")
    print(f"{int(st['stable'].sum())} of {len(st)} labels stable. Report: {out}")


if __name__ == "__main__":
    main()
