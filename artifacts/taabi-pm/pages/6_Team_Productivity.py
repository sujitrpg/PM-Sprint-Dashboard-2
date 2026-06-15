import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.data_loader import get_data, apply_global_filters
from utils.charts import team_productivity_chart, defect_by_assignee, fig_layout
from utils.styles import apply_styles, page_header, section_header, kpi_card, divider
import plotly.graph_objects as go
import pandas as pd

st.set_page_config(page_title="Team Productivity | Taabi", layout="wide")
apply_styles()

df = apply_global_filters(get_data())

page_header("👥 Team Productivity", "Individual performance · Story points · Defects · Estimation accuracy")

col_f1, col_f2 = st.columns(2)
with col_f1:
    if "sprint" in df.columns:
        sprints = ["All"] + sorted(df["sprint"].dropna().unique().tolist())
        sel = st.selectbox("Sprint", sprints, key="prod_sprint")
        if sel != "All": df = df[df["sprint"] == sel]
with col_f2:
    if "team" in df.columns:
        teams = ["All"] + sorted(df["team"].dropna().unique().tolist())
        sel_t = st.selectbox("Team", teams, key="prod_team")
        if sel_t != "All": df = df[df["team"] == sel_t]

if "assignee" not in df.columns:
    st.warning("No assignee data found.")
    st.stop()

prod = df.groupby("assignee").agg(
    stories_delivered=("is_done","sum"),
    story_points=("story_points","sum"),
    defects_created=("is_bug","sum"),
    total=("issue_key","count"),
).reset_index()

if "original_estimate" in df.columns:
    acc = df[df["is_done"] & (df["original_estimate"]>0)].groupby("assignee").apply(
        lambda g: round((1 - abs(g["story_points"]-g["original_estimate"]).mean() /
                         g["original_estimate"].mean())*100, 1) if len(g)>0 else 0
    ).reset_index(name="est_accuracy")
    prod = prod.merge(acc, on="assignee", how="left")
    prod["est_accuracy"] = prod["est_accuracy"].fillna(0).clip(0,100)
else:
    prod["est_accuracy"] = 0

prod["contribution"] = (prod["story_points"]/prod["story_points"].sum()*100).round(1)
top = prod.loc[prod["story_points"].idxmax(), "assignee"] if len(prod)>0 else "—"

c1, c2, c3, c4 = st.columns(4)
with c1: kpi_card("Team Members", len(prod), "", "👤", "blue")
with c2: kpi_card("Top Contributor", top, "", "🏆", "green")
with c3: kpi_card("Total SP Delivered", int(prod["story_points"].sum()), "", "⚡", "blue")
with c4: kpi_card("Avg Est. Accuracy", f"{prod['est_accuracy'].mean():.1f}", "%", "📐",
                  "green" if prod["est_accuracy"].mean()>=85 else "amber")

divider()
section_header("📊", "Performance Charts")

col_a, col_b = st.columns(2)
with col_a:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    fig = team_productivity_chart(df)
    fig.update_layout(height=350, margin=dict(l=20,r=20,t=40,b=30))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with col_b:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    fig2 = defect_by_assignee(df)
    fig2.update_layout(height=350, margin=dict(l=20,r=20,t=40,b=30))
    st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

col_c, col_d = st.columns(2)
with col_c:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    cs = prod.sort_values("contribution", ascending=False)
    fig3 = go.Figure(go.Pie(
        labels=cs["assignee"], values=cs["contribution"],
        hole=0.48, textinfo="label+percent",
        marker=dict(colors=["#1565C0","#1E88E5","#42A5F5","#90CAF9",
                            "#2E7D32","#43A047","#F57F17","#FFA000"]),
    ))
    fig3.update_layout(height=350, paper_bgcolor="white",
                       margin=dict(l=20,r=20,t=40,b=20),
                       legend=dict(orientation="v",x=1,y=0.5),
                       title=dict(text="Contribution Analysis",font=dict(color="#1565C0",size=14)))
    st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with col_d:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    sa = prod.sort_values("est_accuracy")
    colors = ["#2E7D32" if v>=85 else "#F57F17" if v>=70 else "#C62828"
              for v in sa["est_accuracy"]]
    fig4 = go.Figure(go.Bar(
        y=sa["assignee"], x=sa["est_accuracy"], orientation="h",
        marker_color=colors, marker_line_width=0,
        text=sa["est_accuracy"].astype(str)+"%", textposition="outside",
    ))
    fig4.add_vline(x=85, line_dash="dash", line_color="#2E7D32", annotation_text="85%")
    fig4.update_xaxes(range=[0,115], title="Accuracy %")
    fig4 = fig_layout(fig4, "Estimation Accuracy by Developer", height=350)
    fig4.update_layout(margin=dict(l=20,r=20,t=40,b=30))
    st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

divider()
section_header("🏆", "Productivity Leaderboard")
display = prod.sort_values("story_points", ascending=False).reset_index(drop=True)
display.index = display.index + 1
display.columns = [c.replace("_"," ").title() for c in display.columns]
st.dataframe(display, use_container_width=True)
