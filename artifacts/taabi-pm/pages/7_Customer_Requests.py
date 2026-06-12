import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import get_data, apply_global_filters
from utils.charts import customer_demand_chart, fig_layout
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

st.set_page_config(page_title="Customer Requests | Taabi", layout="wide")
st.markdown("""<style>.block-container{padding-top:1rem!important}</style>""", unsafe_allow_html=True)

df = apply_global_filters(get_data())

st.markdown("## 🤝 Customer Requests")

if "customer" not in df.columns or df["customer"].isna().all() or (df["customer"] == "").all():
    st.info("ℹ️ No customer field detected in uploaded data. Showing demo view with synthetic request data.")
    np.random.seed(77)
    customers = ["Mahindra Logistics", "BlueDart", "Delhivery", "Ecom Express", "XpressBees", "DTDC"]
    categories = ["Feature Request", "Bug Report", "Enhancement", "Integration", "Reporting", "Performance"]
    n = 80
    import random
    random.seed(77)
    cust_df = pd.DataFrame({
        "customer": [random.choice(customers) for _ in range(n)],
        "category": [random.choice(categories) for _ in range(n)],
        "status": [random.choice(["Approved"] * 4 + ["Rejected"] * 2 + ["Pending"] * 3) for _ in range(n)],
        "priority": [random.choice(["P0", "P1", "P1", "P2", "P2", "P3"]) for _ in range(n)],
        "sprint": [f"Sprint {random.randint(1, 5)}" for _ in range(n)],
    })
else:
    cust_df = df[df["customer"].notna() & (df["customer"] != "")].copy()
    cust_df["category"] = cust_df.get("labels", pd.Series(["Feature Request"] * len(cust_df)))
    cust_df["status"] = cust_df.get("status", pd.Series(["Pending"] * len(cust_df)))

total = len(cust_df)
approved = (cust_df["status"].str.lower() == "approved").sum() if "status" in cust_df.columns else 0
rejected = (cust_df["status"].str.lower() == "rejected").sum() if "status" in cust_df.columns else 0
pending = total - approved - rejected
unique_customers = cust_df["customer"].nunique() if "customer" in cust_df.columns else 0

col1, col2, col3, col4 = st.columns(4)
col1.metric("Requests Received", total)
col2.metric("✅ Approved", int(approved))
col3.metric("❌ Rejected", int(rejected))
col4.metric("Customers", unique_customers)

st.markdown("---")

col_a, col_b = st.columns(2)

with col_a:
    if "customer" in cust_df.columns:
        by_customer = cust_df.groupby("customer").agg(
            total=("customer", "count"),
            approved=("status", lambda x: (x.str.lower() == "approved").sum()),
        ).reset_index().sort_values("total", ascending=True)
        fig = go.Figure()
        fig.add_trace(go.Bar(y=by_customer["customer"], x=by_customer["total"],
                             orientation="h", name="Total", marker_color="#1E88E5",
                             text=by_customer["total"], textposition="outside"))
        fig.add_trace(go.Bar(y=by_customer["customer"], x=by_customer["approved"],
                             orientation="h", name="Approved", marker_color="#2E7D32",
                             text=by_customer["approved"], textposition="outside"))
        fig.update_layout(barmode="overlay", height=360)
        fig = fig_layout(fig, "Requests by Customer")
        st.plotly_chart(fig, use_container_width=True)

with col_b:
    if "category" in cust_df.columns:
        cat_counts = cust_df["category"].value_counts().reset_index()
        cat_counts.columns = ["Category", "Count"]
        fig2 = go.Figure(go.Pie(
            labels=cat_counts["Category"], values=cat_counts["Count"],
            hole=0.45, textinfo="label+percent"
        ))
        fig2.update_layout(height=360, paper_bgcolor="white",
                           title=dict(text="Request Categories", font=dict(color="#1565C0")))
        st.plotly_chart(fig2, use_container_width=True)

col_c, col_d = st.columns(2)

with col_c:
    if "sprint" in cust_df.columns:
        demand = cust_df.groupby("sprint").size().reset_index(name="requests")
        fig3 = go.Figure(go.Scatter(
            x=demand["sprint"], y=demand["requests"],
            mode="lines+markers", line=dict(color="#1565C0", width=2.5),
            marker=dict(size=8), fill="tozeroy", fillcolor="rgba(21,101,192,0.07)"
        ))
        fig3 = fig_layout(fig3, "Customer Demand Trend by Sprint")
        st.plotly_chart(fig3, use_container_width=True)

with col_d:
    if "status" in cust_df.columns:
        status_counts = cust_df["status"].value_counts().reset_index()
        status_counts.columns = ["Status", "Count"]
        color_map = {"approved": "#2E7D32", "rejected": "#C62828", "pending": "#F57F17"}
        colors = [color_map.get(s.lower(), "#1565C0") for s in status_counts["Status"]]
        fig4 = go.Figure(go.Bar(
            x=status_counts["Status"], y=status_counts["Count"],
            marker_color=colors, text=status_counts["Count"], textposition="outside"
        ))
        approval_rate = round(approved / max(1, total) * 100, 1)
        fig4 = fig_layout(fig4, f"Approval Ratio  ·  {approval_rate}% approval rate")
        st.plotly_chart(fig4, use_container_width=True)

st.markdown("---")
st.markdown("#### Customer Request Details")
disp_cols = [c for c in ["customer", "category", "status", "priority", "sprint"] if c in cust_df.columns]
st.dataframe(cust_df[disp_cols].head(50), use_container_width=True, hide_index=True)
