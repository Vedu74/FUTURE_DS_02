# Retention Analysis Report

## Executive Summary
This project analyzes a synthetic subscription SaaS customer base of **2,600 customers** and **14,453 customer-month records**. The business generated **$638,337** in recurring revenue over the modeled period. Overall churn was **47.7%**, with churned customers staying for an average of **5.2 months**.

## Key Metrics
- Active customers: **1,361**
- Churned customers: **1,239**
- Overall churn rate: **47.7%**
- Avg lifetime of churned customers: **5.2 months**
- Avg lifetime of active customers: **5.9 months**
- 3-month average retention: **66.4%**
- 6-month average retention: **36.9%**
- 12-month average retention: **9.7%**

## Findings
1. **Plan matters.** The **Basic** plan had the highest churn rate at **69.3%**, while the Premium tiers performed materially better.
2. **Retention is weakest in specific regions.** **Latin America** had the highest churn at **53.3%**.
3. **Support experience is the main churn reason.** **Support Issues** was the leading reason, representing **66.6%** of all churned customers.
4. **Low satisfaction and low usage are strong risk signals.** Customers with very low satisfaction churned far more often than customers in the top satisfaction band.
5. **Cohort retention declines steadily.** Average retention drops from **100% at signup** to about **36.9% by month 6** and **9.7% by month 12**.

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
