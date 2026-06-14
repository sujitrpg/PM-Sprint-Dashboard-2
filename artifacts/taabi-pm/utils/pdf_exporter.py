from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                 TableStyle, HRFlowable, PageBreak)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
import io
from datetime import datetime
from typing import Dict, Any


TAABI_BLUE = colors.HexColor("#1565C0")
TAABI_LIGHT = colors.HexColor("#E3F2FD")
GREEN = colors.HexColor("#2E7D32")
AMBER = colors.HexColor("#F57F17")
RED = colors.HexColor("#C62828")
GRAY = colors.HexColor("#78909C")
WHITE = colors.white
DARK = colors.HexColor("#1A1A2E")


def get_status_color(val, green_thresh, amber_thresh, higher=True):
    if higher:
        return GREEN if val >= green_thresh else AMBER if val >= amber_thresh else RED
    else:
        return GREEN if val <= green_thresh else AMBER if val <= amber_thresh else RED


def build_pdf(kpis: Dict[str, Any], sprint_metrics, ai_insights: str = "") -> bytes:
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4,
                            leftMargin=1.5 * cm, rightMargin=1.5 * cm,
                            topMargin=1.5 * cm, bottomMargin=1.5 * cm)
    styles = getSampleStyleSheet()
    story = []

    title_style = ParagraphStyle("Title", parent=styles["Title"],
                                  fontSize=22, textColor=TAABI_BLUE, spaceAfter=4,
                                  alignment=TA_CENTER)
    subtitle_style = ParagraphStyle("Sub", parent=styles["Normal"],
                                     fontSize=10, textColor=GRAY, spaceAfter=12,
                                     alignment=TA_CENTER)
    heading_style = ParagraphStyle("H2", parent=styles["Heading2"],
                                    fontSize=14, textColor=TAABI_BLUE, spaceBefore=16,
                                    spaceAfter=6, borderPad=4)
    body_style = ParagraphStyle("Body", parent=styles["Normal"],
                                 fontSize=9, textColor=DARK, leading=14)
    kpi_label = ParagraphStyle("KPILabel", parent=styles["Normal"],
                                fontSize=8, textColor=GRAY, leading=10)
    kpi_value = ParagraphStyle("KPIValue", parent=styles["Normal"],
                                fontSize=16, textColor=TAABI_BLUE, leading=20, alignment=TA_CENTER)

    story.append(Paragraph("Taabi PM Sprint Dashboard", title_style))
    story.append(Paragraph(f"Executive Report  ·  Generated {datetime.now().strftime('%B %d, %Y %H:%M')}", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=2, color=TAABI_BLUE))
    story.append(Spacer(1, 0.3 * cm))

    story.append(Paragraph("KPI Scorecard", heading_style))

    kpi_items = [
        ("Total Stories", kpis.get("total_stories", 0), "", None, None, True),
        ("Completed", kpis.get("completed_stories", 0), "", None, None, True),
        ("Open Stories", kpis.get("open_stories", 0), "", None, None, False),
        ("Blocked", kpis.get("blocked_stories", 0), "", None, None, False),
        ("Sprint Completion", kpis.get("sprint_completion_pct", 0), "%", 85, 70, True),
        ("Sprint OTIF", kpis.get("sprint_otif", 0), "%", 90, 75, True),
        ("Defect Leakage", kpis.get("defect_leakage", 0), "%", 5, 10, False),
        ("Reopened %", kpis.get("reopened_pct", 0), "%", 5, 10, False),
        ("Avg Resolution", kpis.get("avg_resolution_days", 0), "d", 3, 7, False),
        ("Est. Accuracy", kpis.get("estimation_accuracy", 0), "%", 85, 70, True),
        ("Health Score", kpis.get("health_score", 0), "/100", 80, 60, True),
        ("SP Delivered", kpis.get("sp_done", 0), "pts", None, None, True),
    ]

    cols = 4
    rows_data = []
    for i in range(0, len(kpi_items), cols):
        row_cells = []
        for label, val, unit, g, a, hi in kpi_items[i:i + cols]:
            cell_color = WHITE
            if g is not None:
                fc = get_status_color(val, g, a, hi)
                if fc == GREEN:
                    cell_color = colors.HexColor("#E8F5E9")
                elif fc == AMBER:
                    cell_color = colors.HexColor("#FFF8E1")
                else:
                    cell_color = colors.HexColor("#FFEBEE")
            val_str = f"{val}{unit}"
            row_cells.append([
                Paragraph(label, kpi_label),
                Paragraph(val_str, kpi_value)
            ])
        while len(row_cells) < cols:
            row_cells.append([Paragraph("", kpi_label), Paragraph("", kpi_value)])
        rows_data.append(row_cells)

    flat_rows = []
    for row_cells in rows_data:
        label_row = [cell[0] for cell in row_cells]
        value_row = [cell[1] for cell in row_cells]
        flat_rows.append(label_row)
        flat_rows.append(value_row)

    col_width = (A4[0] - 3 * cm) / cols
    kpi_table = Table(flat_rows, colWidths=[col_width] * cols)
    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), TAABI_LIGHT),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#BBDEFB")),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUND", (0, 0), (-1, -1), [WHITE, TAABI_LIGHT]),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("ROUNDEDCORNERS", [4, 4, 4, 4]),
    ]))
    story.append(kpi_table)
    story.append(Spacer(1, 0.5 * cm))

    if sprint_metrics is not None and not sprint_metrics.empty:
        story.append(Paragraph("Sprint Health Summary", heading_style))
        headers = ["Sprint", "Total", "Done", "SP Planned", "SP Done", "Velocity", "Predictability", "OTIF"]
        rows = [headers]
        for _, r in sprint_metrics.iterrows():
            rows.append([
                str(r.get("sprint", "")),
                str(r.get("total_stories", "")),
                str(r.get("done_stories", "")),
                str(r.get("sp_planned", "")),
                str(r.get("sp_done", "")),
                str(r.get("velocity", "")),
                f"{r.get('predictability', 0)}%",
                f"{r.get('otif', 0)}%",
            ])
        col_w = (A4[0] - 3 * cm) / len(headers)
        sprint_table = Table(rows, colWidths=[col_w] * len(headers))
        sprint_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), TAABI_BLUE),
            ("TEXTCOLOR", (0, 0), (-1, 0), WHITE),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#BBDEFB")),
            ("ROWBACKGROUND", (1, 0), (-1, -1), [WHITE, TAABI_LIGHT]),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
        ]))
        story.append(sprint_table)

    story.append(PageBreak())

    if ai_insights:
        story.append(Paragraph("AI Product Insights", heading_style))
        story.append(HRFlowable(width="100%", thickness=1, color=TAABI_LIGHT))
        story.append(Spacer(1, 0.2 * cm))
        for line in ai_insights.split("\n"):
            if line.strip():
                style = heading_style if line.startswith("##") else body_style
                text = line.replace("##", "").strip()
                story.append(Paragraph(text, style))
                story.append(Spacer(1, 0.1 * cm))

    story.append(Spacer(1, 0.5 * cm))
    story.append(HRFlowable(width="100%", thickness=1, color=TAABI_BLUE))
    story.append(Paragraph(
        f"Taabi PM Sprint Dashboard  ·  Confidential  ·  {datetime.now().strftime('%Y')}",
        ParagraphStyle("Footer", parent=styles["Normal"], fontSize=8, textColor=GRAY, alignment=TA_CENTER)
    ))

    doc.build(story)
    return buf.getvalue()
