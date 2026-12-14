from datetime import date

import numpy as np
import pandas as pd

from geopulse import events as ev


def test_holiday_rules():
    h = ev.us_holidays(2024)
    assert h[date(2024, 1, 1)] == "New Year's Day" and h[date(2024, 1, 15)].startswith("Martin Luther King")
    assert h[date(2024, 5, 27)] == "Memorial Day" and h[date(2024, 11, 28)] == "Thanksgiving"
    assert h[date(2024, 7, 4)] == "Independence Day" and h[date(2024, 9, 2)] == "Labor Day"
    assert h[date(2024, 2, 19)] == "Presidents' Day" and h[date(2024, 10, 14)] == "Columbus Day"
    assert len(h) == 11
    assert ev.us_holidays(2021)[date(2021, 12, 24)] == "Christmas Day"          # Dec 25 2021 is a Saturday -> observed Friday
    assert ev.us_holidays(2022)[date(2021, 12, 31)] == "New Year's Day"        # Jan 1 2022 is a Saturday, observed on Friday Dec 31


def city(days=28, seed=0, boom=None, snow_day=None, start="2024-01-01"):
    """Hand-made hourly data with a weekly pattern (NOT real)."""
    rng = np.random.default_rng(seed)
    t = pd.date_range(start, periods=days * 24, freq="h")
    base = 100 + 30 * np.sin(2 * np.pi * t.hour / 24) + 40 * (t.dayofweek >= 5)
    y = base + rng.normal(0, 3, len(t))
    df = pd.DataFrame({"datetime": t, "taxi_pickups": y, "is_snow": False, "is_wet": False, "temp_c": 0.0})
    if boom is not None:
        df.loc[df.datetime.dt.date == boom, "taxi_pickups"] *= 0.4
    if snow_day is not None:
        m = df.datetime.dt.date == snow_day
        df.loc[m, "taxi_pickups"] *= 0.3
        df.loc[m & (df.datetime.dt.hour < 6), "is_snow"] = True
    return df


def test_detects_planted_drop_and_explains_it():
    d = ev.detect(city(snow_day=date(2024, 1, 17)), "taxi_pickups")
    f = d[d["flag"]]
    assert list(f["date"]) == ["2024-01-17"] and f.iloc[0]["change_pct"] < -50 and f.iloc[0]["note"].startswith("snow hours")


def test_holiday_is_flagged_and_labelled():
    d = ev.detect(city(boom=date(2024, 1, 15)), "taxi_pickups")
    r = d[d["date"] == "2024-01-15"].iloc[0]
    assert r["flag"] and r["holiday"].startswith("Martin Luther King") and r["explained"]


def test_unexplained_and_quiet_months():
    d = ev.detect(city(boom=date(2024, 1, 10)), "taxi_pickups")
    assert not d[d["flag"]].iloc[0]["explained"] and d[d["flag"]].iloc[0]["note"] == ""
    assert not ev.detect(city(), "taxi_pickups")["flag"].any()                  # normal noise is not flagged


def test_render_report():
    tabs = {"taxi_pickups": ev.detect(city(snow_day=date(2024, 1, 17)), "taxi_pickups")}
    md = ev.render_report("2024-01", tabs)
    assert "1 flagged day(s) of 28; 0 unexplained" in md and "2024-01-17" in md
    assert "0 flagged day(s)" in ev.render_report("2024-01", {"taxi_pickups": ev.detect(city(), "taxi_pickups")})
