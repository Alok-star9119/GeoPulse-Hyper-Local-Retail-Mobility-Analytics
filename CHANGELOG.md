# Changelog

Generated from `docs/progress_log.md` by `scripts/build_changelog.py`. Current version: **1.0.0**.

## Week 4

- **Day 30** (2026-12-14): Added a completion check against the internship objectives, handover notes and the Week 4 report, with tests
- **Day 29** (2026-12-14): Prepared the 1.0.0 release: changelog generated from the progress log, version consistency check and a release-check target, with tests
- **Day 28** (2026-12-14): Added a final report generator: facts from the tables, judgement sections marked for the author, credits checked, with tests
- **Day 27** (2026-12-14): Added a generated architecture and data-flow document (Mermaid diagram, layers, module list) with tests that keep it in step with the code
- **Day 26** (2026-12-14): Tested how sensitive the rhythm labels are to the thresholds (+-10% and +-20%); added an optional thresholds argument to the classifier, with tests
- **Day 25** (2026-12-14): Added a data licence and attribution check, a generated licence table and the credit line for dashboards, with tests
- **Day 24** (2026-12-14): Extended the repository checks: scripts named in the Makefile and README must exist and every script must answer --help, with tests
- **Day 23** (2026-12-14): Added a manifest of generated outputs (size, SHA-256, rows) with a verify mode, with tests
- **Day 22** (2026-12-14): Added hub scorecards combining rhythm, volume, retail mix, rain sensitivity and forecast error, with tests

## Week 3

- **Day 21** (2026-12-14): Added a weekly report generator and the Week 3 report whose results are read from the result tables, with tests
- **Day 20** (2026-12-14): Added detection of unusual days (US holidays by rule, robust deviation from the weekday median, snow and wet-hour explanations) with a report, with tests
- **Day 19** (2026-12-14): Added robustness checks for the retail-mobility correlations (leave-one-hub-out range, bootstrap intervals, most influential hub) with a report, with tests
- **Day 18** (2026-12-07): Added flat, typed CSV exports (hub summary with map coordinates, hourly rhythm, city hourly, weather effect, forecast accuracy, correlations) for a Looker Studio dashboard, with a page-by-page build guide and Makefile target, with tests
- **Day 17** (2026-11-25): Ran two experiments: k-means hub clusters compared with the rule-based rhythm labels (adjusted Rand index, silhouette, seed stability) and rain effect by daypart with a forecast ablation; added a design hook to the weather forecast model, with tests
- **Day 16** (2026-11-24): Added a generated findings draft (coverage, hub profiles, retail-mobility correlations, weather, forecasts, quality, limitations) and a table catalog built from the result tables, plus a Makefile findings target, with tests
- **Day 15** (2026-11-23): Added a repository hygiene check (forbidden/large files, script docstrings, docs index, gitignore rules), Makefile shortcuts and a reproducibility guide; added a documentation index to the README and ignore rules for zip/PDF files, with tests

## Week 2

- **Day 14** (2026-11-23): Added a quality check for interpolated weather hours, a generated key-numbers report (quality, forecast accuracy, cross-month stability) and the Week 2 summary with mentor update draft, with tests
- **Day 13** (2026-11-21): Added baseline hourly demand forecasts (seasonal naive, hour-of-week mean, hour-of-week + weather fitted by backfitting) with a time-ordered holdout, city and hub accuracy tables, figure and report, with tests
- **Day 12** (2026-11-21): Built a self-contained HTML dashboard (inline SVG, works offline) from the report tables: KPIs, month comparison, hub tables, daily rhythm, weather effect and correlation consistency; fixed a crash on empty correlation tables, with tests
- **Day 11** (2026-11-20): Added a multi-month pipeline runner and a cross-month comparison (label, rank, correlation and weather-effect stability), plus DST-safe weather gap filling with a weather_filled flag, with tests
- **Day 10** (2026-11-18): Related retail mix (category shares, density, diversity) to taxi/bike mobility per hub: trips per 100 POIs, cautious rank correlations with permutation p-values, rhythm-group profiles, report, charts and first Jupyter notebook, with tests
- **Day 9** (2026-11-18): EDA of daily and weekly hub rhythm: hourly profiles, weekly heatmaps, peak/daypart statistics, rule-based rhythm labels, profile similarity and busiest/quietest days, with tests
- **Day 8** (2026-11-15): Mapped taxi zones to retail hubs (polygon distances, one hub per zone), added taxi pickups to the hub panel, hub taxi-vs-bike summary and a new quality check, with tests

## Week 1

- **Day 7** (2026-11-15): Added automated data-quality review (18 checks, outlier flagging, report generation), Week 1 summary and mentor update draft, with tests
- **Day 6** (2026-11-14): Added Open-Meteo weather ingestion, combined city-hour and hub-hour datasets (taxi + bike + OSM + weather) and a wet/freezing weather-effect analysis, with tests
- **Day 5** (2026-11-13): Ingested Citi Bike trips (chunked), built station table, hub matching (500 m), hub hourly profiles and bike-vs-taxi comparison, with tests
- **Day 4** (2026-11-12): Ingested retail POIs from OpenStreetMap (Overpass), categorised them, and built hub catchment summary (500 m) with tests
- **Day 3** (2026-11-12): Built TLC ingestion pipeline (download, validate, clean, Manhattan filter, hourly profile) with tests; documented TLC columns and cleaning rules; run on real data pending (outputs go to reports/tables and reports/figures)
- **Day 2** (2026-11-11): Researched candidate datasets (docs/data_sources.md); added machine-readable source catalog and Manhattan study-area file (data/reference/); added sources, geo and download modules with 13 unit tests; added study-area map (reports/figures/study_area_hubs.png)
- **Day 1** (2026-11-10): Initialised repo, folder structure, config, logger, README, project plan
