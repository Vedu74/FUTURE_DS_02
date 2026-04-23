from __future__ import annotations

from pathlib import Path
import random
import numpy as np
import pandas as pd

SEED = 42
rng = np.random.default_rng(SEED)
random.seed(SEED)

BASE = Path(__file__).resolve().parents[1]
DATA_DIR = BASE / "data"

SNAPSHOT = pd.Timestamp("2025-06-30")
SIGNUP_START = pd.Timestamp("2024-01-01")
SIGNUP_END = pd.Timestamp("2025-06-30")

REGIONS = ["North America", "Europe", "APAC", "Latin America", "MEA"]
REGION_PROBS = [0.34, 0.27, 0.19, 0.12, 0.08]

PLANS = ["Basic", "Pro", "Business", "Enterprise"]
PLAN_PROBS = [0.44, 0.31, 0.18, 0.07]
PLAN_FEE = {"Basic": 15, "Pro": 29, "Business": 59, "Enterprise": 129}

CHANNELS = ["Organic", "Paid Search", "Referral", "Social", "Email"]
CHANNEL_PROBS = [0.34, 0.24, 0.22, 0.11, 0.09]

REGION_EFFECT = {"North America": -0.18, "Europe": -0.10, "APAC": 0.02, "Latin America": 0.16, "MEA": 0.14}
CHANNEL_EFFECT = {"Organic": -0.05, "Paid Search": 0.08, "Referral": -0.14, "Social": 0.06, "Email": -0.09}
PLAN_EFFECT = {"Basic": 0.24, "Pro": 0.02, "Business": -0.09, "Enterprise": -0.19}
PLAN_USAGE = {"Basic": 4.0, "Pro": 7.0, "Business": 10.0, "Enterprise": 14.0}

def month_start(ts: pd.Timestamp) -> pd.Timestamp:
    return pd.Timestamp(ts).to_period("M").to_timestamp()

def build_dates(n: int) -> list[pd.Timestamp]:
    months = pd.period_range(SIGNUP_START, SIGNUP_END, freq="M")
    month_weights = np.linspace(0.6, 1.4, len(months))
    month_weights = month_weights / month_weights.sum()
    chosen_months = rng.choice(months.astype(str), size=n, p=month_weights)
    dates: list[pd.Timestamp] = []
    for m in chosen_months:
        per = pd.Period(m, freq="M")
        start = per.to_timestamp()
        end = per.to_timestamp(how="end")
        dates.append(pd.Timestamp(start + pd.Timedelta(days=int(rng.integers(0, max(1, (end - start).days + 1))))))
    return dates

def generate(n_customers: int = 2600) -> tuple[pd.DataFrame, pd.DataFrame]:
    signup_dates = build_dates(n_customers)

    master_rows = []
    activity_rows = []
    customer_ids = [f"C{str(i).zfill(5)}" for i in range(1, n_customers + 1)]

    for cid, sdate in zip(customer_ids, signup_dates):
        region = rng.choice(REGIONS, p=REGION_PROBS)
        plan = rng.choice(PLANS, p=PLAN_PROBS)
        channel = rng.choice(CHANNELS, p=CHANNEL_PROBS)
        fee = PLAN_FEE[plan]

        base_sat = 3.35 + {"Basic": -0.18, "Pro": 0.08, "Business": 0.18, "Enterprise": 0.25}[plan]
        base_sat += {"Organic": 0.07, "Paid Search": -0.05, "Referral": 0.12, "Social": -0.02, "Email": 0.03}[channel]
        base_sat += {"North America": 0.08, "Europe": 0.05, "APAC": -0.02, "Latin America": -0.12, "MEA": -0.09}[region]
        init_sat = float(np.clip(rng.normal(base_sat, 0.45), 1.0, 5.0))

        support_propensity = 0.9 + {"Basic": 0.8, "Pro": 0.3, "Business": -0.1, "Enterprise": -0.2}[plan]
        support_propensity += {"Latin America": 0.2, "MEA": 0.15, "APAC": 0.05, "Europe": -0.05, "North America": -0.08}[region]
        support_propensity = max(0.1, support_propensity)

        churned = False
        churn_date = pd.NaT
        churn_reason = ""

        current_sat = init_sat
        months_active = 0
        cumulative_revenue = 0.0
        first_active_month = month_start(sdate)

        current_month = first_active_month
        monthly_usage_history = []

        while current_month <= SNAPSHOT and not churned:
            age_months = (current_month.year - first_active_month.year) * 12 + (current_month.month - first_active_month.month) + 1

            usage = max(0, rng.normal(PLAN_USAGE[plan] - 0.15 * max(0, age_months - 1), 1.9))
            if age_months <= 2:
                usage += 1.2
            if current_sat < 3.0:
                usage -= 1.0
            usage = max(0.0, usage)

            tickets_lambda = support_propensity + max(0, (3.5 - current_sat)) * 1.2 + (0.7 if plan == "Basic" else 0.0)
            tickets = int(rng.poisson(max(0.05, tickets_lambda)))
            payment_failures = int(rng.binomial(1, 0.035 + (0.02 if plan == "Basic" else 0.0) + (0.02 if current_sat < 3.0 else 0.0)))
            logins = int(max(0, rng.normal(11 + usage * 2.2, 2.6)))
            logins = min(logins, 35)

            current_sat = np.clip(current_sat + rng.normal(0, 0.18) - 0.09 * tickets + 0.02 * usage, 1.0, 5.0)
            if plan == "Basic" and age_months > 3:
                current_sat = np.clip(current_sat - 0.02, 1.0, 5.0)

            score = -3.1
            score += PLAN_EFFECT[plan] + REGION_EFFECT[region] + CHANNEL_EFFECT[channel]
            score += 0.55 * (3.2 - current_sat)
            score += 0.18 * max(0, 6 - usage)
            score += 0.22 * tickets
            score += 0.65 * payment_failures
            score += 0.02 * max(0, age_months - 2)
            score += 0.12 if age_months <= 2 else 0.0
            if age_months > 10:
                score += 0.12

            churn_prob = float(np.clip(1 / (1 + np.exp(-score)), 0.005, 0.32))

            upsell = 0
            if plan in ["Business", "Enterprise"]:
                upsell = int(max(0, rng.normal(8 if plan == "Business" else 18, 6)))
            if usage >= 11:
                upsell += int(rng.integers(0, 8))
            monthly_revenue = fee + upsell

            churn_event = 0
            if current_month < SNAPSHOT and age_months > 1 and rng.random() < churn_prob:
                churned = True
                churn_event = 1
                churn_date = current_month + pd.offsets.MonthEnd(0)
                reason_scores = {
                    "Pricing": 1.4 if plan in ["Basic", "Pro"] else 0.5,
                    "Low Usage": max(0, 6 - usage) + (0.3 if age_months > 4 else 0),
                    "Support Issues": tickets + (1.0 if current_sat < 3.0 else 0.0),
                    "Payment Failure": 1.5 * payment_failures + (0.6 if plan == "Basic" else 0),
                    "Feature Gaps": max(0, 3.2 - current_sat) + (0.5 if plan == "Pro" else 0),
                }
                churn_reason = max(reason_scores, key=reason_scores.get)

            activity_rows.append(
                {
                    "customer_id": cid,
                    "signup_date": sdate.date().isoformat(),
                    "cohort_month": first_active_month.strftime("%Y-%m"),
                    "activity_month": current_month.strftime("%Y-%m"),
                    "month_index": age_months - 1,
                    "region": region,
                    "plan": plan,
                    "acquisition_channel": channel,
                    "monthly_fee": fee,
                    "usage_sessions": round(usage, 1),
                    "support_tickets": tickets,
                    "payment_failures": payment_failures,
                    "login_count": logins,
                    "satisfaction_score": round(float(current_sat), 2),
                    "monthly_revenue": monthly_revenue,
                    "active_end_of_month": 0 if churn_event else 1,
                    "churn_event": churn_event,
                }
            )

            monthly_usage_history.append(usage)
            months_active += 1
            cumulative_revenue += monthly_revenue

            if churned:
                break
            current_month = (current_month + pd.offsets.MonthBegin(1)).normalize()

        master_rows.append(
            {
                "customer_id": cid,
                "signup_date": sdate.date().isoformat(),
                "signup_month": first_active_month.strftime("%Y-%m"),
                "region": region,
                "plan": plan,
                "acquisition_channel": channel,
                "monthly_fee": fee,
                "initial_satisfaction_score": round(init_sat, 2),
                "current_status": "Churned" if churned else "Active",
                "churn_date": churn_date.date().isoformat() if pd.notna(churn_date) else "",
                "churn_reason": churn_reason,
                "months_active": months_active,
                "customer_lifetime_revenue": round(cumulative_revenue, 2),
                "average_monthly_usage": round(float(np.mean(monthly_usage_history)), 2),
            }
        )

    return pd.DataFrame(master_rows), pd.DataFrame(activity_rows)

def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    master, activity = generate()
    master.to_csv(DATA_DIR / "customer_master.csv", index=False)
    activity.to_csv(DATA_DIR / "customer_monthly_activity.csv", index=False)
    print(f"Wrote {len(master)} customers and {len(activity)} customer-month rows to {DATA_DIR}")

if __name__ == "__main__":
    main()