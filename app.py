from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(page_title="PM2.5 Forecasts - Quito", layout="wide")

OUTPUT_DIR = Path("outputs")
MONTHLY_PATH = OUTPUT_DIR / "forecast_monthly.csv"
HOURLY_PATH = OUTPUT_DIR / "forecast_hourly.csv"
METRICS_PATH = OUTPUT_DIR / "metrics.csv"


def load_forecast(path: Path) -> pd.DataFrame:
    if path.exists():
        return pd.read_csv(path, parse_dates=["Date_time"])
    return pd.DataFrame()


def load_metrics(path: Path) -> pd.DataFrame:
    if path.exists():
        return pd.read_csv(path)
    return pd.DataFrame()


monthly = load_forecast(MONTHLY_PATH)
hourly = load_forecast(HOURLY_PATH)
metrics = load_metrics(METRICS_PATH)

st.title("PM2.5 Forecasts - Quito")
st.caption("Run JAMWR.ipynb to generate forecasts in outputs/.")

if monthly.empty and hourly.empty:
    st.warning("No forecast files found. Run the notebook to generate outputs.")
    st.stop()

horizon_choice = st.radio("Horizon", ["Monthly (5-10 years)", "Hourly (10 days)"], horizontal=True)
data = monthly if horizon_choice.startswith("Monthly") else hourly

if data.empty:
    st.info("No data available for this horizon.")
    st.stop()

stations = sorted(data["station"].dropna().unique().tolist())
station = st.selectbox("Station", stations)
subset = data[data["station"] == station].copy()

if "horizon" in subset.columns:
    horizons = sorted(subset["horizon"].dropna().unique().tolist())
    horizon = st.selectbox("Forecast horizon", horizons)
    subset = subset[subset["horizon"] == horizon]

if subset.empty:
    st.info("No rows for the selected station/horizon.")
    st.stop()

subset = subset.sort_values("Date_time")
st.line_chart(subset.set_index("Date_time")["pm25_pred"])
st.dataframe(subset.head(50), use_container_width=True)

if not metrics.empty:
    st.subheader("Model metrics")
    st.dataframe(metrics, use_container_width=True)
