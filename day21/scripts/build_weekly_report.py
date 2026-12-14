"""Day 21: build a weekly work report (Week 3 = Days 15-21, Week 4 = Days 22-30).

Usage
  python scripts/build_weekly_report.py --week 3
  python scripts/build_weekly_report.py --week 4

The narrative is fixed text about the work done; the Results section is read from reports/tables/ and
dashboards/, and says "not available" for anything not run yet. Output (committed): docs/weekN_report.md
"""
import argparse
from pathlib import Path

from geopulse import multimonth as mm
from geopulse import weekly
from geopulse.config import PROJECT_ROOT, REPORTS_DIR


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--week", type=int, choices=sorted(weekly.WEEKS), required=True)
    ap.add_argument("--tables-dir", type=Path, default=REPORTS_DIR / "tables")
    ap.add_argument("--out", type=Path)
    a = ap.parse_args()
    months = mm.discover_months(a.tables_dir, "city_hourly_panel_{ym}.csv") if a.tables_dir.exists() else []
    out = a.out or PROJECT_ROOT / "docs" / f"week{a.week}_report.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(weekly.render_week(a.week, a.tables_dir, months, PROJECT_ROOT), encoding="utf-8")
    print(f"Wrote {out} (months with data: {', '.join(months) or 'none'})")


if __name__ == "__main__":
    main()
