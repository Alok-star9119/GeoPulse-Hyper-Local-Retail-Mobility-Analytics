# Day 18: Looker Studio Dashboard

## Why
The offline HTML dashboard (Day 12) is static. Looker Studio gives filters, maps and sharing by link, which
suits a mentor review. Day 18 prepares the data so the dashboard is built from the same numbers as the reports.

## Step 1 - export the data
```bash
python scripts/export_for_looker.py        # or: make looker
```
Writes `dashboards/looker/*.csv` (one tidy table per subject, `month` column instead of one file per month):

| File | One row per | Use |
|---|---|---|
| `monthly_overview.csv` | month | KPI cards, month comparison |
| `city_hourly.csv` | hour of the month | daily rhythm, weather, time series |
| `hub_summary.csv` | month x metric x hub | map, hub ranking, rhythm labels |
| `hub_hourly_rhythm.csv` | month x metric x hub x day type x hour | rhythm lines per hub |
| `weather_effect.csv` | month x flag x metric | rain / cold effect |
| `forecast_metrics.csv` | month x target x model | forecast accuracy |
| `correlations.csv` | month x retail feature x mobility feature | retail mix vs mobility |
| `hub_reference.csv` | hub | coordinates and type |

A hub without data has `has_data` = 0 and an **empty** total (not zero demand). Flags are 1/0.

## Step 2 - load into Looker Studio
1. Go to lookerstudio.google.com, **Create > Report**, choose **File Upload**, upload a CSV (repeat **Add data** for each file). Or import each CSV into one Google Sheet (a tab per file) and use the **Google Sheets** connector.
2. Check field types in each data source: `hour`, `weekday_peak_hour` = Number; `date` = Date (YYYY-MM-DD); `datetime` = Date Hour or Date Hour Minute (YYYY-MM-DD HH:MM:SS); `latlon` = **Geo > Latitude, Longitude**; `has_data`, `is_wet`, `is_cold` = Number.
3. File Upload sources do not refresh by themselves; upload again after new months are processed. A Google Sheet source refreshes when the sheet changes.

## Step 3 - pages and charts
**Page 1 - Overview** (source: `monthly_overview`, `city_hourly`)
- Scorecards: SUM `taxi_total`, SUM `bike_total`, COUNT_DISTINCT `month`.
- Bar chart: dimension `month`, metrics `taxi_per_day`, `bike_per_day`.
- Line chart (`city_hourly`): dimension `hour`, metric AVG `taxi_pickups`, breakdown `day_type`.
- Filter control: `month`.

**Page 2 - Hubs** (source: `hub_summary`)
- Google Maps bubble map: location `latlon`, bubble size SUM `total`, colour `rhythm`; page filter `metric` = taxi_pickups, with a drop-down control for `metric`.
- Bar chart: dimension `hub_name`, metric SUM `total`, sort descending.
- Table: `hub_name`, `hub_type`, `rhythm`, `weekday_peak_hour`, `weekend_ratio`, `has_data`. Conditional format `has_data = 0` grey ("no data").

**Page 3 - Daily rhythm** (source: `hub_hourly_rhythm`)
- Line chart: dimension `hour`, metric AVG `share`, breakdown `hub_name`; controls for `metric`, `day_type`, `hub_name`.
- Explain: commuter hubs peak around the morning/evening rush, leisure hubs in the evening.

**Page 4 - Weather** (source: `weather_effect`, `city_hourly`)
- Bar chart: dimension `flag`, breakdown `metric`, metric AVG `change_pct`.
- Time series (`city_hourly`): dimension `date`, metrics SUM `taxi_pickups` and AVG `temp_c`, optional second axis.
- Scorecard: SUM `is_wet` ("wet hours").

**Page 5 - Retail mix and forecasts** (source: `correlations`, `forecast_metrics`)
- Calculated field in `correlations`: `ABS(rho)`; table sorted by it, columns `retail_feature`, `mobility_feature`, `rho`, `p_value`, `n_hubs`.
- Bar chart (`forecast_metrics`): dimension `model`, metric AVG `wape_pct`, breakdown `target`.
- Text box: "Associations, not causes; about ten hubs."

Use one theme colour per series and keep titles as findings, e.g. "Rain lowers bike use more than taxi use" only after you checked the number.

## Attribution (required)
Add a text box at the bottom of every page with the credit line from `python scripts/check_attribution.py`
(sources: NYC TLC, Citi Bike, OpenStreetMap contributors under ODbL, Open-Meteo under CC BY 4.0).
Details and links: `docs/data_licenses.md`.

## Mid-review talking points (about 5 minutes)
1. Question: how do retail surroundings and weather shape local mobility in Manhattan?
2. Data and method: four public sources, 10 hubs, hourly panel, 19 quality checks, tests.
3. Page 2: where demand is and which hubs behave like commuter or leisure hubs.
4. Page 4: weather effect (state the real number from the dashboard).
5. Page 5: what repeats across months, how predictable demand is, limits (few months, ten hubs, descriptive only).
6. Next steps: more months, interaction effects, final report.

## Limitations
- The dashboard shows only what has been processed; with one month, cross-month charts have a single bar.
- Looker Studio cannot show a result that the pipeline has not computed; do not add numbers by hand.
- Uploaded CSVs are copies. Share the report only with people who may see the data (all sources are public).
