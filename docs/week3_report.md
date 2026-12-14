# Week 3 Report: Reproducibility, Experiments and Presentation

**Project:** GeoPulse - Hyper-Local Retail Mobility Analytics (Manhattan, NYC)  
**Period:** Day 15 - Day 21

## Summary

Week 3 turned the analysis code into something that can be checked, presented and challenged. The repository gained a hygiene check and a reproducibility guide (Day 15), a generated findings draft and table catalog (Day 16), two experiments that tested earlier assumptions (Day 17), and flat exports plus a build guide for a Looker Studio dashboard used for the mid-term review (Day 18). The remaining days asked how fragile the results are: a leave-one-hub-out and bootstrap check of the retail-mobility correlations (Day 19) and a detector for holidays, snow days and other unusual days (Day 20). Day 21 added a generator for these weekly reports.

## Work completed

| Day | Deliverable | Main files |
|---|---|---|
| 15 | Repository hygiene check, Makefile, reproducibility guide | hygiene.py, check_repo.py, Makefile |
| 16 | Findings draft and table catalog generated from the result tables | findings.py, catalog.py, build_findings.py |
| 17 | Experiments: hub clusters vs rule labels (adjusted Rand index); rain by daypart and forecast ablation | experiments.py, run_experiments.py |
| 18 | Tidy CSV exports and page-by-page guide for a Looker Studio dashboard | looker.py, export_for_looker.py |
| 19 | Robustness of correlations: leave-one-hub-out and bootstrap intervals | robustness.py, run_robustness.py |
| 20 | Unusual days: US holidays by rule, robust deviation from the weekday median, explanations | events.py, detect_events.py |
| 21 | Weekly report generator and this report | weekly.py, build_weekly_report.py |

## Problems found and fixed

- The first hygiene run on the working copy found 15 real problems (docs not linked from the README, missing ignore rules for zip and PDF files, a script without usage text); all were fixed by Day 15.
- Day 13 follow-up: a residual-based weather model understated a planted rain effect (-21 instead of -30) because the hour-of-week average already contained past rain; the weather terms are now fitted together with the weekly levels.
- Day 19: a correlation table with fewer than six hubs has undefined intervals; the report now says so instead of labelling it 'not robust'.
- Day 20: the first unusual-day detector scaled each weekday by the spread of only three comparison days, which made ordinary noise look extreme and gave many false flags in a test; it now uses the pooled relative deviation of all days and requires at least a 10% change.

## Results (read from the result tables)

- Robustness (Day 19): not available (run scripts/run_robustness.py).
- Unusual days (Day 20): not available (run scripts/detect_events.py).
- Experiments (Day 17): not available (run scripts/run_experiments.py).
- Forecast (Day 13): not available (run scripts/forecast_baseline.py).
- Looker Studio exports (Day 18): not available (run scripts/export_for_looker.py).

_No result tables were found when this report was generated. Run the pipeline and regenerate: `python scripts/build_weekly_report.py --week 3`._

## Challenges and limitations

- Few months and ten hubs make every statistic wide; Day 19 quantifies this instead of hiding it.
- Experiments (Day 17) are suggestive only and must be repeated on more months before they are quoted as findings.
- Geometry and parquet code could only be tested on the author's machine; the development sandbox had no network or geospatial packages.

## Next steps

- Hub scorecards that combine the separate analyses.
- A manifest of generated outputs and stronger repository checks.
- Data licences and attribution, sensitivity of the rhythm thresholds, architecture documentation.

---
Data: NYC TLC Trip Record Data; Citi Bike system data; (c) OpenStreetMap contributors (ODbL); weather data by Open-Meteo.com (CC BY 4.0).
