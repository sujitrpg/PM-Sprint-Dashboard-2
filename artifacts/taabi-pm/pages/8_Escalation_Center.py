import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.data_loader import get_data, apply_global_filters
from utils.charts import fig_layout
from utils.styles import apply_styles, page_header, section_header, kpi_card, divider
import plotly.graph_objects as go
import pandas as pd
import random

st.set_page_config(page_title="Escalation Center | Taabi", layout="wide")
apply_styles()

df = apply_global_filters(get_data())

page_header("🚨 Escalation Center", "Critical issues · Severity tracking · Aging analysis")

has_esc = ("severity" in df.columns and
           not df["severity"].isna().all() and
           not (df["severity"]=="").all())

if not has_esc:
    random.seed(99)
    issues = [
        ("Route optimization latency exceeds SLA", "Critical", "Ravi Kumar", 12, "Open"),
        ("Driver app crashes on Android 14", "Critical", "Priya Sharma", 8, "Open"),
        ("Fleet tracking not updating real-time", "High", "Amit Singh", 5, "In Progress"),
        ("API gateway returning 504 errors", "High", "Neha Gupta", 3, "In Progress"),
        ("Reporting module fails on large datasets", "High", "Deepak Rao", 15, "Open"),
        ("Enterprise login issues", "High", "Sonal Mehta", 7, "Open"),
        ("Bulk upload feature timeout", "Medium", "Vijay Nair", 2, "In Progress"),
        ("Notification service alerts missing", "Medium", "Lakshmi Patel", 4, "Open"),
        ("Dashboard KPIs showing stale data", "Medium", "Ravi Kumar", 1, "In Progress"),
        ("Mobile app battery drain issue", "Low", "Priya Sharma", 6, "Open"),
    ]
    esc_df = pd.DataFrame(issues, columns=["issue","severity","owner","days_open","status"])
    esc_df["customer"] = ["Mahindra Logistics","BlueDart","Internal","Delhivery",
                          "Ecom Express","XpressBees","Internal","Internal","BlueDart","Delhivery"]
else:
    esc_df = df[df["severity"].notna()&(df["severity"]!="")&df["is_open"]].copy()
    esc_df["issue"]    = esc_df.get("summary","Issue")
    esc_df["owner"]    = esc_df.get("assignee","—")
    esc_df["days_open"]= esc_df.get("days_open",0)

open_esc  = esc_df[esc_df["status"].str.lower()!="resolved"]
critical  = int((esc_df["severity"]=="Critical").sum())
high      = int((esc_df["severity"]=="High").sum())
avg_days  = round(esc_df["days_open"].mean(),1)

c1, c2, c3, c4 = st.columns(4)
with c1: kpi_card("Open Escalations", len(open_esc), "", "🚨",
                  "red" if len(open_esc)>5 else "amber")
with c2: kpi_card("Critical",  critical, "", "🔴",
                  "red" if critical>0 else "green",
                  "Off Track" if critical>0 else "On Track")
with c3: kpi_card("High",      high,     "", "🟡",
                  "amber" if high>3 else "green")
with c4: kpi_card("Avg Days Open", avg_days, "d", "📅",
                  "red" if avg_days>14 else "amber" if avg_days>7 else "green",
                  "Off Track" if avg_days>14 else "At Risk" if avg_days>7 else "On Track")

if critical > 0:
    st.markdown(f"""
    <div style="background:#FFEBEE;border-left:4px solid #C62828;border-radius:12px;
                padding:14px 20px;margin:20px 0;display:flex;align-items:center;gap:12px">
        <span style="font-size:20px">🚨</span>
        <span style="color:#C62828;font-weight:700;font-size:14px">
            {critical} CRITICAL escalation{'s' if critical>1 else ''} require immediate action
        </span>
    </div>
    """, unsafe_allow_html=True)

divider()
section_header("⚡", "Active Escalations")

sev_order = {"Critical":0,"High":1,"Medium":2,"Low":3}
sev_styles = {
    "Critical": ("#FFEBEE","#C62828","🔴"),
    "High":     ("#FFF8E1","#E65100","🟠"),
    "Medium":   ("#E3F2FD","#1565C0","🔵"),
    "Low":      ("#F1F8E9","#558B2F","🟢"),
}
sorted_esc = open_esc.sort_values("severity", key=lambda s: s.map(sev_order).fillna(9))

for _, row in sorted_esc.iterrows():
    bg, color, dot = sev_styles.get(row["severity"], ("#F8FAFF","#607D8B","⚪"))
    cust_text = f" &nbsp;·&nbsp; 🏢 {row['customer']}" if row.get("customer") else ""
    st.markdown(f"""
    <div style="background:{bg};border-left:4px solid {color};border-radius:12px;
                padding:16px 22px;margin-bottom:8px;
                box-shadow:0 2px 8px rgba(0,0,0,0.04)">
        <div style="display:flex;justify-content:space-between;align-items:flex-start">
            <div style="flex:1">
                <div style="font-size:14px;font-weight:700;color:#0D2B6E;margin-bottom:6px">
                    {dot} {row['issue']}
                </div>
                <div style="font-size:12px;color:#607D8B">
                    👤 {row['owner']} &nbsp;·&nbsp; 📅 {int(row['days_open'])} days open{cust_text}
                </div>
            </div>
            <div style="display:flex;gap:10px;align-items:center;flex-shrink:0">
                <span style="background:{bg};color:{color};border:1.5px solid {color};
                             border-radius:20px;padding:3px 12px;font-size:11px;font-weight:700">
                    {row['severity']}
                </span>
                <span style="background:white;color:#607D8B;border-radius:20px;
                             padding:3px 12px;font-size:11px;font-weight:600;
                             border:1px solid #E0E0E0">
                    {row['status']}
                </span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

divider()
section_header("📊", "Escalation Analytics")

col_a, col_b = st.columns(2)
with col_a:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    sv = esc_df["severity"].value_counts().reset_index()
    sv.columns = ["Severity","Count"]
    cm = {"Critical":"#C62828","High":"#E65100","Medium":"#1565C0","Low":"#2E7D32"}
    fig = go.Figure(go.Bar(
        x=sv["Severity"], y=sv["Count"],
        marker_color=[cm.get(s,"#607D8B") for s in sv["Severity"]],
        marker_line_width=0, text=sv["Count"], textposition="outside",
    ))
    fig = fig_layout(fig, "Escalation by Severity")
    fig.update_layout(height=310, margin=dict(l=20,r=20,t=40,b=30))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with col_b:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    bins = [0,7,14,30,float("inf")]
    labels = ["0–7d","8–14d","15–30d","30d+"]
    esc_df["age_bucket"] = pd.cut(esc_df["days_open"], bins=bins, labels=labels)
    aging = esc_df.groupby("age_bucket", observed=True).size().reset_index(name="count")
    fig2 = go.Figure(go.Bar(
        x=aging["age_bucket"], y=aging["count"],
        marker_color=["#2E7D32","#F57F17","#EF6C00","#C62828"][:len(aging)],
        marker_line_width=0, text=aging["count"], textposition="outside",
    ))
    fig2 = fig_layout(fig2, "Escalation Aging")
    fig2.update_layout(height=310, margin=dict(l=20,r=20,t=40,b=30))
    st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)
