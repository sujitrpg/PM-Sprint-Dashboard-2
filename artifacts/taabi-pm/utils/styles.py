GLOBAL_CSS = """
<style>
/* ─── Reset & Base ─────────────────────────────────── */
html, body, [data-testid="stAppViewContainer"] {
    font-family: 'Inter', 'Segoe UI', system-ui, sans-serif !important;
    background: #F4F6FB !important;
}
.block-container {
    padding: 2rem 2.5rem 3rem !important;
    max-width: 1400px !important;
}
[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stDecoration"] { display: none !important; }
footer { display: none !important; }

/* ─── Sidebar ──────────────────────────────────────── */
[data-testid="stSidebar"] {
    background: linear-gradient(175deg, #0D2B6E 0%, #1565C0 60%, #1976D2 100%) !important;
    border-right: none !important;
    box-shadow: 4px 0 24px rgba(13,43,110,0.18) !important;
}
[data-testid="stSidebar"] > div { padding: 0 !important; }
[data-testid="stSidebar"] * { color: #E3F0FF !important; }
[data-testid="stSidebar"] .stMarkdown h3 {
    color: white !important;
    font-size: 18px !important;
    font-weight: 700 !important;
    letter-spacing: -0.3px;
}
[data-testid="stSidebar"] hr {
    border-color: rgba(255,255,255,0.15) !important;
    margin: 12px 0 !important;
}
[data-testid="stSidebar"] .stMultiSelect > div > div {
    background: rgba(255,255,255,0.1) !important;
    border-color: rgba(255,255,255,0.25) !important;
    border-radius: 8px !important;
}
[data-testid="stSidebar"] label {
    color: #BBDEFB !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    letter-spacing: 0.6px !important;
    text-transform: uppercase !important;
}
[data-testid="stSidebar"] .stFileUploader {
    background: rgba(255,255,255,0.1) !important;
    border: 1.5px dashed rgba(255,255,255,0.35) !important;
    border-radius: 10px !important;
    padding: 8px !important;
}
[data-testid="stSidebar"] .stFileUploader label { text-transform: none !important; }
[data-testid="stSidebar"] small, [data-testid="stSidebar"] .stCaption {
    color: rgba(255,255,255,0.55) !important;
    font-size: 11px !important;
}
[data-testid="stSidebar"] .stToggle label { text-transform: none !important; }

/* ─── Page Header ──────────────────────────────────── */
.page-hero {
    background: linear-gradient(120deg, #0D2B6E 0%, #1565C0 55%, #1E88E5 100%);
    border-radius: 18px;
    padding: 32px 36px;
    margin-bottom: 28px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    box-shadow: 0 8px 32px rgba(21,101,192,0.22);
    position: relative;
    overflow: hidden;
}
.page-hero::after {
    content: '';
    position: absolute;
    right: -60px; top: -60px;
    width: 240px; height: 240px;
    background: rgba(255,255,255,0.06);
    border-radius: 50%;
}
.page-hero-title {
    font-size: 26px;
    font-weight: 800;
    color: white;
    letter-spacing: -0.5px;
    margin: 0 0 4px 0;
    line-height: 1.2;
}
.page-hero-sub {
    font-size: 13px;
    color: rgba(255,255,255,0.72);
    margin: 0;
    font-weight: 400;
}
.page-hero-badge {
    background: rgba(255,255,255,0.15);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255,255,255,0.25);
    border-radius: 12px;
    padding: 14px 20px;
    text-align: center;
    min-width: 110px;
}
.page-hero-badge-label {
    font-size: 10px;
    color: rgba(255,255,255,0.65);
    text-transform: uppercase;
    letter-spacing: 0.8px;
    font-weight: 600;
}
.page-hero-badge-val {
    font-size: 24px;
    font-weight: 800;
    color: white;
    line-height: 1.1;
}

/* ─── KPI Cards ─────────────────────────────────────── */
.kpi-grid {
    display: grid;
    gap: 16px;
    margin-bottom: 8px;
}
.kpi-card {
    background: white;
    border-radius: 16px;
    padding: 22px 24px;
    box-shadow: 0 2px 12px rgba(21,101,192,0.07);
    border: 1px solid rgba(21,101,192,0.07);
    position: relative;
    overflow: hidden;
    transition: transform 0.15s, box-shadow 0.15s;
}
.kpi-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(21,101,192,0.13);
}
.kpi-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 4px;
    border-radius: 16px 16px 0 0;
}
.kpi-card.green::before  { background: linear-gradient(90deg, #2E7D32, #43A047); }
.kpi-card.amber::before  { background: linear-gradient(90deg, #F57F17, #FFA000); }
.kpi-card.red::before    { background: linear-gradient(90deg, #C62828, #E53935); }
.kpi-card.blue::before   { background: linear-gradient(90deg, #1565C0, #1E88E5); }
.kpi-icon {
    width: 40px; height: 40px;
    border-radius: 12px;
    display: flex; align-items: center; justify-content: center;
    font-size: 18px;
    margin-bottom: 14px;
}
.kpi-icon.green { background: #E8F5E9; }
.kpi-icon.amber { background: #FFF8E1; }
.kpi-icon.red   { background: #FFEBEE; }
.kpi-icon.blue  { background: #E3F2FD; }
.kpi-label {
    font-size: 11px;
    font-weight: 700;
    color: #90A4AE;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin-bottom: 6px;
}
.kpi-value {
    font-size: 32px;
    font-weight: 800;
    color: #0D2B6E;
    line-height: 1;
    letter-spacing: -1px;
    margin-bottom: 10px;
}
.kpi-value span { font-size: 14px; font-weight: 500; color: #90A4AE; letter-spacing: 0; }
.kpi-status {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    font-size: 11px;
    font-weight: 700;
    padding: 3px 10px;
    border-radius: 20px;
    letter-spacing: 0.2px;
}
.kpi-status.green { background: #E8F5E9; color: #2E7D32; }
.kpi-status.amber { background: #FFF8E1; color: #E65100; }
.kpi-status.red   { background: #FFEBEE; color: #C62828; }
.kpi-status.blue  { background: #E3F2FD; color: #1565C0; }

/* ─── Section Headers ───────────────────────────────── */
.section-header {
    display: flex;
    align-items: center;
    gap: 10px;
    margin: 28px 0 18px;
}
.section-header-icon {
    width: 36px; height: 36px;
    background: #E3F2FD;
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 16px;
    flex-shrink: 0;
}
.section-header-text {
    font-size: 17px;
    font-weight: 700;
    color: #0D2B6E;
    letter-spacing: -0.3px;
}
.section-header-line {
    flex: 1;
    height: 1px;
    background: linear-gradient(90deg, #E3F2FD, transparent);
}

/* ─── Chart Cards ───────────────────────────────────── */
.chart-card {
    background: white;
    border-radius: 16px;
    padding: 24px;
    box-shadow: 0 2px 12px rgba(21,101,192,0.06);
    border: 1px solid rgba(21,101,192,0.07);
    margin-bottom: 4px;
}

/* ─── Data Tables ───────────────────────────────────── */
[data-testid="stDataFrame"] {
    border-radius: 12px !important;
    overflow: hidden !important;
    border: 1px solid #E3F2FD !important;
}
[data-testid="stDataFrame"] th {
    background: #F0F4FF !important;
    color: #1565C0 !important;
    font-weight: 700 !important;
    font-size: 12px !important;
    text-transform: uppercase !important;
    letter-spacing: 0.5px !important;
    padding: 10px 14px !important;
}
[data-testid="stDataFrame"] td {
    padding: 9px 14px !important;
    font-size: 13px !important;
    color: #1A2B4E !important;
    border-bottom: 1px solid #F0F4FF !important;
}
[data-testid="stDataFrame"] tr:hover td { background: #F8FAFF !important; }

/* ─── Metric Widget Override ─────────────────────────── */
[data-testid="metric-container"] {
    background: white !important;
    border-radius: 14px !important;
    padding: 18px 22px !important;
    box-shadow: 0 2px 10px rgba(21,101,192,0.07) !important;
    border: 1px solid rgba(21,101,192,0.07) !important;
}
[data-testid="metric-container"] label {
    font-size: 11px !important;
    color: #90A4AE !important;
    font-weight: 700 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.7px !important;
}
[data-testid="metric-container"] [data-testid="stMetricValue"] {
    font-size: 26px !important;
    font-weight: 800 !important;
    color: #0D2B6E !important;
    letter-spacing: -0.5px !important;
}

/* ─── Tabs ──────────────────────────────────────────── */
[data-baseweb="tab-list"] {
    background: #F0F4FF !important;
    border-radius: 12px !important;
    padding: 4px !important;
    gap: 2px !important;
    border: none !important;
    margin-bottom: 20px !important;
}
[data-baseweb="tab"] {
    border-radius: 9px !important;
    padding: 8px 20px !important;
    font-weight: 600 !important;
    font-size: 13px !important;
    color: #607D8B !important;
    border: none !important;
    background: transparent !important;
    transition: all 0.15s !important;
}
[aria-selected="true"][data-baseweb="tab"] {
    background: white !important;
    color: #1565C0 !important;
    box-shadow: 0 2px 8px rgba(21,101,192,0.12) !important;
}
[data-baseweb="tab-highlight"] { display: none !important; }
[data-baseweb="tab-border"] { display: none !important; }

/* ─── Selectbox & Multiselect ───────────────────────── */
[data-testid="stSelectbox"] > div > div,
[data-testid="stMultiSelect"] > div > div {
    border-radius: 10px !important;
    border-color: #BBDEFB !important;
    background: white !important;
    font-size: 13px !important;
}
[data-testid="stSelectbox"] label,
[data-testid="stMultiSelect"] label {
    font-size: 12px !important;
    font-weight: 600 !important;
    color: #607D8B !important;
    text-transform: uppercase !important;
    letter-spacing: 0.5px !important;
}

/* ─── Sidebar white-box text → dark ────────────────── */
[data-testid="stSidebar"] [data-testid="stMultiSelect"] > div > div *,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="select"] *,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="input"] *,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] span,
[data-testid="stSidebar"] [data-testid="stMultiSelect"] div[class*="placeholder"],
[data-testid="stSidebar"] [data-testid="stSelectbox"] > div > div *,
[data-testid="stSidebar"] [data-testid="stSelectbox"] span {
    color: #1A1A2E !important;
}
[data-testid="stSidebar"] .stFileUploader [data-testid="stFileUploaderDropzone"] *,
[data-testid="stSidebar"] .stFileUploader [data-testid="stFileUploaderDropzone"] span,
[data-testid="stSidebar"] .stFileUploader [data-testid="stFileUploaderDropzone"] small,
[data-testid="stSidebar"] .stFileUploader button span,
[data-testid="stSidebar"] .stFileUploader [data-testid="baseButton-secondary"] span {
    color: #1A1A2E !important;
}

/* ─── Buttons ───────────────────────────────────────── */
[data-testid="baseButton-primary"] {
    background: linear-gradient(135deg, #1565C0, #1E88E5) !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 700 !important;
    font-size: 14px !important;
    padding: 12px 28px !important;
    box-shadow: 0 4px 14px rgba(21,101,192,0.30) !important;
    transition: all 0.15s !important;
}
[data-testid="baseButton-primary"]:hover {
    transform: translateY(-1px) !important;
    box-shadow: 0 6px 20px rgba(21,101,192,0.40) !important;
}
[data-testid="baseButton-secondary"] {
    border-radius: 10px !important;
    border-color: #BBDEFB !important;
    color: #1565C0 !important;
    font-weight: 600 !important;
}

/* ─── Alerts ────────────────────────────────────────── */
[data-testid="stAlert"] {
    border-radius: 12px !important;
    border: none !important;
    font-size: 13px !important;
}

/* ─── Success / Warning / Error ─────────────────────── */
.info-banner {
    background: #E3F2FD;
    border-radius: 12px;
    padding: 14px 20px;
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 13px;
    color: #1565C0;
    font-weight: 500;
    margin-bottom: 20px;
    border-left: 4px solid #1565C0;
}
.insight-box {
    background: white;
    border-radius: 14px;
    padding: 24px;
    border-left: 5px solid;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    margin-bottom: 16px;
}
.insight-box h4 {
    font-size: 13px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    margin: 0 0 12px;
}
.insight-box p {
    font-size: 13px;
    color: #455A64;
    line-height: 1.75;
    margin: 0;
}
.status-pill {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 0.3px;
}
.status-on-track { background: #E8F5E9; color: #2E7D32; }
.status-at-risk  { background: #FFF8E1; color: #E65100; }
.status-delayed  { background: #FFEBEE; color: #C62828; }

/* ─── KPI details button (grid mode) ────────────────── */
.kpi-details-btn > div > button {
    background: transparent !important;
    border: 1px solid #BBDEFB !important;
    border-radius: 8px !important;
    color: #1565C0 !important;
    font-size: 11px !important;
    font-weight: 600 !important;
    padding: 4px 10px !important;
    margin-top: 6px !important;
    height: auto !important;
    line-height: 1.4 !important;
    box-shadow: none !important;
    transition: background 0.15s, border-color 0.15s !important;
}
.kpi-details-btn > div > button:hover {
    background: #E3F2FD !important;
    border-color: #1565C0 !important;
    transform: none !important;
}

/* ─── Back button (featured mode) ───────────────────── */
.kpi-back-btn > div > button {
    background: transparent !important;
    border: 1px solid #BBDEFB !important;
    border-radius: 8px !important;
    color: #1565C0 !important;
    font-size: 12px !important;
    font-weight: 600 !important;
    padding: 6px 16px !important;
    height: auto !important;
    box-shadow: none !important;
    margin-bottom: 12px !important;
    transition: background 0.15s !important;
}
.kpi-back-btn > div > button:hover {
    background: #E3F2FD !important;
    transform: none !important;
}

/* ─── 3D keyframe animations ─────────────────────────── */
@keyframes kpi-featured-in {
    0%   { transform: scale(0.96) translateY(-8px); opacity: 0; }
    60%  { transform: scale(1.01) translateY(2px);  opacity: 1; }
    100% { transform: scale(1)    translateY(0);    opacity: 1; }
}

@keyframes kpi-drilldown-3d {
    0% {
        transform: perspective(1400px) rotateX(-90deg) scaleY(0.6);
        opacity: 0;
        transform-origin: top center;
        box-shadow: 0 0 0 rgba(21,101,192,0);
    }
    50% {
        transform: perspective(1400px) rotateX(10deg) scaleY(1.03);
        opacity: 1;
        transform-origin: top center;
        box-shadow: 0 40px 90px rgba(21,101,192,0.30);
    }
    72% {
        transform: perspective(1400px) rotateX(-4deg) scaleY(0.99);
        transform-origin: top center;
    }
    88% {
        transform: perspective(1400px) rotateX(1.5deg) scaleY(1);
        transform-origin: top center;
    }
    100% {
        transform: perspective(1400px) rotateX(0deg) scaleY(1);
        opacity: 1;
        transform-origin: top center;
        box-shadow: 0 8px 32px rgba(21,101,192,0.13);
    }
}

@keyframes drilldown-row-in {
    0%   { opacity: 0; transform: translateY(12px); }
    100% { opacity: 1; transform: translateY(0); }
}

/* ─── Featured KPI card ──────────────────────────────── */
.kpi-featured-card {
    display: flex;
    align-items: center;
    gap: 24px;
    background: white;
    border-radius: 18px 18px 0 0;
    padding: 22px 28px;
    box-shadow: 0 4px 20px rgba(21,101,192,0.10);
    border: 1.5px solid #E3EAF6;
    border-bottom: none;
    position: relative;
    overflow: hidden;
    animation: kpi-featured-in 0.38s cubic-bezier(0.34, 1.56, 0.64, 1) both;
}
.kpi-featured-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 4px;
    background: linear-gradient(90deg, #0D2B6E, #1565C0, #1E88E5, #42A5F5, #1E88E5);
    background-size: 200% 100%;
    animation: shimmer-bar 2.5s linear infinite;
}
@keyframes shimmer-bar {
    0%   { background-position: 200% 0; }
    100% { background-position: -200% 0; }
}
.kpi-featured-icon-wrap {
    width: 68px;
    height: 68px;
    border-radius: 20px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    font-size: 30px;
}
.kpi-featured-name {
    font-size: 10px;
    font-weight: 700;
    color: #90A4AE;
    text-transform: uppercase;
    letter-spacing: 0.9px;
    margin-bottom: 4px;
}
.kpi-featured-value {
    font-size: 52px;
    font-weight: 900;
    letter-spacing: -2.5px;
    line-height: 1;
}
.kpi-featured-unit {
    font-size: 18px;
    font-weight: 500;
    color: #90A4AE;
    letter-spacing: 0;
}
.kpi-featured-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 9px 18px;
    border-radius: 28px;
    font-size: 13px;
    font-weight: 700;
    margin-left: auto;
    flex-shrink: 0;
}
.kpi-featured-target {
    font-size: 12px;
    color: #90A4AE;
    padding-left: 20px;
    border-left: 1px solid #E3EAF6;
    flex-shrink: 0;
}

/* ─── 3D animated drill-down panel ──────────────────── */
.drilldown-panel-3d {
    background: white;
    border-radius: 0 0 18px 18px;
    border: 1.5px solid #E3EAF6;
    border-top: none;
    overflow: hidden;
    animation: kpi-drilldown-3d 0.70s cubic-bezier(0.23, 1, 0.32, 1) both;
    transform-origin: top center;
    position: relative;
}
.drilldown-glow-line {
    height: 3px;
    width: 100%;
}
.drilldown-inner {
    padding: 24px 28px 20px;
}

/* ─── Formula & value chips ──────────────────────────── */
.drilldown-formula-box {
    background: #F0F4FF;
    border-radius: 12px;
    padding: 16px 20px;
    border-left: 4px solid #1565C0;
    margin-bottom: 18px;
}
.drilldown-formula-title {
    font-size: 10px;
    font-weight: 700;
    color: #1565C0;
    text-transform: uppercase;
    letter-spacing: 0.8px;
    margin-bottom: 6px;
}
.drilldown-formula-text {
    font-size: 14px;
    font-weight: 700;
    color: #0D2B6E;
    font-family: 'Courier New', monospace;
    margin-bottom: 6px;
}
.drilldown-formula-detail {
    font-size: 12px;
    color: #607D8B;
    line-height: 1.6;
}
.drilldown-value-chip {
    display: inline-flex;
    flex-direction: column;
    background: #F8FAFF;
    border: 1px solid #E3EAF6;
    border-radius: 10px;
    padding: 10px 16px;
    min-width: 90px;
}
.drilldown-value-label {
    font-size: 9px;
    font-weight: 700;
    color: #90A4AE;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    margin-bottom: 2px;
}
.drilldown-value-num {
    font-size: 17px;
    font-weight: 800;
    color: #0D2B6E;
}
.drilldown-table-title {
    font-size: 11px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.6px;
    margin-bottom: 8px;
    padding-bottom: 6px;
    border-bottom: 2px solid #E3F2FD;
}
.drilldown-tables-row {
    animation: drilldown-row-in 0.5s 0.45s cubic-bezier(0.23,1,0.32,1) both;
}

/* ─── Sidebar content padding ───────────────────────── */
.sidebar-content { padding: 24px 20px; }

/* ─── Divider ───────────────────────────────────────── */
.styled-divider {
    height: 1px;
    background: linear-gradient(90deg, #E3F2FD 0%, #BBDEFB 50%, #E3F2FD 100%);
    border: none;
    margin: 28px 0;
}
</style>
"""


def apply_styles():
    import streamlit as st
    st.markdown(GLOBAL_CSS, unsafe_allow_html=True)


def hero(title: str, subtitle: str, badge_label: str = "", badge_value: str = ""):
    badge_html = (
        f'<div class="page-hero-badge">'
        f'<div class="page-hero-badge-label">{badge_label}</div>'
        f'<div class="page-hero-badge-val">{badge_value}</div>'
        f'</div>'
    ) if (badge_label and badge_value) else ""
    import streamlit as st
    st.markdown(
        f'<div class="page-hero">'
        f'<div>'
        f'<div class="page-hero-title">{title}</div>'
        f'<div class="page-hero-sub">{subtitle}</div>'
        f'</div>'
        f'{badge_html}'
        f'</div>',
        unsafe_allow_html=True,
    )


def page_header(title: str, subtitle: str = ""):
    import streamlit as st
    sub_html = (
        f'<div style="font-size:12px;color:#90A4AE;margin-top:4px;font-weight:400">{subtitle}</div>'
        if subtitle else ""
    )
    st.markdown(
        f'<div style="padding:14px 0 12px;border-bottom:2px solid #E3EAF6;margin-bottom:8px">'
        f'<span style="font-size:22px;font-weight:800;color:#0D2B6E">{title}</span>'
        f'{sub_html}'
        f'</div>',
        unsafe_allow_html=True,
    )


def section_header(icon: str, text: str):
    import streamlit as st
    st.markdown(f"""
    <div class="section-header">
        <div class="section-header-icon">{icon}</div>
        <div class="section-header-text">{text}</div>
        <div class="section-header-line"></div>
    </div>
    """, unsafe_allow_html=True)


def kpi_card(label: str, value, unit: str = "", icon: str = "📊",
             color: str = "blue", status_text: str = ""):
    import streamlit as st
    status_html = ""
    if status_text:
        status_map = {
            "On Track": ("green", "✅"),
            "At Risk": ("amber", "⚠️"),
            "Off Track": ("red", "🔴"),
        }
        sc, si = status_map.get(status_text, ("blue", "ℹ️"))
        status_html = f'<div class="kpi-status {sc}">{si} {status_text}</div>'

    st.markdown(f"""
    <div class="kpi-card {color}">
        <div class="kpi-icon {color}">{icon}</div>
        <div class="kpi-label">{label}</div>
        <div class="kpi-value">{value}<span> {unit}</span></div>
        {status_html}
    </div>
    """, unsafe_allow_html=True)


def divider():
    import streamlit as st
    st.markdown('<hr class="styled-divider">', unsafe_allow_html=True)
