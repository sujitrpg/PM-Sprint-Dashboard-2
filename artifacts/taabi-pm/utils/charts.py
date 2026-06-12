import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

TAABI_BLUE       = "#1565C0"
TAABI_BLUE_LIGHT = "#1E88E5"
TAABI_ACCENT     = "#42A5F5"
GREEN  = "#2E7D32"
AMBER  = "#F57F17"
RED    = "#C62828"
GRAY   = "#78909C"

COLOR_SEQ = [TAABI_BLUE, TAABI_ACCENT, "#26C6DA", "#AB47BC", "#FF7043", GREEN, AMBER]

LAYOUT_DEFAULTS = dict(
    paper_bgcolor="white",
    plot_bgcolor="#F8FAFF",
    font=dict(family="'Inter','Arial',sans-serif", size=12, color="#1A1A2E"),
    margin=dict(l=40, r=20, t=50, b=40),
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
)


def fig_layout(fig, title="", height=380):
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color=TAABI_BLUE, family="Inter,Arial,sans-serif"), x=0),
        height=height,
        **LAYOUT_DEFAULTS,
    )
    return fig


# ── EHI Charts ────────────────────────────────────────────────────────────

def ehi_gauge(score: float, status: str, prev_score: float = None):
    """Large, premium circular gauge for the EHI."""
    color = GREEN if score >= 80 else AMBER if score >= 60 else RED
    delta_val = round(score - prev_score, 1) if prev_score is not None else None
    delta_cfg = dict(reference=prev_score, increasing=dict(color=GREEN),
                     decreasing=dict(color=RED)) if delta_val is not None else None

    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta" if delta_cfg else "gauge+number",
        value=score,
        delta=delta_cfg,
        number=dict(
            font=dict(size=52, color=TAABI_BLUE, family="Inter,Arial,sans-serif"),
            suffix="",
        ),
        gauge=dict(
            axis=dict(range=[0, 100], tickwidth=1, tickcolor="#B0BEC5",
                      tickfont=dict(size=11, color="#607D8B")),
            bar=dict(color=color, thickness=0.28),
            bgcolor="white",
            borderwidth=0,
            steps=[
                dict(range=[0,  60], color="#FFEBEE"),
                dict(range=[60, 70], color="#FFF8E1"),
                dict(range=[70, 80], color="#FFFDE7"),
                dict(range=[80, 90], color="#F1F8E9"),
                dict(range=[90, 100], color="#E8F5E9"),
            ],
            threshold=dict(line=dict(color=TAABI_BLUE, width=3), thickness=0.75, value=score),
        ),
        title=dict(
            text=f"<b>Executive Health Index</b><br><span style='font-size:13px;color:{color}'>{status}</span>",
            font=dict(size=15, color=TAABI_BLUE),
        ),
    ))
    fig.update_layout(
        height=300,
        margin=dict(l=30, r=30, t=30, b=10),
        paper_bgcolor="white",
    )
    return fig


def ehi_pillar_bars(ehi: dict):
    """Horizontal bar chart showing the 4 pillar scores."""
    pillars = ["Delivery\n(35%)", "Quality\n(25%)", "Execution\n(25%)", "Risk\n(15%)"]
    scores  = [
        ehi["delivery_score"],
        ehi["quality_score"],
        ehi["execution_score"],
        ehi["risk_score"],
    ]
    colors = [GREEN if s >= 80 else AMBER if s >= 60 else RED for s in scores]

    fig = go.Figure()
    fig.add_trace(go.Bar(
        y=pillars, x=scores, orientation="h",
        marker_color=colors, marker_line_width=0,
        text=[f"<b>{s:.1f}</b>" for s in scores],
        textposition="outside",
        textfont=dict(size=14, family="Inter,Arial"),
    ))
    # Target line
    fig.add_vline(x=80, line_dash="dash", line_color="#B0BEC5",
                  annotation_text="Target 80", annotation_position="top")
    fig.update_xaxes(range=[0, 115], title="Score", showgrid=True,
                     gridcolor="#F0F4FF", gridwidth=1)
    fig.update_yaxes(tickfont=dict(size=12))
    return fig_layout(fig, "Pillar Breakdown", height=260)


def ehi_radar(ehi: dict):
    """Radar / spider chart of the 4 pillars."""
    categories = ["Delivery", "Quality", "Execution", "Risk"]
    values = [
        ehi["delivery_score"],
        ehi["quality_score"],
        ehi["execution_score"],
        ehi["risk_score"],
    ]
    values_closed = values + [values[0]]
    cats_closed   = categories + [categories[0]]

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values_closed, theta=cats_closed,
        fill="toself",
        fillcolor="rgba(21,101,192,0.12)",
        line=dict(color=TAABI_BLUE, width=2.5),
        marker=dict(size=8, color=TAABI_BLUE),
        name="Current",
    ))
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=True, range=[0, 100],
                            tickfont=dict(size=10), gridcolor="#E3F2FD"),
            angularaxis=dict(tickfont=dict(size=13, color=TAABI_BLUE)),
            bgcolor="white",
        ),
        showlegend=False,
        paper_bgcolor="white",
        height=280,
        margin=dict(l=30, r=30, t=30, b=30),
    )
    return fig


def ehi_trend(sprint_metrics: pd.DataFrame):
    """EHI trend line across sprints (approximate from predictability + ftr)."""
    if sprint_metrics.empty:
        return go.Figure()
    # Approximate EHI from available sprint metrics
    approx = (
        sprint_metrics["predictability"] * 0.35 +
        sprint_metrics["first_time_right"] * 0.25 +
        sprint_metrics["otif"] * 0.25 +
        (100 - sprint_metrics["bugs"] / sprint_metrics["total_stories"].replace(0,1) * 100).clip(0,100) * 0.15
    ).round(1)

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=sprint_metrics["sprint"], y=approx,
        mode="lines+markers+text",
        text=[f"{v:.0f}" for v in approx],
        textposition="top center",
        textfont=dict(size=11, color=TAABI_BLUE),
        line=dict(color=TAABI_BLUE, width=3),
        marker=dict(size=10, color=[GREEN if v>=80 else AMBER if v>=60 else RED for v in approx],
                    line=dict(width=2, color="white")),
        fill="tozeroy", fillcolor="rgba(21,101,192,0.07)",
    ))
    fig.add_hline(y=80, line_dash="dash", line_color=GREEN,
                  annotation_text="Healthy ≥80", annotation_position="right")
    fig.add_hline(y=60, line_dash="dot", line_color=AMBER,
                  annotation_text="At Risk ≥60", annotation_position="right")
    fig.update_yaxes(range=[0, 110], title="EHI Score")
    return fig_layout(fig, "EHI Trend Across Sprints", height=280)


def component_scorecard(ehi: dict):
    """Grouped bar for all component scores within each pillar."""
    labels = [
        "Sprint\nCompletion", "OTIF", "Predictability",
        "First Time\nRight", "UAT", "Defect\nScore",
        "Est.\nAccuracy", "Resolution\nTime", "WIP\nScore",
        "Blocked\nScore", "Overdue\nScore", "Aging\nScore",
    ]
    values = [
        ehi["sc_sprint_completion"], ehi["sc_otif"], ehi["sc_predictability"],
        ehi["sc_ftr"], ehi["sc_uat"], ehi["sc_defect"],
        ehi["sc_est_acc"], ehi["sc_res_time"], ehi["sc_wip"],
        ehi["sc_blocked"], ehi["sc_overdue"], ehi["sc_aging"],
    ]
    groups = (
        ["Delivery"] * 3 + ["Quality"] * 3 +
        ["Execution"] * 3 + ["Risk"] * 3
    )
    group_colors = {
        "Delivery":  TAABI_BLUE,
        "Quality":   GREEN,
        "Execution": AMBER,
        "Risk":      RED,
    }
    colors = [group_colors[g] for g in groups]

    fig = go.Figure(go.Bar(
        x=labels, y=values,
        marker_color=colors, marker_line_width=0,
        text=[f"{v:.0f}" for v in values], textposition="outside",
        textfont=dict(size=11),
    ))
    fig.add_hline(y=80, line_dash="dash", line_color="#B0BEC5")
    fig.update_yaxes(range=[0, 115], title="Score")

    # Add pillar group labels via shapes
    for i, (start, end, pillar) in enumerate(
        [(0, 2.5, "Delivery"), (3, 5.5, "Quality"), (6, 8.5, "Execution"), (9, 11.5, "Risk")]
    ):
        fig.add_shape(type="rect", x0=start-0.4, x1=end+0.4, y0=108, y1=113,
                      fillcolor=group_colors[pillar], opacity=0.15, line_width=0)
        fig.add_annotation(x=(start+end)/2, y=110.5, text=f"<b>{pillar}</b>",
                           showarrow=False, font=dict(size=11, color=group_colors[pillar]))

    return fig_layout(fig, "All Component Scores", height=340)


# ── Sprint charts ─────────────────────────────────────────────────────────

def burndown_chart(sprint_df: pd.DataFrame, sprint_name: str):
    if sprint_df.empty:
        return go.Figure()
    total_sp = sprint_df["story_points"].sum()
    if total_sp == 0:
        total_sp = len(sprint_df)
    n_days = 14
    ideal  = [total_sp - (total_sp / n_days) * i for i in range(n_days + 1)]
    np.random.seed(hash(sprint_name) % 1000)
    noise  = np.random.normal(0, total_sp * 0.03, n_days + 1)
    actual = [max(0, ideal[i] + noise[i] + (i * 0.5)) for i in range(n_days + 1)]
    actual[-1] = max(0, actual[-1] * 0.3)
    days = list(range(n_days + 1))
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=days, y=ideal, name="Ideal", line=dict(color=GRAY, dash="dash", width=2)))
    fig.add_trace(go.Scatter(x=days, y=actual, name="Actual",
                             line=dict(color=TAABI_BLUE, width=2.5),
                             fill="tozeroy", fillcolor="rgba(21,101,192,0.07)"))
    fig.update_xaxes(title="Day", tickmode="linear", dtick=2)
    fig.update_yaxes(title="Remaining")
    return fig_layout(fig, f"Sprint Burndown — {sprint_name}")


def velocity_trend(sprint_metrics: pd.DataFrame):
    if sprint_metrics.empty:
        return go.Figure()
    fig = go.Figure()
    fig.add_trace(go.Bar(x=sprint_metrics["sprint"], y=sprint_metrics["sp_planned"],
                         name="Planned", marker_color=TAABI_ACCENT, opacity=0.7, marker_line_width=0))
    fig.add_trace(go.Bar(x=sprint_metrics["sprint"], y=sprint_metrics["sp_done"],
                         name="Delivered", marker_color=TAABI_BLUE, marker_line_width=0))
    fig.update_layout(barmode="group")
    return fig_layout(fig, "Sprint Velocity — Planned vs Delivered")


def sprint_predictability_chart(sprint_metrics: pd.DataFrame):
    if sprint_metrics.empty:
        return go.Figure()
    colors = [GREEN if v >= 85 else AMBER if v >= 70 else RED for v in sprint_metrics["predictability"]]
    fig = go.Figure(go.Bar(
        x=sprint_metrics["sprint"], y=sprint_metrics["predictability"],
        marker_color=colors, marker_line_width=0,
        text=sprint_metrics["predictability"].astype(str) + "%", textposition="outside",
    ))
    fig.add_hline(y=85, line_dash="dash", line_color=GREEN, annotation_text="Target 85%")
    fig.update_yaxes(range=[0, 110], title="Predictability %")
    return fig_layout(fig, "Sprint Predictability %")


def first_time_right_chart(sprint_metrics: pd.DataFrame):
    if sprint_metrics.empty:
        return go.Figure()
    fig = go.Figure(go.Scatter(
        x=sprint_metrics["sprint"], y=sprint_metrics["first_time_right"],
        mode="lines+markers+text",
        text=sprint_metrics["first_time_right"].astype(str) + "%",
        textposition="top center",
        line=dict(color=TAABI_BLUE, width=2.5),
        marker=dict(size=9, color=TAABI_BLUE),
    ))
    fig.add_hline(y=90, line_dash="dash", line_color=GREEN, annotation_text="Target 90%")
    fig.update_yaxes(range=[0, 110], title="First Time Right %")
    return fig_layout(fig, "First Time Right % by Sprint")


# ── Backlog charts ────────────────────────────────────────────────────────

def priority_distribution(df: pd.DataFrame):
    if "priority" not in df.columns:
        return go.Figure()
    counts = df["priority"].value_counts().reset_index()
    counts.columns = ["Priority", "Count"]
    color_map = {"P0": RED, "P1": AMBER, "P2": TAABI_BLUE, "P3": GREEN,
                 "Critical": RED, "High": AMBER, "Medium": TAABI_BLUE, "Low": GREEN,
                 "Highest": RED, "Lowest": GREEN}
    colors = [color_map.get(p, GRAY) for p in counts["Priority"]]
    fig = go.Figure(go.Bar(x=counts["Priority"], y=counts["Count"],
                           marker_color=colors, marker_line_width=0,
                           text=counts["Count"], textposition="outside"))
    return fig_layout(fig, "Backlog by Priority")


def status_distribution(df: pd.DataFrame):
    if "status" not in df.columns:
        return go.Figure()
    counts = df["status"].value_counts().reset_index()
    counts.columns = ["Status", "Count"]
    fig = px.pie(counts, values="Count", names="Status",
                 color_discrete_sequence=COLOR_SEQ, hole=0.4)
    fig.update_traces(textposition="inside", textinfo="percent+label")
    return fig_layout(fig, "Work Item Status Distribution")


def issue_type_distribution(df: pd.DataFrame):
    if "issue_type" not in df.columns:
        return go.Figure()
    counts = df["issue_type"].value_counts().reset_index()
    counts.columns = ["Type", "Count"]
    fig = px.bar(counts, x="Count", y="Type", orientation="h",
                 color_discrete_sequence=[TAABI_BLUE])
    fig.update_xaxes(title="Count")
    fig.update_yaxes(title="")
    return fig_layout(fig, "Story Type Distribution")


def backlog_aging(df: pd.DataFrame):
    if "created" not in df.columns:
        return go.Figure()
    open_df = df[df["is_open"]].copy() if "is_open" in df.columns else df.copy()
    open_df["age_days"] = (pd.Timestamp.now() - pd.to_datetime(open_df["created"], errors="coerce")).dt.days
    bins   = [0, 7, 14, 30, 60, float("inf")]
    labels = ["0-7d", "8-14d", "15-30d", "31-60d", "60d+"]
    open_df["age_bucket"] = pd.cut(open_df["age_days"], bins=bins, labels=labels)
    counts = open_df["age_bucket"].value_counts().sort_index().reset_index()
    counts.columns = ["Age Range", "Count"]
    colors = [GREEN, TAABI_ACCENT, AMBER, "#EF6C00", RED]
    fig = go.Figure(go.Bar(x=counts["Age Range"], y=counts["Count"],
                           marker_color=colors[:len(counts)], marker_line_width=0,
                           text=counts["Count"], textposition="outside"))
    return fig_layout(fig, "Backlog Aging Distribution")


# ── Delivery & bug charts ─────────────────────────────────────────────────

def delivery_trend(df: pd.DataFrame):
    if "sprint" not in df.columns:
        return go.Figure()
    done_df = df[df["is_done"]].copy() if "is_done" in df.columns else df.copy()
    if done_df.empty:
        return go.Figure()
    metrics = done_df.groupby("sprint").agg(
        delivered=("issue_key", "count"),
        bugs=("is_bug", "sum"),
        sp=("story_points", "sum"),
    ).reset_index()
    fig = go.Figure()
    fig.add_trace(go.Bar(x=metrics["sprint"], y=metrics["delivered"],
                         name="Delivered", marker_color=TAABI_BLUE, marker_line_width=0))
    fig.add_trace(go.Bar(x=metrics["sprint"], y=metrics["bugs"],
                         name="Bugs", marker_color=RED, marker_line_width=0))
    fig.add_trace(go.Scatter(x=metrics["sprint"], y=metrics["sp"],
                             name="Story Points", yaxis="y2",
                             line=dict(color=AMBER, width=2.5), mode="lines+markers"))
    fig.update_layout(
        barmode="stack",
        yaxis2=dict(overlaying="y", side="right", title="Story Points"),
    )
    return fig_layout(fig, "Delivery Trend by Sprint")


def bug_trend(df: pd.DataFrame):
    if "sprint" not in df.columns:
        return go.Figure()
    created = df[df["is_bug"]].groupby("sprint").size().reset_index(name="created") if "is_bug" in df.columns else pd.DataFrame()
    closed  = df[df["is_bug"] & df["is_done"]].groupby("sprint").size().reset_index(name="closed") if "is_bug" in df.columns else pd.DataFrame()
    if created.empty:
        return go.Figure()
    merged = created.merge(closed, on="sprint", how="outer").fillna(0)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=merged["sprint"], y=merged["created"],
                             name="Bugs Created", line=dict(color=RED, width=2), mode="lines+markers"))
    fig.add_trace(go.Scatter(x=merged["sprint"], y=merged["closed"],
                             name="Bugs Closed", line=dict(color=GREEN, width=2), mode="lines+markers"))
    fig.update_yaxes(title="Bug Count")
    return fig_layout(fig, "Bug Creation vs Closure Trend")


# ── Roadmap & team charts ─────────────────────────────────────────────────

def roadmap_gantt(df: pd.DataFrame):
    if "epic" not in df.columns:
        return go.Figure()
    now = datetime.now()
    epics = df.groupby("epic").agg(
        start=("created", "min"),
        end=("resolved", "max"),
        done=("is_done", "sum"),
        total=("issue_key", "count"),
    ).reset_index()
    epics["end"] = epics["end"].fillna(now + timedelta(days=14))
    epics["progress"] = (epics["done"] / epics["total"] * 100).round(1)
    epics["color"] = epics["progress"].apply(lambda p: GREEN if p >= 80 else AMBER if p >= 50 else RED)
    fig = go.Figure()
    for _, row in epics.iterrows():
        s = row["start"] if pd.notna(row["start"]) else now - timedelta(days=30)
        e = row["end"]   if pd.notna(row["end"])   else now + timedelta(days=14)
        fig.add_trace(go.Bar(
            x=[(e - s).days], y=[row["epic"]], base=[(s - now).days],
            orientation="h", marker_color=row["color"],
            name=row["epic"], text=f"{row['progress']}%", textposition="inside",
            showlegend=False,
        ))
    fig.update_xaxes(title="Days from Today")
    return fig_layout(fig, "Roadmap Timeline", height=400)


def team_productivity_chart(df: pd.DataFrame):
    if "assignee" not in df.columns:
        return go.Figure()
    prod = df[df["is_done"]].groupby("assignee").agg(
        stories=("issue_key", "count"),
        sp=("story_points", "sum"),
    ).reset_index().sort_values("sp", ascending=True)
    fig = go.Figure()
    fig.add_trace(go.Bar(y=prod["assignee"], x=prod["sp"], orientation="h",
                         name="SP Delivered", marker_color=TAABI_BLUE, marker_line_width=0,
                         text=prod["sp"], textposition="outside"))
    return fig_layout(fig, "Story Points Delivered by Assignee", height=400)


def defect_by_assignee(df: pd.DataFrame):
    if "assignee" not in df.columns:
        return go.Figure()
    bugs  = df[df["is_bug"]].groupby("assignee").size().reset_index(name="defects") if "is_bug" in df.columns else pd.DataFrame()
    fixed = df[df["is_bug"] & df["is_done"]].groupby("assignee").size().reset_index(name="fixed") if "is_bug" in df.columns else pd.DataFrame()
    if bugs.empty:
        return go.Figure()
    merged = bugs.merge(fixed, on="assignee", how="outer").fillna(0).sort_values("defects", ascending=False)
    fig = go.Figure()
    fig.add_trace(go.Bar(x=merged["assignee"], y=merged["defects"],
                         name="Defects Created", marker_color=RED, marker_line_width=0))
    fig.add_trace(go.Bar(x=merged["assignee"], y=merged["fixed"],
                         name="Defects Fixed", marker_color=GREEN, marker_line_width=0))
    fig.update_layout(barmode="group")
    return fig_layout(fig, "Defect Performance by Developer")


def customer_demand_chart(df: pd.DataFrame):
    if "customer" not in df.columns:
        return go.Figure()
    cust = df[df["customer"].notna() & (df["customer"] != "")]
    if cust.empty:
        return go.Figure()
    counts = cust.groupby("customer").size().reset_index(name="requests")
    fig = px.bar(counts.sort_values("requests"), x="requests", y="customer",
                 orientation="h", color_discrete_sequence=[TAABI_BLUE])
    return fig_layout(fig, "Requests by Customer")


def escalation_severity(df: pd.DataFrame):
    if "severity" not in df.columns:
        return go.Figure()
    sev_df = df[df["severity"].notna() & (df["severity"] != "")]
    if sev_df.empty:
        return go.Figure()
    counts = sev_df["severity"].value_counts().reset_index()
    counts.columns = ["Severity", "Count"]
    color_map = {"Critical": RED, "High": AMBER, "Medium": TAABI_BLUE, "Low": GREEN}
    colors = [color_map.get(s, GRAY) for s in counts["Severity"]]
    fig = go.Figure(go.Bar(x=counts["Severity"], y=counts["Count"],
                           marker_color=colors, marker_line_width=0,
                           text=counts["Count"], textposition="outside"))
    return fig_layout(fig, "Escalation by Severity")


def health_gauge(score: float):
    """Legacy simple gauge — kept for backward compat."""
    return ehi_gauge(score, "")
