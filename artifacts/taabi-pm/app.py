import streamlit as st
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from utils.data_loader import load_file, get_data, apply_global_filters
from utils.kpi_calculator import calculate_kpis, KPI_THRESHOLDS, get_status_color, get_sprint_metrics
from utils.charts import health_gauge, velocity_trend, delivery_trend
from utils.styles import apply_styles, hero, section_header, kpi_card, divider

st.set_page_config(
    page_title="Taabi PM Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

apply_styles()


def sidebar(df):
    with st.sidebar:
        st.markdown('<div class="sidebar-content">', unsafe_allow_html=True)
        st.markdown("### 📊 Taabi PM")
        st.markdown("---")

        uploaded = st.file_uploader(
            "Upload Jira Export",
            type=["csv", "xlsx", "xls"],
            label_visibility="collapsed",
            help="CSV or Excel from Jira",
            key="file_uploader",
        )

        if uploaded is not None:
            # Read bytes immediately — UploadedFile loses position after first read
            st.session_state["pending_bytes"] = uploaded.read()
            st.session_state["pending_name"] = uploaded.name

        if st.session_state.get("pending_bytes") is not None:
            fname = st.session_state.get("pending_name", "")
            row_hint = ""
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.15);border-radius:10px;
                        padding:10px 14px;margin:8px 0;font-size:12px;
                        border:1px solid rgba(255,255,255,0.3)">
                📄 <b style="color:white">{fname}</b><br>
                <span style="opacity:0.7;font-size:11px">Ready to analyse</span>
            </div>
            """, unsafe_allow_html=True)
            if st.button("▶ Run Analysis", use_container_width=True, type="primary"):
                with st.spinner("Loading data…"):
                    new_df = load_file(
                        st.session_state["pending_bytes"],
                        st.session_state["pending_name"],
                    )
                if not new_df.empty:
                    st.session_state["df"] = new_df
                    st.session_state["filename"] = fname
                    st.session_state["pending_bytes"] = None
                    st.session_state["pending_name"] = None
                    st.rerun()
                else:
                    st.error("Could not parse file. Check the format and try again.")

        elif "filename" in st.session_state:
            st.caption(f"📁 {st.session_state['filename']}")
        else:
            st.markdown("""
            <div style="background:rgba(255,255,255,0.10);border:1.5px dashed rgba(255,255,255,0.30);
                        border-radius:10px;padding:14px;text-align:center;margin-bottom:8px">
                <div style="font-size:20px;margin-bottom:4px">⬆️</div>
                <div style="font-size:12px;opacity:0.8;line-height:1.4">Upload Jira CSV/Excel<br>or use demo data below</div>
            </div>
            """, unsafe_allow_html=True)
            st.caption("🔵 Demo data active")

        st.markdown("---")
        st.markdown("**Filters**")

        filters = {}
        for col, label in [("sprint","Sprint"), ("release","Release"), ("assignee","Assignee"),
                            ("priority","Priority"), ("status","Status")]:
            if col in df.columns:
                opts = sorted(df[col].dropna().unique().tolist())
                sel = st.multiselect(label, opts, default=[], key=f"f_{col}", label_visibility="visible")
                filters[col] = sel

        st.session_state["global_filters"] = filters

        st.markdown("---")
        import datetime
        st.caption(f"🕐 {datetime.datetime.now().strftime('%d %b %Y, %H:%M')}")
        st.markdown('</div>', unsafe_allow_html=True)


def status_for(val, key):
    t = KPI_THRESHOLDS.get(key, {})
    c = get_status_color(val, t, t.get("higher", True))
    return {"green": "On Track", "amber": "At Risk", "red": "Off Track"}.get(c, ""), c


def main():
    raw_df = get_data()
    sidebar(raw_df)
    df = apply_global_filters(raw_df)
    kpis = calculate_kpis(df)
    sprint_metrics = get_sprint_metrics(df)

    # ── Hero ──────────────────────────────────────────────────────────────
    hs = kpis["health_score"]
    hs_color = "#2E7D32" if hs >= 80 else "#F57F17" if hs >= 60 else "#C62828"
    filename = st.session_state.get("filename", "")
    source_label = f"📁 {filename}" if filename else "🔵 Demo data"
    sp_badge_label = "SP Done" if kpis["has_story_points"] else "Issues Done"
    sp_badge_val   = kpis["sp_done"] if kpis["has_story_points"] else kpis["completed_stories"]

    st.markdown(f"""
    <div class="page-hero">
        <div>
            <div class="page-hero-title">📊 Taabi PM Dashboard</div>
            <div class="page-hero-sub">
                Executive Product Intelligence · Real-time KPI monitoring
                &nbsp;·&nbsp;
                <span style="background:rgba(255,255,255,0.18);border-radius:20px;
                             padding:2px 10px;font-size:12px">{source_label}</span>
            </div>
        </div>
        <div style="display:flex;gap:12px;position:relative;z-index:1">
            <div class="page-hero-badge">
                <div class="page-hero-badge-label">Health Index</div>
                <div class="page-hero-badge-val" style="color:{hs_color}">{hs}</div>
            </div>
            <div class="page-hero-badge">
                <div class="page-hero-badge-label">{sp_badge_label}</div>
                <div class="page-hero-badge-val">{sp_badge_val}</div>
            </div>
            <div class="page-hero-badge">
                <div class="page-hero-badge-label">Issue Count</div>
                <div class="page-hero-badge-val">{kpis['total_stories']}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── KPI Row 1 ─────────────────────────────────────────────────────────
    section_header("🎯", "Sprint & Delivery KPIs")
    c1, c2, c3, c4, c5 = st.columns(5)

    st1, col1  = status_for(kpis["sprint_completion_pct"], "sprint_completion_pct")
    st2, col2  = status_for(kpis["sprint_otif"],           "sprint_otif")
    st3, col3  = status_for(kpis["defect_leakage"],        "defect_leakage")
    st4, col4  = status_for(kpis["reopened_pct"],          "reopened_pct")
    st5, col5_ = status_for(kpis["avg_resolution_days"],   "avg_resolution_days")

    with c1: kpi_card("Sprint Completion",  kpis["sprint_completion_pct"], "%",    "🏁", col1,  st1)
    with c2: kpi_card("Sprint OTIF",        kpis["sprint_otif"],           "%",    "🚀", col2,  st2)
    with c3: kpi_card("Defect Leakage",     kpis["defect_leakage"],        "%",    "🐛", col3,  st3)
    with c4: kpi_card("Reopened Stories",   kpis["reopened_pct"],          "%",    "🔄", col4,  st4)
    with c5: kpi_card("Avg Resolution",     kpis["avg_resolution_days"],   "days", "⏱️", col5_, st5)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── KPI Row 2 ─────────────────────────────────────────────────────────
    c1, c2, c3, c4, c5 = st.columns(5)

    ea = kpis["estimation_accuracy"]
    if ea is not None:
        st6, col6 = status_for(ea, "estimation_accuracy")
        ea_display, ea_unit = ea, "%"
    else:
        st6, col6 = "N/A", "blue"
        ea_display, ea_unit = "N/A", ""

    with c1: kpi_card("Total Issues",   kpis["total_stories"],    "",  "📋", "blue")
    with c2: kpi_card("Completed",      kpis["completed_stories"], "",  "✅", "green")
    with c3: kpi_card("Open",           kpis["open_stories"],      "",  "📂",
                      "amber" if kpis["open_stories"] > 20 else "green")
    with c4: kpi_card("Blocked",        kpis["blocked_stories"],   "",  "🚫",
                      "red" if kpis["blocked_stories"] > 5 else "amber")
    with c5: kpi_card("Est. Accuracy",  ea_display, ea_unit, "📐", col6,
                      st6 if ea is not None else "")

    divider()

    # ── Charts ────────────────────────────────────────────────────────────
    section_header("📈", "Performance Overview")
    col_a, col_b = st.columns(2)

    with col_a:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        fig = velocity_trend(sprint_metrics)
        fig.update_layout(height=320, margin=dict(l=20, r=20, t=40, b=30))
        st.plotly_chart(fig, use_container_width=True,
                        config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with col_b:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        fig2 = health_gauge(kpis["health_score"])
        fig2.update_layout(height=320, margin=dict(l=30, r=30, t=50, b=20))
        st.plotly_chart(fig2, use_container_width=True,
                        config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    divider()

    # ── Summary Tables ────────────────────────────────────────────────────
    section_header("📊", "Data Breakdown")
    col_x, col_y, col_z = st.columns(3)

    with col_x:
        st.markdown("**Sprint Summary**")
        if "sprint" in df.columns:
            sdf = df.groupby("sprint").agg(
                Total=("issue_key", "count"),
                Done=("is_done", "sum"),
                SP=("story_points", "sum"),
            ).reset_index()
            sdf["Completion"] = (sdf["Done"] / sdf["Total"].replace(0,1) * 100).round(1).astype(str) + "%"
            st.dataframe(sdf, use_container_width=True, hide_index=True)

    with col_y:
        st.markdown("**Priority Breakdown**")
        if "priority" in df.columns:
            pdf = df.groupby("priority").agg(
                Total=("issue_key", "count"),
                Done=("is_done", "sum"),
            ).reset_index()
            pdf["Open"] = pdf["Total"] - pdf["Done"]
            st.dataframe(pdf, use_container_width=True, hide_index=True)

    with col_z:
        st.markdown("**Story Overview**")
        overview = pd.DataFrame({
            "Metric": ["Total Stories", "Completed", "Open", "Blocked",
                       "Bugs", "SP Delivered", "SP Planned"],
            "Value": [kpis["total_stories"], kpis["completed_stories"],
                      kpis["open_stories"], kpis["blocked_stories"],
                      kpis["bugs_total"], kpis["sp_done"], kpis["sp_planned"]]
        })
        st.dataframe(overview, use_container_width=True, hide_index=True)

    divider()
    section_header("📄", "Recent Issues")
    display_cols = [c for c in ["issue_key","summary","status","priority",
                                "assignee","sprint","story_points"] if c in df.columns]
    st.dataframe(df[display_cols].head(20), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
