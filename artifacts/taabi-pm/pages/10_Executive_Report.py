import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import get_data, apply_global_filters
from utils.kpi_calculator import calculate_kpis, get_sprint_metrics
from utils.pdf_exporter import build_pdf
import pandas as pd

st.set_page_config(page_title="Executive Report | Taabi", layout="wide")
st.markdown("""
<style>
.block-container{padding-top:1rem!important}
.report-preview{background:white;border-radius:12px;padding:32px;box-shadow:0 4px 20px rgba(21,101,192,0.12);border:1px solid #BBDEFB;max-width:800px;margin:0 auto}
.report-header{text-align:center;border-bottom:3px solid #1565C0;padding-bottom:20px;margin-bottom:24px}
.report-title{font-size:28px;font-weight:700;color:#1565C0;margin:0}
.report-subtitle{font-size:13px;color:#78909C;margin-top:4px}
.report-section{margin-bottom:20px}
.report-section-title{font-size:14px;font-weight:700;color:#1565C0;border-bottom:1px solid #E3F2FD;padding-bottom:6px;margin-bottom:12px;text-transform:uppercase;letter-spacing:0.5px}
.kpi-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin-bottom:16px}
.kpi-box{background:#F0F4FF;border-radius:8px;padding:12px;text-align:center;border:1px solid #BBDEFB}
.kpi-box-label{font-size:10px;color:#78909C;font-weight:600;text-transform:uppercase}
.kpi-box-val{font-size:20px;font-weight:700;color:#1565C0}
</style>""", unsafe_allow_html=True)

df = apply_global_filters(get_data())
kpis = calculate_kpis(df)
sprint_metrics = get_sprint_metrics(df)

ai_insights = st.session_state.get("ai_insights_text", "Visit the AI Insights page first to generate insights.")

st.markdown("## 📄 Executive Report")
st.markdown("One-click PDF report generation with KPIs, sprint health, quality, risks, and AI insights.")

st.markdown("---")

col_options, col_preview = st.columns([1, 2])

with col_options:
    st.markdown("### Report Options")
    include_kpis = st.checkbox("KPI Scorecard", value=True)
    include_sprint = st.checkbox("Sprint Health", value=True)
    include_delivery = st.checkbox("Delivery Health", value=True)
    include_risks = st.checkbox("Risks & Escalations", value=True)
    include_ai = st.checkbox("AI Insights", value=True)

    report_title = st.text_input("Report Title", "Taabi PM Executive Report")
    period = st.text_input("Reporting Period", pd.Timestamp.now().strftime("%B %Y"))

    st.markdown("---")
    if st.button("📥 Generate & Download PDF Report", use_container_width=True, type="primary"):
        with st.spinner("Generating PDF report..."):
            try:
                pdf_bytes = build_pdf(
                    kpis=kpis,
                    sprint_metrics=sprint_metrics if include_sprint else None,
                    ai_insights=ai_insights if include_ai else "",
                )
                st.download_button(
                    label="⬇️ Download PDF",
                    data=pdf_bytes,
                    file_name=f"Taabi_PM_Report_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )
                st.success("✅ PDF generated successfully!")
            except Exception as e:
                st.error(f"PDF generation error: {e}")

with col_preview:
    st.markdown("### Report Preview")

    kpi_boxes = "".join(f"""
    <div class="kpi-box">
        <div class="kpi-box-label">{label}</div>
        <div class="kpi-box-val">{val}</div>
    </div>""" for label, val in [
        ("Total Stories", kpis["total_stories"]),
        ("Completed", kpis["completed_stories"]),
        ("Sprint OTIF", f"{kpis['sprint_otif']}%"),
        ("Health Score", f"{kpis['health_score']}/100"),
        ("Completion", f"{kpis['sprint_completion_pct']}%"),
        ("Defect Leakage", f"{kpis['defect_leakage']}%"),
        ("Estimation Acc.", f"{kpis['estimation_accuracy']}%"),
        ("Avg Resolution", f"{kpis['avg_resolution_days']}d"),
    ])

    sprint_rows = ""
    if not sprint_metrics.empty:
        for _, row in sprint_metrics.iterrows():
            color = "#2E7D32" if row["predictability"] >= 85 else "#F57F17" if row["predictability"] >= 70 else "#C62828"
            sprint_rows += f"""
            <tr>
                <td style="padding:6px 8px">{row['sprint']}</td>
                <td style="padding:6px 8px;text-align:center">{int(row['sp_planned'])}</td>
                <td style="padding:6px 8px;text-align:center">{int(row['sp_done'])}</td>
                <td style="padding:6px 8px;text-align:center;color:{color};font-weight:700">{row['predictability']}%</td>
                <td style="padding:6px 8px;text-align:center">{row['otif']}%</td>
            </tr>"""

    ai_text = ai_insights[:600] + "..." if len(ai_insights) > 600 else ai_insights

    st.markdown(f"""
    <div class="report-preview">
        <div class="report-header">
            <div class="report-title">{report_title}</div>
            <div class="report-subtitle">{period} &nbsp;·&nbsp; Generated {pd.Timestamp.now().strftime('%B %d, %Y %H:%M')}</div>
        </div>

        <div class="report-section">
            <div class="report-section-title">KPI Scorecard</div>
            <div class="kpi-grid">{kpi_boxes}</div>
        </div>

        <div class="report-section">
            <div class="report-section-title">Sprint Health</div>
            <table style="width:100%;border-collapse:collapse;font-size:12px">
                <thead>
                    <tr style="background:#1565C0;color:white">
                        <th style="padding:8px;text-align:left">Sprint</th>
                        <th style="padding:8px;text-align:center">SP Planned</th>
                        <th style="padding:8px;text-align:center">SP Done</th>
                        <th style="padding:8px;text-align:center">Predictability</th>
                        <th style="padding:8px;text-align:center">OTIF</th>
                    </tr>
                </thead>
                <tbody>{sprint_rows or '<tr><td colspan="5" style="text-align:center;padding:12px;color:#78909C">No sprint data</td></tr>'}</tbody>
            </table>
        </div>

        <div class="report-section">
            <div class="report-section-title">AI Insights Preview</div>
            <div style="font-size:12px;color:#1A1A2E;line-height:1.7;background:#F8FAFF;padding:12px;border-radius:8px">
                {ai_text.replace(chr(10), '<br>')}
            </div>
        </div>

        <div style="text-align:center;font-size:10px;color:#78909C;border-top:1px solid #E3F2FD;padding-top:12px;margin-top:16px">
            Taabi PM Dashboard &nbsp;·&nbsp; Confidential &nbsp;·&nbsp; {pd.Timestamp.now().year}
        </div>
    </div>
    """, unsafe_allow_html=True)
