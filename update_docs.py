"""Add the missing run lines, status bullets and progress-log rows to README.md and docs/progress_log.md.

Run from the repo root (the folder that contains README.md):
    python update_docs.py              # everything up to the latest day
    python update_docs.py --up-to 21   # only entries for Day 21 and earlier (use this when committing day by day)
Safe to run more than once: it only adds lines that are not already there.
Progress-log rows for Day 19 onwards carry the date on which this script adds them.
"""
import argparse
import re
from datetime import date
from pathlib import Path

README = Path("README.md")
LOG = Path("docs/progress_log.md")

RUN_LINES = [
    ("scripts/ingest_osm.py", "python scripts/ingest_osm.py        # Day 4 OpenStreetMap retail POIs (needs internet)"),
    ("scripts/ingest_citibike.py", "python scripts/ingest_citibike.py --year 2024 --month 1   # Day 5 Citi Bike stations (needs internet)"),
    ("scripts/build_panel.py", "python scripts/build_panel.py --year 2024 --month 1   # Day 6 weather + combined hourly tables (needs internet)"),
    ("scripts/quality_review.py", "python scripts/quality_review.py --year 2024 --month 1   # Day 7 data-quality review"),
    ("scripts/map_zones_to_hubs.py", "python scripts/map_zones_to_hubs.py   # Day 8 taxi zones -> hubs (needs internet)"),
    ("scripts/eda_hub_rhythm.py", "python scripts/eda_hub_rhythm.py --year 2024 --month 1   # Day 9 hub rhythm EDA"),
    ("scripts/retail_vs_mobility.py", "python scripts/retail_vs_mobility.py --year 2024 --month 1   # Day 10 retail mix vs mobility"),
    ("scripts/run_months.py", "python scripts/run_months.py --months 2024-02 2024-03   # Day 11 run the monthly pipeline for several months (needs internet)"),
    ("scripts/compare_months.py", "python scripts/compare_months.py   # Day 11 compare months: which findings repeat"),
    ("scripts/build_dashboard.py", "python scripts/build_dashboard.py   # Day 12 single-file HTML dashboard (reports/dashboard.html)"),
    ("scripts/forecast_baseline.py", "python scripts/forecast_baseline.py --year 2024 --month 1   # Day 13 baseline hourly demand forecasts"),
    ("scripts/week2_key_numbers.py", "python scripts/week2_key_numbers.py   # Day 14 headline numbers for the Week 2 summary"),
    ("scripts/check_repo.py", "python scripts/check_repo.py   # Day 15 repository hygiene check (run before committing)"),
    ("scripts/build_findings.py", "python scripts/build_findings.py   # Day 16 findings draft and table catalog from the result tables"),
    ("scripts/run_experiments.py", "python scripts/run_experiments.py --year 2024 --month 1   # Day 17 experiments: hub clusters vs rule labels, rain by daypart"),
    ("scripts/export_for_looker.py", "python scripts/export_for_looker.py   # Day 18 flat CSV exports for the Looker Studio dashboard"),
    ("scripts/run_robustness.py", "python scripts/run_robustness.py --year 2024 --month 1   # Day 19 robustness of the correlations"),
    ("scripts/detect_events.py", "python scripts/detect_events.py --year 2024 --month 1   # Day 20 unusual days (holidays, snow)"),
    ("scripts/build_weekly_report.py", "python scripts/build_weekly_report.py --week 3   # Day 21 weekly work report"),
    ("scripts/build_scorecards.py", "python scripts/build_scorecards.py --year 2024 --month 1   # Day 22 hub scorecards"),
    ("scripts/build_manifest.py", "python scripts/build_manifest.py   # Day 23 manifest of generated outputs (--verify to check)"),
    ("scripts/check_attribution.py", "python scripts/check_attribution.py --write   # Day 25 data licences and attribution check"),
    ("scripts/run_sensitivity.py", "python scripts/run_sensitivity.py --year 2024 --month 1   # Day 26 rhythm label sensitivity"),
    ("scripts/build_architecture.py", "python scripts/build_architecture.py   # Day 27 architecture document"),
    ("scripts/build_final_report.py", "python scripts/build_final_report.py   # Day 28 final report draft"),
    ("scripts/build_changelog.py", "python scripts/build_changelog.py --version 1.0.0   # Day 29 changelog and version"),
    ("scripts/check_completion.py", "python scripts/check_completion.py   # Day 30 completion checklist"),
]
STATUS = [
    ("Day 4", "- Day 4: retail POI ingestion from OpenStreetMap and hub catchment summary. See [docs/day4_osm_retail_pois.md](docs/day4_osm_retail_pois.md)."),
    ("Day 5", "- Day 5: Citi Bike station activity, hub matching and bike-vs-taxi comparison. See [docs/day5_citibike_stations.md](docs/day5_citibike_stations.md)."),
    ("Day 6", "- Day 6: weather data (Open-Meteo) and combined hourly city/hub datasets with a weather-effect analysis. See [docs/day6_weather_and_panel.md](docs/day6_weather_and_panel.md)."),
    ("Day 7", "- Day 7: automated data-quality review and Week 1 summary. See [docs/week1_summary.md](docs/week1_summary.md)."),
    ("Day 8", "- Day 8: taxi zones mapped to retail hubs; taxi demand added to the hub panel. See [docs/day8_zone_hub_mapping.md](docs/day8_zone_hub_mapping.md)."),
    ("Day 9", "- Day 9: EDA of daily and weekly rhythm per hub (peaks, weekend effect, rhythm labels). See [docs/day9_hub_rhythm_eda.md](docs/day9_hub_rhythm_eda.md)."),
    ("Day 10", "- Day 10: retail mix vs mobility analysis and first notebook. See [docs/day10_retail_vs_mobility.md](docs/day10_retail_vs_mobility.md)."),
    ("Day 11", "- Day 11: multi-month pipeline runner and cross-month comparison (which findings repeat), plus DST-safe weather filling. See [docs/day11_multi_month.md](docs/day11_multi_month.md)."),
    ("Day 12", "- Day 12: offline HTML dashboard (KPIs, hub rhythm, weather effect, repeating correlations). See [docs/day12_dashboard.md](docs/day12_dashboard.md)."),
    ("Day 13", "- Day 13: baseline hourly demand forecasts (seasonal naive, hour-of-week mean, + weather) with a time-ordered test. See [docs/day13_forecast_baselines.md](docs/day13_forecast_baselines.md)."),
    ("Day 14", "- Day 14: Week 2 summary, key-number report and a weather-interpolation quality check. See [docs/week2_summary.md](docs/week2_summary.md)."),
    ("Day 15", "- Day 15: repository hygiene check, Makefile shortcuts and reproducibility guide. See [docs/day15_reproducibility.md](docs/day15_reproducibility.md)."),
    ("Day 16", "- Day 16: generated findings draft and table catalog, ready for the final report. See [docs/day16_findings_wrapup.md](docs/day16_findings_wrapup.md)."),
    ("Day 17", "- Day 17: experiments testing earlier assumptions (hub clusters vs rule labels, rain effect by time of day, forecast ablation). See [docs/day17_experiments.md](docs/day17_experiments.md)."),
    ("Day 18", "- Day 18: tidy CSV exports and build guide for a Looker Studio dashboard. See [docs/day18_looker_studio.md](docs/day18_looker_studio.md)."),
    ("Day 19", "- Day 19: robustness of the retail-mobility correlations (leave-one-hub-out, bootstrap). See [docs/day19_robustness.md](docs/day19_robustness.md)."),
    ("Day 20", "- Day 20: detection of unusual days (holidays, snow, storms). See [docs/day20_unusual_days.md](docs/day20_unusual_days.md)."),
    ("Day 21", "- Day 21: weekly report generator and the Week 3 report. See [docs/week3_report.md](docs/week3_report.md)."),
    ("Day 22", "- Day 22: one scorecard per hub from the earlier analyses. See [docs/day22_scorecards.md](docs/day22_scorecards.md)."),
    ("Day 23", "- Day 23: manifest with checksums of generated outputs. See [docs/day23_manifest.md](docs/day23_manifest.md)."),
    ("Day 24", "- Day 24: stronger repository checks (script references, --help). See [docs/day24_repo_checks.md](docs/day24_repo_checks.md)."),
    ("Day 25", "- Day 25: data licences and attribution check. See [docs/day25_attribution.md](docs/day25_attribution.md)."),
    ("Day 26", "- Day 26: sensitivity of the rhythm labels to the thresholds. See [docs/day26_sensitivity.md](docs/day26_sensitivity.md)."),
    ("Day 27", "- Day 27: generated architecture and data-flow document. See [docs/architecture.md](docs/architecture.md)."),
    ("Day 28", "- Day 28: final report generator. See [docs/day28_final_report.md](docs/day28_final_report.md)."),
    ("Day 29", "- Day 29: release preparation (changelog, version 1.0.0, release check). See [docs/day29_release.md](docs/day29_release.md)."),
    ("Day 30", "- Day 30: completion checklist, handover notes and the Week 4 report. See [docs/handover.md](docs/handover.md) and [docs/week4_report.md](docs/week4_report.md)."),
]
LOG_ROWS = {
    30: "| 30 | __TODAY__ | Added a completion check against the internship objectives, handover notes and the Week 4 report, with tests |",
    29: "| 29 | __TODAY__ | Prepared the 1.0.0 release: changelog generated from the progress log, version consistency check and a release-check target, with tests |",
    28: "| 28 | __TODAY__ | Added a final report generator: facts from the tables, judgement sections marked for the author, credits checked, with tests |",
    27: "| 27 | __TODAY__ | Added a generated architecture and data-flow document (Mermaid diagram, layers, module list) with tests that keep it in step with the code |",
    26: "| 26 | __TODAY__ | Tested how sensitive the rhythm labels are to the thresholds (+-10% and +-20%); added an optional thresholds argument to the classifier, with tests |",
    25: "| 25 | __TODAY__ | Added a data licence and attribution check, a generated licence table and the credit line for dashboards, with tests |",
    24: "| 24 | __TODAY__ | Extended the repository checks: scripts named in the Makefile and README must exist and every script must answer --help, with tests |",
    23: "| 23 | __TODAY__ | Added a manifest of generated outputs (size, SHA-256, rows) with a verify mode, with tests |",
    22: "| 22 | __TODAY__ | Added hub scorecards combining rhythm, volume, retail mix, rain sensitivity and forecast error, with tests |",
    21: "| 21 | __TODAY__ | Added a weekly report generator and the Week 3 report whose results are read from the result tables, with tests |",
    20: "| 20 | __TODAY__ | Added detection of unusual days (US holidays by rule, robust deviation from the weekday median, snow and wet-hour explanations) with a report, with tests |",
    19: "| 19 | __TODAY__ | Added robustness checks for the retail-mobility correlations (leave-one-hub-out range, bootstrap intervals, most influential hub) with a report, with tests |",
    18: "| 18 | 2026-12-07 | Added flat, typed CSV exports (hub summary with map coordinates, hourly rhythm, city hourly, weather effect, forecast accuracy, correlations) for a Looker Studio dashboard, with a page-by-page build guide and Makefile target, with tests |",
    17: "| 17 | 2026-11-25 | Ran two experiments: k-means hub clusters compared with the rule-based rhythm labels (adjusted Rand index, silhouette, seed stability) and rain effect by daypart with a forecast ablation; added a design hook to the weather forecast model, with tests |",
    16: "| 16 | 2026-11-24 | Added a generated findings draft (coverage, hub profiles, retail-mobility correlations, weather, forecasts, quality, limitations) and a table catalog built from the result tables, plus a Makefile findings target, with tests |",
    15: "| 15 | 2026-11-23 | Added a repository hygiene check (forbidden/large files, script docstrings, docs index, gitignore rules), Makefile shortcuts and a reproducibility guide; added a documentation index to the README and ignore rules for zip/PDF files, with tests |",
    14: "| 14 | 2026-11-23 | Added a quality check for interpolated weather hours, a generated key-numbers report (quality, forecast accuracy, cross-month stability) and the Week 2 summary with mentor update draft, with tests |",
    13: "| 13 | 2026-11-21 | Added baseline hourly demand forecasts (seasonal naive, hour-of-week mean, hour-of-week + weather fitted by backfitting) with a time-ordered holdout, city and hub accuracy tables, figure and report, with tests |",
    12: "| 12 | 2026-11-21 | Built a self-contained HTML dashboard (inline SVG, works offline) from the report tables: KPIs, month comparison, hub tables, daily rhythm, weather effect and correlation consistency; fixed a crash on empty correlation tables, with tests |",
    11: "| 11 | 2026-11-20 | Added a multi-month pipeline runner and a cross-month comparison (label, rank, correlation and weather-effect stability), plus DST-safe weather gap filling with a weather_filled flag, with tests |",
    4: "| 4 | 2026-11-12 | Ingested retail POIs from OpenStreetMap (Overpass), categorised them, and built hub catchment summary (500 m) with tests |",
    5: "| 5 | 2026-11-13 | Ingested Citi Bike trips (chunked), built station table, hub matching (500 m), hub hourly profiles and bike-vs-taxi comparison, with tests |",
    6: "| 6 | 2026-11-14 | Added Open-Meteo weather ingestion, combined city-hour and hub-hour datasets (taxi + bike + OSM + weather) and a wet/freezing weather-effect analysis, with tests |",
    10: "| 10 | 2026-11-18 | Related retail mix (category shares, density, diversity) to taxi/bike mobility per hub: trips per 100 POIs, cautious rank correlations with permutation p-values, rhythm-group profiles, report, charts and first Jupyter notebook, with tests |",
    9: "| 9 | 2026-11-18 | EDA of daily and weekly hub rhythm: hourly profiles, weekly heatmaps, peak/daypart statistics, rule-based rhythm labels, profile similarity and busiest/quietest days, with tests |",
    8: "| 8 | 2026-11-15 | Mapped taxi zones to retail hubs (polygon distances, one hub per zone), added taxi pickups to the hub panel, hub taxi-vs-bike summary and a new quality check, with tests |",
    7: "| 7 | 2026-11-15 | Added automated data-quality review (18 checks, outlier flagging, report generation), Week 1 summary and mentor update draft, with tests |",
}
CREDIT = ("Data: NYC Taxi & Limousine Commission (TLC) Trip Record Data; Citi Bike system data (Lyft / NYC Bike Share); "
          "(c) OpenStreetMap contributors (ODbL); Weather data by Open-Meteo.com (CC BY 4.0).")
NEEDLES = ["tlc", "citi bike", "openstreetmap contributors", "odbl", "open-meteo", "cc by 4.0"]
ATTRIBUTION = "Map data (c) OpenStreetMap contributors (ODbL). Weather data by Open-Meteo.com (CC BY 4.0)."


def insert_after_last(lines, prefix, new_line, skip_indented=False):
    idx = max((i for i, l in enumerate(lines) if l.startswith(prefix)), default=None)
    if idx is None:
        lines.append(new_line)
        return
    j = idx + 1
    while skip_indented and j < len(lines) and lines[j].startswith("  "):
        j += 1
    lines.insert(j, new_line)


def day_of(text: str) -> int:
    m = re.search(r"Day (\d+)", text)
    return int(m.group(1)) if m else 0


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--up-to", type=int, default=999, help="only add entries for this day and earlier")
    args = ap.parse_args()
    run_lines = [(k, l) for k, l in RUN_LINES if day_of(l) <= args.up_to]
    status = [(k, l) for k, l in STATUS if day_of(k) <= args.up_to]
    log_rows = {d: r for d, r in LOG_ROWS.items() if d <= args.up_to}
    added = []
    text = README.read_text(encoding="utf-8")
    lines = text.split("\n")

    for key, line in run_lines:
        if key not in text:
            insert_after_last(lines, "python scripts/", line)
            text = "\n".join(lines)
            added.append(f"README run line: {key}")
    for key, line in status:
        if not any(l.startswith(f"- {key}:") for l in lines):
            insert_after_last(lines, "- Day ", line, skip_indented=True)
            added.append(f"README status: {key}")
    text = "\n".join(lines)
    if "Open-Meteo.com" not in text:
        if "Map data (c) OpenStreetMap contributors (ODbL)." in text:
            text = text.replace("Map data (c) OpenStreetMap contributors (ODbL).", ATTRIBUTION)
        else:
            text = text.rstrip("\n") + "\n\n" + ATTRIBUTION + "\n"
        added.append("README attribution")
    if args.up_to >= 25 and not all(n in text.lower() for n in NEEDLES):      # Day 25 attribution rule: all four credits in the README
        text = text.rstrip("\n") + "\n\n" + CREDIT + "\n"
        added.append("README: full data credit line")
    README.write_text(text, encoding="utf-8")

    dd = Path("docs/data_dictionary.md")
    if dd.exists() and "hub_feature_table" not in dd.read_text(encoding="utf-8"):
        with open(dd, "a", encoding="utf-8") as f:
            f.write("\n### Day 10 tables\n"
                    "See [day10_retail_vs_mobility.md](day10_retail_vs_mobility.md) for `hub_feature_table_YYYY-MM.csv` "
                    "(retail + mobility features per hub) and `retail_mobility_correlations_YYYY-MM.csv`.\n")
        added.append("data_dictionary: Day 10 pointer")
    if dd.exists() and "hub_rhythm_stats" not in dd.read_text(encoding="utf-8"):
        with open(dd, "a", encoding="utf-8") as f:
            f.write("\n### Day 9 tables\n"
                    "See [day9_hub_rhythm_eda.md](day9_hub_rhythm_eda.md) for `hub_rhythm_stats_YYYY-MM.csv` "
                    "(peaks, dayparts, weekend ratio, rhythm label) and `hub_hourly_rhythm_YYYY-MM.csv`.\n")
        added.append("data_dictionary: Day 9 pointer")
    if dd.exists() and "zone_hub_map.csv" not in dd.read_text(encoding="utf-8"):
        with open(dd, "a", encoding="utf-8") as f:
            f.write("\n### Day 8 tables\n"
                    "See [day8_zone_hub_mapping.md](day8_zone_hub_mapping.md) for `data/reference/zone_hub_map.csv` "
                    "(zone -> hub), `hub_mode_summary_YYYY-MM.csv` and the `taxi_pickups` column of the hub panel.\n")
        added.append("data_dictionary: Day 8 pointer")

    if dd.exists() and "day11_multi_month" not in dd.read_text(encoding="utf-8"):
        with open(dd, "a", encoding="utf-8") as f:
            f.write("\n### Day 11 tables\n"
                    "See [day11_multi_month.md](day11_multi_month.md) for `monthly_overview.csv`, `rhythm_label_stability.csv`, "
                    "`hub_rank_stability.csv`, `correlation_consistency.csv`, `weather_effect_by_month.csv` and `pipeline_run_log.csv`. "
                    "The weather columns also gain `weather_filled` (True if the hour was interpolated, e.g. a daylight-saving gap).\n")
        added.append("data_dictionary: Day 11 pointer")

    text = README.read_text(encoding="utf-8")
    docs = sorted(p.name for p in Path("docs").glob("*.md"))
    missing = [d for d in docs if d not in text]
    if missing:
        if "## Documentation index" not in text:
            text = text.rstrip("\n") + "\n\n## Documentation index\n"
            added.append("README: documentation index heading")
        text = text.rstrip("\n") + "\n" + "\n".join(f"- [docs/{d}](docs/{d})" for d in missing) + "\n"
        added += [f"README doc link: {d}" for d in missing]
        README.write_text(text, encoding="utf-8")

    gi = Path(".gitignore")
    if gi.exists():
        have = {l.strip() for l in gi.read_text(encoding="utf-8").splitlines()}
        need = [r for r in ("*.zip", "/*.pdf") if r not in have]
        if need:
            with open(gi, "a", encoding="utf-8") as f:
                f.write("\n# Archives and assignment PDFs must not be committed\n" + "\n".join(need) + "\n")
            added += [f".gitignore rule: {r}" for r in need]

    log = LOG.read_text(encoding="utf-8").rstrip("\n").split("\n")
    for day, row in sorted(log_rows.items()):
        if not any(l.startswith(f"| {day} |") for l in log):
            log.append(row.replace("__TODAY__", date.today().isoformat()))
            added.append(f"progress_log: Day {day}")
    LOG.write_text("\n".join(log) + "\n", encoding="utf-8")

    print("Added:" if added else "Nothing to add, everything is already there.")
    for a in added:
        print("  +", a)


if __name__ == "__main__":
    main()
