# Project Handover

## What this project is
GeoPulse relates hourly taxi and Citi Bike demand around ten Manhattan retail hubs to the retail mix in their catchments and to the weather. Everything is descriptive and exploratory.

## Where to start
| Question | File |
|---|---|
| What was built, day by day? | `CHANGELOG.md`, `docs/progress_log.md` |
| How do the pieces fit? | `docs/architecture.md` |
| How do I reproduce it? | `docs/day15_reproducibility.md`, `Makefile` |
| What do the tables contain? | `docs/data_dictionary.md`, `docs/table_catalog.md` |
| What are the results? | `reports/final_findings_draft.md`, `reports/final_report.md`, `reports/dashboard.html` |
| What does each week contain? | `docs/week1_summary.md`, `week2_summary.md`, `week3_report.md`, `week4_report.md` |
| Is the project complete? | `docs/completion_checklist.md` |

## Running it again
```bash
pip install -r requirements.txt && pip install -e .
make test
python scripts/ingest_osm.py && python scripts/map_zones_to_hubs.py
make months MONTHS="2024-01 2024-02 2024-03"
make compare dashboard findings manifest
make release-check
```

## Known limits
Few months, ten hubs, winter and early spring only; yellow taxis and docked bikes only; thresholds for rhythm labels are hand-chosen (see Day 26); licence links must be re-checked before publication.

## Ideas for next steps
More months including summer; a spatial test of the 500 m radius; a holiday calendar in the forecasts; hub-level rain by time of day with more data.
