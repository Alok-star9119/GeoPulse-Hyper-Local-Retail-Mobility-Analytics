# Findings Draft (generated)

Generated from `reports/tables/` by `scripts/build_findings.py`. **Draft**: read it, check the dashboard, then rewrite in your own words and add interpretation. Descriptive and exploratory only.

## 1. Coverage

No processed months found. Run `python scripts/run_months.py` first.

## 2. Hub profiles

No hub rhythm tables found. Run `python scripts/eda_hub_rhythm.py`.

## 3. Retail mix vs mobility

No correlation tables found. Run `python scripts/retail_vs_mobility.py`.

## 4. Weather

No weather-effect tables found.

## 5. Forecast baselines

No forecast tables found. Run `python scripts/forecast_baseline.py`.

## 6. Data quality

No quality tables found. Run `python scripts/quality_review.py`.

## 7. Limitations to state in the report

- Few months, winter and early spring only; no summer or tourist-season data.
- About ten hubs; rank correlations are unstable and many pairs are tested.
- Taxi data covers yellow cabs only; Citi Bike covers docked stations only.
- Weather effects are linear and descriptive; holidays and events are not modelled.
