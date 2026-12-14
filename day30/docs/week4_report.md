# Week 4 Report: Consolidation, Verification and Completion

**Project:** GeoPulse - Hyper-Local Retail Mobility Analytics (Manhattan, NYC)  
**Period:** Day 22 - Day 30

## Summary

Week 4 consolidated the project and checked its claims. Hub scorecards (Day 22) bring rhythm, volume, retail mix, rain sensitivity and forecast accuracy onto one line per hub. A manifest with checksums of every generated output (Day 23) and deeper repository checks (Day 24) make a run verifiable; a licence and attribution check (Day 25) makes sure the open-data credits appear where results are shown. A threshold sensitivity test (Day 26) asks how much the rhythm labels depend on hand-chosen cut-offs, and a generated architecture document (Day 27) keeps the data-flow diagram in step with the code. The last three days added a final report generator (Day 28), release preparation with a changelog and version 1.0.0 (Day 29), and a completion check against the internship objectives (Day 30).

## Work completed

| Day | Deliverable | Main files |
|---|---|---|
| 22 | Hub scorecards from the earlier analyses | scorecard.py, build_scorecards.py |
| 23 | Manifest (size, SHA-256, rows) of generated outputs, with verification | manifest.py, build_manifest.py |
| 24 | Repository checks: scripts named in Makefile/README exist; every script answers --help | hygiene.py (extended), check_repo.py --deep |
| 25 | Data licences and attribution check; generated licence table | attribution.py, check_attribution.py |
| 26 | Sensitivity of rhythm labels to the thresholds (+-10%, +-20%) | sensitivity.py, run_sensitivity.py, eda.py (thresholds argument) |
| 27 | Architecture and data-flow document generated from the code | architecture.py, build_architecture.py |
| 28 | Final report generator | final_report.py, build_final_report.py |
| 29 | Release preparation: changelog from the progress log, version 1.0.0, release check | release.py, build_changelog.py, Makefile |
| 30 | Completion check against the internship objectives; handover notes | completion.py, check_completion.py, docs/handover.md |

## Problems found and fixed

- The Day 26 test needed a thresholds argument on the Day 9 classifier; the default behaviour was checked to be unchanged.
- Day 24: references to scripts in the Makefile and README are now tested, so a renamed or mistyped script is caught before a commit.
- Tests in this week found no defects in the new analysis logic beyond the items above; this is reported as it happened, not as proof of correctness.

## Results (read from the result tables)

- Hub scorecards (Day 22): not available (run scripts/build_scorecards.py).
- Label sensitivity (Day 26): not available (run scripts/run_sensitivity.py).
- Manifest (Day 23): not available (run scripts/build_manifest.py).
- Data quality: not available (run scripts/quality_review.py).

_No result tables were found when this report was generated. Run the pipeline and regenerate: `python scripts/build_weekly_report.py --week 4`._

## Challenges and limitations

- Scorecard rain effects need enough wet hours per hub; hubs below 20 wet hours are shown as n/a.
- The licence links and wording were written from the provider terms known at the time and must be re-checked before publication.
- All conclusions remain descriptive: few months, ten hubs, winter and early spring only.

## Next steps

- Run the pipeline on more months, including summer, and compare.
- Interaction effects (rain by time of day) with more data.
- Hub-level forecasts with a holiday calendar; a spatial sensitivity test of the 500 m catchment radius.

---
Data: NYC TLC Trip Record Data; Citi Bike system data; (c) OpenStreetMap contributors (ODbL); weather data by Open-Meteo.com (CC BY 4.0).
