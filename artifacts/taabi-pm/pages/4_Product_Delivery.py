import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import get_data, apply_global_filters
from utils.kpi_calculator import calculate_kpis
from utils.charts import delivery_trend, bug_trend, fig_layout
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

st.set_page_config(page_title="Product Delivery | Taabi", layout="wide")
st.markdown("""
<style>
.block-container{padding-top:1rem!important}
.kpi-mini{background:white;border-radius:10px;padding:14px;box-shadow:0 2px 8px rgba(21,101,192,0.10);text-align:center}
.kpi-mini-label{font-size:10px;color:#78909C;text-transform:uppercase;font-weight:600}
.kpi-mini-val{font-size:22px;font-weight:700;color:#1565C0}
</style>""", unsafe_allow_html=True)

df = apply_global_filters(get_data())
kpis = calculate_kpis(df)

st.markdown("## 🚀 Product Delivery")

done_df = df[df["is_done"]] if "is_done" in df.columns else pd.DataFrame()
bugs_df = df[df["is_bug"]] if "is_bug" in df.columns else pd.DataFrame()
bugs_open = bugs_df[bugs_df["is_open"]] if "is_open" in bugs_df.columns else pd.DataFrame()
bugs_done = bugs_df[bugs_df["is_done"]] if "is_done" in bugs_df.columns else pd.DataFrame()

features_released = done_df[~done_df["is_bug"]].shape[0] if "is_bug" in done_df.columns else done_df.shape[0]
features_delayed = df[df["is_open"] & ~df["is_bug"]].shape[0] if "is_bug" in df.columns else 0
prod_bugs = len(bugs_open)
defect_leakage = kpis["defect_leakage"]

uat_rate = round((done_df.shape[0] / max(1, len(df))) * 100, 1)
release_health = round(100 - defect_leakage - kpis["reopened_pct"], 1)
release_health = max(0, min(100, release_health))

col1, col2, col3, col4, col5, col6 = st.columns(6)
metrics = [
    ("Features Released", features_released),
    ("Features Delayed", features_delayed),
    ("Production Bugs", prod_bugs),
    ("Defect Leakage", f"{defect_leakage}%"),
    ("UAT Acceptance", f"{uat_rate}%"),
    ("Release Health", f"{release_health:.0f}/100"),
]
for col, (label, val) in zip([col1, col2, col3, col4, col5, col6], metrics):
    with col:
        st.markdown(f'<div class="kpi-mini"><div class="kpi-mini-label">{label}</div><div class="kpi-mini-val">{val}</div></div>', unsafe_allow_html=True)

st.markdown("---")

col_a, col_b = st.columns(2)
with col_a:
    fig = delivery_trend(df)
    st.plotly_chart(fig, use_container_width=True, config={"toImageButtonOptions": {"filename": "delivery_trend"}})
with col_b:
    fig2 = bug_trend(df)
    st.plotly_chart(fig2, use_container_width=True, config={"toImageButtonOptions": {"filename": "bug_trend"}})

col_c, col_d = st.columns(2)
with col_c:
    if "release" in df.columns:
        rel_quality = df.groupby("release").agg(
            total=("issue_key", "count"),
            done=("is_done", "sum"),
            bugs=("is_bug", "sum"),
        ).reset_index()
        rel_quality["quality_score"] = ((rel_quality["done"] / rel_quality["total"].replace(0, 1)) *
                                         (1 - rel_quality["bugs"] / rel_quality["total"].replace(0, 1)) * 100).round(1)
        fig3 = go.Figure(go.Bar(
            x=rel_quality["release"], y=rel_quality["quality_score"],
            marker_color=["#2E7D32" if s >= 80 else "#F57F17" if s >= 60 else "#C62828" for s in rel_quality["quality_score"]],
            text=rel_quality["quality_score"].astype(str) + "%", textposition="outside"
        ))
        fig3.add_hline(y=80, line_dash="dash", line_color="#2E7D32", annotation_text="Target 80%")
        fig3.update_yaxes(range=[0, 110], title="Quality Score")
        fig3 = fig_layout(fig3, "Release Quality Score")
        st.plotly_chart(fig3, use_container_width=True)

with col_d:
    if "sprint" in df.columns:
        sprint_quality = df.groupby("sprint").agg(
            total=("issue_key", "count"),
            bugs=("is_bug", "sum"),
        ).reset_index()
        sprint_quality["bug_rate"] = (sprint_quality["bugs"] / sprint_quality["total"].replace(0, 1) * 100).round(1)
        fig4 = go.Figure()
        fig4.add_trace(go.Scatter(
            x=sprint_quality["sprint"], y=sprint_quality["bug_rate"],
            mode="lines+markers", line=dict(color="#C62828", width=2.5),
            marker=dict(size=8), name="Bug Rate %",
            fill="tozeroy", fillcolor="rgba(198,40,40,0.07)"
        ))
        fig4.add_hline(y=10, line_dash="dash", line_color="#F57F17", annotation_text="Threshold 10%")
        fig4.update_yaxes(title="Bug Rate %")
        fig4 = fig_layout(fig4, "Defect Leakage Trend")
        st.plotly_chart(fig4, use_container_width=True)

st.markdown("---")
st.markdown("#### Delivered Items")
done_display = done_df[[c for c in ["issue_key", "summary", "issue_type", "priority",
                                     "assignee", "sprint", "story_points", "resolved"] if c in done_df.columns]]
st.dataframe(done_display.head(50), use_container_width=True, hide_index=True)
