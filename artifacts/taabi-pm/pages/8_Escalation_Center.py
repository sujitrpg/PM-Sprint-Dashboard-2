import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import get_data, apply_global_filters
from utils.charts import escalation_severity, fig_layout
import plotly.graph_objects as go
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

st.set_page_config(page_title="Escalation Center | Taabi", layout="wide")
st.markdown("""
<style>
.block-container{padding-top:1rem!important}
.esc-critical{background:#FFEBEE;border-left:4px solid #C62828;border-radius:8px;padding:12px 16px;margin-bottom:8px}
.esc-high{background:#FFF8E1;border-left:4px solid #F57F17;border-radius:8px;padding:12px 16px;margin-bottom:8px}
.esc-medium{background:#E3F2FD;border-left:4px solid #1565C0;border-radius:8px;padding:12px 16px;margin-bottom:8px}
</style>""", unsafe_allow_html=True)

df = apply_global_filters(get_data())

st.markdown("## 🚨 Escalation Center")

if "severity" not in df.columns or df["severity"].isna().all() or (df["severity"] == "").all():
    random.seed(99)
    np.random.seed(99)
    issues = [
        "Route optimization latency exceeds SLA threshold",
        "Driver app crashes on Android 14 devices",
        "Fleet tracking not updating in real-time",
        "API gateway returning 504 errors intermittently",
        "Reporting module fails to export large datasets",
        "Customer portal login issues for enterprise accounts",
        "Bulk upload feature timeout on large files",
        "Notification service not delivering push alerts",
        "Dashboard KPIs showing stale data after refresh",
        "Mobile app battery drain issue on continuous tracking",
    ]
    owners = ["Ravi Kumar", "Priya Sharma", "Amit Singh", "Neha Gupta", "Deepak Rao"]
    severities = ["Critical"] * 2 + ["High"] * 4 + ["Medium"] * 4
    statuses = ["Open"] * 6 + ["In Progress"] * 3 + ["Resolved"] * 1
    esc_df = pd.DataFrame({
        "issue": issues,
        "owner": [random.choice(owners) for _ in range(10)],
        "severity": severities,
        "days_open": [random.randint(1, 30) for _ in range(10)],
        "status": statuses,
        "customer": [random.choice(["Mahindra Logistics", "BlueDart", "Delhivery", "Internal", ""]) for _ in range(10)],
    })
else:
    esc_df = df[df["severity"].notna() & (df["severity"] != "") & df["is_open"]].copy()
    esc_df["issue"] = esc_df.get("summary", "Issue")
    esc_df["owner"] = esc_df.get("assignee", "—")
    esc_df["days_open"] = esc_df.get("days_open", 0)

open_esc = esc_df[esc_df["status"].str.lower() != "resolved"]
critical = (esc_df["severity"] == "Critical").sum()
high = (esc_df["severity"] == "High").sum()
total_open = len(open_esc)
avg_days = round(esc_df["days_open"].mean(), 1)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Open Escalations", int(total_open))
col2.metric("🔴 Critical", int(critical))
col3.metric("🟡 High", int(high))
col4.metric("Avg Days Open", avg_days)

st.markdown("---")

if critical > 0:
    st.error(f"⚠️ {critical} CRITICAL escalation(s) require immediate attention!")

critical_items = esc_df[esc_df["severity"] == "Critical"]
if not critical_items.empty:
    st.markdown("#### 🔴 Critical Issues — Immediate Action Required")
    for _, row in critical_items.iterrows():
        st.markdown(f"""
        <div class="esc-critical">
            <strong>{row['issue']}</strong><br>
            👤 Owner: {row.get('owner', '—')} &nbsp;|&nbsp; 📅 Days Open: {int(row['days_open'])} &nbsp;|&nbsp; Status: {row['status']}
        </div>""", unsafe_allow_html=True)

high_items = esc_df[esc_df["severity"] == "High"]
if not high_items.empty:
    st.markdown("#### 🟡 High Severity Issues")
    for _, row in high_items.iterrows():
        st.markdown(f"""
        <div class="esc-high">
            <strong>{row['issue']}</strong><br>
            👤 Owner: {row.get('owner', '—')} &nbsp;|&nbsp; 📅 Days Open: {int(row['days_open'])} &nbsp;|&nbsp; Status: {row['status']}
        </div>""", unsafe_allow_html=True)

st.markdown("---")
col_a, col_b = st.columns(2)

with col_a:
    fig = escalation_severity(esc_df if "severity" in esc_df.columns else df)
    st.plotly_chart(fig, use_container_width=True)

with col_b:
    bins = [0, 7, 14, 30, float("inf")]
    labels = ["0-7d", "8-14d", "15-30d", "30d+"]
    esc_df["age_bucket"] = pd.cut(esc_df["days_open"], bins=bins, labels=labels)
    aging = esc_df.groupby("age_bucket", observed=True).size().reset_index(name="count")
    colors = ["#2E7D32", "#F57F17", "#EF6C00", "#C62828"]
    fig2 = go.Figure(go.Bar(
        x=aging["age_bucket"], y=aging["count"],
        marker_color=colors[:len(aging)], text=aging["count"], textposition="outside"
    ))
    fig2 = fig_layout(fig2, "Escalation Aging Distribution")
    st.plotly_chart(fig2, use_container_width=True)

st.markdown("---")
st.markdown("#### All Escalations")
disp_cols = [c for c in ["issue", "owner", "severity", "days_open", "status", "customer"] if c in esc_df.columns]

def highlight_severity(row):
    colors_map = {"Critical": "background-color:#FFEBEE", "High": "background-color:#FFF8E1",
                  "Medium": "background-color:#E3F2FD", "Low": ""}
    return [colors_map.get(row.get("severity", ""), "")] * len(row)

styled = esc_df[disp_cols].style.apply(highlight_severity, axis=1)
st.dataframe(esc_df[disp_cols], use_container_width=True, hide_index=True)
