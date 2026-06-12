import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.data_loader import get_data, apply_global_filters
from utils.kpi_calculator import calculate_kpis
from utils.charts import delivery_trend, bug_trend, fig_layout
from utils.styles import apply_styles, hero, section_header, kpi_card, divider
import plotly.graph_objects as go
import pandas as pd

st.set_page_config(page_title="Product Delivery | Taabi", layout="wide")
apply_styles()

df = apply_global_filters(get_data())
kpis = calculate_kpis(df)

done_df = df[df["is_done"]] if "is_done" in df.columns else pd.DataFrame()
bugs_df  = df[df["is_bug"]] if "is_bug"  in df.columns else pd.DataFrame()
bugs_open = bugs_df[bugs_df["is_open"]] if "is_open" in bugs_df.columns else bugs_df

features_released = done_df[~done_df["is_bug"]].shape[0] if "is_bug" in done_df.columns else done_df.shape[0]
features_delayed  = df[df["is_open"] & ~df["is_bug"]].shape[0] if "is_bug" in df.columns else 0
prod_bugs = len(bugs_open)
uat_rate  = round(done_df.shape[0] / max(1, len(df)) * 100, 1)
release_health = max(0, min(100, round(100 - kpis["defect_leakage"] - kpis["reopened_pct"], 0)))

hero("🚀 Product Delivery",
     "Features released · Defect leakage · Release quality trends",
     "Release Health", f"{int(release_health)}/100")

c1, c2, c3, c4, c5, c6 = st.columns(6)
with c1: kpi_card("Features Released", features_released, "", "🎉", "green")
with c2: kpi_card("Features Delayed",  features_delayed,  "", "⚠️",
                  "red" if features_delayed > 10 else "amber")
with c3: kpi_card("Production Bugs",   prod_bugs,         "", "🐛",
                  "red" if prod_bugs > 10 else "amber" if prod_bugs > 5 else "green")
with c4: kpi_card("Defect Leakage",    kpis["defect_leakage"], "%", "📉",
                  "green" if kpis["defect_leakage"] <= 5 else "amber" if kpis["defect_leakage"] <= 10 else "red",
                  "On Track" if kpis["defect_leakage"] <= 5 else "At Risk")
with c5: kpi_card("UAT Acceptance",    uat_rate,          "%", "✅",
                  "green" if uat_rate >= 80 else "amber")
with c6: kpi_card("Release Health",    int(release_health), "/100", "🏥",
                  "green" if release_health >= 80 else "amber" if release_health >= 60 else "red",
                  "On Track" if release_health >= 80 else "At Risk")

divider()
section_header("📈", "Delivery Trends")

col_a, col_b = st.columns(2)
with col_a:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    fig = delivery_trend(df)
    fig.update_layout(height=330, margin=dict(l=20, r=20, t=40, b=30))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with col_b:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    fig2 = bug_trend(df)
    fig2.update_layout(height=330, margin=dict(l=20, r=20, t=40, b=30))
    st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

col_c, col_d = st.columns(2)
with col_c:
    if "release" in df.columns:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        rq = df.groupby("release").agg(
            total=("issue_key","count"), done=("is_done","sum"), bugs=("is_bug","sum")
        ).reset_index()
        rq["score"] = ((rq["done"]/rq["total"].replace(0,1)) *
                       (1 - rq["bugs"]/rq["total"].replace(0,1)) * 100).round(1)
        fig3 = go.Figure(go.Bar(
            x=rq["release"], y=rq["score"],
            marker_color=["#2E7D32" if s>=80 else "#F57F17" if s>=60 else "#C62828" for s in rq["score"]],
            text=rq["score"].astype(str)+"%", textposition="outside",
            marker_line_width=0,
        ))
        fig3.add_hline(y=80, line_dash="dash", line_color="#2E7D32", annotation_text="Target 80%")
        fig3.update_yaxes(range=[0,115], title="Quality Score")
        fig3 = fig_layout(fig3, "Release Quality Score")
        fig3.update_layout(height=320, margin=dict(l=20,r=20,t=40,b=30))
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

with col_d:
    if "sprint" in df.columns:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        sq = df.groupby("sprint").agg(
            total=("issue_key","count"), bugs=("is_bug","sum")
        ).reset_index()
        sq["bug_rate"] = (sq["bugs"]/sq["total"].replace(0,1)*100).round(1)
        fig4 = go.Figure(go.Scatter(
            x=sq["sprint"], y=sq["bug_rate"], mode="lines+markers",
            line=dict(color="#C62828", width=2.5),
            marker=dict(size=8, color="#C62828"),
            fill="tozeroy", fillcolor="rgba(198,40,40,0.07)",
        ))
        fig4.add_hline(y=10, line_dash="dash", line_color="#F57F17", annotation_text="Threshold 10%")
        fig4.update_yaxes(title="Bug Rate %")
        fig4 = fig_layout(fig4, "Defect Leakage Trend by Sprint")
        fig4.update_layout(height=320, margin=dict(l=20,r=20,t=40,b=30))
        st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

divider()
section_header("📄", "Delivered Items")
cols = [c for c in ["issue_key","summary","issue_type","priority","assignee","sprint","story_points","resolved"]
        if c in done_df.columns]
st.dataframe(done_df[cols].head(50), use_container_width=True, hide_index=True)
