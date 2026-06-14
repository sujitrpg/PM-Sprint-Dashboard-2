import streamlit as st
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(__file__))

from utils.data_loader import load_file, get_data, apply_global_filters
from utils.kpi_calculator import (calculate_kpis, calculate_ehi,
                                   KPI_THRESHOLDS, get_status_color, get_sprint_metrics)
from utils.charts import (ehi_gauge, ehi_pillar_bars, ehi_radar,
                           ehi_trend, component_scorecard, velocity_trend)
from utils.styles import apply_styles, hero, section_header, kpi_card, divider
from utils.kpi_drilldown import get_drilldown, KPI_LABELS

st.set_page_config(
    page_title="Taabi PM Sprint Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)
apply_styles()


# ── Sidebar ───────────────────────────────────────────────────────────────

def sidebar(df):
    with st.sidebar:
        st.markdown('<div class="sidebar-content">', unsafe_allow_html=True)
        st.markdown("### 📊 Taabi PM")
        st.markdown("---")

        # ── File upload ──────────────────────────────────────────────────
        uploaded = st.file_uploader(
            "Upload Jira Export",
            type=["csv", "xlsx", "xls"],
            label_visibility="collapsed",
            key="file_uploader",
        )
        if uploaded is not None:
            st.session_state["pending_bytes"] = uploaded.read()
            st.session_state["pending_name"]  = uploaded.name

        if st.session_state.get("pending_bytes") is not None:
            fname = st.session_state.get("pending_name", "file")
            st.markdown(f"""
            <div style="background:rgba(255,255,255,0.15);border-radius:10px;
                        padding:10px 14px;margin:8px 0;font-size:12px;
                        border:1px solid rgba(255,255,255,0.3)">
                📄 <b style="color:white">{fname}</b><br>
                <span style="opacity:0.7;font-size:11px">Ready to analyse</span>
            </div>""", unsafe_allow_html=True)
            if st.button("▶ Run Analysis", use_container_width=True, type="primary"):
                with st.spinner("Loading data…"):
                    new_df = load_file(
                        st.session_state["pending_bytes"],
                        st.session_state["pending_name"],
                    )
                if not new_df.empty:
                    st.session_state["df"]            = new_df
                    st.session_state["filename"]      = fname
                    st.session_state["pending_bytes"] = None
                    st.session_state["pending_name"]  = None
                    st.rerun()
                else:
                    st.error("Could not parse file. Check format and try again.")
        elif "filename" in st.session_state:
            st.caption(f"📁 {st.session_state['filename']}")
        else:
            st.markdown("""
            <div style="background:rgba(255,255,255,0.10);border:1.5px dashed rgba(255,255,255,0.30);
                        border-radius:10px;padding:14px;text-align:center;margin-bottom:8px">
                <div style="font-size:20px;margin-bottom:4px">⬆️</div>
                <div style="font-size:12px;opacity:0.8;line-height:1.4">Upload Jira CSV/Excel<br>or use demo data below</div>
            </div>""", unsafe_allow_html=True)
            st.caption("🔵 Demo data active")

        # ── Filters ──────────────────────────────────────────────────────
        st.markdown("---")
        st.markdown("**Filters**")
        filters = {}
        for col, label in [("sprint","Sprint"), ("release","Release"),
                            ("assignee","Assignee"), ("priority","Priority"),
                            ("status","Status")]:
            if col in df.columns:
                opts = sorted(df[col].dropna().unique().tolist())
                sel  = st.multiselect(label, opts, default=[], key=f"f_{col}")
                filters[col] = sel
        st.session_state["global_filters"] = filters

        # ── PM Manual Inputs ─────────────────────────────────────────────
        st.markdown("---")
        with st.expander("⚙️ PM Manual Inputs", expanded=False):
            st.markdown("""
            <div style="font-size:11px;opacity:0.75;margin-bottom:8px;line-height:1.5">
            Enter values not available in Jira (UAT, FTR override). These feed directly into the EHI.
            </div>""", unsafe_allow_html=True)
            uat = st.slider("UAT Acceptance Rate %", 0, 100,
                            st.session_state.get("pm_uat", 75), key="slider_uat")
            st.session_state["pm_uat"] = uat

            use_ftr = st.toggle("Override First Time Right %",
                                value=st.session_state.get("pm_use_ftr", False), key="tog_ftr")
            st.session_state["pm_use_ftr"] = use_ftr
            if use_ftr:
                ftr = st.slider("First Time Right %", 0, 100,
                                st.session_state.get("pm_ftr_val", 85), key="slider_ftr")
                st.session_state["pm_ftr"]     = ftr
                st.session_state["pm_ftr_val"] = ftr
            else:
                st.session_state["pm_ftr"] = None

        import datetime
        st.markdown("---")
        st.caption(f"🕐 {datetime.datetime.now().strftime('%d %b %Y, %H:%M')}")
        st.markdown('</div>', unsafe_allow_html=True)


# ── Helpers ───────────────────────────────────────────────────────────────

def status_for(val, key):
    if val is None:
        return "N/A", "blue"
    t = KPI_THRESHOLDS.get(key, {})
    c = get_status_color(val, t, t.get("higher", True))
    return {"green": "On Track", "amber": "At Risk", "red": "Off Track"}.get(c, ""), c


# ── Main ──────────────────────────────────────────────────────────────────

def main():
    raw_df = get_data()
    sidebar(raw_df)
    df   = apply_global_filters(raw_df)
    kpis = calculate_kpis(df)
    sprint_metrics = get_sprint_metrics(df)

    pm_inputs = {
        "uat_acceptance":        st.session_state.get("pm_uat", 75),
        "ftr_override":          st.session_state.get("pm_ftr", None),
        "est_accuracy_override": kpis.get("estimation_accuracy"),
    }
    ehi = calculate_ehi(df, pm_inputs)

    # ── Hero ──────────────────────────────────────────────────────────────
    filename     = st.session_state.get("filename", "")
    source_label = f"📁 {filename}" if filename else "🔵 Demo data"
    ehi_color_hex = {"green": "#2E7D32", "amber": "#F57F17", "red": "#C62828"}.get(ehi["ehi_color"], "#1565C0")

    st.markdown(f"""
    <div class="page-hero">
        <div>
            <div class="page-hero-title">📊 Taabi PM Sprint Dashboard</div>
            <div class="page-hero-sub">
                Executive Product Intelligence · Real-time KPI monitoring
                &nbsp;·&nbsp;
                <span style="background:rgba(255,255,255,0.18);border-radius:20px;
                             padding:2px 10px;font-size:12px">{source_label}</span>
            </div>
        </div>
        <div style="display:flex;gap:12px;position:relative;z-index:1">
            <div class="page-hero-badge" style="min-width:130px">
                <div class="page-hero-badge-label">Executive Health Index</div>
                <div class="page-hero-badge-val" style="font-size:32px;color:{ehi_color_hex}">{ehi['ehi']}</div>
                <div style="font-size:11px;color:rgba(255,255,255,0.7);font-weight:600">{ehi['ehi_status']}</div>
            </div>
            <div class="page-hero-badge">
                <div class="page-hero-badge-label">Issue Count</div>
                <div class="page-hero-badge-val">{kpis['total_stories']}</div>
            </div>
            <div class="page-hero-badge">
                <div class="page-hero-badge-label">Completed</div>
                <div class="page-hero-badge-val">{kpis['completed_stories']}</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── EHI Section ───────────────────────────────────────────────────────
    section_header("🎯", "Executive Health Index")

    prev_score = None
    if len(sprint_metrics) >= 2:
        prev = sprint_metrics.iloc[-2]
        prev_score = round(prev["predictability"] * 0.35 + prev["otif"] * 0.25 +
                           prev["first_time_right"] * 0.25 + 80 * 0.15, 1)

    ehi_hex = {"green": "#2E7D32", "amber": "#E65100", "red": "#C62828"}.get(ehi["ehi_color"], "#1565C0")
    if prev_score is not None:
        delta = round(ehi["ehi"] - prev_score, 1)
        delta_color = "#2E7D32" if delta >= 0 else "#C62828"
        delta_arrow = "↑" if delta >= 0 else "↓"
        trend_html = f'<span style="color:{delta_color};font-weight:700">{delta_arrow} {abs(delta):.1f} vs prev sprint</span>'
    else:
        trend_html = '<span style="color:#90A4AE">No prior sprint</span>'

    weakest = min(
        [("Delivery", ehi["delivery_score"]), ("Quality", ehi["quality_score"]),
         ("Execution", ehi["execution_score"]), ("Risk", ehi["risk_score"])],
        key=lambda x: x[1]
    )[0]

    # ── Charts first ───────────────────────────────────────────────────
    col_gauge, col_pillars, col_radar = st.columns([1.2, 1.4, 1])

    with col_gauge:
        fig = ehi_gauge(ehi["ehi"], ehi["ehi_status"], prev_score)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

    with col_pillars:
        fig2 = ehi_pillar_bars(ehi)
        st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar": False})

    with col_radar:
        fig3 = ehi_radar(ehi)
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar": False})

    # ── Description cards below charts ─────────────────────────────────
    d1, d2, d3 = st.columns([1.2, 1.4, 1])

    d1.markdown(f"""
    <div style="background:#F8FAFF;border:1.5px solid #E3EAF6;border-radius:14px;
                padding:20px 22px;color:#1A1A2E">
        <div style="font-size:10px;font-weight:700;color:#1565C0;text-transform:uppercase;
                    letter-spacing:0.8px;margin-bottom:12px">🎯 EHI Composite Score</div>
        <div style="font-size:28px;font-weight:900;color:{ehi_hex};line-height:1;margin-bottom:4px">
            {ehi['ehi']}
            <span style="font-size:14px;font-weight:500;color:#90A4AE"> / 100</span>
        </div>
        <div style="font-size:12px;font-weight:600;color:{ehi_hex};margin-bottom:14px">
            {ehi['ehi_status']} &nbsp;·&nbsp; {trend_html}
        </div>
        <div style="border-top:1px solid #E3EAF6;padding-top:12px;display:flex;flex-wrap:wrap;gap:6px">
            <span style="font-size:11px;background:#E8F5E9;color:#2E7D32;padding:3px 9px;border-radius:20px;font-weight:600">🟢 ≥80 Healthy</span>
            <span style="font-size:11px;background:#FFFDE7;color:#F57F17;padding:3px 9px;border-radius:20px;font-weight:600">🟡 70–79 Stable</span>
            <span style="font-size:11px;background:#FFF3E0;color:#E65100;padding:3px 9px;border-radius:20px;font-weight:600">🟠 60–69 At Risk</span>
            <span style="font-size:11px;background:#FFEBEE;color:#C62828;padding:3px 9px;border-radius:20px;font-weight:600">🔴 &lt;60 Critical</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

    d2.markdown(f"""
    <div style="background:#F8FAFF;border:1.5px solid #E3EAF6;border-radius:14px;
                padding:20px 22px;color:#1A1A2E">
        <div style="font-size:10px;font-weight:700;color:#1565C0;text-transform:uppercase;
                    letter-spacing:0.8px;margin-bottom:12px">📊 Pillar Breakdown</div>
        <div style="font-size:12px;color:#455A64;line-height:1.6;margin-bottom:14px">
            Four weighted pillars scored <b style="color:#1A1A2E">0–100</b>. Target threshold: <b style="color:#1565C0">80</b>.
        </div>
        <div style="border-top:1px solid #E3EAF6;padding-top:12px;display:grid;grid-template-columns:1fr 1fr;gap:8px">
            <div style="font-size:12px"><span style="color:#1565C0;font-weight:700">🚀 Delivery</span><br><span style="font-size:20px;font-weight:800;color:#1A1A2E">{ehi['delivery_score']:.0f}</span><span style="font-size:10px;color:#90A4AE"> /100 · 35%</span></div>
            <div style="font-size:12px"><span style="color:#2E7D32;font-weight:700">✅ Quality</span><br><span style="font-size:20px;font-weight:800;color:#1A1A2E">{ehi['quality_score']:.0f}</span><span style="font-size:10px;color:#90A4AE"> /100 · 25%</span></div>
            <div style="font-size:12px"><span style="color:#E65100;font-weight:700">⚙️ Execution</span><br><span style="font-size:20px;font-weight:800;color:#1A1A2E">{ehi['execution_score']:.0f}</span><span style="font-size:10px;color:#90A4AE"> /100 · 25%</span></div>
            <div style="font-size:12px"><span style="color:#C62828;font-weight:700">🛡️ Risk</span><br><span style="font-size:20px;font-weight:800;color:#1A1A2E">{ehi['risk_score']:.0f}</span><span style="font-size:10px;color:#90A4AE"> /100 · 15%</span></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    d3.markdown(f"""
    <div style="background:#F8FAFF;border:1.5px solid #E3EAF6;border-radius:14px;
                padding:20px 22px;color:#1A1A2E">
        <div style="font-size:10px;font-weight:700;color:#1565C0;text-transform:uppercase;
                    letter-spacing:0.8px;margin-bottom:12px">🕸️ Balance Spider</div>
        <div style="font-size:12px;color:#455A64;line-height:1.6;margin-bottom:14px">
            Radial view of all four pillars. A symmetric shape means balanced delivery performance.
        </div>
        <div style="border-top:1px solid #E3EAF6;padding-top:12px">
            <div style="font-size:11px;color:#607D8B;margin-bottom:6px">Weakest pillar</div>
            <div style="font-size:18px;font-weight:800;color:#C62828">{weakest}</div>
            <div style="font-size:11px;color:#90A4AE;margin-top:4px">needs the most attention</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Pillar summary strip ──────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    c1, c2, c3, c4 = st.columns(4)
    for col, (pillar, icon, score, weight, comps) in zip(
        [c1, c2, c3, c4],
        [
            ("Delivery",  "🚀", ehi["delivery_score"],  "35%",
             f"Completion {ehi['sc_sprint_completion']:.0f}% · OTIF {ehi['sc_otif']:.0f}% · Predictability {ehi['sc_predictability']:.0f}%"),
            ("Quality",   "✅", ehi["quality_score"],   "25%",
             f"FTR {ehi['sc_ftr']:.0f}% · UAT {ehi['sc_uat']:.0f}% · Defect {ehi['sc_defect']:.0f}"),
            ("Execution", "⚙️", ehi["execution_score"], "25%",
             f"Est.Acc {ehi['sc_est_acc']:.0f}% · ResTime {ehi['sc_res_time']} · WIP {ehi['sc_wip']}"),
            ("Risk",      "🛡️", ehi["risk_score"],      "15%",
             f"Blocked {ehi['sc_blocked']} · Overdue {ehi['sc_overdue']} · Aging {ehi['sc_aging']}"),
        ]
    ):
        bg    = "#E8F5E9" if score>=80 else "#FFF8E1" if score>=60 else "#FFEBEE"
        color = "#2E7D32" if score>=80 else "#F57F17" if score>=60 else "#C62828"
        col.markdown(f"""
        <div style="background:{bg};border-radius:14px;padding:18px 20px;
                    border-left:4px solid {color};height:100%">
            <div style="font-size:12px;font-weight:700;color:{color};
                        text-transform:uppercase;letter-spacing:0.5px">
                {icon} {pillar} · {weight}
            </div>
            <div style="font-size:34px;font-weight:900;color:{color};
                        line-height:1.1;letter-spacing:-1px;margin:8px 0 6px">
                {score:.1f}
            </div>
            <div style="font-size:11px;color:#607D8B;line-height:1.6">{comps}</div>
        </div>
        """, unsafe_allow_html=True)

    divider()

    # ── Component Scorecard ───────────────────────────────────────────────
    section_header("📊", "All Component Scores")
    st.markdown('<div class="chart-card">', unsafe_allow_html=True)
    fig4 = component_scorecard(ehi)
    st.plotly_chart(fig4, use_container_width=True, config={"displayModeBar": False})
    st.markdown('</div>', unsafe_allow_html=True)

    divider()

    # ── EHI Trend + Velocity ──────────────────────────────────────────────
    section_header("📈", "Trends")
    col_t, col_v = st.columns(2)
    with col_t:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        fig5 = ehi_trend(sprint_metrics)
        st.plotly_chart(fig5, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)
    with col_v:
        st.markdown('<div class="chart-card">', unsafe_allow_html=True)
        fig6 = velocity_trend(sprint_metrics)
        fig6.update_layout(height=280, margin=dict(l=20, r=20, t=40, b=30))
        st.plotly_chart(fig6, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    divider()

    # ── Operational KPI Cards ─────────────────────────────────────────────
    section_header("🔢", "Operational KPIs")

    COLOR_HEX = {"green": "#2E7D32", "amber": "#E65100", "red": "#C62828", "blue": "#1565C0"}
    COLOR_BG  = {"green": "#E8F5E9", "amber": "#FFF8E1", "red": "#FFEBEE", "blue": "#E3F2FD"}
    STATUS_ICON = {"green": "✅", "amber": "⚠️", "red": "🔴", "blue": "ℹ️"}

    ea = kpis["estimation_accuracy"]
    ea_disp = str(ea) if ea is not None else "N/A"
    ea_unit = "%" if ea is not None else ""

    st1, col1  = status_for(kpis["sprint_completion_pct"], "sprint_completion_pct")
    st2, col2  = status_for(kpis["sprint_otif"],           "sprint_otif")
    st3, col3  = status_for(kpis["defect_leakage"],        "defect_leakage")
    st4, col4  = status_for(kpis["reopened_pct"],          "reopened_pct")
    st5, col5_ = status_for(kpis["avg_resolution_days"],   "avg_resolution_days")
    st6, col6  = ("", "blue") if ea is None else status_for(ea, "estimation_accuracy")

    oc = "amber" if kpis["open_stories"] > 20 else "green"
    bc = "red" if kpis["blocked_stories"] > 5 else "amber"
    gc = "red" if kpis["bugs_total"] > 15 else "amber" if kpis["bugs_total"] > 7 else "green"

    ALL_ROWS = [
        [
            ("sprint_completion_pct", "Sprint Completion", kpis["sprint_completion_pct"], "%",    "🏁", col1,  st1,  "≥ 85%"),
            ("sprint_otif",           "Sprint OTIF",       kpis["sprint_otif"],           "%",    "🚀", col2,  st2,  "≥ 90%"),
            ("defect_leakage",        "Defect Leakage",    kpis["defect_leakage"],        "%",    "🐛", col3,  st3,  "≤ 5%"),
            ("reopened_pct",          "Reopened Stories",  kpis["reopened_pct"],          "%",    "🔄", col4,  st4,  "≤ 5%"),
            ("avg_resolution_days",   "Avg Resolution",    kpis["avg_resolution_days"],   "days", "⏱️", col5_, st5,  "≤ 3 days"),
            ("estimation_accuracy",   "Est. Accuracy",     ea_disp,                       ea_unit,"📐", col6,  st6,  "≥ 85%"),
        ],
        [
            ("total_stories",    "Total Issues", kpis["total_stories"],     "", "📋", "blue",  "",         "—"),
            ("completed_stories","Completed",    kpis["completed_stories"], "", "✅", "green", "On Track", "—"),
            ("open_stories",     "Open",         kpis["open_stories"],      "", "📂", oc,      "",         "—"),
            ("blocked_stories",  "Blocked",      kpis["blocked_stories"],   "", "🚫", bc,      "",         "—"),
            ("bugs_total",       "Bugs Total",   kpis["bugs_total"],        "", "🐛", gc,      "",         "—"),
        ],
    ]
    all_flat = {item[0]: item for row in ALL_ROWS for item in row}

    selected = st.session_state.get("selected_kpi")

    # ══════════════════════════════════════════════════════════════════════
    if selected and selected in all_flat:
        # ── FEATURED MODE: only the selected card + 3D animated drill-down
        key, label, val, unit, icon, color, status_text, target = all_flat[selected]
        hex_c  = COLOR_HEX.get(color, "#1565C0")
        bg_c   = COLOR_BG.get(color, "#E3F2FD")
        si     = STATUS_ICON.get(color, "ℹ️")
        stxt   = status_text if status_text else color.title()

        # Back button
        back_col, _ = st.columns([2, 10])
        with back_col:
            st.markdown('<div class="kpi-back-btn">', unsafe_allow_html=True)
            if st.button("← All KPIs", key="btn_back_kpi"):
                st.session_state["selected_kpi"] = None
                st.rerun()
            st.markdown("</div>", unsafe_allow_html=True)

        # Featured card (rounded top, no bottom border — connects to drill-down)
        st.markdown(f"""
        <div class="kpi-featured-card">
            <div class="kpi-featured-icon-wrap" style="background:{bg_c}">{icon}</div>
            <div>
                <div class="kpi-featured-name">{label}</div>
                <div style="display:flex;align-items:baseline;gap:8px;margin-top:2px">
                    <span class="kpi-featured-value" style="color:{hex_c}">{val}</span>
                    <span class="kpi-featured-unit">{unit}</span>
                </div>
            </div>
            <div class="kpi-featured-badge" style="background:{bg_c};color:{hex_c}">{si} {stxt}</div>
            <div class="kpi-featured-target">Target<br><b style="font-size:15px;color:#0D2B6E">{target}</b></div>
        </div>
        """, unsafe_allow_html=True)

        # 3D animated drill-down panel (immediately below, rounds at bottom)
        data = get_drilldown(df, selected, kpis)
        if data:
            chips_html = "".join(
                f'<div class="drilldown-value-chip">'
                f'<div class="drilldown-value-label">{lbl}</div>'
                f'<div class="drilldown-value-num">{v}</div>'
                f'</div>'
                for lbl, v in data["values"].items()
            )
            st.markdown(f"""
            <div class="drilldown-panel-3d">
                <div class="drilldown-glow-line"
                     style="background:linear-gradient(90deg,transparent 0%,{hex_c} 30%,{hex_c}99 70%,transparent 100%)">
                </div>
                <div class="drilldown-inner">
                    <div class="drilldown-formula-box" style="border-left-color:{hex_c}">
                        <div class="drilldown-formula-title">📐 How it is calculated</div>
                        <div class="drilldown-formula-text">{data['formula']}</div>
                        <div class="drilldown-formula-detail">{data['formula_detail']}</div>
                    </div>
                    <div style="margin-bottom:4px">
                        <div style="font-size:10px;font-weight:700;color:#607D8B;text-transform:uppercase;
                                    letter-spacing:0.7px;margin-bottom:10px">Values Used in Calculation</div>
                        <div style="display:flex;flex-wrap:wrap;gap:8px">{chips_html}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            # Tables fade in slightly delayed (via CSS class)
            st.markdown('<div class="drilldown-tables-row">', unsafe_allow_html=True)
            t1, t2 = st.columns(2)
            with t1:
                st.markdown(
                    f'<div class="drilldown-table-title" style="color:{hex_c}">{data["best_label"]}</div>',
                    unsafe_allow_html=True)
                if data["best"] is not None and len(data["best"]) > 0:
                    st.dataframe(data["best"], use_container_width=True, hide_index=True)
                else:
                    st.info("No data available.")
            with t2:
                st.markdown(
                    f'<div class="drilldown-table-title" style="color:#C62828">{data["worst_label"]}</div>',
                    unsafe_allow_html=True)
                if data["worst"] is not None and len(data["worst"]) > 0:
                    st.dataframe(data["worst"], use_container_width=True, hide_index=True)
                else:
                    st.info("No data available.")
            st.markdown("</div>", unsafe_allow_html=True)

    else:
        # ── GRID MODE: all cards in rows with Details buttons ──────────────
        st.markdown(
            '<p style="font-size:12px;color:#90A4AE;margin:-12px 0 14px">'
            'Click any card to see how it is calculated and the top / worst 10 issues.</p>',
            unsafe_allow_html=True,
        )
        row1 = st.columns(6)
        for col, (key, label, val, unit, icon, color, stxt, _) in zip(row1, ALL_ROWS[0]):
            with col:
                kpi_card(label, val, unit, icon, color, stxt)
                st.markdown('<div class="kpi-details-btn">', unsafe_allow_html=True)
                if st.button("🔍 Details", key=f"btn_{key}", use_container_width=True):
                    st.session_state["selected_kpi"] = key
                    st.rerun()
                st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        row2 = st.columns(5)
        for col, (key, label, val, unit, icon, color, stxt, _) in zip(row2, ALL_ROWS[1]):
            with col:
                kpi_card(label, val, unit, icon, color, stxt)
                st.markdown('<div class="kpi-details-btn">', unsafe_allow_html=True)
                if st.button("🔍 Details", key=f"btn_{key}", use_container_width=True):
                    st.session_state["selected_kpi"] = key
                    st.rerun()
                st.markdown("</div>", unsafe_allow_html=True)

    divider()

    # ── Summary Tables ────────────────────────────────────────────────────
    section_header("📄", "Data Summary")
    col_x, col_y, col_z = st.columns(3)

    with col_x:
        st.markdown("**Sprint Summary**")
        if "sprint" in df.columns:
            sdf = df.groupby("sprint").agg(
                Total=("issue_key","count"),
                Done=("is_done","sum"),
                SP=("story_points","sum"),
            ).reset_index()
            sdf["Completion%"] = (sdf["Done"]/sdf["Total"].replace(0,1)*100).round(1)
            st.dataframe(sdf, use_container_width=True, hide_index=True)

    with col_y:
        st.markdown("**Priority Breakdown**")
        if "priority" in df.columns:
            pdf = df.groupby("priority").agg(
                Total=("issue_key","count"),
                Done=("is_done","sum"),
            ).reset_index()
            pdf["Open"] = pdf["Total"] - pdf["Done"]
            st.dataframe(pdf, use_container_width=True, hide_index=True)

    with col_z:
        st.markdown("**EHI Scorecard**")
        scorecard = pd.DataFrame({
            "Pillar":  ["Delivery","Quality","Execution","Risk","EHI"],
            "Score":   [ehi["delivery_score"], ehi["quality_score"],
                        ehi["execution_score"], ehi["risk_score"], ehi["ehi"]],
            "Weight":  ["35%","25%","25%","15%","—"],
            "Status":  [
                "Healthy" if ehi["delivery_score"]>=80 else "Moderate" if ehi["delivery_score"]>=60 else "Critical",
                "Healthy" if ehi["quality_score"]>=80 else "Moderate" if ehi["quality_score"]>=60 else "Critical",
                "Healthy" if ehi["execution_score"]>=80 else "Moderate" if ehi["execution_score"]>=60 else "Critical",
                "Healthy" if ehi["risk_score"]>=80 else "Moderate" if ehi["risk_score"]>=60 else "Critical",
                ehi["ehi_status"],
            ]
        })
        st.dataframe(scorecard, use_container_width=True, hide_index=True)

    divider()
    section_header("📋", "Recent Issues")
    display_cols = [c for c in ["issue_key","summary","status","priority",
                                "assignee","sprint","story_points"] if c in df.columns]
    st.dataframe(df[display_cols].head(20), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    main()
