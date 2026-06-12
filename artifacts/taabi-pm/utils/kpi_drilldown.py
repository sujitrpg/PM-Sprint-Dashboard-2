"""
KPI Drill-down: formula descriptions, calculation values, and top/worst 10 issue lists.
"""
import pandas as pd
import numpy as np
from typing import Dict, Any, Tuple, Optional


def _base_cols(df: pd.DataFrame) -> list:
    """Return the display columns available in df."""
    wanted = ["issue_key", "summary", "status", "priority", "assignee", "sprint"]
    return [c for c in wanted if c in df.columns]


# ── Per-KPI drill-down builders ────────────────────────────────────────────

def _drilldown_sprint_completion(df: pd.DataFrame, kpis: Dict) -> Dict:
    total = kpis["total_stories"]
    done  = kpis["completed_stories"]
    val   = kpis["sprint_completion_pct"]

    values = {
        "✅ Done Issues":  done,
        "📋 Total Issues": total,
        "📊 Result":       f"{val}%",
        "🎯 Target":       "≥ 85%",
    }

    base = _base_cols(df)

    if "resolution_days" in df.columns:
        best = (
            df[df["is_done"]]
            .assign(_metric=df["resolution_days"])
            .sort_values("_metric")
            .head(10)[base + ["resolution_days"]]
            .rename(columns={"resolution_days": "Resolution Days"})
        )
        worst = (
            df[~df["is_done"]]
            .copy()
        )
        if "created" in worst.columns:
            worst["Age (days)"] = (
                pd.Timestamp.now() - pd.to_datetime(worst["created"], errors="coerce")
            ).dt.days
            worst = worst.sort_values("Age (days)", ascending=False).head(10)[base + ["Age (days)"]]
        else:
            worst = worst.head(10)[base]
    else:
        best  = df[df["is_done"]].head(10)[base]
        worst = df[~df["is_done"]].head(10)[base]

    return dict(
        formula="Done Issues ÷ Total Issues × 100",
        formula_detail="Counts every issue marked Done/Resolved/Closed against the full backlog in scope.",
        values=values,
        best=best.reset_index(drop=True),
        worst=worst.reset_index(drop=True),
        best_label="⚡ Fastest Resolved (Best 10)",
        worst_label="🐢 Longest Open — Not Done (Worst 10)",
    )


def _drilldown_sprint_otif(df: pd.DataFrame, kpis: Dict) -> Dict:
    sp_done    = kpis["sp_done"]
    sp_planned = kpis["sp_planned"]
    val        = kpis["sprint_otif"]
    has_sp     = kpis["has_story_points"]

    values = {
        "🚀 SP Delivered":  sp_done if has_sp else "N/A",
        "📌 SP Committed":  sp_planned if has_sp else "N/A",
        "📊 Result":        f"{val}%",
        "🎯 Target":        "≥ 90%",
        "ℹ️ Fallback":      "Sprint Completion % (no SP data)" if not has_sp else "—",
    }

    base = _base_cols(df)
    done_df = df[df["is_done"]].copy()

    if has_sp and "original_estimate" in df.columns:
        done_df = done_df[done_df["original_estimate"] > 0].copy()
        done_df["SP Variance"] = (done_df["story_points"] - done_df["original_estimate"]).abs()
        done_df["Accuracy %"]  = (
            (1 - done_df["SP Variance"] / done_df["original_estimate"].replace(0, np.nan)) * 100
        ).clip(0, 100).round(1)
        best  = done_df.sort_values("Accuracy %", ascending=False).head(10)[base + ["story_points", "original_estimate", "Accuracy %"]]
        worst = done_df.sort_values("Accuracy %").head(10)[base + ["story_points", "original_estimate", "Accuracy %"]]
        best  = best.rename(columns={"story_points": "Actual SP", "original_estimate": "Est SP"})
        worst = worst.rename(columns={"story_points": "Actual SP", "original_estimate": "Est SP"})
    else:
        best  = done_df.head(10)[base]
        worst = df[~df["is_done"]].head(10)[base]

    return dict(
        formula="Story Points Delivered ÷ Story Points Committed × 100",
        formula_detail="On-Time In-Full: measures whether the team delivered the committed scope by sprint end. Falls back to Sprint Completion % when story points are absent.",
        values=values,
        best=best.reset_index(drop=True),
        worst=worst.reset_index(drop=True),
        best_label="🎯 Best Estimation Accuracy (Top 10)",
        worst_label="⚠️ Largest SP Deviation (Worst 10)",
    )


def _drilldown_defect_leakage(df: pd.DataFrame, kpis: Dict) -> Dict:
    bugs        = kpis["bugs_total"]
    done        = kpis["completed_stories"]
    bugs_done   = int(df[df["is_bug"] & df["is_done"]].shape[0]) if "is_bug" in df.columns else 0
    stories_done = done - bugs_done
    val          = kpis["defect_leakage"]

    values = {
        "🐛 Total Bugs":         bugs,
        "✅ Done Stories":        stories_done,
        "🔢 Denominator":        f"{stories_done} + {bugs} = {stories_done + bugs}",
        "📊 Result":              f"{val}%",
        "🎯 Target":              "≤ 5%",
    }

    base = _base_cols(df)

    if "is_bug" in df.columns:
        bug_done_df = df[df["is_bug"] & df["is_done"]].copy()
        bug_open_df = df[df["is_bug"] & ~df["is_done"]].copy()

        if "resolution_days" in bug_done_df.columns:
            bug_done_df = bug_done_df.sort_values("resolution_days")

        if "created" in bug_open_df.columns:
            bug_open_df["Age (days)"] = (
                pd.Timestamp.now() - pd.to_datetime(bug_open_df["created"], errors="coerce")
            ).dt.days.fillna(0).astype(int)
            bug_open_df = bug_open_df.sort_values("Age (days)", ascending=False)
            best  = bug_done_df.head(10)[base + (["resolution_days"] if "resolution_days" in bug_done_df.columns else [])]
            worst = bug_open_df.head(10)[base + ["Age (days)"]]
        else:
            best  = bug_done_df.head(10)[base]
            worst = bug_open_df.head(10)[base]
    else:
        best  = df[df["is_done"]].head(10)[base]
        worst = df[~df["is_done"]].head(10)[base]

    return dict(
        formula="Bugs ÷ (Done Stories + Bugs) × 100",
        formula_detail="Percentage of the completed work that was bug-related. High leakage means bugs are slipping through into production rather than being caught early.",
        values=values,
        best=best.reset_index(drop=True),
        worst=worst.reset_index(drop=True),
        best_label="✅ Resolved Bugs (Best 10 — fastest fixed)",
        worst_label="🔴 Open Bugs Still In-Flight (Worst 10 — oldest)",
    )


def _drilldown_reopened_pct(df: pd.DataFrame, kpis: Dict) -> Dict:
    reopened_count = kpis["reopened_count"]
    total          = kpis["total_stories"]
    val            = kpis["reopened_pct"]

    values = {
        "🔄 Reopened Count": reopened_count,
        "📋 Total Issues":   total,
        "📊 Result":         f"{val}%",
        "🎯 Target":         "≤ 5%",
    }

    base = _base_cols(df)

    if "reopened" in df.columns:
        reopened_df  = df[df["reopened"] == True].copy()
        clean_df     = df[df["reopened"] == False].copy()

        if "created" in reopened_df.columns:
            reopened_df["Age (days)"] = (
                pd.Timestamp.now() - pd.to_datetime(reopened_df["created"], errors="coerce")
            ).dt.days.fillna(0).astype(int)
            reopened_df = reopened_df.sort_values("Age (days)", ascending=False)
            worst = reopened_df.head(10)[base + ["Age (days)"]]
        else:
            worst = reopened_df.head(10)[base]

        if "resolution_days" in clean_df.columns:
            clean_df = clean_df[clean_df["is_done"]].sort_values("resolution_days")
        best = clean_df.head(10)[base]
    else:
        best  = df[df["is_done"]].head(10)[base]
        worst = df.head(10)[base]

    return dict(
        formula="Reopened Issues ÷ Total Issues × 100",
        formula_detail="Tracks rework rate — issues that were marked Done but had to be re-opened. High rates signal quality problems or premature closure.",
        values=values,
        best=best.reset_index(drop=True),
        worst=worst.reset_index(drop=True),
        best_label="✅ Never Reopened — Done & Stable (Best 10)",
        worst_label="🔄 Reopened Issues — Rework Cases (Worst 10)",
    )


def _drilldown_avg_resolution(df: pd.DataFrame, kpis: Dict) -> Dict:
    val  = kpis["avg_resolution_days"]
    done = kpis["completed_stories"]

    values = {
        "📦 Done Issues Measured": done,
        "📊 Average":              f"{val} days",
        "🎯 Target":               "≤ 3 days (Green) · ≤ 7 days (Amber)",
    }

    base = _base_cols(df)
    done_df = df[df["is_done"]].copy()

    if "resolution_days" in done_df.columns:
        done_df = done_df.dropna(subset=["resolution_days"])
        done_df["Resolution Days"] = done_df["resolution_days"].astype(int)
        best  = done_df.sort_values("Resolution Days").head(10)[base + ["Resolution Days"]]
        worst = done_df.sort_values("Resolution Days", ascending=False).head(10)[base + ["Resolution Days"]]
    else:
        best  = done_df.head(10)[base]
        worst = done_df.tail(10)[base]

    return dict(
        formula="Mean(Resolved Date − Created Date) across all Done issues",
        formula_detail="Average calendar days from issue creation to resolution. Only issues with both a Created and Resolved date are included.",
        values=values,
        best=best.reset_index(drop=True),
        worst=worst.reset_index(drop=True),
        best_label="⚡ Fastest Resolved (Best 10)",
        worst_label="🐢 Slowest Resolved (Worst 10)",
    )


def _drilldown_estimation_accuracy(df: pd.DataFrame, kpis: Dict) -> Dict:
    ea = kpis["estimation_accuracy"]
    val = f"{ea}%" if ea is not None else "N/A"

    values = {
        "📊 Result":   val,
        "🎯 Target":   "≥ 85%",
        "ℹ️ Formula":  "Per issue: 1 − |Actual SP − Est SP| / Est SP",
        "📝 Note":     "Only Done issues with original estimate > 0 are included.",
    }

    base = _base_cols(df)

    if "original_estimate" in df.columns and "story_points" in df.columns:
        done_df = df[df["is_done"] & (df["original_estimate"] > 0)].copy()
        done_df["Est SP"]       = done_df["original_estimate"]
        done_df["Actual SP"]    = done_df["story_points"]
        done_df["Deviation"]    = (done_df["Actual SP"] - done_df["Est SP"]).abs()
        done_df["Accuracy %"]   = (
            (1 - done_df["Deviation"] / done_df["Est SP"]) * 100
        ).clip(0, 100).round(1)
        cols = base + ["Est SP", "Actual SP", "Deviation", "Accuracy %"]
        best  = done_df.sort_values("Accuracy %", ascending=False).head(10)[cols]
        worst = done_df.sort_values("Accuracy %").head(10)[cols]
    else:
        best  = df[df["is_done"]].head(10)[base]
        worst = df[df["is_done"]].tail(10)[base]

    return dict(
        formula="(1 − |Actual SP − Original Estimate| ÷ Mean(Original Estimate)) × 100",
        formula_detail="Measures how close the team's story point actuals were to their original estimates for each completed issue. Averaged across all done issues with estimates.",
        values=values,
        best=best.reset_index(drop=True),
        worst=worst.reset_index(drop=True),
        best_label="🎯 Most Accurate Estimates (Best 10)",
        worst_label="⚠️ Biggest Estimation Gaps (Worst 10)",
    )


def _drilldown_total_issues(df: pd.DataFrame, kpis: Dict) -> Dict:
    values = {
        "📋 Total Issues": kpis["total_stories"],
        "✅ Done":         kpis["completed_stories"],
        "📂 Open":         kpis["open_stories"],
        "🚫 Blocked":      kpis["blocked_stories"],
    }
    base = _base_cols(df)
    by_created = df.copy()
    if "created" in by_created.columns:
        by_created["Age (days)"] = (
            pd.Timestamp.now() - pd.to_datetime(by_created["created"], errors="coerce")
        ).dt.days.fillna(0).astype(int)
        best  = by_created.sort_values("Age (days)").head(10)[base + ["Age (days)"]]
        worst = by_created.sort_values("Age (days)", ascending=False).head(10)[base + ["Age (days)"]]
    else:
        best  = df.head(10)[base]
        worst = df.tail(10)[base]

    return dict(
        formula="COUNT(*) — all issues in the current filtered scope",
        formula_detail="Simple count of every issue in the active dataset. Use filters in the sidebar to narrow by sprint, assignee, priority, or status.",
        values=values,
        best=best.reset_index(drop=True),
        worst=worst.reset_index(drop=True),
        best_label="🆕 Newest Issues (Top 10 by Created Date)",
        worst_label="🕰️ Oldest Issues (Top 10 by Age)",
    )


def _drilldown_completed(df: pd.DataFrame, kpis: Dict) -> Dict:
    values = {
        "✅ Completed": kpis["completed_stories"],
        "📋 Total":     kpis["total_stories"],
        "📊 Rate":      f"{kpis['sprint_completion_pct']}%",
    }
    base = _base_cols(df)
    done_df = df[df["is_done"]].copy()
    if "resolution_days" in done_df.columns:
        done_df["Resolution Days"] = done_df["resolution_days"].fillna(0).astype(int)
        best  = done_df.sort_values("Resolution Days").head(10)[base + ["Resolution Days"]]
        worst = done_df.sort_values("Resolution Days", ascending=False).head(10)[base + ["Resolution Days"]]
    else:
        best  = done_df.head(10)[base]
        worst = done_df.tail(10)[base]

    return dict(
        formula="COUNT(status IN Done/Resolved/Closed)",
        formula_detail="Issues whose status maps to a completed state: Done, Closed, Resolved, Complete, Completed.",
        values=values,
        best=best.reset_index(drop=True),
        worst=worst.reset_index(drop=True),
        best_label="⚡ Fastest to Complete (Best 10)",
        worst_label="🐢 Slowest to Complete (Worst 10)",
    )


def _drilldown_open(df: pd.DataFrame, kpis: Dict) -> Dict:
    values = {
        "📂 Open Issues": kpis["open_stories"],
        "📋 Total":       kpis["total_stories"],
    }
    base = _base_cols(df)
    open_df = df[~df["is_done"]].copy()
    if "created" in open_df.columns:
        open_df["Age (days)"] = (
            pd.Timestamp.now() - pd.to_datetime(open_df["created"], errors="coerce")
        ).dt.days.fillna(0).astype(int)
        best  = open_df.sort_values("Age (days)").head(10)[base + ["Age (days)"]]
        worst = open_df.sort_values("Age (days)", ascending=False).head(10)[base + ["Age (days)"]]
    else:
        best  = open_df.head(10)[base]
        worst = open_df.tail(10)[base]

    return dict(
        formula="COUNT(status NOT IN Done/Resolved/Closed)",
        formula_detail="All issues that have not yet reached a terminal status. Includes In Progress, To Do, Blocked, In Review, etc.",
        values=values,
        best=best.reset_index(drop=True),
        worst=worst.reset_index(drop=True),
        best_label="🆕 Recently Created Open Issues (Top 10)",
        worst_label="🕰️ Longest Open — Aging Issues (Worst 10)",
    )


def _drilldown_blocked(df: pd.DataFrame, kpis: Dict) -> Dict:
    values = {
        "🚫 Blocked Issues": kpis["blocked_stories"],
        "📋 Total":          kpis["total_stories"],
    }
    base = _base_cols(df)
    blocked_df = df[df["is_blocked"]].copy() if "is_blocked" in df.columns else pd.DataFrame(columns=base)

    if "created" in blocked_df.columns and len(blocked_df) > 0:
        blocked_df["Age (days)"] = (
            pd.Timestamp.now() - pd.to_datetime(blocked_df["created"], errors="coerce")
        ).dt.days.fillna(0).astype(int)
        blocked_df = blocked_df.sort_values("Age (days)", ascending=False)
        worst = blocked_df.head(10)[base + ["Age (days)"]]
        best  = blocked_df.tail(10)[base + ["Age (days)"]]
    else:
        worst = blocked_df.head(10)[base] if len(blocked_df) > 0 else blocked_df[base] if len(base) > 0 else pd.DataFrame()
        best  = pd.DataFrame()

    return dict(
        formula="COUNT(status IN Blocked/Impediment/On Hold)",
        formula_detail="Issues explicitly in a blocked state. Each blocked issue represents a delivery risk that should be escalated immediately.",
        values=values,
        best=best.reset_index(drop=True),
        worst=worst.reset_index(drop=True),
        best_label="🆕 Most Recently Blocked (watch list)",
        worst_label="🚨 Longest Blocked — Highest Risk (Worst 10)",
    )


def _drilldown_bugs(df: pd.DataFrame, kpis: Dict) -> Dict:
    values = {
        "🐛 Total Bugs": kpis["bugs_total"],
        "📋 Total":      kpis["total_stories"],
        "📊 Bug Rate":   f"{round(kpis['bugs_total'] / max(kpis['total_stories'], 1) * 100, 1)}%",
    }
    base = _base_cols(df)
    bug_df = df[df["is_bug"]].copy() if "is_bug" in df.columns else pd.DataFrame(columns=base)

    best_df  = bug_df[bug_df["is_done"]]   if "is_done" in bug_df.columns else pd.DataFrame()
    worst_df = bug_df[~bug_df["is_done"]]  if "is_done" in bug_df.columns else bug_df

    if "resolution_days" in best_df.columns and len(best_df) > 0:
        best_df = best_df.sort_values("resolution_days").head(10)
        best = best_df[base + ["resolution_days"]].rename(columns={"resolution_days": "Resolution Days"})
    else:
        best = best_df.head(10)[base] if len(best_df) > 0 else pd.DataFrame()

    if "created" in worst_df.columns and len(worst_df) > 0:
        worst_df["Age (days)"] = (
            pd.Timestamp.now() - pd.to_datetime(worst_df["created"], errors="coerce")
        ).dt.days.fillna(0).astype(int)
        worst_df = worst_df.sort_values("Age (days)", ascending=False)
        cols_w = base + ["Age (days)"]
        if "priority" in cols_w:
            pass
        worst = worst_df.head(10)[cols_w]
    else:
        worst = worst_df.head(10)[base] if len(worst_df) > 0 else pd.DataFrame()

    return dict(
        formula="COUNT(issue_type CONTAINS 'Bug')",
        formula_detail="All issues identified as bugs. High bug counts relative to total issues indicate quality debt accumulating in the backlog.",
        values=values,
        best=best.reset_index(drop=True),
        worst=worst.reset_index(drop=True),
        best_label="✅ Resolved Bugs — Fixed (Best 10)",
        worst_label="🐛 Open Bugs — Still Active (Worst 10 by Age)",
    )


# ── Public API ──────────────────────────────────────────────────────────────

_BUILDERS = {
    "sprint_completion_pct": _drilldown_sprint_completion,
    "sprint_otif":           _drilldown_sprint_otif,
    "defect_leakage":        _drilldown_defect_leakage,
    "reopened_pct":          _drilldown_reopened_pct,
    "avg_resolution_days":   _drilldown_avg_resolution,
    "estimation_accuracy":   _drilldown_estimation_accuracy,
    "total_stories":         _drilldown_total_issues,
    "completed_stories":     _drilldown_completed,
    "open_stories":          _drilldown_open,
    "blocked_stories":       _drilldown_blocked,
    "bugs_total":            _drilldown_bugs,
}

KPI_LABELS = {
    "sprint_completion_pct": "Sprint Completion",
    "sprint_otif":           "Sprint OTIF",
    "defect_leakage":        "Defect Leakage",
    "reopened_pct":          "Reopened Stories",
    "avg_resolution_days":   "Avg Resolution",
    "estimation_accuracy":   "Est. Accuracy",
    "total_stories":         "Total Issues",
    "completed_stories":     "Completed",
    "open_stories":          "Open Issues",
    "blocked_stories":       "Blocked",
    "bugs_total":            "Bugs Total",
}


def get_drilldown(df: pd.DataFrame, kpi_key: str, kpis: Dict) -> Optional[Dict]:
    builder = _BUILDERS.get(kpi_key)
    if builder is None:
        return None
    try:
        return builder(df, kpis)
    except Exception as e:
        return dict(
            formula="Error computing drill-down",
            formula_detail=str(e),
            values={},
            best=pd.DataFrame(),
            worst=pd.DataFrame(),
            best_label="Best 10",
            worst_label="Worst 10",
        )
