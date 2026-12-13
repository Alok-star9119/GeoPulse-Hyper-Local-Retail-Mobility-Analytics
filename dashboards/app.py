"""Interactive Streamlit dashboard for processed GeoPulse report tables."""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
TABLES_DIR = ROOT / "reports" / "tables"
CITY_FILE = re.compile(r"city_hourly_panel_(\d{4}-\d{2})\.csv$")
METRICS = {
    "taxi_pickups": "Taxi pickups",
    "bike_starts_hubs": "Citi Bike starts near hubs",
}

st.set_page_config(page_title="GeoPulse | Retail Mobility", page_icon="📍", layout="wide")


def get_months() -> list[str]:
    if not TABLES_DIR.exists():
        return []
    return sorted(
        match.group(1)
        for path in TABLES_DIR.glob("city_hourly_panel_*.csv")
        if (match := CITY_FILE.fullmatch(path.name))
    )


def load_table(template: str, months: tuple[str, ...]) -> pd.DataFrame:
    frames = []
    for month in months:
        path = TABLES_DIR / template.format(month=month)
        if path.exists():
            frame = pd.read_csv(path)
            frame["month"] = month
            frames.append(frame)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def load_city(months: tuple[str, ...]) -> pd.DataFrame:
    frames = []
    for month in months:
        path = TABLES_DIR / f"city_hourly_panel_{month}.csv"
        if path.exists():
            frame = pd.read_csv(path, parse_dates=["datetime"])
            frame["month"] = month
            frame["date"] = frame["datetime"].dt.date
            frame["hour"] = frame["datetime"].dt.hour
            frame["day_type"] = frame["datetime"].dt.day_of_week.map(
                lambda day: "Weekend" if day >= 5 else "Weekday"
            )
            frames.append(frame)
    return pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()


def show_empty_data() -> None:
    st.info("No processed monthly panels were found. Generate the report tables, then refresh this page.")
    st.code(
        "python scripts/run_months.py --months 2024-02 2024-03\n"
        "python scripts/eda_hub_rhythm.py --year 2024 --month 2",
        language="bash",
    )
    st.caption(
        "The pipeline requires its source data and configuration. "
        "See the project README and docs/day11_multi_month.md for setup."
    )


def render_overview(city: pd.DataFrame, months: tuple[str, ...]) -> None:
    taxi_total = int(city["taxi_pickups"].sum()) if "taxi_pickups" in city else 0
    bike_total = int(city["bike_starts_hubs"].sum()) if "bike_starts_hubs" in city else 0
    trips_total = taxi_total + bike_total
    wet_hours = int((city["precip_mm"] >= 0.1).sum()) if "precip_mm" in city else 0

    kpis = st.columns(4)
    kpis[0].metric("Months", len(months))
    kpis[1].metric("Taxi pickups", f"{taxi_total:,}")
    kpis[2].metric("Bike starts near hubs", f"{bike_total:,}")
    kpis[3].metric("Wet hours", f"{wet_hours:,}")
    st.caption(
        f"Selected: {', '.join(months)} · Bike share of these trips: "
        f"{100 * bike_total / trips_total:.1f}%"
        if trips_total
        else f"Selected: {', '.join(months)}"
    )

    daily = (
        city.groupby(["month", "date"], as_index=False)[
            [column for column in METRICS if column in city.columns]
        ]
        .sum()
    )
    if not daily.empty:
        daily["date"] = pd.to_datetime(daily["date"])
        day_counts = daily.groupby("month")["date"].nunique()
        monthly = daily.groupby("month", as_index=False)[
            [column for column in METRICS if column in daily.columns]
        ].sum()
        for column in METRICS:
            if column in monthly:
                monthly[column] = monthly[column] / monthly["month"].map(day_counts)
        monthly_long = monthly.melt(
            id_vars="month", var_name="measure", value_name="average_per_day"
        )
        monthly_long["measure"] = monthly_long["measure"].map(METRICS)
        st.subheader("Average daily mobility by month")
        st.plotly_chart(
            px.bar(
                monthly_long,
                x="month",
                y="average_per_day",
                color="measure",
                barmode="group",
                labels={"average_per_day": "Trips per day", "month": "Month"},
                color_discrete_sequence=["#2563eb", "#10b981"],
            ),
            use_container_width=True,
        )

    left, right = st.columns(2)
    metric_options = [column for column in METRICS if column in city.columns]
    with left:
        st.subheader("Daily trips")
        if metric_options:
            metric = st.selectbox(
                "Measure", metric_options, format_func=METRICS.get, key="daily_metric"
            )
            series = daily.groupby("date", as_index=False)[metric].sum()
            st.plotly_chart(
                px.line(
                    series,
                    x="date",
                    y=metric,
                    labels={metric: METRICS[metric], "date": "Date"},
                    color_discrete_sequence=["#2563eb"],
                ),
                use_container_width=True,
            )
        else:
            st.info("Trip measures are not available in these tables.")
    with right:
        st.subheader("Hourly pattern")
        if metric_options:
            metric = st.selectbox(
                "Measure",
                metric_options,
                format_func=METRICS.get,
                key="hourly_metric",
            )
            hourly = city.groupby(["hour", "day_type"], as_index=False)[metric].mean()
            st.plotly_chart(
                px.line(
                    hourly,
                    x="hour",
                    y=metric,
                    color="day_type",
                    markers=True,
                    labels={"hour": "Hour of day", metric: f"Average {METRICS[metric]}"},
                    color_discrete_sequence=["#2563eb", "#f97316"],
                ),
                use_container_width=True,
            )
        else:
            st.info("Trip measures are not available in these tables.")


def render_hubs(months: tuple[str, ...]) -> None:
    stats = load_table("hub_rhythm_stats_{month}.csv", months)
    rhythms = load_table("hub_hourly_rhythm_{month}.csv", months)
    if stats.empty:
        st.info("Hub statistics are not available. Run the hub rhythm analysis after building panels.")
        return

    metrics = stats["metric"].dropna().unique().tolist()
    selected_metric = st.selectbox(
        "Mobility measure",
        metrics,
        format_func=lambda value: METRICS.get(value, value.replace("_", " ").title()),
    )
    available_months = sorted(stats["month"].dropna().unique())
    chosen_month = st.selectbox(
        "Month", available_months, index=len(available_months) - 1, key="hub_month"
    )
    current = stats[(stats["metric"] == selected_metric) & (stats["month"] == chosen_month)].copy()
    if current.empty:
        st.info("No hub rows are available for this selection.")
        return

    current["display_total"] = pd.to_numeric(current["total"], errors="coerce").fillna(0)
    has_data = current[current["display_total"] > 0].sort_values("display_total", ascending=False)
    if not has_data.empty:
        st.plotly_chart(
            px.bar(
                has_data,
                x="display_total",
                y="hub_name",
                orientation="h",
                color="rhythm",
                labels={"display_total": "Trips", "hub_name": "Hub", "rhythm": "Rhythm"},
                color_discrete_sequence=px.colors.qualitative.Safe,
            ),
            use_container_width=True,
        )
    else:
        st.info("No hub demand is recorded for this measure and month.")

    columns = [
        column
        for column in (
            "hub_name",
            "hub_type",
            "total",
            "weekday_peak_hour",
            "weekend_ratio",
            "rhythm",
        )
        if column in current.columns
    ]
    st.dataframe(current[columns], hide_index=True, use_container_width=True)
    st.caption("A hub marked “no data” has no recorded trips in its catchment; it does not mean zero demand.")

    if not rhythms.empty:
        rhythm_months = rhythms[
            (rhythms["metric"] == selected_metric) & (rhythms["month"] == chosen_month)
        ]
        if not rhythm_months.empty:
            hubs = sorted(rhythm_months["hub_name"].dropna().unique())
            selected_hub = st.selectbox("Hub hourly profile", hubs)
            day_type = st.radio("Day type", ["weekday", "weekend"], horizontal=True)
            profile = rhythm_months[
                (rhythm_months["hub_name"] == selected_hub)
                & (rhythm_months["day_type"] == day_type)
            ].sort_values("hour")
            st.plotly_chart(
                px.line(
                    profile,
                    x="hour",
                    y="avg",
                    markers=True,
                    labels={"hour": "Hour of day", "avg": "Average trips"},
                    title=f"{selected_hub} · {day_type}",
                    color_discrete_sequence=["#2563eb"],
                ),
                use_container_width=True,
            )


def render_weather(months: tuple[str, ...]) -> None:
    effect = load_table("weather_effect_{month}.csv", months)
    if effect.empty:
        st.info("Weather comparisons are not available for these months.")
    else:
        st.caption("Descriptive comparison only; this does not establish a causal weather effect.")
        st.plotly_chart(
            px.bar(
                effect,
                x="month",
                y="change_pct",
                color="metric",
                facet_col="flag",
                barmode="group",
                labels={"month": "Month", "change_pct": "Change vs. other hours (%)"},
                color_discrete_sequence=["#2563eb", "#10b981"],
            ),
            use_container_width=True,
        )
        st.dataframe(effect, hide_index=True, use_container_width=True)

    city = load_city(months)
    if {"datetime", "temp_c", "precip_mm"}.issubset(city.columns):
        weather = city.assign(date=city["datetime"].dt.date).groupby("date", as_index=False).agg(
            temp_c=("temp_c", "mean"), precip_mm=("precip_mm", "sum")
        )
        weather["date"] = pd.to_datetime(weather["date"])
        left, right = st.columns(2)
        with left:
            st.plotly_chart(
                px.line(weather, x="date", y="temp_c", labels={"temp_c": "Mean temperature (°C)"}),
                use_container_width=True,
            )
        with right:
            st.plotly_chart(
                px.bar(weather, x="date", y="precip_mm", labels={"precip_mm": "Precipitation (mm)"}),
                use_container_width=True,
            )


def render_retail_and_forecasts(months: tuple[str, ...]) -> None:
    correlations = load_table("retail_mobility_correlations_{month}.csv", months)
    st.subheader("Retail mix and mobility")
    if correlations.empty:
        st.info("Retail-mobility correlations are not available for these months.")
    else:
        st.caption("Correlations are associations, not evidence that retail mix causes mobility.")
        st.dataframe(
            correlations.sort_values("rho", key=lambda values: values.abs(), ascending=False),
            hide_index=True,
            use_container_width=True,
        )

    forecasts = load_table("forecast_metrics_{month}.csv", months)
    st.subheader("Forecast baselines")
    if forecasts.empty:
        st.info("Forecast metrics are not available for these months.")
    else:
        st.plotly_chart(
            px.bar(
                forecasts,
                x="month",
                y="wape_pct",
                color="model",
                facet_col="target",
                barmode="group",
                labels={"wape_pct": "Weighted absolute percentage error (%)"},
            ),
            use_container_width=True,
        )
        st.dataframe(forecasts, hide_index=True, use_container_width=True)


def main() -> None:
    st.title("GeoPulse")
    st.markdown("### Hyper-local retail & mobility analytics")
    st.caption(
        "Manhattan foot-traffic, hub rhythms and weather · Exploratory results from public data"
    )

    months = get_months()
    if not months:
        show_empty_data()
        return

    selected = st.sidebar.multiselect("Months", months, default=months)
    if not selected:
        st.info("Choose at least one month in the sidebar.")
        return
    selected_months = tuple(sorted(selected))
    city = load_city(selected_months)
    if city.empty:
        show_empty_data()
        return

    overview_tab, hubs_tab, weather_tab, insights_tab = st.tabs(
        ["Overview", "Hub performance", "Weather", "Retail & forecasts"]
    )
    with overview_tab:
        render_overview(city, selected_months)
    with hubs_tab:
        render_hubs(selected_months)
    with weather_tab:
        render_weather(selected_months)
    with insights_tab:
        render_retail_and_forecasts(selected_months)

    st.divider()
    st.caption(
        "Sources: NYC TLC, Citi Bike, OpenStreetMap contributors (ODbL), and Open-Meteo (CC BY 4.0). "
        "All results are descriptive."
    )


if __name__ == "__main__":
    main()
