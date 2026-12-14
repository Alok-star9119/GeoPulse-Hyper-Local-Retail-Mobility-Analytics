"""Day 28: assemble the final project report from the result tables and the project's own documents.

Facts (coverage, hub profiles, correlations, weather, forecasts, quality, limitations) come from `findings.build`
so they always match the tables. The sections that need the author's judgement (interpretation, recommendations,
personal reflection) are marked clearly with ">> AUTHOR" and are NOT filled with invented conclusions.
"""
from __future__ import annotations

from pathlib import Path

from geopulse import attribution as at
from geopulse import findings
from geopulse import keynumbers as kn
from geopulse import multimonth as mm

AUTHOR = ">> AUTHOR: "


def _findings_body(tables: Path, months: list[str]) -> str:
    text = findings.build(tables, months)
    start = text.index("## 1. Coverage")
    end = text.index("## 7. Limitations")
    return text[start:end].replace("## ", "### ")


def render(tables: Path, months: list[str], root: Path) -> str:
    q = kn.quality_summary(tables, months)
    n_checks = int(q["checks"].sum()) if len(q) else 0
    L = ["# GeoPulse: Hyper-Local Retail Mobility Analytics - Final Report", "",
         "Manhattan, New York City. Internship project, 30-day plan.", "",
         "## Abstract", "",
         f"This project builds a reproducible pipeline that relates hourly taxi and bike-share demand around ten Manhattan retail hubs "
         f"to the retail mix in their catchments and to the weather. It covers {len(months)} month(s) ({', '.join(months) or 'none processed yet'}) "
         f"and {n_checks} automated data-quality checks. All results are descriptive and exploratory. "
         f"{AUTHOR}add two sentences with your most important finding and its caveat, using the numbers in section 4.", "",
         "## 1. Objectives", "",
         "Collect, clean, analyse and visualise public mobility, retail and weather data; produce dashboards and reports; "
         "document the work and report progress to the mentor every week.", "",
         "## 2. Data", "",
         "| Source | Used for |", "|---|---|"]
    L += [f"| {s['name']} ({s['licence']}) | {s['use']} |" for s in at.SOURCES]
    L += ["", "## 3. Method", "",
          "1. Ten retail hubs with 500 m catchments; taxi zones assigned to hubs by polygon distance.",
          "2. Hourly city and hub tables combining taxi, bike, retail points of interest and weather; daylight-saving gaps filled and flagged.",
          "3. Quality review (outliers, coverage, ranges). A hub without a station or zone is 'no data', never zero demand.",
          "4. Descriptive analysis: daily and weekly rhythm, rule-based rhythm labels, weather effect against comparable hours.",
          "5. Spearman rank correlations with permutation p-values between retail mix and mobility; leave-one-hub-out and bootstrap checks.",
          "6. Baseline hourly forecasts evaluated on the last week of each month; experiments on clustering and rain by time of day.",
          "7. Repeat for several months and report only what repeats.", "",
          "## 4. Results", ""]
    L.append(_findings_body(tables, months))
    L += ["## 5. Discussion", "",
          f"{AUTHOR}explain why the hubs behave as the numbers show (for example commuter versus leisure patterns), what the weather effect means for retail, and which findings you trust most (those that repeat across months and survive the robustness check).", "",
          "## 6. Limitations", "",
          "- Few months, winter and early spring only; seasonal effects are not covered.",
          "- About ten hubs: rank correlations are unstable and many pairs are tested, so some will look strong by chance.",
          "- Yellow taxis and docked Citi Bike stations only; other modes and trips are missing.",
          "- Weather effects are linear and descriptive; holidays and events are only flagged, not modelled.",
          "- The rhythm labels use hand-chosen thresholds; the sensitivity test shows which hubs are borderline.", "",
          "## 7. Recommendations and future work", "",
          f"{AUTHOR}give two or three practical recommendations that follow from your results, then future work, for example more months including summer, a spatial test of the catchment radius and a holiday calendar for the forecasts.", "",
          "## 8. Reproducibility", "",
          "```bash", "make test", "python scripts/run_months.py --months 2024-01 2024-02 2024-03", "python scripts/compare_months.py",
          "python scripts/forecast_baseline.py --year 2024 --month 1", "python scripts/build_dashboard.py",
          "python scripts/build_findings.py", "python scripts/build_manifest.py", "python scripts/check_repo.py", "```", "",
          "Architecture: `docs/architecture.md`. Weekly reports: `docs/week1_summary.md`, `docs/week2_summary.md`, `docs/week3_report.md`, `docs/week4_report.md`.", "",
          "## 9. Attribution", "", at.credit_line(), ""]
    return "\n".join(L)


def author_todos(text: str) -> list[str]:
    """Lines still waiting for the author (a final report should have none)."""
    return [l.strip() for l in text.splitlines() if AUTHOR in l]
