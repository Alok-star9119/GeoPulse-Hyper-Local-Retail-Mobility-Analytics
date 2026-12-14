# Day 20: Unusual Days

## Why
Holidays, snowstorms and events distort weekly patterns and can drive a weather or rhythm result. Before
interpreting a month, know which days were unusual and why.

## Method
- Expected total = median of the other days with the same weekday in the month.
- Relative deviation = actual / expected - 1. Its spread is estimated robustly (median absolute deviation) over **all** days; using only the 3-4 days of one weekday gave unstable spreads and false alarms in testing.
- Flag a day when its robust z-score is at least 3 **and** it differs from normal by at least 10%.
- Explain flagged days with a US federal holiday (computed by rule, including observed dates), snow hours, or many wet hours; otherwise `unexplained`.

## How to run
```bash
python scripts/detect_events.py --year 2024 --month 1
```
Outputs: `reports/tables/unusual_days_YYYY-MM.csv`, `reports/day20_unusual_days_YYYY-MM.md`.

## Findings
_Fill in after running: which days were flagged, which are explained, and whether any flagged day affects the weather or rhythm results._

## Limitations
- Local events (parades, marathons, concerts) are not in the calendar; they appear as unexplained.
- A month has only four or five of each weekday, so the expected value is rough.
