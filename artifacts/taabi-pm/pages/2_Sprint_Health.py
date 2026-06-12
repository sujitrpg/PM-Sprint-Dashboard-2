import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.data_loader import get_data, apply_global_filters
from utils.kpi_calculator import get_sprint_metrics
from utils.charts import (burndown_chart, velocity_trend, sprint_predictability_chart,
                           first_time_right_chart, fig_layout)
from utils.styles import apply_styles, hero, section_header, kpi_card, divider
import plotly.graph_objects as go

st.set_page_config(page_title="Sprint Health | Taabi", layout="wide")
apply_styles()

df = apply_global_filters(get_data())
sprint_metrics = get_sprint_metrics(df)

hero("🏃 Sprint Health",
     "Burndown · Velocity · Predictability · First-Time-Right",
     "Sprints Tracked", str(len(sprint_metrics)))

if sprint_metrics.empty:
    st.warning("No sprint data found. Upload a Jira export with sprint information.")
    st.stop()

last = sprint_metrics.iloc[-1]
prev = sprint_metrics.iloc[-2] if len(sprint_metrics) >= 2 else None

# ── Top KPIs ──────────────────────────────────────────────────────────────
c1, c2, c3, c4, c5, c6 = st.columns(6)
vel_delta = int(last["velocity"] - prev["velocity"]) if prev is not None else 0

with c1: kpi_card("Velocity", int(last["velocity"]), "SP", "⚡",
                  "green" if last["velocity"] >= 30 else "amber")
with c2: kpi_card("Predictability", last["predictability"], "%", "🎯",
                  "green" if last["predictability"] >= 85 else "amber" if last["predictability"] >= 70 else "red",
                  "On Track" if last["predictability"] >= 85 else "At Risk" if last["predictability"] >= 70 else "Off Track")
with c3: kpi_card("OTIF", last["otif"], "%", "🚀",
                  "green" if last["otif"] >= 90 else "amber" if last["otif"] >= 75 else "red",
                  "On Track" if last["otif"] >= 90 else "At Risk")
with c4: kpi_card("First Time Right", last["first_time_right"], "%", "✅",
                  "green" if last["first_time_right"] >= 90 else "amber")
with c5: kpi_card("SP Planned", int(last["sp_planned"]), "", "📋", "blue")
with c6: kpi_card("SP Delivered", int(last["sp_done"]), "", "📦",
                  "green" if last["sp_done"] >= last["sp_planned"] * 0.9 else "amber")

divider()
section_header("📉", "Sprint Burndown")

sprints = sorted(sprint_metrics["sprint"].unique().tolist())
selected_sprint = st.selectbox("Select Sprint", sprints, index=len(sprints)-1,
                               label_visibility="collapsed")

col_a, col_b = st.columns(2)
with col_a:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    sprint_df = df[df["sprint"] == selected_sprint] if "sprint" in df.columns else df
    fig = burndown_chart(sprint_df, selected_sprint)
    fig.update_layout(height=330, margin=dict(l=20, r=20, t=40, b=30))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with col_b:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    fig2 = velocity_trend(sprint_metrics)
    fig2.update_layout(height=330, margin=dict(l=20, r=20, t=40, b=30))
    st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

divider()
section_header("📊", "Quality & Predictability Trends")

col_c, col_d = st.columns(2)
with col_c:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    fig3 = sprint_predictability_chart(sprint_metrics)
    fig3.update_layout(height=310, margin=dict(l=20, r=20, t=40, b=30))
    st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with col_d:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    fig4 = first_time_right_chart(sprint_metrics)
    fig4.update_layout(height=310, margin=dict(l=20, r=20, t=40, b=30))
    st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

divider()
section_header("📋", "Sprint Metrics Table")

disp = sprint_metrics.rename(columns={
    "sprint": "Sprint", "total_stories": "Total", "done_stories": "Done",
    "sp_planned": "SP Planned", "sp_done": "SP Done", "velocity": "Velocity",
    "predictability": "Predictability %", "otif": "OTIF %",
    "bugs": "Bugs", "reopened": "Reopened", "first_time_right": "FTR %"
})
st.dataframe(disp, use_container_width=True, hide_index=True)
