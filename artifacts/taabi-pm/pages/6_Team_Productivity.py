import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import get_data, apply_global_filters
from utils.charts import team_productivity_chart, defect_by_assignee, fig_layout
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd

st.set_page_config(page_title="Team Productivity | Taabi", layout="wide")
st.markdown("""<style>.block-container{padding-top:1rem!important}</style>""", unsafe_allow_html=True)

df = apply_global_filters(get_data())

st.markdown("## 👥 Team Productivity")

col1, col2 = st.columns([2, 1])
with col1:
    if "sprint" in df.columns:
        sprints = ["All"] + sorted(df["sprint"].dropna().unique().tolist())
        sel_sprint = st.selectbox("Filter by Sprint", sprints)
        if sel_sprint != "All":
            df = df[df["sprint"] == sel_sprint]
with col2:
    if "team" in df.columns:
        teams = ["All"] + sorted(df["team"].dropna().unique().tolist())
        sel_team = st.selectbox("Filter by Team", teams)
        if sel_team != "All":
            df = df[df["team"] == sel_team]

if "assignee" not in df.columns:
    st.warning("No assignee data found.")
    st.stop()

prod_table = df.groupby("assignee").agg(
    stories_delivered=("is_done", "sum"),
    story_points=("story_points", "sum"),
    defects_created=("is_bug", "sum"),
    defects_fixed=("is_bug", lambda x: (x & df.loc[x.index, "is_done"]).sum()),
    total=("issue_key", "count"),
).reset_index()

if "original_estimate" in df.columns:
    est_acc = df[df["is_done"] & (df["original_estimate"] > 0)].groupby("assignee").apply(
        lambda g: round((1 - abs(g["story_points"] - g["original_estimate"]).mean() /
                         g["original_estimate"].mean()) * 100, 1) if len(g) > 0 else 0
    ).reset_index(name="estimation_accuracy")
    prod_table = prod_table.merge(est_acc, on="assignee", how="left")
    prod_table["estimation_accuracy"] = prod_table["estimation_accuracy"].fillna(0).clip(0, 100)
else:
    prod_table["estimation_accuracy"] = 0

prod_table["contribution_pct"] = (prod_table["story_points"] / prod_table["story_points"].sum() * 100).round(1)

top_contributor = prod_table.loc[prod_table["story_points"].idxmax(), "assignee"] if len(prod_table) > 0 else "—"
total_sp = prod_table["story_points"].sum()
total_bugs = prod_table["defects_created"].sum()
avg_accuracy = prod_table["estimation_accuracy"].mean().round(1)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Team Members", len(prod_table))
col2.metric("Top Contributor", top_contributor)
col3.metric("Total SP Delivered", int(total_sp))
col4.metric("Avg Est. Accuracy", f"{avg_accuracy}%")

st.markdown("---")

tab1, tab2 = st.tabs(["📊 Charts", "📋 Leaderboard"])

with tab1:
    col_a, col_b = st.columns(2)
    with col_a:
        fig = team_productivity_chart(df)
        st.plotly_chart(fig, use_container_width=True, config={"toImageButtonOptions": {"filename": "team_prod"}})
    with col_b:
        fig2 = defect_by_assignee(df)
        st.plotly_chart(fig2, use_container_width=True, config={"toImageButtonOptions": {"filename": "defects"}})

    col_c, col_d = st.columns(2)
    with col_c:
        contrib_sorted = prod_table.sort_values("contribution_pct", ascending=False)
        fig3 = go.Figure(go.Pie(
            labels=contrib_sorted["assignee"],
            values=contrib_sorted["contribution_pct"],
            hole=0.4,
            textinfo="label+percent"
        ))
        fig3.update_layout(height=360, paper_bgcolor="white",
                           legend=dict(orientation="v", x=1, y=0.5),
                           title=dict(text="Contribution Analysis", font=dict(color="#1565C0")))
        st.plotly_chart(fig3, use_container_width=True)

    with col_d:
        if "estimation_accuracy" in prod_table.columns:
            sorted_acc = prod_table.sort_values("estimation_accuracy", ascending=True)
            colors = ["#2E7D32" if v >= 85 else "#F57F17" if v >= 70 else "#C62828"
                      for v in sorted_acc["estimation_accuracy"]]
            fig4 = go.Figure(go.Bar(
                y=sorted_acc["assignee"], x=sorted_acc["estimation_accuracy"],
                orientation="h", marker_color=colors,
                text=sorted_acc["estimation_accuracy"].astype(str) + "%", textposition="outside"
            ))
            fig4.add_vline(x=85, line_dash="dash", line_color="#2E7D32", annotation_text="Target 85%")
            fig4.update_xaxes(range=[0, 115], title="Accuracy %")
            fig4 = fig_layout(fig4, "Estimation Accuracy by Developer", height=360)
            st.plotly_chart(fig4, use_container_width=True)

with tab2:
    st.markdown("#### 🏆 Productivity Leaderboard")
    display = prod_table.sort_values("story_points", ascending=False).reset_index(drop=True)
    display.index = display.index + 1
    display.columns = [c.replace("_", " ").title() for c in display.columns]
    st.dataframe(display, use_container_width=True)

    st.markdown("---")
    if "sprint" in df.columns:
        st.markdown("#### Sprint-by-Sprint Breakdown")
        sprint_breakdown = df.groupby(["sprint", "assignee"]).agg(
            stories=("is_done", "sum"),
            sp=("story_points", "sum"),
        ).reset_index()
        pivot = sprint_breakdown.pivot(index="assignee", columns="sprint", values="sp").fillna(0)
        st.dataframe(pivot.style.background_gradient(cmap="Blues"), use_container_width=True)
