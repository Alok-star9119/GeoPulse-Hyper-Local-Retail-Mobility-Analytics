"""Day 20: unusual days - holidays, storms and other events that distort the weekly pattern.

Daily totals are compared with the median of the same weekday in the same month (robust to a single odd day).
A day is flagged when its robust z-score is beyond +-3 and it differs by at least 10%. Each flagged
day is labelled with a US holiday, a snow/heavy-rain note, or "unexplained". Descriptive only.
"""
from __future__ import annotations

from datetime import date, timedelta

import numpy as np
import pandas as pd

Z_LIMIT = 3.0
HEAVY_RAIN_HOURS = 6
MIN_SCALE = 0.02       # at least 2% spread, so a very regular series does not flag tiny changes
MIN_CHANGE = 0.10      # and a flagged day must differ by at least 10% from normal


def _nth_weekday(year: int, month: int, weekday: int, n: int) -> date:
    d = date(year, month, 1)
    d += timedelta(days=(weekday - d.weekday()) % 7)
    return d + timedelta(weeks=n - 1)


def _last_weekday(year: int, month: int, weekday: int) -> date:
    d = date(year + (month == 12), month % 12 + 1, 1) - timedelta(days=1)
    return d - timedelta(days=(d.weekday() - weekday) % 7)


def _observed(d: date) -> date:
    return d - timedelta(days=1) if d.weekday() == 5 else d + timedelta(days=1) if d.weekday() == 6 else d


def us_holidays(year: int) -> dict[date, str]:
    """US federal holidays (observed dates) computed by rule, no external package."""
    fixed = {"New Year's Day": date(year, 1, 1), "Juneteenth": date(year, 6, 19), "Independence Day": date(year, 7, 4),
             "Veterans Day": date(year, 11, 11), "Christmas Day": date(year, 12, 25)}
    out = {_observed(d): n for n, d in fixed.items()}
    out.update({_nth_weekday(year, 1, 0, 3): "Martin Luther King Jr. Day", _nth_weekday(year, 2, 0, 3): "Presidents' Day",
                _last_weekday(year, 5, 0): "Memorial Day", _nth_weekday(year, 9, 0, 1): "Labor Day",
                _nth_weekday(year, 10, 0, 2): "Columbus Day", _nth_weekday(year, 11, 3, 4): "Thanksgiving"})
    return out


def daily_table(city: pd.DataFrame, metric: str) -> pd.DataFrame:
    c = city.copy()
    c["date"] = pd.to_datetime(c["datetime"]).dt.normalize()
    g = c.groupby("date").agg(total=(metric, "sum"), snow_hours=("is_snow", "sum"), wet_hours=("is_wet", "sum"),
                              temp_mean=("temp_c", "mean")).reset_index()
    g["weekday"] = g["date"].dt.dayofweek
    return g


def detect(city: pd.DataFrame, metric: str, z_limit: float = Z_LIMIT) -> pd.DataFrame:
    """One row per day with expected total, robust z-score, flag and explanation."""
    d = daily_table(city, metric)
    expected = []
    for _, r in d.iterrows():
        same = d[(d["weekday"] == r["weekday"]) & (d["date"] != r["date"])]["total"]
        expected.append(same.median() if len(same) >= 2 else np.nan)
    d["expected"] = expected
    rel = d["total"] / d["expected"] - 1                       # relative deviation from the same weekday's median
    centre = rel.median()
    scale = max(1.4826 * (rel - centre).abs().median(), MIN_SCALE)   # pooled over all days: 3-4 days per weekday is too few for a per-weekday spread
    d["robust_z"] = ((rel - centre) / scale).round(2)
    d["change_pct"] = (100 * rel).round(1)
    d["flag"] = (d["robust_z"].abs() >= z_limit) & (rel.abs() >= MIN_CHANGE)
    years = {int(y) + k for y in d["date"].dt.year.unique() for k in (0, 1)}      # next year: Jan 1 on a Saturday is observed on Dec 31
    hol = {k: v for y in years for k, v in us_holidays(y).items()}
    d["holiday"] = d["date"].dt.date.map(hol).fillna("")
    d["note"] = np.select([d["holiday"] != "", d["snow_hours"] > 0, d["wet_hours"] >= HEAVY_RAIN_HOURS],
                          ["holiday: " + d["holiday"], "snow hours: " + d["snow_hours"].astype(int).astype(str),
                           "wet hours: " + d["wet_hours"].astype(int).astype(str)], "")
    d["explained"] = d["note"] != ""
    d["date"] = d["date"].dt.strftime("%Y-%m-%d")
    d.insert(0, "metric", metric)
    return d[["metric", "date", "total", "expected", "change_pct", "robust_z", "flag", "holiday", "snow_hours", "wet_hours", "note", "explained"]]


def render_report(ym: str, tables: dict[str, pd.DataFrame]) -> str:
    L = [f"# Day 20: Unusual Days ({ym})", "",
         f"A day is flagged when its total differs from the same weekday's median by |robust z| >= {Z_LIMIT:g} and at least {MIN_CHANGE:.0%}. "
         "Notes list holidays, snow or many wet hours; anything else is `unexplained` and deserves a look before it is used.", ""]
    for metric, d in tables.items():
        f = d[d["flag"]]
        L += [f"## {metric}", "", f"{len(f)} flagged day(s) of {len(d)}; {int((~f['explained']).sum())} unexplained.", ""]
        if len(f):
            L += ["| Date | Total | Expected | Change | z | Note |", "|---|---|---|---|---|---|"]
            L += [f"| {r.date} | {r.total:,.0f} | {r.expected:,.0f} | {r.change_pct:+.1f}% | {r.robust_z} | {r.note or 'unexplained'} |" for r in f.itertuples()]
            L.append("")
    L += ["## Caveats", "- With four or five weeks, each weekday has only 3-4 comparison days; the median is rough.",
          "- Holidays are US federal holidays by rule; local events (parades, marathon) are not listed.", ""]
    return "\n".join(L)
