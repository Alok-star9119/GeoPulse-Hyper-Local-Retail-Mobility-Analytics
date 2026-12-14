# GeoPulse: Hyper-Local Retail Mobility Analytics - Final Report

Manhattan, New York City. Internship project, 30-day plan.

## Abstract

This project builds a reproducible pipeline that relates hourly taxi and bike-share demand around ten Manhattan retail hubs to the retail mix in their catchments and to the weather. It covers 0 month(s) (none processed yet) and 0 automated data-quality checks. All results are descriptive and exploratory. >> AUTHOR: add two sentences with your most important finding and its caveat, using the numbers in section 4.

## 1. Objectives

Collect, clean, analyse and visualise public mobility, retail and weather data; produce dashboards and reports; document the work and report progress to the mentor every week.

## 2. Data

| Source | Used for |
|---|---|
| NYC TLC Trip Record Data (NYC open data terms of use) | yellow taxi pickups per hour and zone |
| Citi Bike System Data (Citi Bike data licence agreement) | bike trip starts at stations near each hub |
| OpenStreetMap (Open Database Licence (ODbL) 1.0) | retail points of interest around each hub |
| Open-Meteo Historical Weather API (CC BY 4.0) | hourly temperature, precipitation and snow |

## 3. Method

1. Ten retail hubs with 500 m catchments; taxi zones assigned to hubs by polygon distance.
2. Hourly city and hub tables combining taxi, bike, retail points of interest and weather; daylight-saving gaps filled and flagged.
3. Quality review (outliers, coverage, ranges). A hub without a station or zone is 'no data', never zero demand.
4. Descriptive analysis: daily and weekly rhythm, rule-based rhythm labels, weather effect against comparable hours.
5. Spearman rank correlations with permutation p-values between retail mix and mobility; leave-one-hub-out and bootstrap checks.
6. Baseline hourly forecasts evaluated on the last week of each month; experiments on clustering and rain by time of day.
7. Repeat for several months and report only what repeats.

## 4. Results

### 1. Coverage

No processed months found. Run `python scripts/run_months.py` first.

### 2. Hub profiles

No hub rhythm tables found. Run `python scripts/eda_hub_rhythm.py`.

### 3. Retail mix vs mobility

No correlation tables found. Run `python scripts/retail_vs_mobility.py`.

### 4. Weather

No weather-effect tables found.

### 5. Forecast baselines

No forecast tables found. Run `python scripts/forecast_baseline.py`.

### 6. Data quality

No quality tables found. Run `python scripts/quality_review.py`.


## 5. Discussion

>> AUTHOR: explain why the hubs behave as the numbers show (for example commuter versus leisure patterns), what the weather effect means for retail, and which findings you trust most (those that repeat across months and survive the robustness check).

## 6. Limitations

- Few months, winter and early spring only; seasonal effects are not covered.
- About ten hubs: rank correlations are unstable and many pairs are tested, so some will look strong by chance.
- Yellow taxis and docked Citi Bike stations only; other modes and trips are missing.
- Weather effects are linear and descriptive; holidays and events are only flagged, not modelled.
- The rhythm labels use hand-chosen thresholds; the sensitivity test shows which hubs are borderline.

## 7. Recommendations and future work

>> AUTHOR: give two or three practical recommendations that follow from your results, then future work, for example more months including summer, a spatial test of the catchment radius and a holiday calendar for the forecasts.

## 8. Reproducibility

```bash
make test
python scripts/run_months.py --months 2024-01 2024-02 2024-03
python scripts/compare_months.py
python scripts/forecast_baseline.py --year 2024 --month 1
python scripts/build_dashboard.py
python scripts/build_findings.py
python scripts/build_manifest.py
python scripts/check_repo.py
```

Architecture: `docs/architecture.md`. Weekly reports: `docs/week1_summary.md`, `docs/week2_summary.md`, `docs/week3_report.md`, `docs/week4_report.md`.

## 9. Attribution

Data: NYC Taxi & Limousine Commission (TLC) Trip Record Data; Citi Bike system data (Lyft / NYC Bike Share); © OpenStreetMap contributors (ODbL); Weather data by Open-Meteo.com (CC BY 4.0).
