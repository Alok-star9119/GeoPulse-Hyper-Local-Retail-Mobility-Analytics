"""Day 22: one scorecard per hub, bringing the separate analyses together.

For each hub: what it is (type, dominant retail category, diversity), how busy (taxi and bike volume rank),
when (rhythm label, weekday peak hour), how weather-sensitive (rain effect on its own trips) and how
predictable (forecast WAPE). A missing piece is shown as "n/a" / "no data", never as zero.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from geopulse.panel import weather_effect

MIN_WET_HOURS = 20          # fewer wet hours at a hub than this: the rain effect is too noisy to report


def hub_rain_effect(hub_panel: pd.DataFrame, metric: str, flag: str = "is_wet") -> pd.DataFrame:
    rows = []
    for (hid, name), g in hub_panel.groupby(["hub_id", "hub_name"], sort=False):
        total = g[metric].fillna(0).sum() if metric in g.columns else 0
        n_wet = int(g[flag].fillna(False).astype(bool).sum()) if flag in g.columns else 0
        if total <= 0 or n_wet < MIN_WET_HOURS:
            rows.append({"hub_id": hid, f"{metric}_rain_pct": np.nan, f"{metric}_wet_hours": n_wet})
            continue
        e = weather_effect(g, [metric], flag)
        pct = e["change_pct"].iloc[0] if len(e) else np.nan
        rows.append({"hub_id": hid, f"{metric}_rain_pct": pct, f"{metric}_wet_hours": n_wet})
    return pd.DataFrame(rows)


def rank_desc(s: pd.Series) -> pd.Series:
    return s.where(s > 0).rank(ascending=False, method="min")


def build_scorecards(stats: pd.DataFrame, features: pd.DataFrame | None, hub_panel: pd.DataFrame | None,
                     hub_forecast: pd.DataFrame | None) -> pd.DataFrame:
    base = stats[["hub_id", "hub_name", "hub_type"]].drop_duplicates("hub_id").reset_index(drop=True)
    for metric, pre in (("taxi_pickups", "taxi"), ("bike_starts", "bike")):
        s = stats[stats["metric"] == metric]
        if s.empty:
            continue
        part = s[["hub_id", "total", "rhythm", "weekday_peak_hour"]].rename(
            columns={"total": f"{pre}_total", "rhythm": f"{pre}_rhythm", "weekday_peak_hour": f"{pre}_peak_hour"})
        part[f"{pre}_total"] = part[f"{pre}_total"].where(part[f"{pre}_total"] > 0)
        part[f"{pre}_rank"] = rank_desc(part[f"{pre}_total"].fillna(0))
        base = base.merge(part, on="hub_id", how="left")
    if features is not None and len(features):
        keep = [c for c in ("hub_id", "poi_total", "diversity", "dominant_category") if c in features.columns]
        base = base.merge(features[keep], on="hub_id", how="left")
    if hub_panel is not None and len(hub_panel):
        for m in ("taxi_pickups", "bike_starts"):
            if m in hub_panel.columns:
                base = base.merge(hub_rain_effect(hub_panel, m), on="hub_id", how="left")
    if hub_forecast is not None and len(hub_forecast):
        f = hub_forecast[hub_forecast["status"] == "ok"]
        for t, pre in (("taxi_pickups", "taxi"), ("bike_starts", "bike")):
            part = f[f["target"] == t][["hub_id", "wape_weather"]].rename(columns={"wape_weather": f"{pre}_forecast_wape"})
            if len(part):
                base = base.merge(part, on="hub_id", how="left")
    return base


def describe(row: pd.Series) -> str:
    """One plain-language sentence from the numbers on the card (no interpretation beyond them)."""
    parts = [f"{row['hub_name']} ({row['hub_type']})"]
    if pd.notna(row.get("taxi_rank")):
        parts.append(f"ranks {int(row['taxi_rank'])} for taxi pickups")
    if isinstance(row.get("taxi_rhythm"), str) and row["taxi_rhythm"] != "no data":
        pk = row.get("taxi_peak_hour")
        parts.append(f"has a {row['taxi_rhythm']} taxi rhythm" + (f" peaking at {int(pk)}:00" if pd.notna(pk) else ""))
    if pd.isna(row.get("bike_total")):
        parts.append("has no Citi Bike data")
    elif pd.notna(row.get("bike_rank")):
        parts.append(f"ranks {int(row['bike_rank'])} for bike starts")
    if pd.notna(row.get("bike_starts_rain_pct")):
        parts.append(f"bike starts change {row['bike_starts_rain_pct']:+.0f}% in rainy hours")
    return "; ".join(parts) + "."


def render(ym: str, cards: pd.DataFrame) -> str:
    L = [f"# Day 22: Hub Scorecards ({ym})", "",
         "One line per hub, assembled from the earlier analyses. `n/a` = not enough data, `no data` = no station or zone. Descriptive only.", ""]
    if cards.empty:
        return "\n".join(L + ["No hub statistics found.", ""])
    L += ["## Summary", ""] + [f"- {describe(r)}" for _, r in cards.iterrows()]
    cols = [c for c in ("hub_name", "taxi_rank", "taxi_rhythm", "bike_rank", "bike_rhythm", "diversity", "taxi_pickups_rain_pct",
                        "bike_starts_rain_pct", "taxi_forecast_wape") if c in cards.columns]
    L += ["", "## Table", "", "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for _, r in cards.iterrows():
        L.append("| " + " | ".join("n/a" if pd.isna(r[c]) else (f"{r[c]:.1f}" if isinstance(r[c], float) else str(r[c])) for c in cols) + " |")
    return "\n".join(L + ["", "Rain effect uses hours with rain at that hub only when at least 20 wet hours exist.", ""])
