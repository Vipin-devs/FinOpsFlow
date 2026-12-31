"""
app.py
FinOpsFlow Interactive Multi-Cloud Cost Analytics Dashboard.
Reads unified FOCUS 1.0 marts and flagged cost anomalies from DuckDB.
"""

import os
import duckdb
import pandas as pd
import streamlit as st

st.set_page_config(page_title="FinOpsFlow Dashboard", page_icon="📊", layout="wide")

DB_PATH = os.path.join("data", "finops_warehouse.duckdb")


@st.cache_data(ttl=60)
def load_table(query: str) -> pd.DataFrame:
    if not os.path.exists(DB_PATH):
        return pd.DataFrame()
    con = duckdb.connect(DB_PATH, read_only=True)
    df = con.execute(query).df()
    con.close()
    return df


st.title("FinOpsFlow — Multi-Cloud Cost & Anomaly Engine")
st.caption("Unified AWS & Azure Spend Analytics powered by FOCUS 1.0, DuckDB, and dbt")

if not os.path.exists(DB_PATH):
    st.error(f"DuckDB warehouse not found at `{DB_PATH}`. Run `python run_pipeline.py` first.")
    st.stop()

# Load core datasets
daily_df = load_table("SELECT * FROM mart_daily_cloud_spend ORDER BY charge_date")
cat_df = load_table("SELECT * FROM mart_service_category_summary ORDER BY total_billed_usd DESC")
anom_df = load_table("SELECT * FROM fact_cost_anomalies ORDER BY ABS(z_score) DESC")

# Sidebar filters
st.sidebar.header("Filters")
providers = sorted(daily_df["provider_name"].unique().tolist()) if not daily_df.empty else []
selected_providers = st.sidebar.multiselect("Cloud Provider", providers, default=providers)

severities = sorted(anom_df["severity"].unique().tolist()) if not anom_df.empty else []
selected_severities = st.sidebar.multiselect("Anomaly Severity", severities, default=severities)

filtered_daily = (
    daily_df[daily_df["provider_name"].isin(selected_providers)]
    if selected_providers and not daily_df.empty
    else daily_df
)
filtered_anom = (
    anom_df[
        anom_df["provider_name"].isin(selected_providers)
        & anom_df["severity"].isin(selected_severities)
    ]
    if not anom_df.empty and selected_providers and selected_severities
    else anom_df
)

# KPI Row
total_billed = filtered_daily["total_billed_cost_usd"].sum() if not filtered_daily.empty else 0.0
total_effective = filtered_daily["total_effective_cost_usd"].sum() if not filtered_daily.empty else 0.0
total_anomalies = len(filtered_anom) if not filtered_anom.empty else 0

col1, col2, col3 = st.columns(3)
col1.metric("Total Billed Spend (USD)", f"${total_billed:,.2f}")
col2.metric("Total Effective Spend (USD)", f"${total_effective:,.2f}")
col3.metric("Flagged Cost Anomalies", f"{total_anomalies}")

st.divider()

# Spend Trend
st.subheader("Daily Cloud Spend Trend")
if not filtered_daily.empty:
    trend = (
        filtered_daily.groupby(["charge_date", "provider_name"], as_index=False)["total_billed_cost_usd"]
        .sum()
        .pivot(index="charge_date", columns="provider_name", values="total_billed_cost_usd")
        .fillna(0)
    )
    st.line_chart(trend)
else:
    st.info("No daily spend records available for the selected filters.")

# Category Unit Economics + Bar Chart
st.subheader("Cross-Cloud Service Category Summary (Unit Economics)")
if not cat_df.empty:
    filtered_cat = (
        cat_df[cat_df["provider_name"].isin(selected_providers)]
        if selected_providers
        else cat_df
    )
    chart_data = (
        filtered_cat.groupby("service_category", as_index=False)["total_billed_usd"]
        .sum()
        .set_index("service_category")
    )
    st.bar_chart(chart_data)
    st.dataframe(filtered_cat, use_container_width=True, hide_index=True)

# Anomalies Section + CSV Export
st.subheader("Flagged Cost Anomalies (Z-Score >= 2.0)")
if not filtered_anom.empty:
    st.dataframe(filtered_anom, use_container_width=True, hide_index=True)
    csv_bytes = filtered_anom.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Filtered Anomalies (CSV)",
        data=csv_bytes,
        file_name="finops_anomalies.csv",
        mime="text/csv",
    )
else:
    st.success("No cost anomalies match the selected filters.")
st.divider()

# 30-Day Budget Forecast Section
st.subheader("30-Day Cloud Budget Forecast & Utilization")
forecast_path = os.path.join("data", "processed", "budget_forecast.json")
if os.path.exists(forecast_path):
    import json
    with open(forecast_path, "r", encoding="utf-8") as f:
        forecast_data = json.load(f).get("forecasts", [])
    if forecast_data:
        forecast_df = pd.DataFrame(forecast_data)
        st.dataframe(forecast_df, use_container_width=True, hide_index=True)
        for row in forecast_data:
            if row["status"] == "OVER_BUDGET":
                st.warning(
                    f"{row['provider']} is projected to exceed budget: "
                    f"${row['projected_30d_usd']:,.2f} vs ${row['monthly_budget_usd']:,.2f} "
                    f"({row['utilization_pct']}%)"
                )
    else:
        st.info("No forecast entries found.")
else:
    st.info("Run `python run_pipeline.py` to generate the 30-day budget forecast.")