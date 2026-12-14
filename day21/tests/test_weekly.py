import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
from test_keynumbers import make                      # synthetic tables (hand-made, NOT real data)
from test_multimonth import MONTHS

from geopulse import weekly


def test_every_week_has_complete_content():
    for wk, w in weekly.WEEKS.items():
        assert w["title"].startswith(f"Week {wk}") and len(w["work"]) >= 7 and w["issues"] and w["challenges"] and w["next"]
        days = [int(d) for d, *_ in w["work"]]
        assert days == sorted(days) and len(set(days)) == len(days)
    assert [d for d, *_ in weekly.WEEKS[3]["work"]][0] == "15" and [d for d, *_ in weekly.WEEKS[4]["work"]][-1] == "30"


def test_render_without_tables_says_not_available(tmp_path):
    md = weekly.render_week(3, tmp_path / "none", [], tmp_path)
    assert md.startswith("# Week 3 Report") and "not available" in md and "No result tables were found" in md
    assert "| 20 | Unusual days" in md and "ODbL" in md


def test_render_with_tables_reads_numbers(tmp_path):
    make(tmp_path)
    for ym in MONTHS:
        pd.DataFrame({"retail_feature": ["a", "b"], "mobility_feature": "m", "robust": [True, False]}).to_csv(tmp_path / f"robustness_{ym}.csv", index=False)
        pd.DataFrame({"metric": ["taxi_pickups"], "date": ["2024-01-02"], "flag": [True], "explained": [False]}).to_csv(tmp_path / f"unusual_days_{ym}.csv", index=False)
    md = weekly.render_week(3, tmp_path, MONTHS, tmp_path)
    assert "3 of 6 correlations robust across 3 month(s)" in md                
    assert "3 flagged day(s) in 3 month(s); 3 unexplained" in md
    assert "No result tables were found" not in md and "forecast" in md.lower()


def test_week4_results_and_manifest(tmp_path):
    make(tmp_path)
    (tmp_path / "reports").mkdir()
    pd.DataFrame({"path": ["a", "b"], "bytes": [1, 2], "sha256": ["x", "y"], "rows": [1, 1]}).to_csv(tmp_path / "reports/manifest.csv", index=False)
    for ym in MONTHS:
        pd.DataFrame({"metric": "t", "hub_name": ["A", "B"], "label": "c", "flips": [0, 2], "tests": 20, "stable": [True, False]}).to_csv(tmp_path / f"label_stability_{ym}.csv", index=False)
    md = weekly.render_week(4, tmp_path, MONTHS, tmp_path)
    assert "Manifest (Day 23): 2 tracked output file(s)" in md and "3 of 6 hub-metric labels unchanged" in md
    assert "Data quality: 11 pass, 3 warn, 1 fail checks over 3 month(s)" in md
