import numpy as np
import pandas as pd

from geopulse import scorecard as sc


def stats():
    rows = []
    for metric in ("taxi_pickups", "bike_starts"):
        for i in range(4):
            tot = 0 if (metric == "bike_starts" and i == 3) else (4 - i) * 1000
            rows.append({"metric": metric, "hub_id": f"H{i}", "hub_name": f"Hub {i}", "hub_type": "t", "total": tot,
                         "rhythm": "no data" if tot == 0 else "commuter", "weekday_peak_hour": np.nan if tot == 0 else 8})
    return pd.DataFrame(rows)


def hub_panel(rain_effect=-0.5, wet_hours=60):
    rng = np.random.default_rng(0)
    out = []
    for i in range(4):
        t = pd.date_range("2024-01-01", periods=24 * 28, freq="h")
        wet = np.zeros(len(t), bool)
        wet[rng.choice(len(t), wet_hours, replace=False)] = True
        bike = 50 * (1 + rain_effect * wet) if i != 3 else np.zeros(len(t))
        out.append(pd.DataFrame({"hub_id": f"H{i}", "hub_name": f"Hub {i}", "datetime": t, "hour": t.hour,
                                 "day_type": np.where(t.dayofweek >= 5, "weekend", "weekday"), "is_wet": wet,
                                 "taxi_pickups": 100.0, "bike_starts": bike}))
    return pd.concat(out)


def test_scorecard_assembly_and_no_data():
    c = sc.build_scorecards(stats(), None, hub_panel(), None).set_index("hub_id")
    assert c.loc["H0", "taxi_rank"] == 1 and c.loc["H3", "taxi_rank"] == 4
    assert pd.isna(c.loc["H3", "bike_total"]) and pd.isna(c.loc["H3", "bike_rank"]) and c.loc["H3", "bike_rhythm"] == "no data"
    assert c.loc["H0", "bike_starts_rain_pct"] == -50.0                       # planted -50% rain effect recovered
    assert pd.isna(c.loc["H3", "bike_starts_rain_pct"])                       # no bike data: no rain effect


def test_too_few_wet_hours_gives_na():
    c = sc.build_scorecards(stats(), None, hub_panel(wet_hours=10), None).set_index("hub_id")
    assert c["bike_starts_rain_pct"].isna().all() and (c["bike_starts_wet_hours"] == 10).all()


def test_features_and_forecasts_merge():
    feats = pd.DataFrame({"hub_id": ["H0", "H1"], "poi_total": [5, 7], "diversity": [0.5, 0.9], "dominant_category": ["a", "b"]})
    hf = pd.DataFrame({"hub_id": ["H0", "H1", "H2"], "target": "taxi_pickups", "status": ["ok", "ok", "no data"],
                       "wape_weather": [20.0, 25.0, np.nan]})
    c = sc.build_scorecards(stats(), feats, None, hf).set_index("hub_id")
    assert c.loc["H0", "diversity"] == 0.5 and pd.isna(c.loc["H2", "diversity"])
    assert c.loc["H1", "taxi_forecast_wape"] == 25.0 and pd.isna(c.loc["H2", "taxi_forecast_wape"])


def test_describe_and_render():
    c = sc.build_scorecards(stats(), None, hub_panel(), None)
    assert "ranks 1 for taxi pickups" in sc.describe(c.iloc[0]) and "bike starts change -50% in rainy hours" in sc.describe(c.iloc[0])
    assert "has no Citi Bike data" in sc.describe(c.iloc[3])
    md = sc.render("2024-01", c)
    assert md.startswith("# Day 22") and "| Hub 3 |" in md and "n/a" in md
    assert "No hub statistics" in sc.render("2024-01", pd.DataFrame())
