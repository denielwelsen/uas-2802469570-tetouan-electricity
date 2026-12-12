from __future__ import annotations

from datetime import date
from pathlib import Path
from typing import Dict

import joblib
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed"
MODEL_DIR = ROOT / "models"

ZONE_COLS = [
    "zone_1_power_consumption",
    "zone_2_power_consumption",
    "zone_3_power_consumption",
]
ZONE_LABELS = {
    "zone_1_power_consumption": "Zone 1",
    "zone_2_power_consumption": "Zone 2",
    "zone_3_power_consumption": "Zone 3",
}
WEATHER_COLS = [
    "temperature",
    "humidity",
    "wind_speed",
    "general_diffuse_flows",
    "diffuse_flows",
]
LAG_STEPS = [1, 2, 3, 6]

st.set_page_config(
    page_title="Tetouan Electricity Analytics",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
      .block-container {padding-top: 1.7rem; padding-bottom: 2.2rem;}
      div[data-testid="stMetric"] {background: #f5f8fc; border: 1px solid #e3eaf2; padding: 12px 14px; border-radius: 12px;}
      .note {background: #f5f8fc; border-left: 4px solid #4c78a8; padding: 0.75rem 1rem; border-radius: 6px;}
      .small-muted {color: #65758b; font-size: 0.88rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def load_csv(name: str, **kwargs) -> pd.DataFrame:
    path = DATA_DIR / name
    if not path.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {path}")
    return pd.read_csv(path, **kwargs)


@st.cache_resource(show_spinner=False)
def load_model(zone_key: str):
    path = MODEL_DIR / f"{zone_key.replace('_power_consumption', '')}_60min_model.joblib"
    if not path.exists():
        raise FileNotFoundError(f"Model tidak ditemukan: {path}")
    return joblib.load(path)


@st.cache_data(show_spinner=False)
def load_all_data() -> Dict[str, pd.DataFrame]:
    base = load_csv("tetouan_cleaned_base.csv", parse_dates=["datetime"])
    base = base.sort_values("datetime").reset_index(drop=True)

    hourly = load_csv("descriptive_hourly_consumption.csv")
    monthly = load_csv("descriptive_monthly_consumption.csv")
    corr = load_csv("descriptive_weather_correlation.csv", index_col=0)
    metrics = load_csv("predictive_test_metrics.csv")
    validation = load_csv("predictive_validation_metrics.csv")
    predictions = load_csv(
        "predictive_test_predictions.csv",
        parse_dates=["origin_datetime", "forecast_datetime"],
    )
    importance = load_csv("predictive_feature_importance.csv")
    alerts = load_csv("prescriptive_p90_alert_evaluation.csv")
    recommendations = load_csv("prescriptive_recommendations.csv")
    scenarios = load_csv("prescriptive_threshold_scenarios.csv")
    workload = load_csv("prescriptive_workload_summary.csv")

    return {
        "base": base,
        "hourly": hourly,
        "monthly": monthly,
        "corr": corr,
        "metrics": metrics,
        "validation": validation,
        "predictions": predictions,
        "importance": importance,
        "alerts": alerts,
        "recommendations": recommendations,
        "scenarios": scenarios,
        "workload": workload,
    }


def zone_name(zone_key: str) -> str:
    return ZONE_LABELS.get(zone_key, zone_key.replace("_power_consumption", "").replace("_", " ").title())


def build_forecast_features(base: pd.DataFrame, origin: pd.Timestamp) -> pd.DataFrame:
    """Build predictors using only observations available at the selected origin time."""
    matches = base.index[base["datetime"] == origin]
    if len(matches) == 0:
        raise ValueError("Timestamp yang dipilih tidak ditemukan dalam dataset.")
    idx = int(matches[0])
    if idx < max(LAG_STEPS):
        raise ValueError("Timestamp terlalu awal untuk membentuk seluruh lag features.")

    row = base.iloc[idx]
    forecast_time = origin + pd.Timedelta(minutes=60)

    features = {
        "temperature": float(row["temperature"]),
        "humidity": float(row["humidity"]),
        "wind_speed": float(row["wind_speed"]),
        "general_diffuse_flows": float(row["general_diffuse_flows"]),
        "diffuse_flows": float(row["diffuse_flows"]),
        "forecast_hour": int(forecast_time.hour),
        "forecast_day_of_week": int(forecast_time.dayofweek),
        "forecast_month": int(forecast_time.month),
        "forecast_is_weekend": int(forecast_time.dayofweek >= 5),
    }

    for zone in ZONE_COLS:
        features[zone] = float(row[zone])
        short = zone.replace("_power_consumption", "")
        for lag in LAG_STEPS:
            features[f"{short}_lag_{lag}"] = float(base.iloc[idx - lag][zone])

    return pd.DataFrame([features]), forecast_time


def add_zone_filter(frame: pd.DataFrame, zone_key: str) -> pd.DataFrame:
    return frame[frame["zone"] == zone_key].copy()


try:
    data = load_all_data()
except Exception as exc:
    st.error(f"Gagal memuat data dashboard: {exc}")
    st.info("Pastikan dashboard/app.py dijalankan dari repository dengan folder data/processed dan models/ tersedia.")
    st.stop()

base = data["base"]
min_date = base["datetime"].min().date()
max_date = base["datetime"].max().date()

st.title("⚡ Electricity Consumption Analytics — Tetouan City")
st.caption("Dashboard analisis deskriptif, prediksi konsumsi listrik 60 menit ke depan, dan prioritas pemantauan.")
st.markdown(
    '<div class="note"><b>Ruang lingkup:</b> Dashboard ini menggunakan data historis Tetouan tahun 2017. '
    'Forecast simulator merupakan demonstrasi berbasis timestamp historis, bukan feed real-time atau prediksi kondisi listrik saat ini.</div>',
    unsafe_allow_html=True,
)

with st.sidebar:
    st.header("Dashboard Filters")
    date_range = st.date_input(
        "Historical date range",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    if isinstance(date_range, tuple) and len(date_range) == 2:
        start_date, end_date = date_range
    else:
        start_date = end_date = date_range
    if start_date > end_date:
        start_date, end_date = end_date, start_date

    selected_zone = st.selectbox(
        "Zone focus",
        options=ZONE_COLS,
        format_func=zone_name,
        index=0,
    )
    st.divider()
    st.caption("Data source: UCI Machine Learning Repository")
    st.caption("Forecast horizon: 60 minutes")

base_filtered = base[
    base["datetime"].dt.date.between(start_date, end_date)
].copy()
if base_filtered.empty:
    st.warning("Tidak ada observasi pada rentang tanggal yang dipilih.")
    st.stop()

selected_zone_label = zone_name(selected_zone)

# -----------------------------------------------------------------------------
# KPI HEADER
# -----------------------------------------------------------------------------
means = base_filtered[ZONE_COLS].mean()
col1, col2, col3, col4 = st.columns(4)
col1.metric("Average — Zone 1", f"{means[ZONE_COLS[0]]:,.0f}")
col2.metric("Average — Zone 2", f"{means[ZONE_COLS[1]]:,.0f}")
col3.metric("Average — Zone 3", f"{means[ZONE_COLS[2]]:,.0f}")
col4.metric("Observations", f"{len(base_filtered):,}")
st.caption(f"Selected period: {start_date:%d %b %Y} – {end_date:%d %b %Y}. Values are shown in the dataset's recorded consumption unit.")

# -----------------------------------------------------------------------------
# DASHBOARD TABS
# -----------------------------------------------------------------------------
overview_tab, predictive_tab, monitoring_tab, about_tab = st.tabs(
    ["Overview", "Predictive Analytics", "Monitoring & Recommendations", "About & Method"]
)

with overview_tab:
    st.subheader("Historical consumption patterns")
    st.markdown("**Key question:** How does electricity consumption change over time across the three distribution zones?")

    hourly_series = (
        base_filtered.set_index("datetime")[ZONE_COLS]
        .resample("1h").mean().reset_index()
    )
    long_series = hourly_series.melt(
        id_vars="datetime", value_vars=ZONE_COLS,
        var_name="zone", value_name="consumption",
    )
    long_series["zone_label"] = long_series["zone"].map(ZONE_LABELS)
    fig_trend = px.line(
        long_series, x="datetime", y="consumption", color="zone_label",
        title="Hourly average electricity consumption by zone",
        labels={"datetime": "Date and time", "consumption": "Average consumption", "zone_label": "Distribution zone"},
    )
    fig_trend.update_layout(legend_title_text="Zone", hovermode="x unified")
    st.plotly_chart(fig_trend, use_container_width=True)

    left, right = st.columns(2)
    with left:
        hourly_profile = (
            base_filtered.assign(hour=base_filtered["datetime"].dt.hour)
            .groupby("hour")[ZONE_COLS].mean().reset_index()
            .melt(id_vars="hour", var_name="zone", value_name="consumption")
        )
        hourly_profile["zone_label"] = hourly_profile["zone"].map(ZONE_LABELS)
        fig_hour = px.line(
            hourly_profile, x="hour", y="consumption", color="zone_label", markers=True,
            title="Average consumption by hour of day",
            labels={"hour": "Hour of day", "consumption": "Average consumption", "zone_label": "Zone"},
        )
        fig_hour.update_xaxes(dtick=2)
        st.plotly_chart(fig_hour, use_container_width=True)
    with right:
        monthly = data["monthly"].copy()
        monthly_long = monthly.melt(
            id_vars="month", value_vars=ZONE_COLS,
            var_name="zone", value_name="consumption",
        )
        monthly_long["zone_label"] = monthly_long["zone"].map(ZONE_LABELS)
        fig_month = px.line(
            monthly_long, x="month", y="consumption", color="zone_label", markers=True,
            title="Monthly average consumption (full dataset)",
            labels={"month": "Month", "consumption": "Average consumption", "zone_label": "Zone"},
        )
        fig_month.update_xaxes(dtick=1)
        st.plotly_chart(fig_month, use_container_width=True)

    st.subheader(f"Weather relationship — {selected_zone_label}")
    corr = data["corr"].copy()
    if selected_zone in corr.columns:
        corr_zone = corr[selected_zone].rename("pearson_correlation").reset_index()
        corr_zone.columns = ["weather_variable", "pearson_correlation"]
        fig_corr = px.bar(
            corr_zone, x="weather_variable", y="pearson_correlation",
            color="pearson_correlation", color_continuous_scale="RdBu",
            range_color=[-1, 1], title=f"Pearson correlation with {selected_zone_label} consumption",
        )
        fig_corr.add_hline(y=0, line_dash="dash", line_color="gray")
        st.plotly_chart(fig_corr, use_container_width=True)
    st.caption("Correlation describes association, not causation. Monthly chart summarizes the full 2017 dataset and is not restricted by the date filter.")

    st.subheader("Descriptive summary by zone")
    summary = base_filtered[ZONE_COLS].agg(["mean", "median", "std", "min", "max"]).T
    summary.index = [ZONE_LABELS[x] for x in summary.index]
    summary.columns = ["Mean", "Median", "Standard deviation", "Minimum", "Maximum"]
    st.dataframe(summary.style.format("{:,.2f}"), use_container_width=True)

with predictive_tab:
    st.subheader("Model performance on held-out test data")
    st.markdown("**Key question:** How accurately can the models predict each zone's electricity consumption 60 minutes ahead?")

    metrics = data["metrics"].copy()
    metrics["zone_label"] = metrics["zone"].map(ZONE_LABELS)
    metrics_selected = metrics[metrics["zone"] == selected_zone].copy()
    display_metrics = metrics_selected[["model", "MAE", "RMSE", "R2", "test_observations"]].rename(
        columns={"model": "Model", "MAE": "MAE", "RMSE": "RMSE", "R2": "R²", "test_observations": "Test observations"}
    )
    st.dataframe(
        display_metrics.style.format({"MAE": "{:,.2f}", "RMSE": "{:,.2f}", "R²": "{:.4f}"}),
        use_container_width=True,
        hide_index=True,
    )

    fig_model = px.bar(
        metrics, x="zone_label", y="RMSE", color="model", barmode="group",
        title="Test RMSE comparison: Linear Regression vs Random Forest",
        labels={"zone_label": "Zone", "RMSE": "RMSE", "model": "Model"},
    )
    st.plotly_chart(fig_model, use_container_width=True)

    predictions = add_zone_filter(data["predictions"], selected_zone)
    predictions = predictions[
        predictions["origin_datetime"].dt.date.between(start_date, end_date)
    ].sort_values("forecast_datetime")
    if not predictions.empty:
        recent = predictions.tail(1500).melt(
            id_vars="forecast_datetime",
            value_vars=["actual_consumption", "predicted_consumption"],
            var_name="series", value_name="consumption",
        )
        recent["series"] = recent["series"].map({
            "actual_consumption": "Actual", "predicted_consumption": "Predicted"
        })
        fig_actual = px.line(
            recent, x="forecast_datetime", y="consumption", color="series",
            title=f"Actual vs predicted — {selected_zone_label}",
            labels={"forecast_datetime": "Forecast timestamp", "consumption": "Consumption", "series": "Series"},
        )
        fig_actual.update_layout(hovermode="x unified")
        st.plotly_chart(fig_actual, use_container_width=True)
    else:
        st.info("Tidak ada hasil prediksi testing pada rentang tanggal ini. Ubah rentang tanggal untuk melihat hasil model.")

    st.subheader(f"Important predictors — {selected_zone_label}")
    importance = add_zone_filter(data["importance"], selected_zone).nlargest(12, "importance").sort_values("importance")
    if not importance.empty:
        fig_imp = px.bar(
            importance, x="importance", y="feature", orientation="h",
            title="Top 12 Random Forest feature importances",
            labels={"importance": "Relative importance", "feature": "Feature"},
        )
        st.plotly_chart(fig_imp, use_container_width=True)
    st.caption("Feature importance is a model-based ranking, not evidence of causality.")

    st.divider()
    st.subheader("60-minute forecast simulator")
    st.markdown("Pilih timestamp historis sebagai titik awal simulasi. Input cuaca dan konsumsi berasal dari waktu tersebut; cuaca aktual satu jam ke depan tidak digunakan.")
    latest = base["datetime"].max()
    default_date = latest.date()
    default_hour = latest.hour
    default_minute = (latest.minute // 10) * 10
    sim_col1, sim_col2, sim_col3 = st.columns(3)
    with sim_col1:
        sim_date = st.date_input("Forecast origin date", value=default_date, min_value=min_date, max_value=max_date, key="sim_date")
    with sim_col2:
        sim_hour = st.selectbox("Hour", options=list(range(24)), index=default_hour, key="sim_hour")
    with sim_col3:
        minute_options = [0, 10, 20, 30, 40, 50]
        sim_minute = st.selectbox("Minute", options=minute_options, index=minute_options.index(default_minute), key="sim_minute")

    origin = pd.Timestamp(year=sim_date.year, month=sim_date.month, day=sim_date.day, hour=sim_hour, minute=sim_minute)
    try:
        X_sim, target_time = build_forecast_features(base, origin)
        forecast_values = []
        for zone in ZONE_COLS:
            model = load_model(zone)
            model_features = list(model.feature_names_in_)
            pred = float(model.predict(X_sim[model_features])[0])
            threshold_row = data["alerts"][data["alerts"]["zone"] == ZONE_LABELS[zone]]
            threshold = float(threshold_row.iloc[0]["threshold_value"])
            forecast_values.append({
                "Zone": ZONE_LABELS[zone],
                "Predicted consumption": pred,
                "Training P90 threshold": threshold,
                "Monitoring status": "Priority monitoring" if pred > threshold else "Routine monitoring",
            })
        forecast_table = pd.DataFrame(forecast_values)
        st.success(f"Simulated forecast origin: {origin:%d %b %Y, %H:%M} → target: {target_time:%d %b %Y, %H:%M}")
        st.dataframe(
            forecast_table.style.format({"Predicted consumption": "{:,.2f}", "Training P90 threshold": "{:,.2f}"}),
            use_container_width=True,
            hide_index=True,
        )
        for _, row in forecast_table.iterrows():
            if row["Monitoring status"] == "Priority monitoring":
                st.warning(f"{row['Zone']}: predicted value exceeds its training P90 threshold. Prioritize monitoring.")
            else:
                st.info(f"{row['Zone']}: predicted value is below or equal to its training P90 threshold. Continue routine monitoring.")
    except Exception as exc:
        st.error(f"Forecast simulation tidak dapat dijalankan: {exc}")

with monitoring_tab:
    st.subheader("P90 threshold-based monitoring")
    st.markdown("**Decision rule:** Priority monitoring is triggered when the predicted consumption at t+60 exceeds the zone-specific 90th percentile calculated from training data.")

    alerts = data["alerts"].copy()
    alerts["zone_label"] = alerts["zone"].map({"Zone 1": "Zone 1", "Zone 2": "Zone 2", "Zone 3": "Zone 3"})
    workload = data["workload"].iloc[0]
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Test timestamps", f"{int(workload['test_forecast_timestamps']):,}")
    k2.metric("Any-zone alert timestamps", f"{int(workload['timestamps_with_any_alert']):,}", f"{workload['timestamps_with_any_alert_pct']:.2f}%")
    k3.metric("2+ zones alerted", f"{int(workload['timestamps_with_two_or_more_zone_alerts']):,}")
    k4.metric("All 3 zones alerted", f"{int(workload['timestamps_with_all_three_zone_alerts']):,}")

    st.dataframe(
        alerts[["zone", "threshold_value", "actual_high_rate_pct", "predicted_alerts", "alert_rate_pct", "precision_pct", "recall_pct"]].rename(
            columns={"zone": "Zone", "threshold_value": "P90 threshold", "actual_high_rate_pct": "Actual high rate (%)", "predicted_alerts": "Predicted alerts", "alert_rate_pct": "Alert rate (%)", "precision_pct": "Precision (%)", "recall_pct": "Recall (%)"}
        ).style.format({"P90 threshold": "{:,.2f}", "Actual high rate (%)": "{:.2f}", "Alert rate (%)": "{:.2f}", "Precision (%)": "{:.2f}", "Recall (%)": "{:.2f}"}),
        use_container_width=True,
        hide_index=True,
    )

    recommendations = data["recommendations"].copy()
    st.subheader("Zone-specific recommended actions")
    for _, item in recommendations.iterrows():
        with st.expander(f"{item['zone']} — threshold {item['threshold_value']:,.2f}", expanded=(item["zone"] == "Zone 2")):
            st.write(item["recommended_action"])
            st.caption(item["reason"])

    st.subheader("What-if threshold scenarios")
    scenario = data["scenarios"].copy()
    scenario = scenario[scenario["zone"] == selected_zone_label]
    fig_scenario = px.line(
        scenario, x="threshold_percentile", y="alert_rate_pct", markers=True,
        title=f"Predicted alert rate under different thresholds — {selected_zone_label}",
        labels={"threshold_percentile": "Threshold percentile", "alert_rate_pct": "Predicted alert rate (%)"},
    )
    st.plotly_chart(fig_scenario, use_container_width=True)
    st.caption("P85 is more sensitive and generally produces more alerts; P95 is more selective. P90 is the chosen reference rule for this project.")

    st.warning(
        "Interpretation limit: the dataset has no grid-capacity, outage, cost, or intervention records. "
        "These rules support monitoring prioritization only and do not represent grid-dispatch optimization or guaranteed outage prevention."
    )

with about_tab:
    st.subheader("Project information")
    st.write("**Student:** Deniel Welsen Ng  ")
    st.write("**NIM:** 2802469570  ")
    st.write("**Class:** LA18  ")
    st.write("**Dataset:** Power Consumption of Tetouan City  ")
    st.write("**Source:** UCI Machine Learning Repository — https://archive.ics.uci.edu/dataset/849/power+consumption+of+tetouan+city  ")
    st.write("**License:** CC BY 4.0")

    st.subheader("Methodology")
    st.markdown(
        """
        - Descriptive analysis: zone summaries, hourly and monthly patterns, and weather correlations.
        - Predictive analysis: separate Linear Regression and Random Forest Regression models for each zone.
        - Forecast horizon: 60 minutes ahead (six 10-minute intervals).
        - Validation: chronological training/validation/testing split with a six-row purge gap.
        - Prescriptive analysis: training-period P90 threshold for monitoring prioritization.
        """
    )
    st.subheader("Limitations")
    st.markdown(
        """
        - Historical observations cover 2017 only and do not provide live operational updates.
        - Weather predictors in the simulator use observations at the forecast origin, not future weather forecasts.
        - Monitoring alerts are statistical thresholds, not evidence of overload, outages, or safety incidents.
        - Model performance on the 2017 test period is not a guarantee of performance in other years or cities.
        """
    )
    st.subheader("AI use disclosure")
    st.write("ChatGPT supported planning, code drafting/debugging, and explanation. The student is responsible for validating and understanding all submitted code, results, and interpretations.")

st.divider()
st.markdown(
    '<p class="small-muted">Academic prototype · UCI Tetouan City dataset (2017) · Forecast horizon: 60 minutes · Values use dataset-recorded units.</p>',
    unsafe_allow_html=True,
)
