"""Day 28: assemble the final report (reports/final_report.md) from the result tables.

Usage
  python scripts/build_final_report.py

Facts come from the tables; sections that need your judgement are marked ">> AUTHOR:" - write them yourself
(the script lists how many are left). Re-running overwrites the file, so write your text in a copy
(for example docs/final_report_submitted.md) or after the last run.
"""
from pathlib import Path

from geopulse import final_report as fr
from geopulse import multimonth as mm
from geopulse.config import PROJECT_ROOT, REPORTS_DIR


def main() -> None:
    tables = REPORTS_DIR / "tables"
    months = mm.discover_months(tables, "city_hourly_panel_{ym}.csv") if tables.exists() else []
    text = fr.render(tables, months, PROJECT_ROOT)
    out = REPORTS_DIR / "final_report.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text, encoding="utf-8")
    todo = fr.author_todos(text)
    print(f"Wrote {out} ({len(months)} month(s)). {len(todo)} section(s) still marked '>> AUTHOR'.")


if __name__ == "__main__":
    main()
