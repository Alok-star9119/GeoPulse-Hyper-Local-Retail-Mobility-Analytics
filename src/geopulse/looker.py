"""Day 18: flat, typed CSV exports for BI tools (Looker Studio, Power BI, Tableau, Google Sheets).

BI tools want one tidy table per subject: one row per observation, a `month` column instead of one file
per month, real dates, 1/0 flags, and a "lat,lon" text column for maps. Everything is read from the
committed result tables, so the dashboard shows the same numbers as the reports.
A hub with no data keeps its row with `has_data` = 0 and an empty total (never zero demand).
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from geopulse import multimonth as mm

HUB_COLS = ["hub_id", "hub_name", "hub_type", "lat", "lon", "latlon"]


def hub_reference(hubs: list[dict]) -> pd.DataFrame:
    h = pd.DataFrame(hubs).rename(columns={"name": "hub_name", "type": "hub_type"})
    h["latlon"] = h["lat"].astype(str) + "," + h["lon"].astype(str)
    return h[HUB_COLS]


def hub_summary(stats: pd.DataFrame, ref: pd.DataFrame) -> pd.DataFrame:
    keep = ["month", "metric", "hub_id", "total", "rhythm", "weekday_peak_hour", "weekend_ratio"]
    s = stats[[c for c in keep if c in stats.columns]].copy()
    out = s.merge(ref, on="hub_id", how="left")
    out["has_data"] = (out["total"].fillna(0) > 0).astype(int)
    for c in ("total", "weekday_peak_hour", "weekend_ratio"):
        if c in out.columns:
            out.loc[out["has_data"] == 0, c] = pd.NA                      # no data is not zero demand
    cols = ["month", "metric", "hub_id", "hub_name", "hub_type", "lat", "lon", "latlon", "has_data", "total", "rhythm",
            "weekday_peak_hour", "weekend_ratio"]
    return out[[c for c in cols if c in out.columns]]


def hub_hourly(rhythm: pd.DataFrame, ref: pd.DataFrame) -> pd.DataFrame:
    r = rhythm.merge(ref[["hub_id", "hub_type"]], on="hub_id", how="left")
    cols = ["month", "metric", "hub_id", "hub_name", "hub_type", "day_type", "hour", "avg", "share"]
    return r[[c for c in cols if c in r.columns]]


def city_hourly(tables: Path, months: list[str]) -> pd.DataFrame:
    frames = []
    for ym in months:
        f = Path(tables) / f"city_hourly_panel_{ym}.csv"
        if f.exists():
            c = pd.read_csv(f, parse_dates=["datetime"])
            c["month"] = ym
            frames.append(c)
    if not frames:
        return pd.DataFrame()
    c = pd.concat(frames, ignore_index=True)
    c["date"] = c["datetime"].dt.strftime("%Y-%m-%d")
    c["hour"] = c["datetime"].dt.hour
    c["day_type"] = c["datetime"].dt.dayofweek.map(lambda d: "weekend" if d >= 5 else "weekday")
    c["weekday"] = c["datetime"].dt.day_name()
    c["datetime"] = c["datetime"].dt.strftime("%Y-%m-%d %H:%M:%S")
    for flag in ("is_wet", "is_snow", "is_cold", "weather_filled"):
        if flag in c.columns:
            c[flag] = c[flag].fillna(False).astype(bool).astype(int)
    cols = ["datetime", "date", "month", "hour", "weekday", "day_type", "taxi_pickups", "bike_starts_hubs",
            "temp_c", "precip_mm", "is_wet", "is_snow", "is_cold", "weather_filled"]
    return c[[x for x in cols if x in c.columns]]


def build_all(tables: Path, months: list[str], hubs: list[dict]) -> dict[str, pd.DataFrame]:
    """Name -> DataFrame for every export that has input data (missing inputs are skipped, not faked)."""
    ref = hub_reference(hubs)
    out: dict[str, pd.DataFrame] = {"hub_reference": ref}
    stats, _ = mm.stack(tables, "hub_rhythm_stats_{ym}.csv", months)
    if len(stats):
        out["hub_summary"] = hub_summary(stats, ref)
    rhythm, _ = mm.stack(tables, "hub_hourly_rhythm_{ym}.csv", months)
    if len(rhythm):
        out["hub_hourly_rhythm"] = hub_hourly(rhythm, ref)
    city = city_hourly(tables, months)
    if len(city):
        out["city_hourly"] = city
    ov = mm.monthly_overview(tables, months)
    if len(ov):
        out["monthly_overview"] = ov
    for name, template, cols in (
        ("weather_effect", "weather_effect_{ym}.csv", ["month", "flag", "metric", "flagged_hours", "other_hours", "change_pct"]),
        ("forecast_metrics", "forecast_metrics_{ym}.csv", ["month", "target", "model", "n", "mae", "wape_pct", "bias_pct", "train_days", "test_days"]),
        ("correlations", "retail_mobility_correlations_{ym}.csv", ["month", "retail_feature", "mobility_feature", "n_hubs", "rho", "p_value"]),
    ):
        d, _ = mm.stack(tables, template, months)
        if len(d):
            out[name] = d[[c for c in cols if c in d.columns]]
    return out


def write_all(exports: dict[str, pd.DataFrame], out_dir: Path) -> list[Path]:
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, df in exports.items():
        p = out_dir / f"{name}.csv"
        df.to_csv(p, index=False, encoding="utf-8")                      # plain UTF-8, header row, no index: what BI tools expect
        paths.append(p)
    return paths
