"""Day 21 / Day 30: weekly work reports (Week 3 = Days 15-21, Week 4 = Days 22-30).

The narrative describes what was built; the "Results" section is filled from the committed tables when they
exist and says plainly when they do not. No number is typed by hand, so the report can be regenerated after
every new run:  python scripts/build_weekly_report.py --week 3
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from geopulse import keynumbers as kn
from geopulse import multimonth as mm

WEEKS = {
    3: {
        "title": "Week 3 Report: Reproducibility, Experiments and Presentation",
        "days": "Day 15 - Day 21",
        "summary": (
            "Week 3 turned the analysis code into something that can be checked, presented and challenged. The repository "
            "gained a hygiene check and a reproducibility guide (Day 15), a generated findings draft and table catalog "
            "(Day 16), two experiments that tested earlier assumptions (Day 17), and flat exports plus a build guide for a "
            "Looker Studio dashboard used for the mid-term review (Day 18). The remaining days asked how fragile the results "
            "are: a leave-one-hub-out and bootstrap check of the retail-mobility correlations (Day 19) and a detector for "
            "holidays, snow days and other unusual days (Day 20). Day 21 added a generator for these weekly reports."),
        "work": [
            ("15", "Repository hygiene check, Makefile, reproducibility guide", "hygiene.py, check_repo.py, Makefile"),
            ("16", "Findings draft and table catalog generated from the result tables", "findings.py, catalog.py, build_findings.py"),
            ("17", "Experiments: hub clusters vs rule labels (adjusted Rand index); rain by daypart and forecast ablation", "experiments.py, run_experiments.py"),
            ("18", "Tidy CSV exports and page-by-page guide for a Looker Studio dashboard", "looker.py, export_for_looker.py"),
            ("19", "Robustness of correlations: leave-one-hub-out and bootstrap intervals", "robustness.py, run_robustness.py"),
            ("20", "Unusual days: US holidays by rule, robust deviation from the weekday median, explanations", "events.py, detect_events.py"),
            ("21", "Weekly report generator and this report", "weekly.py, build_weekly_report.py"),
        ],
        "issues": [
            "The first hygiene run on the working copy found 15 real problems (docs not linked from the README, missing ignore rules for zip and PDF files, a script without usage text); all were fixed by Day 15.",
            "Day 13 follow-up: a residual-based weather model understated a planted rain effect (-21 instead of -30) because the hour-of-week average already contained past rain; the weather terms are now fitted together with the weekly levels.",
            "Day 19: a correlation table with fewer than six hubs has undefined intervals; the report now says so instead of labelling it 'not robust'.",
            "Day 20: the first unusual-day detector scaled each weekday by the spread of only three comparison days, which made ordinary noise look extreme and gave many false flags in a test; it now uses the pooled relative deviation of all days and requires at least a 10% change.",
        ],
        "challenges": [
            "Few months and ten hubs make every statistic wide; Day 19 quantifies this instead of hiding it.",
            "Experiments (Day 17) are suggestive only and must be repeated on more months before they are quoted as findings.",
            "Geometry and parquet code could only be tested on the author's machine; the development sandbox had no network or geospatial packages.",
        ],
        "next": ["Hub scorecards that combine the separate analyses.", "A manifest of generated outputs and stronger repository checks.",
                 "Data licences and attribution, sensitivity of the rhythm thresholds, architecture documentation."],
        "results": ["robustness", "events", "experiments", "forecast", "looker"],
    },
    4: {
        "title": "Week 4 Report: Consolidation, Verification and Completion",
        "days": "Day 22 - Day 30",
        "summary": (
            "Week 4 consolidated the project and checked its claims. Hub scorecards (Day 22) bring rhythm, volume, retail mix, "
            "rain sensitivity and forecast accuracy onto one line per hub. A manifest with checksums of every generated output "
            "(Day 23) and deeper repository checks (Day 24) make a run verifiable; a licence and attribution check (Day 25) "
            "makes sure the open-data credits appear where results are shown. A threshold sensitivity test (Day 26) asks how "
            "much the rhythm labels depend on hand-chosen cut-offs, and a generated architecture document (Day 27) keeps the "
            "data-flow diagram in step with the code. The last three days added a final report generator (Day 28), release "
            "preparation with a changelog and version 1.0.0 (Day 29), and a completion check against the internship objectives (Day 30)."),
        "work": [
            ("22", "Hub scorecards from the earlier analyses", "scorecard.py, build_scorecards.py"),
            ("23", "Manifest (size, SHA-256, rows) of generated outputs, with verification", "manifest.py, build_manifest.py"),
            ("24", "Repository checks: scripts named in Makefile/README exist; every script answers --help", "hygiene.py (extended), check_repo.py --deep"),
            ("25", "Data licences and attribution check; generated licence table", "attribution.py, check_attribution.py"),
            ("26", "Sensitivity of rhythm labels to the thresholds (+-10%, +-20%)", "sensitivity.py, run_sensitivity.py, eda.py (thresholds argument)"),
            ("27", "Architecture and data-flow document generated from the code", "architecture.py, build_architecture.py"),
            ("28", "Final report generator", "final_report.py, build_final_report.py"),
            ("29", "Release preparation: changelog from the progress log, version 1.0.0, release check", "release.py, build_changelog.py, Makefile"),
            ("30", "Completion check against the internship objectives; handover notes", "completion.py, check_completion.py, docs/handover.md"),
        ],
        "issues": [
            "The Day 26 test needed a thresholds argument on the Day 9 classifier; the default behaviour was checked to be unchanged.",
            "Day 24: references to scripts in the Makefile and README are now tested, so a renamed or mistyped script is caught before a commit.",
            "Tests in this week found no defects in the new analysis logic beyond the items above; this is reported as it happened, not as proof of correctness.",
        ],
        "challenges": [
            "Scorecard rain effects need enough wet hours per hub; hubs below 20 wet hours are shown as n/a.",
            "The licence links and wording were written from the provider terms known at the time and must be re-checked before publication.",
            "All conclusions remain descriptive: few months, ten hubs, winter and early spring only.",
        ],
        "next": ["Run the pipeline on more months, including summer, and compare.", "Interaction effects (rain by time of day) with more data.",
                 "Hub-level forecasts with a holiday calendar; a spatial sensitivity test of the 500 m catchment radius."],
        "results": ["scorecards", "sensitivity", "manifest", "keynumbers"],
    },
}


def _read(tables: Path, template: str, months: list[str]) -> pd.DataFrame:
    d, _ = mm.stack(tables, template, months)
    return d


def results_lines(week: int, tables: Path, months: list[str], root: Path) -> list[str]:
    """Bullets built from existing tables; a missing table gives an explicit 'not available' line."""
    out = []
    for kind in WEEKS[week]["results"]:
        if kind == "robustness":
            d = _read(tables, "robustness_{ym}.csv", months)
            out.append(f"Robustness (Day 19): {int(d['robust'].sum())} of {len(d)} correlations robust across {d['month'].nunique()} month(s)." if len(d)
                       else "Robustness (Day 19): not available (run scripts/run_robustness.py).")
        elif kind == "events":
            d = _read(tables, "unusual_days_{ym}.csv", months)
            if len(d):
                f = d[d["flag"].astype(bool)]
                out.append(f"Unusual days (Day 20): {len(f)} flagged day(s) in {d['month'].nunique()} month(s); {int((~f['explained'].astype(bool)).sum())} unexplained.")
            else:
                out.append("Unusual days (Day 20): not available (run scripts/detect_events.py).")
        elif kind == "experiments":
            d = _read(tables, "experiment_cluster_summary_{ym}.csv", months)
            d = d[d.get("status", pd.Series(dtype=str)) == "ok"] if len(d) else d
            out.append("Experiments (Day 17): " + "; ".join(f"{r.metric} {r.month}: ARI vs rule labels {r.ari_vs_rule_labels}, silhouette {r.silhouette}" for r in d.itertuples())
                       if len(d) else "Experiments (Day 17): not available (run scripts/run_experiments.py).")
        elif kind == "forecast":
            f = kn.forecast_summary(tables, months)
            out.append("Forecast WAPE (Day 13): " + "; ".join(f"{r.month} {r.target}: {r.wape_naive}% naive, {r.wape_hour_of_week}% hour-of-week, {r.wape_with_weather}% with weather" for r in f.itertuples())
                       if len(f) else "Forecast (Day 13): not available (run scripts/forecast_baseline.py).")
        elif kind == "looker":
            d = Path(root) / "dashboards" / "looker"
            n = len(list(d.glob("*.csv"))) if d.exists() else 0
            out.append(f"Looker Studio exports (Day 18): {n} CSV file(s) in dashboards/looker." if n else "Looker Studio exports (Day 18): not available (run scripts/export_for_looker.py).")
        elif kind == "scorecards":
            d = _read(tables, "hub_scorecards_{ym}.csv", months)
            out.append(f"Hub scorecards (Day 22): {d['hub_id'].nunique()} hub(s) over {d['month'].nunique()} month(s)." if len(d)
                       else "Hub scorecards (Day 22): not available (run scripts/build_scorecards.py).")
        elif kind == "sensitivity":
            d = _read(tables, "label_stability_{ym}.csv", months)
            out.append(f"Label sensitivity (Day 26): {int(d['stable'].sum())} of {len(d)} hub-metric labels unchanged under all threshold changes." if len(d)
                       else "Label sensitivity (Day 26): not available (run scripts/run_sensitivity.py).")
        elif kind == "manifest":
            p = Path(root) / "reports" / "manifest.csv"
            out.append(f"Manifest (Day 23): {len(pd.read_csv(p))} tracked output file(s)." if p.exists() else "Manifest (Day 23): not available (run scripts/build_manifest.py).")
        elif kind == "keynumbers":
            q = kn.quality_summary(tables, months)
            out.append(f"Data quality: {int(q['pass'].sum())} pass, {int(q['warn'].sum())} warn, {int(q['fail'].sum())} fail checks over {len(q)} month(s)." if len(q)
                       else "Data quality: not available (run scripts/quality_review.py).")
    return out


def render_week(week: int, tables: Path, months: list[str], root: Path) -> str:
    w = WEEKS[week]
    L = [f"# {w['title']}", "", f"**Project:** GeoPulse - Hyper-Local Retail Mobility Analytics (Manhattan, NYC)  ",
         f"**Period:** {w['days']}", "", "## Summary", "", w["summary"], "", "## Work completed", "",
         "| Day | Deliverable | Main files |", "|---|---|---|"]
    L += [f"| {d} | {t} | {f} |" for d, t, f in w["work"]]
    L += ["", "## Problems found and fixed", ""] + [f"- {i}" for i in w["issues"]]
    L += ["", "## Results (read from the result tables)", ""]
    res = results_lines(week, tables, months, root)
    L += [f"- {r}" for r in res]
    if all("not available" in r for r in res):
        L += ["", "_No result tables were found when this report was generated. Run the pipeline and regenerate: "
              f"`python scripts/build_weekly_report.py --week {week}`._"]
    L += ["", "## Challenges and limitations", ""] + [f"- {c}" for c in w["challenges"]]
    L += ["", "## Next steps", ""] + [f"- {n}" for n in w["next"]]
    L += ["", "---", "Data: NYC TLC Trip Record Data; Citi Bike system data; (c) OpenStreetMap contributors (ODbL); "
          "weather data by Open-Meteo.com (CC BY 4.0).", ""]
    return "\n".join(L)
