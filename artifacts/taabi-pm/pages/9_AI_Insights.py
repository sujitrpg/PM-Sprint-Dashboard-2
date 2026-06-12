import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.data_loader import get_data, apply_global_filters
from utils.kpi_calculator import calculate_kpis, get_sprint_metrics
from utils.styles import apply_styles, hero, section_header, divider
import pandas as pd

st.set_page_config(page_title="AI Insights | Taabi", layout="wide")
apply_styles()

df = apply_global_filters(get_data())
kpis = calculate_kpis(df)
sprint_metrics = get_sprint_metrics(df)


def generate(kpis, sprint_metrics):
    has = not sprint_metrics.empty and len(sprint_metrics) >= 2
    last = sprint_metrics.iloc[-1] if has else None
    prev = sprint_metrics.iloc[-2] if has and len(sprint_metrics)>=2 else None

    vel_change = round(last["velocity"]-prev["velocity"],1) if last and prev else 0
    vel_dir = "increased" if vel_change>=0 else "decreased"
    vel_pct = abs(round(vel_change/max(1, prev["velocity"])*100,1)) if prev else 0

    sprint = []
    if last:
        sprint += [
            f"Velocity {vel_dir} by {vel_pct}% vs previous sprint ({int(prev['velocity'])} → {int(last['velocity'])} SP).",
            f"Sprint predictability is {last['predictability']}% — {'above' if last['predictability']>=85 else 'below'} the 85% target.",
            f"OTIF stands at {last['otif']}% — {'meeting' if last['otif']>=90 else 'missing'} the 90% delivery target.",
            f"First-Time-Right is {last['first_time_right']}%, indicating {'strong' if last['first_time_right']>=85 else 'moderate'} quality discipline.",
        ]
    else:
        sprint = ["Upload data with sprint information for sprint-level analysis."]

    risk = []
    if kpis["blocked_stories"]>5:
        risk.append(f"{kpis['blocked_stories']} blocked stories detected — immediate dependency resolution required.")
    else:
        risk.append(f"Blocked story count is low ({kpis['blocked_stories']}). No significant blockers.")
    if kpis["reopened_pct"]>8:
        risk.append(f"Reopened story rate {kpis['reopened_pct']}% exceeds 8% threshold by {round(kpis['reopened_pct']-8,1)}% — review acceptance criteria.")
    else:
        risk.append(f"Reopened story rate ({kpis['reopened_pct']}%) within acceptable limits.")
    if kpis["avg_resolution_days"]>7:
        risk.append(f"Average resolution time {kpis['avg_resolution_days']} days exceeds 7-day SLA. Sprint capacity review recommended.")
    else:
        risk.append(f"Average resolution time ({kpis['avg_resolution_days']}d) within SLA targets.")
    if kpis["open_stories"]>kpis["total_stories"]*0.4:
        risk.append(f"Open backlog at {kpis['open_stories']} items ({round(kpis['open_stories']/max(1,kpis['total_stories'])*100)}% of total). Grooming recommended.")

    quality = []
    dl = kpis["defect_leakage"]
    if dl<=5:   quality.append(f"Defect leakage at {dl}% — excellent quality gate performance.")
    elif dl<=10: quality.append(f"Defect leakage at {dl}% — approaching the 10% threshold. Review QA coverage.")
    else:        quality.append(f"Defect leakage at {dl}% exceeds threshold. Immediate QA process review required.")
    ea = kpis["estimation_accuracy"]
    quality.append(f"Estimation accuracy {ea}% — {'well-calibrated teams' if ea>=85 else 'planning poker sessions recommended'}.")
    if has and len(sprint_metrics)>=3 and sprint_metrics.tail(3)["first_time_right"].is_monotonic_increasing:
        quality.append("First-Time-Right % has improved for three consecutive sprints — quality culture strengthening.")

    delivery = []
    done_pct = round(kpis["completed_stories"]/max(1,kpis["total_stories"])*100,1)
    delivery += [
        f"{kpis['completed_stories']} of {kpis['total_stories']} stories completed ({done_pct}% completion rate).",
        f"{kpis['sp_done']} story points delivered of {kpis['sp_planned']} planned — OTIF: {kpis['sprint_otif']}%.",
        f"Executive Health Index: {kpis['health_score']}/100 — {'Excellent' if kpis['health_score']>=80 else 'Good' if kpis['health_score']>=60 else 'Needs Attention'}.",
    ]

    recs = []
    if kpis["estimation_accuracy"]<75:
        recs.append(("🔴 HIGH", "Improve Estimation Practices",
            f"Accuracy at {kpis['estimation_accuracy']}%. Introduce Planning Poker, story decomposition workshops, and historical velocity analysis. Target: 85%+ within 2 sprints."))
    if kpis["blocked_stories"]>3:
        recs.append(("🔴 HIGH", "Resolve Sprint Blockers",
            f"{kpis['blocked_stories']} items blocked. Schedule daily blocker reviews. Assign scrum master to track dependencies. Clear P0/P1 blockers within 48 hours."))
    if kpis["defect_leakage"]>8:
        recs.append(("🟡 MEDIUM", "Strengthen Quality Gates",
            f"Defect leakage at {kpis['defect_leakage']}%. Implement automated regression, mandatory code review SLA < 4h, and shift-left testing."))
    if kpis["reopened_pct"]>5:
        recs.append(("🟡 MEDIUM", "Tighten Acceptance Criteria",
            f"Reopened rate {kpis['reopened_pct']}%. Implement Definition of Done checklist, 3-amigos review, and UAT sign-off before Done."))
    if kpis["sprint_completion_pct"]<80:
        recs.append(("🟡 MEDIUM", "Optimize Sprint Capacity",
            f"Completion at {kpis['sprint_completion_pct']}%. Review velocity trends, account for 20% meeting overhead, add buffer stories."))
    if not recs:
        recs.append(("🟢 INFO", "Strong Performance — Sustain Momentum",
            "All KPIs performing well. Focus on velocity consistency, proactive grooming, and knowledge sharing."))
    return dict(sprint=sprint, risk=risk, quality=quality, delivery=delivery, recs=recs)


hero("🤖 AI Product Insights",
     "Rule-based executive intelligence — auto-generated from your Jira data",
     "Health Score", f"{kpis['health_score']}/100")

col_btn, _ = st.columns([1,4])
with col_btn:
    if st.button("🔄 Regenerate Insights", type="secondary"):
        st.rerun()

insights = generate(kpis, sprint_metrics)

SECTION_STYLES = {
    "sprint":   ("#E3F2FD","#1565C0","🏃","Sprint Summary"),
    "delivery": ("#E8F5E9","#2E7D32","📦","Delivery Summary"),
    "risk":     ("#FFEBEE","#C62828","⚠️","Risk Summary"),
    "quality":  ("#FFF8E1","#E65100","🔬","Quality Summary"),
}

col_l, col_r = st.columns(2)
for i, (key, (bg, color, icon, title)) in enumerate(SECTION_STYLES.items()):
    col = col_l if i%2==0 else col_r
    bullets = "".join(
        f'<div style="padding:8px 0;border-bottom:1px solid {bg};font-size:13px;'
        f'color:#455A64;line-height:1.65">{b}</div>'
        for b in insights[key]
    )
    col.markdown(f"""
    <div class="insight-box" style="border-left-color:{color}">
        <h4 style="color:{color}">{icon} {title}</h4>
        {bullets}
    </div>
    """, unsafe_allow_html=True)

divider()
section_header("💡", "PM Recommendations")

for priority, title, body in insights["recs"]:
    p_color = {"🔴 HIGH":"#FFEBEE","🟡 MEDIUM":"#FFF8E1","🟢 INFO":"#E8F5E9"}.get(priority,"#F0F4FF")
    b_color = {"🔴 HIGH":"#C62828","🟡 MEDIUM":"#E65100","🟢 INFO":"#2E7D32"}.get(priority,"#1565C0")
    st.markdown(f"""
    <div style="background:{p_color};border-radius:14px;padding:20px 24px;
                margin-bottom:12px;border-left:5px solid {b_color}">
        <div style="font-size:12px;font-weight:800;color:{b_color};
                    text-transform:uppercase;letter-spacing:0.5px;margin-bottom:6px">
            {priority} &nbsp;·&nbsp; {title}
        </div>
        <div style="font-size:13px;color:#455A64;line-height:1.7">{body}</div>
    </div>
    """, unsafe_allow_html=True)

st.session_state["ai_insights_text"] = "\n\n".join([
    "## Sprint Summary\n"   + "\n".join(insights["sprint"]),
    "## Risk Summary\n"     + "\n".join(insights["risk"]),
    "## Quality Summary\n"  + "\n".join(insights["quality"]),
    "## Delivery Summary\n" + "\n".join(insights["delivery"]),
])

divider()
section_header("📄", "Export Report Text")
report = f"""TAABI PRODUCT MANAGEMENT — EXECUTIVE SUMMARY
{"="*60}
Health Index: {kpis['health_score']}/100

SPRINT SUMMARY
{chr(10).join("• " + b for b in insights["sprint"])}

RISK SUMMARY
{chr(10).join("• " + b for b in insights["risk"])}

QUALITY SUMMARY
{chr(10).join("• " + b for b in insights["quality"])}

DELIVERY SUMMARY
{chr(10).join("• " + b for b in insights["delivery"])}

RECOMMENDATIONS
{chr(10).join(f"[{p}] {t}: {b}" for p,t,b in insights["recs"])}
"""
with st.expander("View Report Text"):
    st.code(report, language=None)
    st.download_button("📥 Download .txt", report,
                       "taabi_insights.txt","text/plain", use_container_width=True)
