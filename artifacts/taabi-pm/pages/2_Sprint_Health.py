import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import get_data, apply_global_filters
from utils.kpi_calculator import get_sprint_metrics
from utils.charts import (burndown_chart, velocity_trend, sprint_predictability_chart,
                           first_time_right_chart, fig_layout)
import plotly.graph_objects as go

st.set_page_config(page_title="Sprint Health | Taabi", layout="wide")
st.markdown("""
<style>
.block-container{padding-top:1rem!important}
.kpi-mini{background:white;border-radius:10px;padding:14px;box-shadow:0 2px 8px rgba(21,101,192,0.10);text-align:center}
.kpi-mini-label{font-size:10px;color:#78909C;text-transform:uppercase;font-weight:600}
.kpi-mini-val{font-size:22px;font-weight:700;color:#1565C0}
</style>""", unsafe_allow_html=True)

df = apply_global_filters(get_data())
sprint_metrics = get_sprint_metrics(df)

st.markdown("## 🏃 Sprint Health")

if sprint_metrics.empty:
    st.warning("No sprint data available. Upload a Jira export with sprint information.")
    st.stop()

latest = sprint_metrics.iloc[-1]
col1, col2, col3, col4, col5, col6 = st.columns(6)
with col1:
    st.markdown(f'<div class="kpi-mini"><div class="kpi-mini-label">Velocity</div><div class="kpi-mini-val">{int(latest["velocity"])} SP</div></div>', unsafe_allow_html=True)
with col2:
    st.markdown(f'<div class="kpi-mini"><div class="kpi-mini-label">Predictability</div><div class="kpi-mini-val">{latest["predictability"]}%</div></div>', unsafe_allow_html=True)
with col3:
    st.markdown(f'<div class="kpi-mini"><div class="kpi-mini-label">OTIF</div><div class="kpi-mini-val">{latest["otif"]}%</div></div>', unsafe_allow_html=True)
with col4:
    st.markdown(f'<div class="kpi-mini"><div class="kpi-mini-label">First Time Right</div><div class="kpi-mini-val">{latest["first_time_right"]}%</div></div>', unsafe_allow_html=True)
with col5:
    st.markdown(f'<div class="kpi-mini"><div class="kpi-mini-label">SP Planned</div><div class="kpi-mini-val">{int(latest["sp_planned"])}</div></div>', unsafe_allow_html=True)
with col6:
    st.markdown(f'<div class="kpi-mini"><div class="kpi-mini-label">SP Delivered</div><div class="kpi-mini-val">{int(latest["sp_done"])}</div></div>', unsafe_allow_html=True)

st.markdown("---")

sprints = sorted(sprint_metrics["sprint"].unique().tolist())
selected_sprint = st.selectbox("Select Sprint for Burndown", sprints, index=len(sprints) - 1)

col_left, col_right = st.columns(2)
with col_left:
    sprint_df = df[df["sprint"] == selected_sprint] if "sprint" in df.columns else df
    fig = burndown_chart(sprint_df, selected_sprint)
    st.plotly_chart(fig, use_container_width=True, config={"toImageButtonOptions": {"filename": "burndown"}})

with col_right:
    fig2 = velocity_trend(sprint_metrics)
    st.plotly_chart(fig2, use_container_width=True, config={"toImageButtonOptions": {"filename": "velocity"}})

col_l2, col_r2 = st.columns(2)
with col_l2:
    fig3 = sprint_predictability_chart(sprint_metrics)
    st.plotly_chart(fig3, use_container_width=True, config={"toImageButtonOptions": {"filename": "predictability"}})

with col_r2:
    fig4 = first_time_right_chart(sprint_metrics)
    st.plotly_chart(fig4, use_container_width=True, config={"toImageButtonOptions": {"filename": "ftr"}})

st.markdown("---")
st.markdown("#### Sprint Metrics Table")

display_cols = {
    "sprint": "Sprint", "total_stories": "Total", "done_stories": "Done",
    "sp_planned": "SP Planned", "sp_done": "SP Done", "velocity": "Velocity",
    "predictability": "Predictability %", "otif": "OTIF %",
    "bugs": "Bugs", "reopened": "Reopened", "first_time_right": "FTR %"
}
show_df = sprint_metrics[[c for c in display_cols if c in sprint_metrics.columns]].rename(columns=display_cols)

def highlight_pct(val):
    if isinstance(val, (int, float)):
        if val >= 85: return "background-color:#E8F5E9; color:#2E7D32"
        elif val >= 70: return "background-color:#FFF8E1; color:#F57F17"
        elif val < 70: return "background-color:#FFEBEE; color:#C62828"
    return ""

st.dataframe(show_df, use_container_width=True, hide_index=True)

req_stability = sprint_metrics.copy()
if "bugs" in req_stability.columns and "total_stories" in req_stability.columns:
    req_stability["requirement_stability"] = (
        (1 - req_stability["bugs"] / req_stability["total_stories"].replace(0, 1)) * 100
    ).round(1)

    fig5 = go.Figure(go.Scatter(
        x=req_stability["sprint"], y=req_stability["requirement_stability"],
        mode="lines+markers+text",
        text=req_stability["requirement_stability"].astype(str) + "%",
        textposition="top center",
        line=dict(color="#1565C0", width=2.5),
        marker=dict(size=8, color="#1565C0"),
        fill="tozeroy", fillcolor="rgba(21,101,192,0.07)"
    ))
    fig5.add_hline(y=90, line_dash="dash", line_color="#2E7D32", annotation_text="Target 90%")
    fig5.update_yaxes(range=[0, 110], title="Stability %")
    fig5 = fig_layout(fig5, "Requirement Stability % by Sprint")
    st.plotly_chart(fig5, use_container_width=True)
