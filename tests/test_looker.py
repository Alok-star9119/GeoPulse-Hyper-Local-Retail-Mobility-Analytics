import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from test_keynumbers import make                      # synthetic tables (hand-made, NOT real data)
from test_dashboard import add_rhythm
from test_multimonth import MONTHS

from geopulse import looker

HUBS = [{"hub_id": f"H{i:02d}", "name": f"Hub H{i:02d}", "type": "x", "lat": 40.7 + i / 100, "lon": -73.9} for i in range(1, 11)]


def prepared(tmp_path):
    make(tmp_path)
    for ym in MONTHS:
        add_rhythm(tmp_path, ym)
    return tmp_path


def test_hub_reference_and_summary(tmp_path):
    ex = looker.build_all(prepared(tmp_path), MONTHS, HUBS)
    ref = ex["hub_reference"]
    assert ref.loc[0, "latlon"] == "40.71,-73.9" and list(ref.columns) == looker.HUB_COLS
    s = ex["hub_summary"]
    assert len(s) == 60 and s["lat"].notna().all()
    nd = s[(s.metric == "bike_starts") & (s.hub_id.isin(["H01", "H02"]))]
    assert (nd["has_data"] == 0).all() and nd["total"].isna().all() and nd["weekend_ratio"].isna().all()   # no data, not zero
    ok = s[(s.metric == "taxi_pickups")]
    assert (ok["has_data"] == 1).all() and ok["total"].notna().all()


def test_city_hourly_is_typed_for_bi(tmp_path):
    c = looker.build_all(prepared(tmp_path), MONTHS, HUBS)["city_hourly"]
    assert len(c) == (31 + 29 + 31) * 24
    assert c["datetime"].iloc[0] == "2024-01-01 00:00:00" and c["date"].iloc[0] == "2024-01-01"
    assert set(c["day_type"]) == {"weekday", "weekend"} and c.loc[c.date == "2024-01-06", "day_type"].iloc[0] == "weekend"
    assert c["hour"].between(0, 23).all() and set(c["month"]) == set(MONTHS)


def test_other_exports_have_month_column(tmp_path):
    ex = looker.build_all(prepared(tmp_path), MONTHS, HUBS)
    for name in ("weather_effect", "forecast_metrics", "correlations", "monthly_overview", "hub_hourly_rhythm"):
        assert "month" in ex[name].columns and set(ex[name]["month"]) == set(MONTHS), name
    assert "hub_type" in ex["hub_hourly_rhythm"].columns


def test_missing_inputs_are_skipped_not_faked(tmp_path):
    ex = looker.build_all(tmp_path, MONTHS, HUBS)
    assert list(ex) == ["hub_reference"]


def test_write_all_roundtrip(tmp_path):
    (tmp_path / "t").mkdir()
    ex = looker.build_all(prepared(tmp_path / "t"), MONTHS, HUBS)
    paths = looker.write_all(ex, tmp_path / "out")
    back = pd.read_csv(tmp_path / "out" / "hub_summary.csv")
    assert len(paths) == len(ex) and len(back) == len(ex["hub_summary"]) and "latlon" in back.columns
    assert back["total"].isna().sum() == (ex["hub_summary"]["total"].isna()).sum()               # empty cells stay empty
