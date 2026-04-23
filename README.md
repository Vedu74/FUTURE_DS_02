# Data Science & Analytics – Task 2
## Customer Retention & Churn Analysis

This project is built for the Future Interns **Data Science & Analytics** track, aligned with the task brief on **customer retention, churn patterns, cohort analysis, and lifetime trends**. 
#  📊 FUTURE_DS_02 — Customer Retention & Churn Analysis
## 📌 Project Overview

This project analyzes customer behavior for a subscription-based business to identify churn patterns, retention drivers, and customer lifetime trends.

The goal is to move beyond basic analysis and provide actionable business insights that help reduce customer churn and improve long-term growth.

#  🎯 Objective

To answer key business questions:

Why are customers leaving the platform?
Which customer segments are most likely to churn?
How long do customers stay active?
What actions can improve customer retention?
🛠️ Tools Used
Power BI — Dashboard creation & business storytelling
Microsoft Excel — Data cleaning and preprocessing

## Project Goal
Analyze customer and subscription data to answer:
- Why are customers leaving?
- Which customer segments are most likely to churn?
- How long do customers stay active?
- What actions can improve retention?

## What’s Included
- `data/customer_master.csv`
- `data/customer_monthly_activity.csv`
- `data/cohort_retention_table.csv`
- `src/generate_data.py`
- `src/analyze_retention.py`
- `app.py` Streamlit dashboard
- `outputs/charts/` visual analytics
- `reports/retention_analysis_report.md`

## Key Results from This Project
- Total customers: **2,600**
- Churned customers: **1,241**
- Active customers: **1,359**
- Overall churn rate: **47.7%**
- Average lifetime of churned customers: **5.24 months**
- Top churn reason: **Support Issues**
- Highest churn plan: **Basic**
- Highest churn region: **MEA**

## Main Insights
- The **Basic** plan has the highest churn rate, showing that price-sensitive users are more likely to leave.
- **Support Issues** are the biggest churn driver.
- Lower satisfaction and lower product usage correlate with higher churn.
- Retention drops gradually across cohorts, so early lifecycle engagement is important.
- Regions such as **MEA** need better customer success coverage.

## Recommendations
1. Strengthen onboarding in the first 60 days.
2. Fix support bottlenecks and route high-risk tickets faster.
3. Trigger retention campaigns for low-usage customers.
4. Review pricing and value communication for Basic-plan users.
5. Localize retention actions for high-churn regions.

## How to Run
```bash
pip install -r requirements.txt
python src/generate_data.py
python src/analyze_retention.py
streamlit run app.py
```

## Dashboard
The dashboard is implemented in streamlit.
#  📊 Dashboard Overview

The Power BI dashboard is designed for business decision-makers and consists of 4 key sections:

1️⃣ Executive Overview
Total Customers
Active vs Churned Customers
Churn Rate & Retention Rate
Revenue trends
Churn by region and plan

👉 Provides a high-level health check of the business

2️⃣ Cohort Retention Analysis
Customer retention by signup month
Cohort-based retention trends

👉 Identifies how long customers stay and where drop-offs occur

3️⃣ Churn Drivers Analysis
Churn reasons
Usage vs churn relationship
Support tickets vs churn

👉 Explains why customers are leaving

4️⃣ Segment Analysis
Churn by plan, region, and acquisition channel
Customer lifetime by segment

👉 Highlights high-risk and high-value customer segments

##  📈 Key Metrics
Churn Rate
Retention Rate
Customer Lifetime (Tenure)
Monthly Revenue
Cohort Retention
Usage & Engagement Metrics
##  🔍 Key Insights
Customer churn is highest during the early lifecycle stage
Low engagement users are significantly more likely to churn
Basic plan customers show higher churn rates compared to premium users
Increased support interactions correlate with higher churn probability
Certain acquisition channels bring lower-retention customers
##  💡 Recommendations
Improve onboarding experience for new users
Target low-usage customers with engagement campaigns
Optimize pricing/value communication for Basic plan users
Reduce support friction for at-risk customers
Focus marketing spend on high-retention acquisition channels
Monitor churn trends regularly with data-driven dashboards
📄 Deliverables
✅ Power BI Dashboard (.pbix)
✅ Dashboard Screenshots
✅ Retention Analysis Report
✅ Business Insights & Recommendations
✅ Cleaned Dataset & Documentation
##  🚀 Business Impact

This project demonstrates how data analytics can:

Improve customer retention strategies
Increase customer lifetime value
Reduce revenue loss due to churn
Enable data-driven decision making

