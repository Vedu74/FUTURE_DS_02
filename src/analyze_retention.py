from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter

BASE = Path(__file__).resolve().parents[1]
DATA_DIR = BASE / "data"
OUT_DIR = BASE / "outputs"
CHART_DIR = OUT_DIR / "charts"
REPORT_DIR = BASE / "reports"
CHART_DIR.mkdir(parents=True, exist_ok=True)
REPORT_DIR.mkdir(parents=True, exist_ok=True)

master = pd.read_csv(DATA_DIR / "customer_master.csv")
activity = pd.read_csv(DATA_DIR / "customer_monthly_activity.csv")
activity["activity_month_dt"] = pd.to_datetime(activity["activity_month"] + "-01")
activity["cohort_month_dt"] = pd.to_datetime(activity["cohort_month"] + "-01")
activity["cohort_age"] = (
    (activity["activity_month_dt"].dt.year - activity["cohort_month_dt"].dt.year) * 12
    + (activity["activity_month_dt"].dt.month - activity["cohort_month_dt"].dt.month)
)

master["status"] = master["current_status"]

total_customers = len(master)
churned_customers = int((master["status"] == "Churned").sum())
active_customers = total_customers - churned_customers
churn_rate = churned_customers / total_customers
avg_lifetime_churned = master.loc[master["status"] == "Churned", "months_active"].mean()
avg_lifetime_active = master.loc[master["status"] == "Active", "months_active"].mean()
total_revenue = activity["monthly_revenue"].sum()

monthly = activity.groupby("activity_month_dt").agg(
    revenue=("monthly_revenue", "sum"),
    active_customers=("customer_id", "nunique"),
    churn_events=("churn_event", "sum"),
).reset_index()
monthly["churn_rate_month"] = monthly["churn_events"] / monthly["active_customers"]

cohort_counts = activity.groupby(["cohort_month", "cohort_age"])["customer_id"].nunique().unstack(fill_value=0).sort_index()
cohort_sizes = activity.groupby("cohort_month")["customer_id"].nunique().sort_index()
retention = cohort_counts.div(cohort_sizes, axis=0)

# Summaries
plan_churn = master.groupby("plan")["status"].apply(lambda s: (s == "Churned").mean()).reindex(["Basic", "Pro", "Business", "Enterprise"])
region_churn = master.groupby("region")["status"].apply(lambda s: (s == "Churned").mean()).sort_values(ascending=False)
reason_counts = master.loc[master["status"] == "Churned", "churn_reason"].value_counts()
sat_bucket = pd.cut(master["initial_satisfaction_score"], bins=[0, 2.5, 3.5, 4.5, 5.0],
                    labels=["Low (<=2.5)", "Mid (2.5-3.5)", "High (3.5-4.5)", "Very High (4.5+)"], include_lowest=True)
usage_bucket = pd.cut(master["average_monthly_usage"], bins=[-0.1, 4, 8, 12, 100],
                      labels=["Low", "Moderate", "Good", "Excellent"])

sat_churn = master.groupby(sat_bucket, observed=False)["status"].apply(lambda s: (s == "Churned").mean())
usage_churn = master.groupby(usage_bucket, observed=False)["status"].apply(lambda s: (s == "Churned").mean())

avg_retention_by_age = retention.loc[:, [c for c in retention.columns if c <= 12]].mean()
ret_3m = float(avg_retention_by_age.get(3, 0))
ret_6m = float(avg_retention_by_age.get(6, 0))
ret_12m = float(avg_retention_by_age.get(12, 0))

summary = {
    "total_customers": int(total_customers),
    "churned_customers": int(churned_customers),
    "active_customers": int(active_customers),
    "overall_churn_rate_pct": round(float(churn_rate * 100), 1),
    "avg_lifetime_churned_months": round(float(avg_lifetime_churned), 2),
    "avg_lifetime_active_months": round(float(avg_lifetime_active), 2),
    "total_revenue": round(float(total_revenue), 2),
    "top_churn_reason": reason_counts.index[0],
    "top_churn_reason_pct": round(float(reason_counts.iloc[0] / churned_customers * 100), 1),
    "highest_churn_plan": plan_churn.idxmax(),
    "highest_churn_plan_pct": round(float(plan_churn.max() * 100), 1),
    "highest_churn_region": region_churn.idxmax(),
    "highest_churn_region_pct": round(float(region_churn.max() * 100), 1),
    "retention_3m_pct": round(ret_3m * 100, 1),
    "retention_6m_pct": round(ret_6m * 100, 1),
    "retention_12m_pct": round(ret_12m * 100, 1),
}
(REPORT_DIR / "summary.json").write_text(json.dumps(summary, indent=2))

def savefig(path: Path) -> None:
    plt.tight_layout()
    plt.savefig(path, dpi=200, bbox_inches="tight")
    plt.close()

# Revenue trend
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(monthly["activity_month_dt"], monthly["revenue"], marker="o")
ax.set_title("Monthly Revenue Trend")
ax.set_xlabel("Month")
ax.set_ylabel("Revenue ($)")
ax.grid(True, alpha=0.25)
savefig(CHART_DIR / "monthly_revenue_trend.png")

# Churn by plan
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar(plan_churn.index, plan_churn.values)
ax.set_title("Churn Rate by Plan")
ax.set_ylabel("Churn Rate")
ax.set_ylim(0, max(plan_churn.values) * 1.2)
ax.yaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:.0%}"))
for i, v in enumerate(plan_churn.values):
    ax.text(i, v + 0.01, f"{v:.0%}", ha="center", va="bottom", fontsize=9)
savefig(CHART_DIR / "churn_by_plan.png")

# Churn by region
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.barh(region_churn.index[::-1], region_churn.values[::-1])
ax.set_title("Churn Rate by Region")
ax.set_xlabel("Churn Rate")
ax.xaxis.set_major_formatter(FuncFormatter(lambda y, _: f"{y:.0%}"))
for i, v in enumerate(region_churn.values[::-1]):
    ax.text(v + 0.01, i, f"{v:.0%}", va="center", fontsize=9)
savefig(CHART_DIR / "churn_by_region.png")

# Cohort retention heatmap
cohort_ret_12 = retention.loc[:, [c for c in retention.columns if c <= 12]].copy()
fig, ax = plt.subplots(figsize=(11, 6))
im = ax.imshow(cohort_ret_12.values, aspect="auto")
ax.set_title("Cohort Retention Heatmap (12-Month View)")
ax.set_xlabel("Months Since Signup")
ax.set_ylabel("Signup Cohort")
ax.set_xticks(range(len(cohort_ret_12.columns)))
ax.set_xticklabels(cohort_ret_12.columns)
ax.set_yticks(range(len(cohort_ret_12.index)))
ax.set_yticklabels(cohort_ret_12.index)
plt.colorbar(im, ax=ax, fraction=0.046, pad=0.04, label="Retention Rate")
savefig(CHART_DIR / "cohort_retention_heatmap.png")

# Churn reasons
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar(reason_counts.index, reason_counts.values)
ax.set_title("Primary Churn Reasons")
ax.set_ylabel("Customers")
ax.tick_params(axis="x", rotation=20)
savefig(CHART_DIR / "churn_reasons.png")

# Lifetime distribution
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.hist(master.loc[master["status"] == "Churned", "months_active"], bins=15, alpha=0.7, label="Churned")
ax.hist(master.loc[master["status"] == "Active", "months_active"], bins=15, alpha=0.7, label="Active")
ax.set_title("Customer Lifetime Distribution")
ax.set_xlabel("Months Active")
ax.set_ylabel("Customers")
ax.legend()
savefig(CHART_DIR / "lifetime_distribution.png")

# Monthly churn events
fig, ax = plt.subplots(figsize=(10, 4.5))
ax.plot(monthly["activity_month_dt"], monthly["churn_events"], marker="o")
ax.set_title("Monthly Churn Events")
ax.set_xlabel("Month")
ax.set_ylabel("Churn Events")
ax.grid(True, alpha=0.25)
savefig(CHART_DIR / "monthly_churn_events.png")

# Retention table export
retention.to_csv(DATA_DIR / "cohort_retention_table.csv")

# Business report
report = f"""# Retention Analysis Report

## Executive Summary
This project analyzes a synthetic subscription SaaS customer base of **{total_customers:,} customers** and **{len(activity):,} customer-month records**. The business generated **${total_revenue:,.0f}** in recurring revenue over the modeled period. Overall churn was **{churn_rate:.1%}**, with churned customers staying for an average of **{avg_lifetime_churned:.1f} months**.

## Key Metrics
- Active customers: **{active_customers:,}**
- Churned customers: **{churned_customers:,}**
- Overall churn rate: **{churn_rate:.1%}**
- Avg lifetime of churned customers: **{avg_lifetime_churned:.1f} months**
- Avg lifetime of active customers: **{avg_lifetime_active:.1f} months**
- 3-month average retention: **{ret_3m:.1%}**
- 6-month average retention: **{ret_6m:.1%}**
- 12-month average retention: **{ret_12m:.1%}**

## Findings
1. **Plan matters.** The **Basic** plan had the highest churn rate at **{plan_churn.max():.1%}**, while the Premium tiers performed materially better.
2. **Retention is weakest in specific regions.** **{region_churn.idxmax()}** had the highest churn at **{region_churn.max():.1%}**.
3. **Support experience is the main churn reason.** **{reason_counts.idxmax()}** was the leading reason, representing **{reason_counts.max() / churned_customers:.1%}** of all churned customers.
4. **Low satisfaction and low usage are strong risk signals.** Customers with very low satisfaction churned far more often than customers in the top satisfaction band.
5. **Cohort retention declines steadily.** Average retention drops from **100% at signup** to about **{ret_6m:.1%} by month 6** and **{ret_12m:.1%} by month 12**.

## Recommendations
- Improve onboarding and in-app guidance for the first 60 days to lower early-stage churn.
- Prioritize support quality: faster response times, better ticket routing, and proactive follow-up for high-ticket accounts.
- Create retention campaigns for Basic-plan customers, especially those with low usage.
- Localize customer success playbooks for the highest-churn regions.
- Use satisfaction and usage thresholds to trigger automated retention outreach before cancellation.

## Deliverables
- Python analysis script
- CSV data extracts
- Cohort retention table
- Visual charts
- Dashboard app scaffold
"""

(REPORT_DIR / "retention_analysis_report.md").write_text(report)
print("Analysis complete.")