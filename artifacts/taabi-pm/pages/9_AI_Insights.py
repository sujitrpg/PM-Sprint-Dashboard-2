import streamlit as st
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from utils.data_loader import get_data, apply_global_filters
from utils.kpi_calculator import calculate_kpis, calculate_ehi, get_sprint_metrics
from utils.styles import apply_styles, hero, section_header, divider

st.set_page_config(page_title="AI Insights | Taabi", layout="wide")
apply_styles()

df   = apply_global_filters(get_data())
kpis = calculate_kpis(df)
sprint_metrics = get_sprint_metrics(df)

pm_inputs = {
    "uat_acceptance":        st.session_state.get("pm_uat", 75),
    "ftr_override":          st.session_state.get("pm_ftr", None),
    "est_accuracy_override": kpis.get("estimation_accuracy"),
}
ehi = calculate_ehi(df, pm_inputs)


# ── Generate insights from EHI pillars ───────────────────────────────────

def build_insights(kpis, ehi, sprint_metrics):
    has = len(sprint_metrics) >= 2

    # ── 1. Overall Health Summary ─────────────────────────────────────────
    score = ehi["ehi"]
    status = ehi["ehi_status"]
    weakest = min(
        [("Delivery", ehi["delivery_score"]),
         ("Quality",  ehi["quality_score"]),
         ("Execution",ehi["execution_score"]),
         ("Risk",     ehi["risk_score"])],
        key=lambda x: x[1]
    )
    strongest = max(
        [("Delivery", ehi["delivery_score"]),
         ("Quality",  ehi["quality_score"]),
         ("Execution",ehi["execution_score"]),
         ("Risk",     ehi["risk_score"])],
        key=lambda x: x[1]
    )
    if score >= 80:
        summary = (
            f"The product is in {status} shape with an EHI of {score}/100. "
            f"{strongest[0]} is the standout pillar at {strongest[1]:.1f}. "
            f"Focus on sustaining momentum and elevating {weakest[0]} ({weakest[1]:.1f}) further."
        )
    elif score >= 60:
        summary = (
            f"The EHI of {score}/100 signals {status} conditions. "
            f"{weakest[0]} ({weakest[1]:.1f}) is the primary drag on the overall score. "
            f"{strongest[0]} ({strongest[1]:.1f}) is performing well — use it as a baseline for improvement."
        )
    else:
        summary = (
            f"EHI at {score}/100 — {status}. Immediate corrective action is required. "
            f"{weakest[0]} ({weakest[1]:.1f}) is critically low. "
            f"Escalate to leadership and prioritise a sprint-zero recovery plan."
        )

    # ── 2. Delivery Assessment ────────────────────────────────────────────
    ds = ehi["delivery_score"]
    if ds >= 80:
        delivery = (
            f"Delivery performance is healthy at {ds:.1f}. "
            f"Sprint completion sits at {ehi['sc_sprint_completion']:.1f}% and OTIF at {ehi['sc_otif']:.1f}%. "
            f"Predictability ({ehi['sc_predictability']:.1f}%) shows teams are committing to achievable scope."
        )
    elif ds >= 60:
        delivery = (
            f"Delivery is moderate at {ds:.1f}. "
            f"OTIF of {ehi['sc_otif']:.1f}% suggests mid-sprint scope changes or estimation issues. "
            f"Sprint completion of {ehi['sc_sprint_completion']:.1f}% is recoverable — "
            f"tighten sprint planning and limit late additions."
        )
    else:
        delivery = (
            f"Delivery is underperforming at {ds:.1f}. "
            f"Sprint completion ({ehi['sc_sprint_completion']:.1f}%) and OTIF ({ehi['sc_otif']:.1f}%) "
            f"are both below healthy thresholds. Conduct a sprint retrospective immediately — "
            f"identify the top 3 root causes of incomplete commitments."
        )

    # ── 3. Quality Assessment ─────────────────────────────────────────────
    qs = ehi["quality_score"]
    if qs >= 80:
        quality = (
            f"Quality remains the strongest pillar at {qs:.1f}. "
            f"UAT acceptance at {ehi['sc_uat']:.1f}% and First Time Right at {ehi['sc_ftr']:.1f}% "
            f"reflect disciplined development and strong QA processes. "
            f"Defect leakage ({ehi['defect_leakage_pct']:.1f}%) is well-controlled."
        )
    elif qs >= 60:
        quality = (
            f"Quality at {qs:.1f} requires attention. "
            f"Defect leakage of {ehi['defect_leakage_pct']:.1f}% is pushing the defect score to {ehi['sc_defect']:.1f}. "
            f"First Time Right at {ehi['sc_ftr']:.1f}% suggests stories are being reopened too frequently. "
            f"Enforce 3-amigos refinement and mandatory UAT sign-off before marking Done."
        )
    else:
        quality = (
            f"Quality is critical at {qs:.1f}. "
            f"High defect leakage ({ehi['defect_leakage_pct']:.1f}%) and low First Time Right "
            f"({ehi['sc_ftr']:.1f}%) indicate systemic quality failures. "
            f"Introduce automated regression coverage immediately and freeze new feature work "
            f"until quality gates are restored."
        )

    # ── 4. Execution Assessment ───────────────────────────────────────────
    es = ehi["execution_score"]
    wip_comment = (
        f"WIP is under control at {ehi['wip_pct']:.1f}%."
        if ehi["wip_pct"] <= 40 else
        f"WIP at {ehi['wip_pct']:.1f}% is too high — consider a WIP limit policy."
    )
    res_comment = (
        f"Resolution time averaging {ehi['avg_res_days']:.1f} days is within SLA."
        if ehi["avg_res_days"] <= 7 else
        f"Average resolution time of {ehi['avg_res_days']:.1f} days exceeds the 7-day target."
    )
    if es >= 80:
        execution = (
            f"Execution efficiency is excellent at {es:.1f}. "
            f"Estimation accuracy at {ehi['sc_est_acc']:.1f}% shows well-calibrated planning. "
            f"{res_comment} {wip_comment}"
        )
    elif es >= 60:
        execution = (
            f"Execution at {es:.1f} is functional but improvable. "
            f"Estimation accuracy ({ehi['sc_est_acc']:.1f}%) is dragging efficiency — "
            f"run Planning Poker sessions and decompose stories >8 SP. "
            f"{res_comment} {wip_comment}"
        )
    else:
        execution = (
            f"Execution is constrained at {es:.1f}. "
            f"Estimation accuracy ({ehi['sc_est_acc']:.1f}%) indicates significant variance between "
            f"planned and actual effort. {res_comment} {wip_comment} "
            f"Implement strict WIP limits and daily standup impediment tracking."
        )

    # ── 5. Risk Assessment ────────────────────────────────────────────────
    rs = ehi["risk_score"]
    if rs >= 80:
        risk = (
            f"Risk is well-managed at {rs:.1f}. "
            f"Only {ehi['blocked_n']} blocked items and {ehi['aging_30_n']} aging stories "
            f"(>30 days) in the backlog. Maintain current dependency management practices."
        )
    elif rs >= 60:
        risk = (
            f"Risk is moderate at {rs:.1f}. "
            f"{ehi['blocked_n']} blocked stories and {ehi['overdue_n']} overdue items "
            f"require active monitoring. {ehi['aging_30_n']} stories older than 30 days "
            f"should be triaged — either scheduled or closed."
        )
    else:
        risk = (
            f"Risk is elevated at {rs:.1f}. "
            f"{ehi['blocked_n']} blocked stories are stalling the team. "
            f"{ehi['aging_30_n']} items older than 30 days indicate backlog rot. "
            f"Hold an emergency dependency review and a backlog grooming session this week."
        )

    # ── 6. Recommendations ───────────────────────────────────────────────
    recs = []
    if ehi["sc_sprint_completion"] < 80:
        recs.append(("🔴 HIGH", "Improve Sprint Completion",
            f"At {ehi['sc_sprint_completion']:.1f}%, sprint completion is below the 80% threshold. "
            f"Reduce sprint capacity by 10–15%, enforce story decomposition to ≤5 SP, "
            f"and introduce daily progress check-ins."))
    if ehi["sc_otif"] < 75:
        recs.append(("🔴 HIGH", "Fix On-Time Delivery",
            f"OTIF at {ehi['sc_otif']:.1f}% indicates commitments are not being met. "
            f"Audit scope-creep sources, enforce change-freeze after sprint planning, "
            f"and track delivery against due dates per story."))
    if ehi["sc_ftr"] < 80:
        recs.append(("🔴 HIGH", "Raise First Time Right Rate",
            f"FTR at {ehi['sc_ftr']:.1f}% means too many stories are being reopened. "
            f"Enforce Definition of Done, 3-amigos review, and AC sign-off before development."))
    if ehi["defect_leakage_pct"] > 8:
        recs.append(("🟡 MEDIUM", "Reduce Defect Leakage",
            f"{ehi['defect_leakage_pct']:.1f}% leakage. Add automated regression, "
            f"mandatory code review SLA < 4h, and shift-left testing in sprint."))
    if ehi["blocked_n"] > 3:
        recs.append(("🟡 MEDIUM", "Unblock Impediments",
            f"{ehi['blocked_n']} stories blocked. Schedule daily blocker reviews and assign "
            f"scrum master to resolve P0/P1 dependencies within 48 hours."))
    if ehi["wip_pct"] > 40:
        recs.append(("🟡 MEDIUM", "Implement WIP Limits",
            f"WIP at {ehi['wip_pct']:.1f}% reduces flow efficiency. "
            f"Cap WIP at 2 × team size. Pull-based flow improves throughput by 20–30%."))
    if ehi["aging_30_n"] > 10:
        recs.append(("🟡 MEDIUM", "Groom Aging Backlog",
            f"{ehi['aging_30_n']} items older than 30 days. "
            f"Schedule a grooming session to close stale items or escalate to roadmap."))
    if not recs:
        recs.append(("🟢 INFO", "Sustain Healthy Performance",
            f"All EHI pillars are performing well. Focus on velocity consistency, "
            f"proactive backlog grooming, and knowledge-sharing to sustain momentum."))

    return dict(summary=summary, delivery=delivery, quality=quality,
                execution=execution, risk=risk, recs=recs)


# ── Render ────────────────────────────────────────────────────────────────

hero("🤖 AI Product Insights",
     "Rule-based executive intelligence — driven by the 4-pillar EHI engine",
     "EHI Score", f"{ehi['ehi']}/100")

if st.button("🔄 Regenerate", type="secondary"):
    st.rerun()

insights = build_insights(kpis, ehi, sprint_metrics)

# ── Pillar status strip ───────────────────────────────────────────────────
cols = st.columns(4)
for col, (pillar, score, weight) in zip(cols, [
    ("🚀 Delivery",   ehi["delivery_score"],  "35%"),
    ("✅ Quality",    ehi["quality_score"],   "25%"),
    ("⚙️ Execution", ehi["execution_score"], "25%"),
    ("🛡️ Risk",      ehi["risk_score"],      "15%"),
]):
    color  = "#2E7D32" if score >= 80 else "#F57F17" if score >= 60 else "#C62828"
    bg     = "#E8F5E9" if score >= 80 else "#FFF8E1" if score >= 60 else "#FFEBEE"
    status = "Healthy" if score >= 80 else "Moderate" if score >= 60 else "Critical"
    col.markdown(f"""
    <div style="background:{bg};border-radius:14px;padding:16px 18px;
                text-align:center;border-left:4px solid {color}">
        <div style="font-size:12px;font-weight:700;color:{color};margin-bottom:4px">{pillar}</div>
        <div style="font-size:28px;font-weight:900;color:{color};line-height:1">{score:.1f}</div>
        <div style="font-size:11px;color:#90A4AE;margin-top:4px">{weight} · {status}</div>
    </div>
    """, unsafe_allow_html=True)

divider()

# ── Assessment sections ───────────────────────────────────────────────────
section_header("📝", "Executive Intelligence Report")

SECTIONS = [
    ("🏥 Overall Health Summary", insights["summary"],   "#1565C0", "#E3F2FD"),
    ("🚀 Delivery Assessment",    insights["delivery"],  "#1565C0", "#E3F2FD"),
    ("✅ Quality Assessment",     insights["quality"],   "#2E7D32", "#E8F5E9"),
    ("⚙️ Execution Assessment",  insights["execution"], "#F57F17", "#FFF8E1"),
    ("🛡️ Risk Assessment",       insights["risk"],      "#C62828", "#FFEBEE"),
]

col_l, col_r = st.columns(2)
for i, (title, body, color, bg) in enumerate(SECTIONS):
    col = col_l if i % 2 == 0 else col_r
    col.markdown(f"""
    <div style="background:{bg};border-left:5px solid {color};border-radius:14px;
                padding:20px 22px;margin-bottom:14px">
        <div style="font-size:12px;font-weight:800;color:{color};
                    text-transform:uppercase;letter-spacing:0.5px;margin-bottom:10px">
            {title}
        </div>
        <div style="font-size:13px;color:#455A64;line-height:1.8">{body}</div>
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

# Store insights for Executive Report page
st.session_state["ai_insights_text"] = "\n\n".join([
    f"## {t.split(' ', 1)[1]}\n{b}" for t, b, *_ in SECTIONS
])
st.session_state["ehi_recs"] = insights["recs"]

divider()
section_header("📄", "Export")
report = f"""TAABI PM DASHBOARD — EXECUTIVE HEALTH INDEX REPORT
{"="*60}
EHI Score: {ehi['ehi']}/100 — {ehi['ehi_status']}
Delivery: {ehi['delivery_score']:.1f}  Quality: {ehi['quality_score']:.1f}  Execution: {ehi['execution_score']:.1f}  Risk: {ehi['risk_score']:.1f}

OVERALL HEALTH SUMMARY
{insights['summary']}

DELIVERY ASSESSMENT
{insights['delivery']}

QUALITY ASSESSMENT
{insights['quality']}

EXECUTION ASSESSMENT
{insights['execution']}

RISK ASSESSMENT
{insights['risk']}

RECOMMENDATIONS
{chr(10).join(f"[{p}] {t}: {b}" for p, t, b in insights['recs'])}
"""
with st.expander("View Full Report Text"):
    st.code(report, language=None)
    st.download_button("📥 Download .txt", report,
                       "taabi_ehi_insights.txt", "text/plain",
                       use_container_width=True)
