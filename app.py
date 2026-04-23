from __future__ import annotations

from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

BASE = Path(__file__).resolve().parent
DATA_DIR = BASE / "data"

st.set_page_config(page_title="Retention Dashboard", layout="wide")
st.title("Customer Retention & Churn Dashboard")

master = pd.read_csv(DATA_DIR / "customer_master.csv")
activity = pd.read_csv(DATA_DIR / "customer_monthly_activity.csv")

master["signup_date"] = pd.to_datetime(master["signup_date"])
if "churn_date" in master.columns:
    master["churn_date"] = pd.to_datetime(master["churn_date"], errors="coerce")
activity["activity_month_dt"] = pd.to_datetime(activity["activity_month"] + "-01")

# Filters
col1, col2, col3 = st.columns(3)
with col1:
    plan_sel = st.multiselect("Plan", sorted(master["plan"].unique()), default=sorted(master["plan"].unique()))
with col2:
    region_sel = st.multiselect("Region", sorted(master["region"].unique()), default=sorted(master["region"].unique()))
with col3:
    channel_sel = st.multiselect("Acquisition Channel", sorted(master["acquisition_channel"].unique()), default=sorted(master["acquisition_channel"].unique()))

f = master[
    master["plan"].isin(plan_sel) &
    master["region"].isin(region_sel) &
    master["acquisition_channel"].isin(channel_sel)
].copy()
a = activity[activity["customer_id"].isin(f["customer_id"])].copy()

total = len(f)
churned = int((f["current_status"] == "Churned").sum())
active = total - churned
churn_rate = churned / total if total else 0
total_revenue = a["monthly_revenue"].sum()

m1, m2, m3, m4 = st.columns(4)
m1.metric("Customers", f"{total:,}")
m2.metric("Active", f"{active:,}")
m3.metric("Churned", f"{churned:,}")
m4.metric("Revenue", f"${total_revenue:,.0f}")

left, right = st.columns(2)

with left:
    monthly = a.groupby("activity_month_dt", as_index=False)["monthly_revenue"].sum()
    fig = px.line(monthly, x="activity_month_dt", y="monthly_revenue", markers=True, title="Monthly Revenue Trend")
    st.plotly_chart(fig, use_container_width=True)

with right:
    plan_churn = f.groupby("plan", as_index=False).agg(churn_rate=("current_status", lambda s: (s == "Churned").mean()))
    fig = px.bar(plan_churn, x="plan", y="churn_rate", title="Churn by Plan")
    st.plotly_chart(fig, use_container_width=True)

left, right = st.columns(2)
with left:
    region_churn = f.groupby("region", as_index=False).agg(churn_rate=("current_status", lambda s: (s == "Churned").mean())).sort_values("churn_rate", ascending=True)
    fig = px.bar(region_churn, x="churn_rate", y="region", orientation="h", title="Churn by Region")
    st.plotly_chart(fig, use_container_width=True)

with right:
    reason = f.loc[f["current_status"] == "Churned", "churn_reason"].value_counts().reset_index()
    reason.columns = ["reason", "count"]
    fig = px.bar(reason, x="reason", y="count", title="Primary Churn Reasons")
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Cohort Retention")
coh = a.copy()
coh["cohort_age"] = coh["month_index"]
ctab = coh.pivot_table(index="cohort_month", columns="cohort_age", values="customer_id", aggfunc="nunique", fill_value=0)
cohort_sizes = coh.groupby("cohort_month")["customer_id"].nunique()
retention = ctab.div(cohort_sizes, axis=0)
st.dataframe((retention * 100).round(1), use_container_width=True)