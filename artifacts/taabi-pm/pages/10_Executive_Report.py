import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.data_loader import get_data, apply_global_filters
from utils.kpi_calculator import calculate_kpis, get_sprint_metrics
from utils.pdf_exporter import build_pdf
from utils.styles import apply_styles, hero, section_header, kpi_card, divider
import pandas as pd

st.set_page_config(page_title="Executive Report | Taabi", layout="wide")
apply_styles()

df = apply_global_filters(get_data())
kpis = calculate_kpis(df)
sprint_metrics = get_sprint_metrics(df)
ai_insights = st.session_state.get("ai_insights_text",
    "Visit the AI Insights page first to generate insights.")

hero("📄 Executive Report",
     "One-click PDF · KPI scorecard · Sprint health · AI insights",
     "Ready to Export", "✅")

col_opt, col_prev = st.columns([1, 2])

with col_opt:
    section_header("⚙️", "Report Options")
    st.markdown('<div style="background:white;border-radius:14px;padding:24px;'
                'box-shadow:0 2px 12px rgba(21,101,192,0.07);'
                'border:1px solid rgba(21,101,192,0.07)">', unsafe_allow_html=True)

    include_sprint  = st.checkbox("Sprint Health Table", value=True)
    include_ai      = st.checkbox("AI Insights",         value=True)
    st.markdown("---")
    report_title = st.text_input("Report Title", "Taabi PM Executive Report")
    period = st.text_input("Period", pd.Timestamp.now().strftime("%B %Y"))
    st.markdown("---")

    if st.button("📥 Generate PDF", use_container_width=True, type="primary"):
        with st.spinner("Building your report…"):
            try:
                pdf = build_pdf(
                    kpis=kpis,
                    sprint_metrics=sprint_metrics if include_sprint else None,
                    ai_insights=ai_insights if include_ai else "",
                )
                st.download_button("⬇️ Download PDF", pdf,
                    f"Taabi_Report_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.pdf",
                    "application/pdf", use_container_width=True)
                st.success("PDF ready!")
            except Exception as e:
                st.error(f"Error: {e}")
    st.markdown('</div>', unsafe_allow_html=True)

with col_prev:
    section_header("👁️", "Report Preview")

    hs = kpis["health_score"]
    hs_color = "#2E7D32" if hs>=80 else "#F57F17" if hs>=60 else "#C62828"

    kpi_html = ""
    for label, val, unit in [
        ("Total Stories",    kpis["total_stories"],       ""),
        ("Completed",        kpis["completed_stories"],   ""),
        ("Sprint OTIF",      kpis["sprint_otif"],         "%"),
        ("Health Score",     kpis["health_score"],        "/100"),
        ("Completion",       kpis["sprint_completion_pct"],"%"),
        ("Defect Leakage",   kpis["defect_leakage"],      "%"),
        ("Est. Accuracy",    kpis["estimation_accuracy"], "%"),
        ("Avg Resolution",   kpis["avg_resolution_days"], "d"),
    ]:
        kpi_html += f"""
        <div style="background:#F0F4FF;border-radius:10px;padding:12px 14px;text-align:center">
            <div style="font-size:10px;color:#90A4AE;font-weight:700;
                        text-transform:uppercase;letter-spacing:0.5px">{label}</div>
            <div style="font-size:20px;font-weight:800;color:#0D2B6E">{val}{unit}</div>
        </div>"""

    sprint_rows = ""
    if not sprint_metrics.empty:
        for _, r in sprint_metrics.iterrows():
            c = "#2E7D32" if r["predictability"]>=85 else "#F57F17" if r["predictability"]>=70 else "#C62828"
            sprint_rows += f"""
            <tr style="border-bottom:1px solid #F0F4FF">
                <td style="padding:8px 10px;font-size:12px">{r['sprint']}</td>
                <td style="padding:8px 10px;text-align:center;font-size:12px">{int(r['sp_planned'])}</td>
                <td style="padding:8px 10px;text-align:center;font-size:12px">{int(r['sp_done'])}</td>
                <td style="padding:8px 10px;text-align:center;font-size:12px;color:{c};font-weight:700">{r['predictability']}%</td>
                <td style="padding:8px 10px;text-align:center;font-size:12px">{r['otif']}%</td>
            </tr>"""

    ai_preview = ai_insights[:500]+"…" if len(ai_insights)>500 else ai_insights

    st.markdown(f"""
    <div style="background:white;border-radius:18px;padding:36px;
                box-shadow:0 4px 24px rgba(21,101,192,0.10);
                border:1px solid rgba(21,101,192,0.08)">

        <div style="text-align:center;border-bottom:3px solid #1565C0;padding-bottom:20px;margin-bottom:24px">
            <div style="font-size:22px;font-weight:800;color:#0D2B6E">{report_title}</div>
            <div style="font-size:12px;color:#90A4AE;margin-top:4px">
                {period} &nbsp;·&nbsp; Generated {pd.Timestamp.now().strftime('%d %b %Y %H:%M')}
            </div>
        </div>

        <div style="margin-bottom:8px">
            <div style="font-size:12px;font-weight:700;color:#1565C0;
                        text-transform:uppercase;letter-spacing:0.6px;margin-bottom:12px">
                Executive Health Index
            </div>
            <div style="display:flex;align-items:center;gap:16px;
                        background:#F8FAFF;border-radius:12px;padding:16px 20px">
                <div style="font-size:48px;font-weight:900;color:{hs_color};
                            line-height:1;letter-spacing:-2px">{hs}</div>
                <div>
                    <div style="font-size:13px;color:#455A64;font-weight:500">/100</div>
                    <div style="font-size:12px;color:{'#2E7D32' if hs>=80 else '#F57F17' if hs>=60 else '#C62828'};
                                font-weight:700;margin-top:2px">
                        {'Excellent' if hs>=80 else 'Good' if hs>=60 else 'Needs Attention'}
                    </div>
                </div>
            </div>
        </div>

        <div style="margin:20px 0">
            <div style="font-size:12px;font-weight:700;color:#1565C0;
                        text-transform:uppercase;letter-spacing:0.6px;margin-bottom:12px">KPI Scorecard</div>
            <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px">
                {kpi_html}
            </div>
        </div>

        <div style="margin:20px 0">
            <div style="font-size:12px;font-weight:700;color:#1565C0;
                        text-transform:uppercase;letter-spacing:0.6px;margin-bottom:10px">Sprint Health</div>
            <table style="width:100%;border-collapse:collapse;font-size:12px">
                <thead>
                    <tr style="background:#1565C0">
                        <th style="padding:10px;text-align:left;color:white;border-radius:6px 0 0 0">Sprint</th>
                        <th style="padding:10px;text-align:center;color:white">SP Planned</th>
                        <th style="padding:10px;text-align:center;color:white">SP Done</th>
                        <th style="padding:10px;text-align:center;color:white">Predictability</th>
                        <th style="padding:10px;text-align:center;color:white;border-radius:0 6px 0 0">OTIF</th>
                    </tr>
                </thead>
                <tbody>
                    {sprint_rows or '<tr><td colspan="5" style="text-align:center;padding:14px;color:#90A4AE">No sprint data</td></tr>'}
                </tbody>
            </table>
        </div>

        <div style="background:#F8FAFF;border-radius:10px;padding:16px;margin-top:16px">
            <div style="font-size:12px;font-weight:700;color:#1565C0;
                        text-transform:uppercase;letter-spacing:0.6px;margin-bottom:8px">AI Insights Preview</div>
            <div style="font-size:12px;color:#455A64;line-height:1.8">
                {ai_preview.replace(chr(10),'<br>')}
            </div>
        </div>

        <div style="text-align:center;font-size:10px;color:#90A4AE;
                    border-top:1px solid #F0F4FF;padding-top:14px;margin-top:18px">
            Taabi PM Sprint Dashboard &nbsp;·&nbsp; Confidential &nbsp;·&nbsp; {pd.Timestamp.now().year}
        </div>
    </div>
    """, unsafe_allow_html=True)
