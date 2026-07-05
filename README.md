# Customer Retention & Churn Analysis — StreamFlix (Simulated Streaming Platform)

Client-ready churn analysis built as part of a data analytics internship task. Simulates
8,000 subscribers to a streaming subscription platform ("StreamFlix") and analyzes retention
patterns, churn drivers, and stated churn reasons, then delivers a formal report and an
interactive dashboard.

> **Note on the data:** Netflix does not publish real churn data, and even the closest
> public "streaming churn" datasets on Kaggle are themselves synthetic. Rather than
> mislabel synthetic data as real, this project builds a transparent simulated dataset
> using a month-by-month survival model with realistic churn dynamics (early-lifecycle
> attrition, engagement decay, support friction, payment failures) — the same statistical
> realism as those datasets, without the ambiguity.

## 📁 Contents

| File | Description |
|---|---|
| `streamflix_customers.csv` | Simulated dataset — 8,000 customers with signup date, plan, billing cycle, region, engagement, support tickets, payment failures, churn status/date/reason |
| `StreamFlix_Churn_Analysis_Report.docx` | Full client-ready report: KPIs, cohort retention curves, survival analysis, churn drivers, stated reasons, and 7 recommendations |
| `charts/` | All charts used in the report, exported as standalone PNGs |
| `dashboard/app.py` | Interactive Python (Streamlit + Plotly) dashboard — filter by plan, region, billing cycle, status; cohort retention curves, churn driver breakdowns, churn reasons, raw data export |
| `dashboard/requirements.txt` | Python dependencies for the dashboard |

## 📊 Key Findings

- **Overall churn rate:** 42.6% across 8,000 simulated subscribers
- **Highest-risk window:** the first 60 days after signup — steepest drop-off of any period
- **Plan effect:** Basic-plan churn (47.7%) is notably higher than Premium (39.3%), despite Premium costing more
- **Billing effect:** Annual-billing customers churn far less than monthly customers — one of the clearest actionable levers
- **Top behavioral drivers:** low content engagement (<2 hrs/week), rising support tickets, and payment failures each show a strong, near-linear relationship with churn
- **Top stated reasons:** "Low usage" and "Price too high" account for the largest share of churn, followed by payment failures

## 🎯 Top Recommendations

1. Redesign the first-60-days onboarding flow to target the steepest drop-off window
2. Incentivize annual billing to lock in lower-churn commitment
3. Build a real-time engagement risk score to flag at-risk accounts before cancellation
4. Fix payment failures proactively (smarter retry logic, card-expiration reminders)
5. Investigate Basic-plan value perception vs. Premium
6. Launch a loyalty touchpoint around the 18–24 month renewal-fatigue window
7. Route customers with 2+ support tickets to a proactive retention specialist

## 🚀 Running the Dashboard

```bash
cd dashboard
pip install -r requirements.txt
streamlit run app.py
```

The app looks for `streamflix_customers.csv` in the same folder (already included). It opens
at `http://localhost:8501` with sidebar filters (signup date range, plan, region, billing
cycle, status) and five tabs: Retention & Survival, Segments, Churn Drivers, Churn Reasons,
and Raw Data (with CSV export).

To deploy it publicly for free, push this repo to GitHub and deploy via
[Streamlit Community Cloud](https://share.streamlit.io) — point it at `dashboard/app.py`.

## 🛠️ Methodology & Tools

- **Data generation:** Python (numpy, pandas) — month-by-month survival simulation with a
  bathtub-shaped hazard function (elevated churn risk in months 1–2, stable through month 12,
  rising again after 18–24 months), modulated by plan tier, billing cycle, engagement,
  support tickets, payment failures, and discounts
- **Analysis & visualization:** Python (pandas, matplotlib for the static report; Plotly for
  the interactive dashboard)
- **Report:** Generated as a formatted Word document (docx)

To adapt this for a real company's data, replace `streamflix_customers.csv` with an actual
subscription/usage export (mapped to the same column structure) — no other changes required.
