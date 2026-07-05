"""
StreamFlix Customer Retention & Churn Dashboard
-------------------------------------------------
Interactive analytics dashboard for a simulated streaming subscription platform.

Run locally:
    pip install -r requirements.txt
    streamlit run app.py

Expects `streamflix_customers.csv` in the same folder. If missing, you'll be
prompted to upload a CSV with the same column structure.
"""

import os
import numpy as np
import pandas as pd
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(page_title="Churn & Retention Dashboard", page_icon="📉", layout="wide")

NAVY = "#1F3864"
BLUE = "#2E5EAA"
TEAL = "#1B998B"
ORANGE = "#F0913B"
RED = "#C94277"
PURPLE = "#6C63A5"
PALETTE = [BLUE, TEAL, ORANGE, RED, PURPLE]

st.markdown(
    """
    <style>
    .block-container {padding-top: 1.5rem; padding-bottom: 2rem;}
    [data-testid="stMetric"] {
        background-color: #F5F7FA; border: 1px solid #E3E8EF; border-radius: 10px;
        padding: 14px 16px 10px 16px;
    }
    [data-testid="stMetricLabel"] { font-size: 0.8rem; color: #595959; }
    [data-testid="stMetricValue"] { font-size: 1.5rem; color: #1F3864; }
    h1, h2, h3 { color: #1F3864; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data(path_or_buffer):
    df = pd.read_csv(path_or_buffer, parse_dates=["Signup Date", "Churn Date"])
    df["Signup Month"] = df["Signup Date"].dt.to_period("M").dt.to_timestamp()
    df["Signup Quarter"] = df["Signup Date"].dt.to_period("Q").astype(str)
    df["Churned"] = (df["Status"] == "Churned").astype(int)
    return df


DEFAULT_PATH = os.path.join(os.path.dirname(__file__), "streamflix_customers.csv")

if os.path.exists(DEFAULT_PATH):
    df_raw = load_data(DEFAULT_PATH)
else:
    st.title("📉 Customer Retention & Churn Dashboard")
    st.info("No `streamflix_customers.csv` found next to this script. Upload a CSV with the expected columns to continue.")
    uploaded = st.file_uploader("Upload customer data (CSV)", type=["csv"])
    if uploaded is None:
        st.stop()
    df_raw = load_data(uploaded)

# ---------------- Sidebar filters ----------------
st.sidebar.title("📉 Churn Dashboard")
st.sidebar.caption("Filter subscribers below — all views update live.")

min_date, max_date = df_raw["Signup Date"].min().date(), df_raw["Signup Date"].max().date()
date_range = st.sidebar.date_input("Signup date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date, end_date = min_date, max_date

plans = st.sidebar.multiselect("Plan", sorted(df_raw["Plan"].unique()), default=sorted(df_raw["Plan"].unique()))
regions = st.sidebar.multiselect("Region", sorted(df_raw["Region"].unique()), default=sorted(df_raw["Region"].unique()))
billing = st.sidebar.multiselect("Billing Cycle", sorted(df_raw["Billing Cycle"].unique()), default=sorted(df_raw["Billing Cycle"].unique()))
status_filter = st.sidebar.multiselect("Status", sorted(df_raw["Status"].unique()), default=sorted(df_raw["Status"].unique()))

st.sidebar.markdown("---")
st.sidebar.caption("Built with Streamlit + Plotly · Simulated data")

mask = (
    (df_raw["Signup Date"].dt.date >= start_date)
    & (df_raw["Signup Date"].dt.date <= end_date)
    & (df_raw["Plan"].isin(plans))
    & (df_raw["Region"].isin(regions))
    & (df_raw["Billing Cycle"].isin(billing))
    & (df_raw["Status"].isin(status_filter))
)
df = df_raw.loc[mask].copy()

if df.empty:
    st.warning("No customers match the current filters. Adjust the sidebar.")
    st.stop()

# ---------------- Header + KPIs ----------------
st.title("📉 Customer Retention & Churn Dashboard")
st.caption(f"Showing {len(df):,} customers signed up between {start_date} and {end_date}")

total = len(df)
churned = int((df.Status == "Churned").sum())
active = total - churned
churn_rate = churned / total if total else 0
avg_tenure = df["Tenure (Months)"].mean()
avg_tenure_churned = df.loc[df.Status == "Churned", "Tenure (Months)"].mean() if churned else 0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Customers", f"{total:,}")
k2.metric("Churn Rate", f"{churn_rate:.1%}")
k3.metric("Active", f"{active:,}")
k4.metric("Churned", f"{churned:,}")
k5.metric("Avg Tenure (Churned)", f"{avg_tenure_churned:.1f} mo")

st.markdown("---")

tab_retention, tab_segments, tab_drivers, tab_reasons, tab_data = st.tabs(
    ["📈 Retention & Survival", "🗂️ Segments", "⚠️ Churn Drivers", "💬 Churn Reasons", "🔎 Raw Data"]
)

# ---- Retention & Survival ----
with tab_retention:
    max_month = st.slider("Months to project cohort retention", 3, 24, 12)
    cohort_cutoff = df["Signup Date"].max() - pd.DateOffset(months=max_month)
    eligible = sorted(df.loc[df["Signup Date"] <= cohort_cutoff, "Signup Quarter"].unique())

    if eligible:
        fig = go.Figure()
        for i, q in enumerate(eligible):
            cohort = df[df["Signup Quarter"] == q]
            n0 = len(cohort)
            pts = [( (cohort["Tenure (Months)"] >= m).sum() / n0 * 100) for m in range(0, max_month + 1)]
            fig.add_trace(go.Scatter(x=list(range(0, max_month + 1)), y=pts, mode="lines+markers",
                                       name=q, line=dict(color=PALETTE[i % len(PALETTE)])))
        fig.update_layout(title="Retention Curves by Signup Cohort", xaxis_title="Months Since Signup",
                            yaxis_title="% Retained", height=480, margin=dict(t=50, l=10, r=10, b=10))
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Not enough mature cohorts in the current filter/window to plot retention curves. Try a shorter month projection or widen filters.")

    max_t = int(df["Tenure (Months)"].max())
    survival = [(df["Tenure (Months)"] >= m).sum() / len(df) * 100 for m in range(0, max_t + 1)]
    fig2 = px.area(x=list(range(0, max_t + 1)), y=survival)
    fig2.update_traces(line_color=BLUE, fillcolor="rgba(46,94,170,0.12)")
    fig2.update_layout(title="Overall Survival Curve", xaxis_title="Months Since Signup",
                         yaxis_title="% Still Subscribed", margin=dict(t=50, l=10, r=10, b=10))
    st.plotly_chart(fig2, use_container_width=True)

    fig3 = px.histogram(df, x="Tenure (Months)", color="Status", barmode="overlay", nbins=30,
                          color_discrete_map={"Churned": RED, "Active": TEAL}, opacity=0.65)
    fig3.update_layout(title="Tenure Distribution: Churned vs Active", margin=dict(t=50, l=10, r=10, b=10))
    st.plotly_chart(fig3, use_container_width=True)

# ---- Segments ----
with tab_segments:
    c1, c2 = st.columns(2)
    with c1:
        plan_churn = df.groupby("Plan")["Churned"].mean().reset_index()
        plan_churn["Churned"] *= 100
        fig = px.bar(plan_churn.sort_values("Churned", ascending=False), x="Plan", y="Churned",
                      color="Plan", color_discrete_sequence=PALETTE, text="Churned")
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig.update_layout(title="Churn Rate by Plan", showlegend=False, yaxis_title="Churn Rate (%)",
                            margin=dict(t=50, l=10, r=10, b=10))
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        billing_churn = df.groupby("Billing Cycle")["Churned"].mean().reset_index()
        billing_churn["Churned"] *= 100
        fig = px.bar(billing_churn.sort_values("Churned", ascending=False), x="Billing Cycle", y="Churned",
                      color="Billing Cycle", color_discrete_sequence=[RED, TEAL], text="Churned")
        fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
        fig.update_layout(title="Churn Rate by Billing Cycle", showlegend=False, yaxis_title="Churn Rate (%)",
                            margin=dict(t=50, l=10, r=10, b=10))
        st.plotly_chart(fig, use_container_width=True)

    region_churn = df.groupby("Region")["Churned"].mean().reset_index().sort_values("Churned", ascending=True)
    region_churn["Churned"] *= 100
    fig = px.bar(region_churn, x="Churned", y="Region", orientation="h", color_discrete_sequence=[PURPLE], text="Churned")
    fig.update_traces(texttemplate="%{text:.1f}%", textposition="outside")
    fig.update_layout(title="Churn Rate by Region", xaxis_title="Churn Rate (%)", margin=dict(t=50, l=10, r=10, b=10))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("**Plan × Region churn heatmap**")
    pivot = df.pivot_table(index="Plan", columns="Region", values="Churned", aggfunc="mean") * 100
    fig = px.imshow(pivot, text_auto=".1f", color_continuous_scale="Reds", aspect="auto")
    fig.update_layout(margin=dict(t=10, l=10, r=10, b=10))
    st.plotly_chart(fig, use_container_width=True)

# ---- Churn Drivers ----
with tab_drivers:
    df["Engagement Tier"] = pd.cut(df["Avg Watch Hours/Week"], bins=[-0.1, 2, 5, 12, 100],
                                     labels=["Very Low (<2h)", "Low (2-5h)", "Medium (5-12h)", "High (12h+)"])
    df["Support Tier"] = pd.cut(df["Support Tickets"], bins=[-1, 0, 1, 2, 100], labels=["0", "1", "2", "3+"])
    df["Payment Fail Tier"] = pd.cut(df["Payment Failures"], bins=[-1, 0, 1, 100], labels=["0", "1", "2+"])

    c1, c2, c3 = st.columns(3)
    for col, tier_col, title, color in zip(
        [c1, c2, c3],
        ["Engagement Tier", "Support Tier", "Payment Fail Tier"],
        ["Churn by Engagement", "Churn by Support Tickets", "Churn by Payment Failures"],
        [BLUE, ORANGE, RED],
    ):
        data = df.groupby(tier_col, observed=True)["Churned"].mean().reset_index()
        data["Churned"] *= 100
        fig = px.bar(data, x=tier_col, y="Churned", color_discrete_sequence=[color], text="Churned")
        fig.update_traces(texttemplate="%{text:.0f}%", textposition="outside")
        fig.update_layout(title=title, yaxis_title="Churn Rate (%)", margin=dict(t=50, l=10, r=10, b=10), height=380)
        col.plotly_chart(fig, use_container_width=True)

    st.markdown("**Engagement vs Tenure scatter (colored by churn status)**")
    sample = df.sample(min(2000, len(df)), random_state=1)
    fig = px.scatter(sample, x="Tenure (Months)", y="Avg Watch Hours/Week", color="Status",
                       color_discrete_map={"Churned": RED, "Active": TEAL}, opacity=0.55)
    fig.update_layout(margin=dict(t=10, l=10, r=10, b=10))
    st.plotly_chart(fig, use_container_width=True)

# ---- Churn Reasons ----
with tab_reasons:
    churned_df = df[df.Status == "Churned"]
    if churned_df.empty:
        st.info("No churned customers in the current filter selection.")
    else:
        reason_counts = churned_df["Churn Reason"].value_counts().reset_index()
        reason_counts.columns = ["Reason", "Customers"]
        fig = px.bar(reason_counts.sort_values("Customers"), x="Customers", y="Reason", orientation="h",
                      color_discrete_sequence=[TEAL], text="Customers")
        fig.update_traces(textposition="outside")
        fig.update_layout(title="Churn Reasons", margin=dict(t=50, l=10, r=10, b=10), height=420)
        st.plotly_chart(fig, use_container_width=True)

        c1, c2 = st.columns(2)
        with c1:
            reason_by_plan = churned_df.groupby(["Plan", "Churn Reason"]).size().reset_index(name="Count")
            fig = px.bar(reason_by_plan, x="Plan", y="Count", color="Churn Reason", barmode="stack",
                          color_discrete_sequence=PALETTE)
            fig.update_layout(title="Churn Reasons by Plan", margin=dict(t=50, l=10, r=10, b=10))
            st.plotly_chart(fig, use_container_width=True)
        with c2:
            fig = px.pie(reason_counts, names="Reason", values="Customers", hole=0.45,
                          color_discrete_sequence=PALETTE)
            fig.update_traces(textinfo="percent+label")
            fig.update_layout(title="Reason Share", margin=dict(t=50, l=10, r=10, b=10))
            st.plotly_chart(fig, use_container_width=True)

# ---- Raw Data ----
with tab_data:
    st.markdown(f"**{len(df):,} rows** match the current filters.")
    st.dataframe(df.drop(columns=["Signup Month", "Signup Quarter", "Churned"], errors="ignore"),
                  use_container_width=True, height=450)
    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Download filtered data as CSV", csv, "filtered_streamflix_customers.csv", "text/csv")
