import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import get_data, apply_global_filters
from utils.charts import roadmap_gantt, fig_layout
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

st.set_page_config(page_title="Roadmap Tracker | Taabi", layout="wide")
st.markdown("""
<style>
.block-container{padding-top:1rem!important}
.status-pill{display:inline-block;padding:3px 12px;border-radius:20px;font-size:11px;font-weight:700;letter-spacing:0.3px}
.on-track{background:#E8F5E9;color:#2E7D32}
.at-risk{background:#FFF8E1;color:#F57F17}
.delayed{background:#FFEBEE;color:#C62828}
</style>""", unsafe_allow_html=True)

df = apply_global_filters(get_data())

st.markdown("## 🗺️ Roadmap Tracker")

if "epic" not in df.columns:
    st.warning("No epic/feature data found. Please upload a Jira export with Epic Link or Epic Name.")
    st.stop()

epics = df.groupby("epic").agg(
    owner=("assignee", lambda x: x.mode()[0] if len(x) > 0 else "—"),
    priority=("priority", lambda x: x.mode()[0] if len(x) > 0 else "P2"),
    sprint_target=("sprint", lambda x: x.max() if len(x) > 0 else "—"),
    total=("issue_key", "count"),
    done=("is_done", "sum"),
    blocked=("is_blocked", "sum"),
    start=("created", "min"),
    end=("resolved", "max"),
).reset_index()

epics["progress"] = (epics["done"] / epics["total"].replace(0, 1) * 100).round(1)

def classify_status(row):
    if row["progress"] >= 80:
        return "On Track"
    elif row["blocked"] > 0 or row["progress"] < 40:
        return "Delayed"
    return "At Risk"

epics["status"] = epics.apply(classify_status, axis=1)

on_track = (epics["status"] == "On Track").sum()
at_risk = (epics["status"] == "At Risk").sum()
delayed = (epics["status"] == "Delayed").sum()
in_progress = (epics["total"] - epics["done"]).sum()

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Total Features", len(epics))
with col2:
    st.metric("🟢 On Track", int(on_track))
with col3:
    st.metric("🟡 At Risk", int(at_risk))
with col4:
    st.metric("🔴 Delayed", int(delayed))

st.markdown("---")

tab1, tab2, tab3 = st.tabs(["📊 Roadmap Table", "📅 Timeline View", "🔥 Delivery Heatmap"])

with tab1:
    def status_pill(s):
        css = {"On Track": "on-track", "At Risk": "at-risk", "Delayed": "delayed"}.get(s, "at-risk")
        return f'<span class="status-pill {css}">{s}</span>'

    display = epics[["epic", "owner", "priority", "sprint_target", "status", "progress", "done", "total"]].copy()
    display.columns = ["Feature", "Owner", "Priority", "Sprint Target", "Status", "Progress %", "Done", "Total"]

    for _, row in display.iterrows():
        cols = st.columns([3, 2, 1, 2, 2, 2, 1, 1])
        cols[0].write(row["Feature"])
        cols[1].write(row["Owner"])
        cols[2].write(row["Priority"])
        cols[3].write(row["Sprint Target"])
        cols[4].markdown(status_pill(row["Status"]), unsafe_allow_html=True)
        cols[5].progress(int(row["Progress %"]) / 100)
        cols[6].write(f'{row["Done"]}')
        cols[7].write(f'{row["Total"]}')

with tab2:
    fig = roadmap_gantt(df)
    st.plotly_chart(fig, use_container_width=True, config={"toImageButtonOptions": {"filename": "roadmap"}})

    st.markdown("##### Upcoming Milestones")
    upcoming = epics[epics["status"] != "On Track"][["epic", "sprint_target", "status", "progress"]].head(10)
    upcoming.columns = ["Feature", "Sprint Target", "Status", "Progress %"]
    st.dataframe(upcoming, use_container_width=True, hide_index=True)

with tab3:
    if "sprint" in df.columns and "epic" in df.columns:
        pivot = df.groupby(["sprint", "epic"])["is_done"].mean().reset_index()
        pivot["is_done"] = (pivot["is_done"] * 100).round(1)
        try:
            heatmap_data = pivot.pivot(index="epic", columns="sprint", values="is_done").fillna(0)
            fig_heat = go.Figure(go.Heatmap(
                z=heatmap_data.values,
                x=heatmap_data.columns.tolist(),
                y=heatmap_data.index.tolist(),
                colorscale=[[0, "#FFEBEE"], [0.5, "#FFF8E1"], [1, "#E8F5E9"]],
                text=heatmap_data.values,
                texttemplate="%{text:.0f}%",
                showscale=True,
                colorbar=dict(title="Completion %"),
            ))
            fig_heat = fig_layout(fig_heat, "Feature Completion Heatmap by Sprint", height=420)
            st.plotly_chart(fig_heat, use_container_width=True)
        except Exception:
            st.info("Heatmap requires overlapping sprint and epic data.")
    else:
        st.info("Heatmap requires both Sprint and Epic data.")

    st.markdown("##### Feature Progress Tracker")
    prog_fig = go.Figure()
    for _, row in epics.sort_values("progress").iterrows():
        color = "#2E7D32" if row["status"] == "On Track" else "#F57F17" if row["status"] == "At Risk" else "#C62828"
        prog_fig.add_trace(go.Bar(
            x=[row["progress"]], y=[row["epic"]], orientation="h",
            marker_color=color, name=row["epic"], showlegend=False,
            text=f'{row["progress"]}%', textposition="outside"
        ))
    prog_fig.add_vline(x=75, line_dash="dash", line_color="#78909C", annotation_text="75%")
    prog_fig.update_xaxes(range=[0, 115], title="Completion %")
    prog_fig = fig_layout(prog_fig, "Feature Progress Tracker", height=max(350, len(epics) * 35))
    st.plotly_chart(prog_fig, use_container_width=True)
