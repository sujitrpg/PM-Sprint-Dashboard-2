import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import sys
import os

sys.path.insert(0, os.path.dirname(__file__))

from utils.data_loader import load_file, get_data, apply_global_filters
from utils.kpi_calculator import calculate_kpis, KPI_THRESHOLDS, get_status_color
from utils.charts import health_gauge

st.set_page_config(
    page_title="Taabi PM Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
    [data-testid="stSidebar"] { background: linear-gradient(180deg, #1565C0 0%, #0D47A1 100%); }
    [data-testid="stSidebar"] * { color: white !important; }
    [data-testid="stSidebar"] .stSelectbox label,
    [data-testid="stSidebar"] .stMultiSelect label { color: #BBDEFB !important; font-size: 12px; }
    .kpi-card {
        background: white;
        border-radius: 12px;
        padding: 18px 20px;
        box-shadow: 0 2px 10px rgba(21,101,192,0.10);
        border-left: 5px solid #1565C0;
        margin-bottom: 4px;
        transition: box-shadow 0.2s;
    }
    .kpi-card:hover { box-shadow: 0 4px 18px rgba(21,101,192,0.18); }
    .kpi-label { font-size: 11px; color: #78909C; font-weight: 600; letter-spacing: 0.5px; text-transform: uppercase; margin-bottom: 2px; }
    .kpi-value { font-size: 28px; font-weight: 700; color: #1565C0; line-height: 1.1; }
    .kpi-sub { font-size: 12px; margin-top: 4px; }
    .badge-green { background:#E8F5E9; color:#2E7D32; border-radius:4px; padding:2px 8px; font-size:11px; font-weight:600; }
    .badge-amber { background:#FFF8E1; color:#F57F17; border-radius:4px; padding:2px 8px; font-size:11px; font-weight:600; }
    .badge-red   { background:#FFEBEE; color:#C62828; border-radius:4px; padding:2px 8px; font-size:11px; font-weight:600; }
    .header-bar {
        background: linear-gradient(90deg, #1565C0 0%, #1E88E5 100%);
        color: white;
        padding: 18px 28px;
        border-radius: 12px;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        justify-content: space-between;
    }
    .upload-zone {
        border: 2px dashed #1565C0;
        border-radius: 12px;
        padding: 20px;
        background: #F0F4FF;
        text-align: center;
    }
    div[data-testid="stMetric"] label { font-size: 11px !important; color: #78909C !important; }
    .stTabs [data-baseweb="tab"] { font-size: 13px; }
    .block-container { padding-top: 1rem !important; }
</style>
""", unsafe_allow_html=True)


def sidebar_filters(df):
    with st.sidebar:
        st.markdown("### 🔵 Taabi PM Dashboard")
        st.markdown("---")

        uploaded = st.file_uploader(
            "Upload Jira Export",
            type=["csv", "xlsx", "xls"],
            help="Upload Jira CSV or Excel export",
        )
        if uploaded:
            new_df = load_file(uploaded)
            if not new_df.empty:
                st.session_state["df"] = new_df
                st.session_state["filename"] = uploaded.name
                st.success(f"✅ Loaded: {uploaded.name}")
                st.rerun()

        if "filename" in st.session_state:
            st.caption(f"📁 {st.session_state['filename']}")
        else:
            st.caption("📁 Using demo data")

        st.markdown("---")
        st.markdown("**Global Filters**")

        filters = {}

        if "sprint" in df.columns:
            sprints = sorted(df["sprint"].dropna().unique().tolist())
            selected = st.multiselect("Sprint", sprints, default=[], key="f_sprint")
            filters["sprint"] = selected

        if "release" in df.columns:
            releases = sorted(df["release"].dropna().unique().tolist())
            selected = st.multiselect("Release", releases, default=[], key="f_release")
            filters["release"] = selected

        if "assignee" in df.columns:
            assignees = sorted(df["assignee"].dropna().unique().tolist())
            selected = st.multiselect("Assignee", assignees, default=[], key="f_assignee")
            filters["assignee"] = selected

        if "priority" in df.columns:
            priorities = sorted(df["priority"].dropna().unique().tolist())
            selected = st.multiselect("Priority", priorities, default=[], key="f_priority")
            filters["priority"] = selected

        if "status" in df.columns:
            statuses = sorted(df["status"].dropna().unique().tolist())
            selected = st.multiselect("Status", statuses, default=[], key="f_status")
            filters["status"] = selected

        st.session_state["global_filters"] = filters

        st.markdown("---")

        dark_mode = st.toggle("🌙 Dark Mode", value=st.session_state.get("dark_mode", False))
        st.session_state["dark_mode"] = dark_mode

        st.markdown("---")
        import datetime
        st.caption(f"🕐 Last updated: {datetime.datetime.now().strftime('%H:%M:%S')}")


def kpi_card(label, value, unit="", color="blue", trend=None, badge_color=None):
    badge_html = ""
    if badge_color and trend:
        css_class = f"badge-{badge_color}"
        badge_html = f'<span class="{css_class}">{trend}</span>'
    border_colors = {"green": "#2E7D32", "amber": "#F57F17", "red": "#C62828", "blue": "#1565C0"}
    bc = border_colors.get(badge_color or "blue", "#1565C0")
    st.markdown(f"""
    <div class="kpi-card" style="border-left-color:{bc}">
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}<span style="font-size:14px;color:#90A4AE">{unit}</span></div>
        <div class="kpi-sub">{badge_html}</div>
    </div>
    """, unsafe_allow_html=True)


def main():
    raw_df = get_data()
    sidebar_filters(raw_df)
    df = apply_global_filters(raw_df)
    kpis = calculate_kpis(df)

    st.markdown("""
    <div class="header-bar">
        <div>
            <div style="font-size:24px;font-weight:700;letter-spacing:-0.5px">📊 Taabi PM Dashboard</div>
            <div style="font-size:13px;opacity:0.85;margin-top:2px">Executive Summary — Product & Sprint Intelligence</div>
        </div>
        <div style="text-align:right;font-size:12px;opacity:0.8">Executive Health Index</div>
    </div>
    """, unsafe_allow_html=True)

    col_main, col_gauge = st.columns([3, 1])
    with col_gauge:
        fig = health_gauge(kpis["health_score"])
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with col_main:
        st.markdown("#### Key Performance Indicators")
        row1 = st.columns(5)
        row2 = st.columns(5)

        def badge(val, thresh_key):
            t = KPI_THRESHOLDS.get(thresh_key, {})
            c = get_status_color(val, t, t.get("higher", True))
            icon = {"green": "✅ On Track", "amber": "⚠️ At Risk", "red": "🔴 Off Track"}
            return icon.get(c, ""), c

        trend0, color0 = badge(kpis["sprint_completion_pct"], "sprint_completion_pct")
        with row1[0]: kpi_card("Sprint Completion", kpis["sprint_completion_pct"], "%", badge_color=color0, trend=trend0)

        trend1, color1 = badge(kpis["sprint_otif"], "sprint_otif")
        with row1[1]: kpi_card("Sprint OTIF", kpis["sprint_otif"], "%", badge_color=color1, trend=trend1)

        trend2, color2 = badge(kpis["defect_leakage"], "defect_leakage")
        with row1[2]: kpi_card("Defect Leakage", kpis["defect_leakage"], "%", badge_color=color2, trend=trend2)

        trend3, color3 = badge(kpis["reopened_pct"], "reopened_pct")
        with row1[3]: kpi_card("Reopened Story %", kpis["reopened_pct"], "%", badge_color=color3, trend=trend3)

        trend4, color4 = badge(kpis["avg_resolution_days"], "avg_resolution_days")
        with row1[4]: kpi_card("Avg Resolution", kpis["avg_resolution_days"], "d", badge_color=color4, trend=trend4)

        with row2[0]: kpi_card("Total Stories", kpis["total_stories"])
        with row2[1]: kpi_card("Completed", kpis["completed_stories"], badge_color="green")
        with row2[2]: kpi_card("Open Stories", kpis["open_stories"], badge_color="amber" if kpis["open_stories"] > 20 else "green")
        with row2[3]: kpi_card("Blocked", kpis["blocked_stories"], badge_color="red" if kpis["blocked_stories"] > 5 else "amber")

        trend5, color5 = badge(kpis["estimation_accuracy"], "estimation_accuracy")
        with row2[4]: kpi_card("Estimation Accuracy", kpis["estimation_accuracy"], "%", badge_color=color5, trend=trend5)

    st.markdown("---")
    col_a, col_b, col_c = st.columns(3)

    with col_a:
        st.markdown("##### 📋 Story Breakdown")
        breakdown_data = {
            "Category": ["Total Stories", "Completed", "Open", "Blocked", "Bugs", "Story Points Done"],
            "Value": [
                kpis["total_stories"], kpis["completed_stories"], kpis["open_stories"],
                kpis["blocked_stories"], kpis["bugs_total"], kpis["sp_done"]
            ]
        }
        st.dataframe(pd.DataFrame(breakdown_data), use_container_width=True, hide_index=True)

    with col_b:
        if "sprint" in df.columns:
            st.markdown("##### 🏃 Sprint Overview")
            sprint_sum = df.groupby("sprint").agg(
                Total=("issue_key", "count"),
                Done=("is_done", "sum"),
                SP=("story_points", "sum"),
            ).reset_index()
            sprint_sum["Completion"] = (sprint_sum["Done"] / sprint_sum["Total"] * 100).round(1).astype(str) + "%"
            st.dataframe(sprint_sum, use_container_width=True, hide_index=True)

    with col_c:
        if "priority" in df.columns:
            st.markdown("##### 🎯 Priority Breakdown")
            pri = df.groupby("priority").agg(
                Total=("issue_key", "count"),
                Done=("is_done", "sum"),
            ).reset_index()
            pri["Open"] = pri["Total"] - pri["Done"]
            st.dataframe(pri[["priority", "Total", "Done", "Open"]], use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("##### 📄 Recent Issues")
    display_cols = [c for c in ["issue_key", "summary", "status", "priority", "assignee", "sprint", "story_points"]
                    if c in df.columns]
    st.dataframe(df[display_cols].head(25), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
