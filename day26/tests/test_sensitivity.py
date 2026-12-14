import numpy as np
import pandas as pd

from geopulse import eda
from geopulse import sensitivity as sn


def stats():
    rows = [
        # clearly commuter, clearly leisure, borderline commuter (rush just above 0.30), no data
        dict(metric="taxi_pickups", hub_name="Clear commuter", rush_share=0.45, evening_share=0.05, midday_share=0.10, weekend_ratio=0.6),
        dict(metric="taxi_pickups", hub_name="Clear leisure", rush_share=0.15, evening_share=0.35, midday_share=0.10, weekend_ratio=1.4),
        dict(metric="taxi_pickups", hub_name="Borderline", rush_share=0.31, evening_share=0.05, midday_share=0.10, weekend_ratio=0.7),
        dict(metric="bike_starts", hub_name="Empty", rush_share=np.nan, evening_share=np.nan, midday_share=np.nan, weekend_ratio=np.nan),
    ]
    s = pd.DataFrame(rows)
    s["rhythm"] = ["no data" if pd.isna(r) else eda.classify_rhythm(r, e, m, w) for r, e, m, w in
                   zip(s.rush_share, s.evening_share, s.midday_share, s.weekend_ratio)]
    return s


def test_default_thresholds_unchanged_behaviour():
    assert eda.classify_rhythm(0.35, 0.1, 0.1, 0.5) == "commuter"
    assert eda.classify_rhythm(0.35, 0.1, 0.1, 0.5, {"rush": 0.4}) == "all-day mixed"
    assert eda.classify_rhythm(np.nan, 0.1, 0.1, 0.5) == "no data"
    assert eda.default_thresholds()["rush"] == eda.COMMUTER_RUSH_SHARE


def test_borderline_hub_flips_and_clear_hubs_do_not():
    s = stats()
    ch = sn.sensitivity(s)
    st = sn.stability(s, ch).set_index("hub_name")
    assert not st.loc["Borderline", "stable"] and st.loc["Borderline", "flips"] >= 1
    assert st.loc["Clear commuter", "stable"] and st.loc["Clear leisure", "stable"]
    assert "Empty" not in st.index                                           # no-data hubs are not tested
    assert set(ch[ch.hub_name == "Borderline"]["threshold"]) == {"rush"}      # only the rush threshold can flip it
    assert (ch[ch.hub_name == "Borderline"]["scale"] > 1).all()               # raising the threshold removes the label


def test_render():
    s = stats()
    ch = sn.sensitivity(s)
    md = sn.render("2024-01", sn.stability(s, ch), ch)
    assert md.startswith("# Day 26") and "2 of 3 hub-metric labels never changed in 20 perturbations" in md
    assert "Borderline (taxi_pickups): commuter -> all-day mixed" in md
    assert "No hubs with data" in sn.render("2024-01", sn.stability(s.iloc[0:0], sn.sensitivity(s.iloc[0:0])), pd.DataFrame())
