import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from utils.data_loader import get_data, apply_global_filters
from utils.kpi_calculator import calculate_kpis, get_sprint_metrics
import pandas as pd

st.set_page_config(page_title="AI Insights | Taabi", layout="wide")
st.markdown("""
<style>
.block-container{padding-top:1rem!important}
.insight-card{background:white;border-radius:12px;padding:20px;box-shadow:0 2px 10px rgba(21,101,192,0.10);margin-bottom:16px;border-left:4px solid #1565C0}
.insight-title{font-size:14px;font-weight:700;color:#1565C0;margin-bottom:8px;text-transform:uppercase;letter-spacing:0.5px}
.insight-body{font-size:13px;color:#1A1A2E;line-height:1.7}
.insight-bullet{padding:4px 0;border-bottom:1px solid #F0F4FF}
.insight-bullet:last-child{border-bottom:none}
.rec-card{background:#F0F4FF;border-radius:10px;padding:16px;margin-bottom:10px;border:1px solid #BBDEFB}
.rec-title{font-weight:700;color:#1565C0;font-size:13px}
.rec-body{color:#1A1A2E;font-size:12px;margin-top:4px;line-height:1.6}
</style>""", unsafe_allow_html=True)

df = apply_global_filters(get_data())
kpis = calculate_kpis(df)
sprint_metrics = get_sprint_metrics(df)


def generate_insights(kpis: dict, sprint_metrics: pd.DataFrame) -> dict:
    has_sprints = not sprint_metrics.empty and len(sprint_metrics) >= 2
    last = sprint_metrics.iloc[-1] if has_sprints else None
    prev = sprint_metrics.iloc[-2] if has_sprints and len(sprint_metrics) >= 2 else None

    velocity_change = round(last["velocity"] - prev["velocity"], 1) if last is not None and prev is not None else 0
    velocity_dir = "increased" if velocity_change >= 0 else "decreased"
    velocity_pct = abs(round(velocity_change / max(1, prev["velocity"]) * 100, 1)) if prev is not None else 0

    sprint_summary = []
    if last is not None:
        sprint_summary.append(
            f"📈 Velocity {velocity_dir} by {velocity_pct}% vs previous sprint "
            f"({int(prev['velocity']) if prev is not None else '—'} → {int(last['velocity'])} SP)."
        )
        sprint_summary.append(
            f"🎯 Sprint predictability is {last['predictability']}% "
            f"({'above' if last['predictability'] >= 85 else 'below'} the 85% target)."
        )
        sprint_summary.append(
            f"✅ OTIF stands at {last['otif']}% "
            f"({'meeting' if last['otif'] >= 90 else 'missing'} the 90% delivery target)."
        )
        sprint_summary.append(
            f"🔄 First-Time-Right is {last['first_time_right']}%, indicating "
            f"{'strong' if last['first_time_right'] >= 85 else 'moderate'} quality discipline."
        )
    else:
        sprint_summary.append("Upload data with sprint information for sprint-level analysis.")

    risk_summary = []
    if kpis["blocked_stories"] > 5:
        risk_summary.append(
            f"🚫 {kpis['blocked_stories']} blocked stories detected — immediate dependency resolution required."
        )
    else:
        risk_summary.append(f"✅ Blocked story count is low ({kpis['blocked_stories']}). No blockers at risk scale.")

    if kpis["reopened_pct"] > 8:
        risk_summary.append(
            f"⚠️ Reopened story rate at {kpis['reopened_pct']}% exceeds the 8% threshold by "
            f"{round(kpis['reopened_pct'] - 8, 1)}% — review requirement clarity and acceptance criteria."
        )
    else:
        risk_summary.append(f"✅ Reopened story rate ({kpis['reopened_pct']}%) is within acceptable limits.")

    if kpis["avg_resolution_days"] > 7:
        risk_summary.append(
            f"⏱️ Average resolution time is {kpis['avg_resolution_days']} days — exceeds 7-day SLA. "
            "Consider sprint capacity review."
        )
    else:
        risk_summary.append(
            f"✅ Average resolution time ({kpis['avg_resolution_days']}d) is within SLA targets."
        )

    if kpis["open_stories"] > kpis["total_stories"] * 0.4:
        risk_summary.append(
            f"📋 Open backlog is {kpis['open_stories']} items ({round(kpis['open_stories']/max(1,kpis['total_stories'])*100)}% of total). "
            "Backlog grooming recommended."
        )

    quality_summary = []
    if kpis["defect_leakage"] <= 5:
        quality_summary.append(
            f"🏆 Defect leakage at {kpis['defect_leakage']}% — excellent quality gate performance."
        )
    elif kpis["defect_leakage"] <= 10:
        quality_summary.append(
            f"⚠️ Defect leakage at {kpis['defect_leakage']}% — approaching the 10% threshold. "
            "Review QA coverage."
        )
    else:
        quality_summary.append(
            f"🔴 Defect leakage at {kpis['defect_leakage']}% exceeds threshold. "
            "Immediate QA process review recommended."
        )

    quality_summary.append(
        f"📐 Estimation accuracy is {kpis['estimation_accuracy']}% — "
        f"{'well-calibrated' if kpis['estimation_accuracy'] >= 85 else 'needs improvement'}. "
        f"{'Teams are breaking down stories effectively.' if kpis['estimation_accuracy'] >= 85 else 'Consider planning poker and story refinement sessions.'}"
    )

    if has_sprints and len(sprint_metrics) >= 3:
        last3 = sprint_metrics.tail(3)
        if last3["first_time_right"].is_monotonic_increasing:
            quality_summary.append(
                "📈 First-Time-Right % has improved for three consecutive sprints — quality culture strengthening."
            )

    delivery_summary = []
    done_pct = round(kpis["completed_stories"] / max(1, kpis["total_stories"]) * 100, 1)
    delivery_summary.append(
        f"🚀 {kpis['completed_stories']} of {kpis['total_stories']} stories completed ({done_pct}% completion rate)."
    )
    delivery_summary.append(
        f"📦 {kpis['sp_done']} story points delivered of {kpis['sp_planned']} planned (OTIF: {kpis['sprint_otif']}%)."
    )
    delivery_summary.append(
        f"🏥 Executive Health Index: {kpis['health_score']}/100 — "
        f"{'Excellent' if kpis['health_score'] >= 80 else 'Good' if kpis['health_score'] >= 60 else 'Needs Attention'}."
    )

    recommendations = []
    if kpis["estimation_accuracy"] < 75:
        recommendations.append({
            "priority": "🔴 HIGH",
            "title": "Improve Estimation Practices",
            "body": (
                f"Estimation accuracy is {kpis['estimation_accuracy']}% — below the 75% minimum. "
                "Introduce mandatory Planning Poker sessions, story decomposition workshops, and historical velocity analysis. "
                "Target: 85%+ accuracy within 2 sprints."
            )
        })
    if kpis["blocked_stories"] > 3:
        recommendations.append({
            "priority": "🔴 HIGH",
            "title": "Resolve Sprint Blockers",
            "body": (
                f"{kpis['blocked_stories']} items are blocked. Schedule a daily standup blocker review. "
                "Assign a scrum master to track and escalate dependencies. "
                "Aim to clear all P0/P1 blockers within 48 hours."
            )
        })
    if kpis["defect_leakage"] > 8:
        recommendations.append({
            "priority": "🟡 MEDIUM",
            "title": "Strengthen Quality Gates",
            "body": (
                f"Defect leakage at {kpis['defect_leakage']}%. "
                "Implement automated regression suite, mandatory code review SLA (< 4 hours), "
                "and acceptance criteria review before sprint start. Consider shift-left testing."
            )
        })
    if kpis["reopened_pct"] > 5:
        recommendations.append({
            "priority": "🟡 MEDIUM",
            "title": "Tighten Acceptance Criteria",
            "body": (
                f"Reopened story rate ({kpis['reopened_pct']}%) suggests ambiguous acceptance criteria. "
                "Implement Definition of Done checklist, 3-amigos review for complex stories, "
                "and UAT sign-off before marking stories Done."
            )
        })
    if kpis["sprint_completion_pct"] < 80:
        recommendations.append({
            "priority": "🟡 MEDIUM",
            "title": "Optimize Sprint Capacity Planning",
            "body": (
                f"Sprint completion at {kpis['sprint_completion_pct']}% — below 80% target. "
                "Review sprint velocity trends, account for meeting overhead (typically 20%), "
                "and implement buffer stories to fill partial capacity."
            )
        })
    if not recommendations:
        recommendations.append({
            "priority": "🟢 INFO",
            "title": "Strong Performance — Sustain Momentum",
            "body": (
                "All key KPIs are performing well. Focus on maintaining velocity consistency, "
                "proactive backlog grooming, and knowledge sharing across teams. "
                "Consider publishing team performance dashboards to stakeholders."
            )
        })

    return {
        "sprint": sprint_summary,
        "risk": risk_summary,
        "quality": quality_summary,
        "delivery": delivery_summary,
        "recommendations": recommendations,
    }


st.markdown("## 🤖 AI Product Insights")
st.markdown("*Rule-based executive intelligence derived from your Jira data — updated automatically on upload.*")

if st.button("🔄 Regenerate Insights", use_container_width=False):
    st.rerun()

insights = generate_insights(kpis, sprint_metrics)

col_left, col_right = st.columns(2)

with col_left:
    st.markdown("""<div class="insight-card">
    <div class="insight-title">🏃 Sprint Summary</div>
    <div class="insight-body">""" + "".join(f'<div class="insight-bullet">{b}</div>' for b in insights["sprint"]) +
    "</div></div>", unsafe_allow_html=True)

    st.markdown("""<div class="insight-card" style="border-left-color:#2E7D32">
    <div class="insight-title" style="color:#2E7D32">📦 Delivery Summary</div>
    <div class="insight-body">""" + "".join(f'<div class="insight-bullet">{b}</div>' for b in insights["delivery"]) +
    "</div></div>", unsafe_allow_html=True)

with col_right:
    st.markdown("""<div class="insight-card" style="border-left-color:#C62828">
    <div class="insight-title" style="color:#C62828">⚠️ Risk Summary</div>
    <div class="insight-body">""" + "".join(f'<div class="insight-bullet">{b}</div>' for b in insights["risk"]) +
    "</div></div>", unsafe_allow_html=True)

    st.markdown("""<div class="insight-card" style="border-left-color:#F57F17">
    <div class="insight-title" style="color:#F57F17">🔬 Quality Summary</div>
    <div class="insight-body">""" + "".join(f'<div class="insight-bullet">{b}</div>' for b in insights["quality"]) +
    "</div></div>", unsafe_allow_html=True)

st.markdown("---")
st.markdown("### 💡 PM Recommendations")

for rec in insights["recommendations"]:
    st.markdown(f"""
    <div class="rec-card">
        <div class="rec-title">{rec['priority']} — {rec['title']}</div>
        <div class="rec-body">{rec['body']}</div>
    </div>""", unsafe_allow_html=True)

st.markdown("---")
st.markdown("### 📋 Executive Report Format")

with st.expander("📄 View Full Executive Report Text", expanded=False):
    report_text = f"""
TAABI PRODUCT MANAGEMENT — EXECUTIVE SUMMARY
Generated: {pd.Timestamp.now().strftime('%B %d, %Y')}
{'='*60}

HEALTH INDEX: {kpis['health_score']}/100

SPRINT SUMMARY
{chr(10).join('• ' + b for b in insights['sprint'])}

RISK SUMMARY
{chr(10).join('• ' + b for b in insights['risk'])}

QUALITY SUMMARY
{chr(10).join('• ' + b for b in insights['quality'])}

DELIVERY SUMMARY
{chr(10).join('• ' + b for b in insights['delivery'])}

PM RECOMMENDATIONS
{chr(10).join(f"[{r['priority']}] {r['title']}: {r['body']}" for r in insights['recommendations'])}
"""
    st.code(report_text, language=None)
    st.download_button("📥 Download Report Text", report_text, "taabi_insights.txt", "text/plain")

if "ai_insights_text" not in st.session_state:
    st.session_state["ai_insights_text"] = "\n\n".join([
        "## Sprint Summary\n" + "\n".join(insights["sprint"]),
        "## Risk Summary\n" + "\n".join(insights["risk"]),
        "## Quality Summary\n" + "\n".join(insights["quality"]),
        "## Delivery Summary\n" + "\n".join(insights["delivery"]),
    ])
