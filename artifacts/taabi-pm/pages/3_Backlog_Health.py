import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.data_loader import get_data, apply_global_filters
from utils.charts import priority_distribution, status_distribution, issue_type_distribution, backlog_aging
from utils.styles import apply_styles, hero, section_header, kpi_card, divider

st.set_page_config(page_title="Backlog Health | Taabi", layout="wide")
apply_styles()

df = apply_global_filters(get_data())
open_df = df[df["is_open"]] if "is_open" in df.columns else df
total_backlog = len(open_df)
blocked = int(df["is_blocked"].sum()) if "is_blocked" in df.columns else 0
ready = open_df[open_df["story_points"] > 0].shape[0] if "story_points" in df.columns else 0
pending_est = open_df[open_df["story_points"] == 0].shape[0] if "story_points" in df.columns else 0
awaiting_prd = open_df[open_df.get("labels", "").str.contains("prd|awaiting", case=False, na=False)].shape[0] if "labels" in df.columns else 0

hero("📋 Backlog Health",
     "Backlog composition, aging, priority distribution & drill-down",
     "Total Backlog", str(total_backlog))

# ── KPIs ──────────────────────────────────────────────────────────────────
c1, c2, c3, c4, c5 = st.columns(5)
with c1: kpi_card("Total Backlog", total_backlog, "", "📋", "blue")
with c2: kpi_card("Ready for Sprint", ready, "", "✅", "green")
with c3: kpi_card("Awaiting PRD", awaiting_prd, "", "📄", "amber")
with c4: kpi_card("Pending Estimation", pending_est, "", "📐",
                  "red" if pending_est > 20 else "amber")
with c5: kpi_card("Blocked", blocked, "", "🚫",
                  "red" if blocked > 5 else "amber")

divider()
section_header("📊", "Distribution Analysis")

col_a, col_b = st.columns(2)
with col_a:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    fig = priority_distribution(open_df)
    fig.update_layout(height=320, margin=dict(l=20, r=20, t=40, b=30))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with col_b:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    fig2 = backlog_aging(df)
    fig2.update_layout(height=320, margin=dict(l=20, r=20, t=40, b=30))
    st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

col_c, col_d = st.columns(2)
with col_c:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    fig3 = status_distribution(df)
    fig3.update_layout(height=320, margin=dict(l=20, r=20, t=40, b=30))
    st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with col_d:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    fig4 = issue_type_distribution(df)
    fig4.update_layout(height=320, margin=dict(l=20, r=20, t=40, b=30))
    st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

divider()
section_header("🔍", "Backlog Drill-Down")

col_f1, col_f2, col_f3 = st.columns(3)
with col_f1:
    pri_filter = st.multiselect("Priority", df["priority"].dropna().unique().tolist()
                                if "priority" in df.columns else [], key="pri_f") 
with col_f2:
    status_filter = st.multiselect("Status", df["status"].dropna().unique().tolist()
                                   if "status" in df.columns else [], key="stat_f")
with col_f3:
    type_filter = st.multiselect("Type", df["issue_type"].dropna().unique().tolist()
                                 if "issue_type" in df.columns else [], key="type_f")

drill = open_df.copy()
if pri_filter:    drill = drill[drill["priority"].isin(pri_filter)]
if status_filter: drill = drill[drill["status"].isin(status_filter)]
if type_filter and "issue_type" in drill.columns:
    drill = drill[drill["issue_type"].isin(type_filter)]

cols = [c for c in ["issue_key","summary","issue_type","status","priority",
                    "assignee","sprint","story_points","created"] if c in drill.columns]
st.dataframe(drill[cols].head(100), use_container_width=True, hide_index=True)
st.caption(f"Showing {min(100, len(drill))} of {len(drill)} items")
