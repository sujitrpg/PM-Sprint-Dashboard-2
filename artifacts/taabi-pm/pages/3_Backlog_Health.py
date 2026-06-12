import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import get_data, apply_global_filters
from utils.charts import (priority_distribution, status_distribution,
                           issue_type_distribution, backlog_aging)
import pandas as pd

st.set_page_config(page_title="Backlog Health | Taabi", layout="wide")
st.markdown("""
<style>
.block-container{padding-top:1rem!important}
.kpi-mini{background:white;border-radius:10px;padding:14px;box-shadow:0 2px 8px rgba(21,101,192,0.10);text-align:center}
.kpi-mini-label{font-size:10px;color:#78909C;text-transform:uppercase;font-weight:600}
.kpi-mini-val{font-size:22px;font-weight:700;color:#1565C0}
</style>""", unsafe_allow_html=True)

df = apply_global_filters(get_data())

st.markdown("## 📋 Backlog Health")

open_df = df[df["is_open"]] if "is_open" in df.columns else df
total_backlog = len(open_df)

ready = 0
awaiting_prd = 0
pending_est = 0
blocked = df["is_blocked"].sum() if "is_blocked" in df.columns else 0

if "story_points" in df.columns:
    ready = open_df[open_df["story_points"] > 0].shape[0]
    pending_est = open_df[open_df["story_points"] == 0].shape[0]

if "labels" in df.columns:
    awaiting_prd = open_df[open_df["labels"].str.contains("prd|awaiting", case=False, na=False)].shape[0]

col1, col2, col3, col4, col5 = st.columns(5)
metrics = [
    ("Total Backlog", total_backlog),
    ("Ready for Sprint", ready),
    ("Awaiting PRD", awaiting_prd),
    ("Pending Estimation", pending_est),
    ("Blocked Items", int(blocked)),
]
for col, (label, val) in zip([col1, col2, col3, col4, col5], metrics):
    with col:
        st.markdown(f'<div class="kpi-mini"><div class="kpi-mini-label">{label}</div><div class="kpi-mini-val">{val}</div></div>', unsafe_allow_html=True)

st.markdown("---")

col_a, col_b = st.columns(2)
with col_a:
    fig = priority_distribution(open_df)
    st.plotly_chart(fig, use_container_width=True, config={"toImageButtonOptions": {"filename": "priority_dist"}})
with col_b:
    fig2 = backlog_aging(df)
    st.plotly_chart(fig2, use_container_width=True, config={"toImageButtonOptions": {"filename": "backlog_aging"}})

col_c, col_d = st.columns(2)
with col_c:
    fig3 = status_distribution(df)
    st.plotly_chart(fig3, use_container_width=True, config={"toImageButtonOptions": {"filename": "status_dist"}})
with col_d:
    fig4 = issue_type_distribution(df)
    st.plotly_chart(fig4, use_container_width=True, config={"toImageButtonOptions": {"filename": "type_dist"}})

st.markdown("---")
st.markdown("#### Backlog Drill-Down")

col_filter1, col_filter2 = st.columns(2)
with col_filter1:
    if "priority" in df.columns:
        pri_filter = st.multiselect("Filter by Priority", df["priority"].dropna().unique().tolist())
with col_filter2:
    if "status" in df.columns:
        status_filter = st.multiselect("Filter by Status", df["status"].dropna().unique().tolist())

drill_df = open_df.copy()
if "priority" in df.columns and pri_filter:
    drill_df = drill_df[drill_df["priority"].isin(pri_filter)]
if "status" in df.columns and status_filter:
    drill_df = drill_df[drill_df["status"].isin(status_filter)]

display_cols = [c for c in ["issue_key", "summary", "issue_type", "status", "priority",
                              "assignee", "sprint", "story_points", "created"] if c in drill_df.columns]
st.dataframe(drill_df[display_cols].head(100), use_container_width=True, hide_index=True)
st.caption(f"Showing {min(100, len(drill_df))} of {len(drill_df)} backlog items")
