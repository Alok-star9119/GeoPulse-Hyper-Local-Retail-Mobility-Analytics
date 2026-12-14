"""Day 20: flag unusual days (holidays, snow, storms) in the daily taxi and bike totals.

Usage
  python scripts/detect_events.py --year 2024 --month 1

Needs reports/tables/city_hourly_panel_YYYY-MM.csv (Day 6). Outputs (committed):
  reports/tables/unusual_days_YYYY-MM.csv, reports/day20_unusual_days_YYYY-MM.md
"""
import argparse

import pandas as pd

from geopulse import events as ev
from geopulse.config import REPORTS_DIR, ensure_directories


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--year", type=int, default=2024)
    ap.add_argument("--month", type=int, default=1)
    a = ap.parse_args()
    ym = f"{a.year}-{a.month:02d}"
    ensure_directories()
    f = REPORTS_DIR / "tables" / f"city_hourly_panel_{ym}.csv"
    if not f.exists():
        raise SystemExit(f"{f.name} not found. Run scripts/build_panel.py --year {a.year} --month {a.month} first.")
    city = pd.read_csv(f, parse_dates=["datetime"])
    for col in ("is_snow", "is_wet"):
        city[col] = city[col].fillna(False).astype(bool)
    tables = {m: ev.detect(city, m) for m in ("taxi_pickups", "bike_starts_hubs") if m in city.columns}
    pd.concat(tables.values(), ignore_index=True).to_csv(REPORTS_DIR / "tables" / f"unusual_days_{ym}.csv", index=False)
    out = REPORTS_DIR / f"day20_unusual_days_{ym}.md"
    out.write_text(ev.render_report(ym, tables), encoding="utf-8")
    print({m: int(t["flag"].sum()) for m, t in tables.items()}, "flagged days. Report:", out)


if __name__ == "__main__":
    main()
