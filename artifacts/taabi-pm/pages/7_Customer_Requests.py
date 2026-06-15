import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.data_loader import get_data, apply_global_filters
from utils.charts import fig_layout
from utils.styles import apply_styles, page_header, section_header, kpi_card, divider
import plotly.graph_objects as go
import pandas as pd
import numpy as np
import random

st.set_page_config(page_title="Customer Requests | Taabi", layout="wide")
apply_styles()

df = apply_global_filters(get_data())

page_header("🤝 Customer Requests", "Request tracking · Approval ratios · Customer demand trends")

has_customer = ("customer" in df.columns and
                not df["customer"].isna().all() and
                not (df["customer"]=="").all())

if not has_customer:
    random.seed(77); np.random.seed(77)
    customers  = ["Mahindra Logistics","BlueDart","Delhivery","Ecom Express","XpressBees","DTDC"]
    categories = ["Feature Request","Bug Report","Enhancement","Integration","Reporting","Performance"]
    statuses   = ["Approved"]*4 + ["Rejected"]*2 + ["Pending"]*3
    n = 80
    cust_df = pd.DataFrame({
        "customer": [random.choice(customers) for _ in range(n)],
        "category": [random.choice(categories) for _ in range(n)],
        "status":   [random.choice(statuses) for _ in range(n)],
        "priority": [random.choice(["P0","P1","P1","P2","P2","P3"]) for _ in range(n)],
        "sprint":   [f"Sprint {random.randint(1,5)}" for _ in range(n)],
    })
    st.markdown("""
    <div class="info-banner">
        ℹ️ No customer field in uploaded data — showing illustrative demo data.
    </div>""", unsafe_allow_html=True)
else:
    cust_df = df[df["customer"].notna() & (df["customer"]!="")].copy()
    cust_df["category"] = cust_df["labels"] if "labels" in cust_df.columns else "Request"
    cust_df["status"]   = cust_df["status"] if "status" in cust_df.columns else "Pending"

total    = len(cust_df)
approved = int((cust_df["status"].str.lower()=="approved").sum())
rejected = int((cust_df["status"].str.lower()=="rejected").sum())
pending  = total - approved - rejected
customers_count = cust_df["customer"].nunique()
approval_rate = round(approved/max(1,total)*100, 1)

c1, c2, c3, c4, c5 = st.columns(5)
with c1: kpi_card("Requests Received", total,           "", "📥", "blue")
with c2: kpi_card("Approved",          approved,        "", "✅", "green")
with c3: kpi_card("Rejected",          rejected,        "", "❌", "red")
with c4: kpi_card("Pending",           pending,         "", "⏳", "amber")
with c5: kpi_card("Approval Rate",     approval_rate,   "%", "📊",
                  "green" if approval_rate>=60 else "amber")

divider()
section_header("📊", "Request Analytics")

col_a, col_b = st.columns(2)
with col_a:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    bc = cust_df.groupby("customer").agg(
        total=("customer","count"),
        approved=("status", lambda x: (x.str.lower()=="approved").sum()),
    ).reset_index().sort_values("total", ascending=True)
    fig = go.Figure()
    fig.add_trace(go.Bar(y=bc["customer"], x=bc["total"],   orientation="h",
                         name="Total",    marker_color="#1E88E5", marker_line_width=0,
                         text=bc["total"], textposition="outside"))
    fig.add_trace(go.Bar(y=bc["customer"], x=bc["approved"], orientation="h",
                         name="Approved", marker_color="#2E7D32", marker_line_width=0,
                         text=bc["approved"], textposition="outside"))
    fig.update_layout(barmode="overlay", height=340, margin=dict(l=20,r=20,t=40,b=30))
    fig = fig_layout(fig, "Requests by Customer")
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

with col_b:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    cc = cust_df["category"].value_counts().reset_index()
    cc.columns = ["Category","Count"]
    fig2 = go.Figure(go.Pie(
        labels=cc["Category"], values=cc["Count"], hole=0.48,
        textinfo="label+percent",
        marker=dict(colors=["#1565C0","#1E88E5","#2E7D32","#F57F17","#C62828","#AB47BC"]),
    ))
    fig2.update_layout(height=340, paper_bgcolor="white",
                       margin=dict(l=20,r=20,t=40,b=20),
                       title=dict(text="Request Categories",font=dict(color="#1565C0",size=14)))
    st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

col_c, col_d = st.columns(2)
with col_c:
    if "sprint" in cust_df.columns:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        demand = cust_df.groupby("sprint").size().reset_index(name="requests")
        fig3 = go.Figure(go.Scatter(
            x=demand["sprint"], y=demand["requests"], mode="lines+markers",
            line=dict(color="#1565C0",width=2.5),
            marker=dict(size=9,color="#1565C0"),
            fill="tozeroy", fillcolor="rgba(21,101,192,0.07)",
        ))
        fig3 = fig_layout(fig3, "Customer Demand Trend")
        fig3.update_layout(height=310, margin=dict(l=20,r=20,t=40,b=30))
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

with col_d:
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    sc = cust_df["status"].value_counts().reset_index()
    sc.columns = ["Status","Count"]
    cmap = {"approved":"#2E7D32","rejected":"#C62828","pending":"#F57F17"}
    fig4 = go.Figure(go.Bar(
        x=sc["Status"], y=sc["Count"],
        marker_color=[cmap.get(s.lower(),"#1565C0") for s in sc["Status"]],
        marker_line_width=0,
        text=sc["Count"], textposition="outside",
    ))
    fig4 = fig_layout(fig4, f"Approval Ratio — {approval_rate}% approval rate")
    fig4.update_layout(height=310, margin=dict(l=20,r=20,t=40,b=30))
    st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

divider()
section_header("📋", "Request Details")
cols = [c for c in ["customer","category","status","priority","sprint"] if c in cust_df.columns]
st.dataframe(cust_df[cols].head(50), use_container_width=True, hide_index=True)
