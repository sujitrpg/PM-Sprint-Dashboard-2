import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.data_loader import get_data, apply_global_filters
from utils.charts import roadmap_gantt, fig_layout
from utils.styles import apply_styles, page_header, section_header, kpi_card, divider
import plotly.graph_objects as go
import pandas as pd

st.set_page_config(page_title="Roadmap Tracker | Taabi", layout="wide")
apply_styles()

df = apply_global_filters(get_data())

page_header("🗺️ Roadmap Tracker", "Feature timeline · Progress tracking · Milestone visibility")

if "epic" not in df.columns:
    st.warning("No Epic data found. Upload a Jira export with Epic Link or Epic Name columns.")
    st.stop()

epics = df.groupby("epic").agg(
    owner=("assignee", lambda x: x.mode()[0] if len(x) > 0 else "—"),
    priority=("priority", lambda x: x.mode()[0] if len(x) > 0 else "P2"),
    sprint_target=("sprint", lambda x: x.max() if len(x) > 0 else "—"),
    total=("issue_key","count"),
    done=("is_done","sum"),
    blocked=("is_blocked","sum"),
).reset_index()

epics["progress"] = (epics["done"] / epics["total"].replace(0,1) * 100).round(1)

def classify(row):
    if row["progress"] >= 80: return "On Track"
    if row["blocked"] > 0 or row["progress"] < 40: return "Delayed"
    return "At Risk"

epics["status"] = epics.apply(classify, axis=1)
on_track = (epics["status"]=="On Track").sum()
at_risk   = (epics["status"]=="At Risk").sum()
delayed   = (epics["status"]=="Delayed").sum()

c1, c2, c3, c4 = st.columns(4)
with c1: kpi_card("Total Features", len(epics), "", "🗂️", "blue")
with c2: kpi_card("On Track", int(on_track), "", "✅", "green")
with c3: kpi_card("At Risk",  int(at_risk),  "", "⚠️", "amber")
with c4: kpi_card("Delayed",  int(delayed),  "", "🔴", "red")

divider()

tab1, tab2, tab3 = st.tabs(["📋 Feature Table", "📅 Timeline", "🔥 Heatmap"])

with tab1:
    section_header("📋", "Feature Status")
    for _, row in epics.sort_values("progress", ascending=False).iterrows():
        sc = {"On Track":"status-on-track","At Risk":"status-at-risk","Delayed":"status-delayed"}
        pct = int(row["progress"])
        prog_color = "#2E7D32" if pct>=80 else "#F57F17" if pct>=50 else "#C62828"
        st.markdown(f"""
        <div style="background:white;border-radius:14px;padding:18px 22px;
                    margin-bottom:10px;box-shadow:0 2px 10px rgba(21,101,192,0.07);
                    border:1px solid rgba(21,101,192,0.07);display:flex;
                    align-items:center;gap:20px">
            <div style="flex:2;min-width:0">
                <div style="font-size:14px;font-weight:700;color:#0D2B6E;
                            white-space:nowrap;overflow:hidden;text-overflow:ellipsis">
                    {row['epic']}
                </div>
                <div style="font-size:12px;color:#90A4AE;margin-top:2px">
                    👤 {row['owner']} &nbsp;·&nbsp; 🎯 {row['priority']} &nbsp;·&nbsp; 🏁 {row['sprint_target']}
                </div>
            </div>
            <div style="flex:1">
                <div style="background:#F0F4FF;border-radius:20px;height:8px;overflow:hidden">
                    <div style="width:{pct}%;height:100%;background:{prog_color};
                                border-radius:20px;transition:width 0.3s"></div>
                </div>
                <div style="font-size:11px;color:#607D8B;margin-top:4px;text-align:right">{pct}%</div>
            </div>
            <div style="flex:0 0 auto">
                <span class="status-pill {sc.get(row['status'],'status-at-risk')}">{row['status']}</span>
            </div>
            <div style="flex:0 0 80px;text-align:center">
                <div style="font-size:10px;color:#90A4AE">Done / Total</div>
                <div style="font-size:15px;font-weight:700;color:#1565C0">
                    {int(row['done'])}/{int(row['total'])}
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

with tab2:
    section_header("📅", "Roadmap Timeline")
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    fig = roadmap_gantt(df)
    fig.update_layout(height=max(380, len(epics)*42), margin=dict(l=20,r=20,t=40,b=30))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

    section_header("⚠️", "Features Needing Attention")
    attention = epics[epics["status"]!="On Track"][["epic","sprint_target","status","progress"]].head(10)
    attention.columns = ["Feature","Sprint Target","Status","Progress %"]
    st.dataframe(attention, use_container_width=True, hide_index=True)

with tab3:
    if "sprint" in df.columns:
        section_header("🔥", "Completion Heatmap")
        pivot = df.groupby(["sprint","epic"])["is_done"].mean().reset_index()
        pivot["is_done"] = (pivot["is_done"]*100).round(1)
        try:
            hm = pivot.pivot(index="epic", columns="sprint", values="is_done").fillna(0)
            fig_h = go.Figure(go.Heatmap(
                z=hm.values, x=hm.columns.tolist(), y=hm.index.tolist(),
                colorscale=[[0,"#FFEBEE"],[0.5,"#FFF8E1"],[1,"#E8F5E9"]],
                text=hm.values, texttemplate="%{text:.0f}%",
                showscale=True, colorbar=dict(title="Completion %"),
            ))
            fig_h = fig_layout(fig_h, "Feature Completion by Sprint", height=max(380, len(hm)*36))
            fig_h.update_layout(margin=dict(l=20,r=20,t=40,b=30))
            st.markdown('<div class="chart-card">', unsafe_allow_html=True)
            st.plotly_chart(fig_h, use_container_width=True, config={"displayModeBar": False})
            st.markdown('</div>', unsafe_allow_html=True)
        except Exception:
            st.info("Not enough overlapping sprint/epic data for heatmap.")
