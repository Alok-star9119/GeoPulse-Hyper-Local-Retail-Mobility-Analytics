# Day 22: Hub Scorecards

## Why
Days 9-19 produced separate tables. A scorecard puts the main facts about each hub on one line so a reader
can compare hubs without opening six files.

## Contents (per hub)
Type and dominant retail category, diversity, taxi and bike volume rank, rhythm label and weekday peak hour,
the effect of rain on its own trips (only with at least 20 wet hours at that hub) and its forecast error.
A missing piece is `n/a`; a hub without a station or zone is `no data`, never zero.

## How to run
```bash
python scripts/build_scorecards.py --year 2024 --month 1
```
Outputs: `reports/tables/hub_scorecards_YYYY-MM.csv`, `reports/day22_hub_scorecards_YYYY-MM.md`.

## Findings
_Fill in: two hubs that differ most, and one thing a scorecard cannot tell you._

## Limitations
- Descriptive; the sentences only restate the numbers on the card.
- Rain effect per hub is noisy when wet hours are few.
