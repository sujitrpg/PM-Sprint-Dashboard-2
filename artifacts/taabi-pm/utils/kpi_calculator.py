import pandas as pd
import numpy as np
from typing import Dict, Any


def safe_div(a, b, default=0.0):
    try:
        return a / b if b else default
    except Exception:
        return default


def calculate_kpis(df: pd.DataFrame) -> Dict[str, Any]:
    total = len(df)
    done = df["is_done"].sum() if "is_done" in df.columns else 0
    open_ = df["is_open"].sum() if "is_open" in df.columns else total - done
    blocked = df["is_blocked"].sum() if "is_blocked" in df.columns else 0
    bugs = df["is_bug"].sum() if "is_bug" in df.columns else 0
    stories = df["is_story"].sum() if "is_story" in df.columns else total

    sprint_completion = round(safe_div(done, total) * 100, 1)

    sp_col = "story_points" if "story_points" in df.columns else None
    sp_done    = int(df.loc[df["is_done"], "story_points"].sum()) if sp_col else 0
    sp_total   = int(df["story_points"].sum()) if sp_col else 0
    sp_planned = int(df["original_estimate"].sum()) if "original_estimate" in df.columns else sp_total
    has_sp     = sp_planned > 0 and sp_total > 0

    # OTIF: use story-point ratio when available; fall back to story-count ratio
    if has_sp:
        otif = round(safe_div(sp_done, sp_planned) * 100, 1)
    else:
        otif = sprint_completion   # count-based: done / total

    bugs_done = df.loc[df["is_bug"] & df["is_done"]].shape[0] if "is_bug" in df.columns else 0
    stories_done = done - bugs_done
    defect_leakage = round(safe_div(bugs, stories_done + bugs) * 100, 1) if (stories_done + bugs) > 0 else 0

    reopened = df["reopened"].sum() if "reopened" in df.columns else 0
    reopened_pct = round(safe_div(reopened, total) * 100, 1)

    res_days = df.loc[df["is_done"], "resolution_days"].dropna() if "resolution_days" in df.columns else pd.Series()
    avg_resolution = round(res_days.mean(), 1) if len(res_days) > 0 else 0

    # Estimation accuracy: only meaningful when both SP and original estimate exist
    if has_sp and "original_estimate" in df.columns:
        done_df = df[df["is_done"] & (df["original_estimate"] > 0)]
        if len(done_df) > 0:
            accuracy = round(
                (1 - abs(done_df["story_points"] - done_df["original_estimate"]).mean() /
                 done_df["original_estimate"].mean()) * 100, 1
            )
            estimation_accuracy = max(0, min(100, accuracy))
        else:
            estimation_accuracy = None   # not calculable
    else:
        estimation_accuracy = None       # not calculable — no SP data

    ea_for_health = estimation_accuracy if estimation_accuracy is not None else 70  # neutral default

    health_score = round(
        sprint_completion * 0.30 +
        otif * 0.25 +
        (100 - defect_leakage) * 0.25 +
        (100 - reopened_pct) * 0.20, 1
    )
    health_score = max(0, min(100, health_score))

    return {
        "total_stories":        total,
        "completed_stories":    int(done),
        "open_stories":         int(open_),
        "blocked_stories":      int(blocked),
        "sprint_completion_pct": sprint_completion,
        "sprint_otif":          otif,
        "defect_leakage":       defect_leakage,
        "reopened_pct":         reopened_pct,
        "avg_resolution_days":  avg_resolution,
        "estimation_accuracy":  estimation_accuracy,   # None = no SP data
        "sp_done":              sp_done,
        "sp_planned":           sp_planned,
        "bugs_total":           int(bugs),
        "health_score":         health_score,
        "stories_total":        int(stories),
        "has_story_points":     has_sp,
    }


def get_sprint_metrics(df: pd.DataFrame) -> pd.DataFrame:
    if "sprint" not in df.columns:
        return pd.DataFrame()
    sprints = []
    for sprint_name, sdf in df.groupby("sprint"):
        total = len(sdf)
        done = sdf["is_done"].sum()
        sp_planned = sdf["original_estimate"].sum() if "original_estimate" in sdf.columns else 0
        sp_done = sdf.loc[sdf["is_done"], "story_points"].sum() if "story_points" in sdf.columns else 0
        bugs = sdf["is_bug"].sum() if "is_bug" in sdf.columns else 0
        reopened = sdf["reopened"].sum() if "reopened" in sdf.columns else 0
        predictability = round(safe_div(done, total) * 100, 1)
        velocity = int(sp_done)
        otif = round(safe_div(sp_done, sp_planned) * 100, 1) if sp_planned else 0
        ftr = round((1 - safe_div(reopened + bugs, total)) * 100, 1)
        sprints.append({
            "sprint": sprint_name,
            "total_stories": total,
            "done_stories": int(done),
            "sp_planned": int(sp_planned),
            "sp_done": velocity,
            "predictability": predictability,
            "velocity": velocity,
            "otif": otif,
            "bugs": int(bugs),
            "reopened": int(reopened),
            "first_time_right": max(0, ftr),
        })
    return pd.DataFrame(sprints).sort_values("sprint")


def get_status_color(value: float, targets: dict, higher_is_better: bool = True) -> str:
    green_thresh = targets.get("green", 80)
    amber_thresh = targets.get("amber", 60)
    if higher_is_better:
        if value >= green_thresh:
            return "green"
        elif value >= amber_thresh:
            return "amber"
        return "red"
    else:
        if value <= green_thresh:
            return "green"
        elif value <= amber_thresh:
            return "amber"
        return "red"


KPI_THRESHOLDS = {
    "sprint_completion_pct": {"green": 85, "amber": 70, "higher": True},
    "sprint_otif": {"green": 90, "amber": 75, "higher": True},
    "defect_leakage": {"green": 5, "amber": 10, "higher": False},
    "reopened_pct": {"green": 5, "amber": 10, "higher": False},
    "avg_resolution_days": {"green": 3, "amber": 7, "higher": False},
    "estimation_accuracy": {"green": 85, "amber": 70, "higher": True},
    "health_score": {"green": 80, "amber": 60, "higher": True},
}
