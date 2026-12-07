"""Day 18: export flat CSV tables for Looker Studio (or Power BI / Tableau / Google Sheets).

Usage
  python scripts/export_for_looker.py

Reads reports/tables/ (all processed months) and writes dashboards/looker/*.csv. Upload these in
Looker Studio (Add data > File Upload, or import them into Google Sheets first). Build steps: docs/day18_looker_studio.md
"""
import argparse
from pathlib import Path

from geopulse import looker
from geopulse import multimonth as mm
from geopulse.config import DASHBOARD_DIR, REPORTS_DIR, ensure_directories
from geopulse.sources import load_study_area


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tables-dir", type=Path, default=REPORTS_DIR / "tables")
    ap.add_argument("--out-dir", type=Path, default=DASHBOARD_DIR / "looker")
    a = ap.parse_args()
    ensure_directories()
    months = mm.discover_months(a.tables_dir, "city_hourly_panel_{ym}.csv")
    if not months:
        raise SystemExit("No processed months found. Run build_panel.py (or run_months.py) first.")
    exports = looker.build_all(a.tables_dir, months, load_study_area()["hubs"])
    for p in looker.write_all(exports, a.out_dir):
        print(f"{p.name:24s} {len(exports[p.stem]):>7,} rows")
    print(f"\nMonths: {', '.join(months)}\nFolder: {a.out_dir}")
    skipped = {"hub_summary", "hub_hourly_rhythm", "city_hourly", "monthly_overview", "weather_effect", "forecast_metrics", "correlations"} - set(exports)
    if skipped:
        print("Not exported (inputs missing): " + ", ".join(sorted(skipped)))


if __name__ == "__main__":
    main()
