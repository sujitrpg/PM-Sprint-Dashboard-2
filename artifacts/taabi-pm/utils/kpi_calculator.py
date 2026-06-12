import pandas as pd
import numpy as np
from typing import Dict, Any, Optional


def safe_div(a, b, default=0.0):
    try:
        return a / b if b else default
    except Exception:
        return default


# ── Scoring helpers ───────────────────────────────────────────────────────

def _res_time_score(avg_days: float) -> int:
    if avg_days <= 5:   return 100
    if avg_days <= 10:  return 80
    if avg_days <= 15:  return 60
    if avg_days <= 20:  return 40
    return 20


def _wip_score(wip_pct: float) -> int:
    if wip_pct <= 25:  return 100
    if wip_pct <= 40:  return 80
    if wip_pct <= 55:  return 60
    if wip_pct <= 70:  return 40
    return 20


def _blocked_score(n: int) -> int:
    if n == 0:    return 100
    if n <= 3:    return 80
    if n <= 6:    return 60
    if n <= 10:   return 40
    return 20


def _overdue_score(n: int) -> int:
    return _blocked_score(n)          # same scale


def _aging_score(n: int) -> int:
    if n <= 5:   return 100
    if n <= 10:  return 80
    if n <= 20:  return 60
    if n <= 30:  return 40
    return 20


def _defect_leakage_score(leakage_pct: float) -> float:
    return max(0.0, min(100.0, 100 - leakage_pct * 10))


def _ehi_status(score: float) -> str:
    if score >= 90: return "Exceptional"
    if score >= 80: return "Healthy"
    if score >= 70: return "Stable"
    if score >= 60: return "At Risk"
    return "Critical"


def _ehi_color(score: float) -> str:
    if score >= 80: return "green"
    if score >= 60: return "amber"
    return "red"


# ── Main KPI calculator ───────────────────────────────────────────────────

def calculate_kpis(df: pd.DataFrame) -> Dict[str, Any]:
    total = len(df)
    done  = int(df["is_done"].sum())   if "is_done"    in df.columns else 0
    open_ = int(df["is_open"].sum())   if "is_open"    in df.columns else total - done
    blocked = int(df["is_blocked"].sum()) if "is_blocked" in df.columns else 0
    bugs  = int(df["is_bug"].sum())    if "is_bug"     in df.columns else 0
    stories = int(df["is_story"].sum()) if "is_story"  in df.columns else total

    sprint_completion = round(safe_div(done, total) * 100, 1)

    sp_col     = "story_points" if "story_points" in df.columns else None
    sp_done    = int(df.loc[df["is_done"], "story_points"].sum()) if sp_col else 0
    sp_total   = int(df["story_points"].sum()) if sp_col else 0
    sp_planned = int(df["original_estimate"].sum()) if "original_estimate" in df.columns else sp_total
    has_sp     = sp_planned > 0 and sp_total > 0

    otif = round(safe_div(sp_done, sp_planned) * 100, 1) if has_sp else sprint_completion

    bugs_done     = df.loc[df["is_bug"] & df["is_done"]].shape[0] if "is_bug" in df.columns else 0
    stories_done  = done - bugs_done
    defect_leakage = round(safe_div(bugs, stories_done + bugs) * 100, 1) if (stories_done + bugs) > 0 else 0

    reopened    = int(df["reopened"].sum()) if "reopened" in df.columns else 0
    reopened_pct = round(safe_div(reopened, total) * 100, 1)

    res_days = df.loc[df["is_done"], "resolution_days"].dropna() if "resolution_days" in df.columns else pd.Series()
    avg_resolution = round(res_days.mean(), 1) if len(res_days) > 0 else 0

    if has_sp and "original_estimate" in df.columns:
        done_df = df[df["is_done"] & (df["original_estimate"] > 0)]
        if len(done_df) > 0:
            accuracy = round(
                (1 - abs(done_df["story_points"] - done_df["original_estimate"]).mean() /
                 done_df["original_estimate"].mean()) * 100, 1
            )
            estimation_accuracy: Optional[float] = max(0.0, min(100.0, accuracy))
        else:
            estimation_accuracy = None
    else:
        estimation_accuracy = None

    return {
        "total_stories":         total,
        "completed_stories":     done,
        "open_stories":          open_,
        "blocked_stories":       blocked,
        "sprint_completion_pct": sprint_completion,
        "sprint_otif":           otif,
        "defect_leakage":        defect_leakage,
        "reopened_pct":          reopened_pct,
        "avg_resolution_days":   avg_resolution,
        "estimation_accuracy":   estimation_accuracy,
        "sp_done":               sp_done,
        "sp_planned":            sp_planned,
        "bugs_total":            bugs,
        "stories_total":         stories,
        "has_story_points":      has_sp,
        "reopened_count":        reopened,
    }


# ── Executive Health Index engine ─────────────────────────────────────────

def calculate_ehi(df: pd.DataFrame, pm_inputs: Dict[str, Any]) -> Dict[str, Any]:
    """
    Calculate the 4-pillar Executive Health Index.
    pm_inputs keys: uat_acceptance, ftr_override (both 0-100 or None)
    """
    total    = len(df)
    done     = int(df["is_done"].sum())   if "is_done"    in df.columns else 0
    blocked  = int(df["is_blocked"].sum()) if "is_blocked" in df.columns else 0
    bugs     = int(df["is_bug"].sum())    if "is_bug"     in df.columns else 0
    reopened = int(df["reopened"].sum())  if "reopened"   in df.columns else 0

    sp_col     = "story_points" if "story_points" in df.columns else None
    sp_done    = int(df.loc[df["is_done"], "story_points"].sum()) if sp_col else 0
    sp_planned = int(df["original_estimate"].sum()) if "original_estimate" in df.columns else 0
    has_sp     = sp_planned > 0

    res_days = df.loc[df["is_done"], "resolution_days"].dropna() if "resolution_days" in df.columns else pd.Series()
    avg_res  = float(res_days.mean()) if len(res_days) > 0 else 0

    # ── DELIVERY PILLAR ────────────────────────────────────────────────────
    sc_sprint_completion = round(safe_div(done, total) * 100, 1)

    # OTIF: resolved on time vs committed (use due_date if available else SP ratio)
    if has_sp:
        sc_otif = round(safe_div(sp_done, sp_planned) * 100, 1)
    else:
        sc_otif = sc_sprint_completion

    # Predictability: SP delivered / SP committed
    sc_predictability = round(safe_div(sp_done, sp_planned) * 100, 1) if has_sp else sc_sprint_completion

    delivery_score = round(
        sc_sprint_completion * 0.40 +
        sc_otif              * 0.30 +
        sc_predictability    * 0.30, 1
    )

    # ── QUALITY PILLAR ─────────────────────────────────────────────────────
    # First Time Right
    if pm_inputs.get("ftr_override") is not None:
        sc_ftr = float(pm_inputs["ftr_override"])
    elif done > 0:
        sc_ftr = round((1 - safe_div(reopened, done)) * 100, 1)
    else:
        sc_ftr = 100.0

    # UAT Acceptance: PM manual input
    sc_uat = float(pm_inputs.get("uat_acceptance") or 75.0)

    # Defect Leakage Score
    bugs_done  = df.loc[df["is_bug"] & df["is_done"]].shape[0] if "is_bug" in df.columns else 0
    stories_done = done - bugs_done
    defect_leakage_pct = round(safe_div(bugs, stories_done + bugs) * 100, 1)
    sc_defect  = _defect_leakage_score(defect_leakage_pct)

    quality_score = round(
        sc_ftr    * 0.40 +
        sc_uat    * 0.30 +
        sc_defect * 0.30, 1
    )

    # ── EXECUTION PILLAR ───────────────────────────────────────────────────
    # Estimation Accuracy
    if has_sp and "original_estimate" in df.columns:
        done_df = df[df["is_done"] & (df["original_estimate"] > 0)]
        if len(done_df) > 0:
            sc_est_acc = max(0.0, min(100.0, round(
                (1 - abs(done_df["story_points"] - done_df["original_estimate"]).mean() /
                 done_df["original_estimate"].mean()) * 100, 1
            )))
        else:
            sc_est_acc = 70.0
    else:
        sc_est_acc = float(pm_inputs.get("est_accuracy_override") or 70.0)

    # Resolution Time Score
    sc_res_time = _res_time_score(avg_res)

    # WIP Score
    wip = int(df["is_open"].sum()) if "is_open" in df.columns else total - done
    wip_pct = round(safe_div(wip, total) * 100, 1)
    sc_wip = _wip_score(wip_pct)

    execution_score = round(
        sc_est_acc  * 0.40 +
        sc_res_time * 0.30 +
        sc_wip      * 0.30, 1
    )

    # ── RISK PILLAR ────────────────────────────────────────────────────────
    sc_blocked = _blocked_score(blocked)

    # Overdue: open stories older than their sprint end (approximate: age > 14 days)
    if "created" in df.columns and "is_open" in df.columns:
        open_df = df[df["is_open"]].copy()
        open_df["age"] = (pd.Timestamp.now() - pd.to_datetime(open_df["created"], errors="coerce")).dt.days
        overdue_n = int((open_df["age"] > 14).sum())
        aging_30_n = int((open_df["age"] > 30).sum())
    else:
        overdue_n = 0
        aging_30_n = 0

    sc_overdue = _overdue_score(overdue_n)
    sc_aging   = _aging_score(aging_30_n)

    risk_score = round(
        sc_blocked * 0.35 +
        sc_overdue * 0.35 +
        sc_aging   * 0.30, 1
    )

    # ── FINAL EHI ─────────────────────────────────────────────────────────
    ehi = round(
        delivery_score  * 0.35 +
        quality_score   * 0.25 +
        execution_score * 0.25 +
        risk_score      * 0.15, 0
    )
    ehi = int(max(0, min(100, ehi)))

    return {
        # Final
        "ehi":              ehi,
        "ehi_status":       _ehi_status(ehi),
        "ehi_color":        _ehi_color(ehi),
        # Pillars
        "delivery_score":   delivery_score,
        "quality_score":    quality_score,
        "execution_score":  execution_score,
        "risk_score":       risk_score,
        # Delivery components
        "sc_sprint_completion": sc_sprint_completion,
        "sc_otif":              sc_otif,
        "sc_predictability":    sc_predictability,
        # Quality components
        "sc_ftr":     sc_ftr,
        "sc_uat":     sc_uat,
        "sc_defect":  sc_defect,
        "defect_leakage_pct": defect_leakage_pct,
        # Execution components
        "sc_est_acc":   sc_est_acc,
        "sc_res_time":  sc_res_time,
        "sc_wip":       sc_wip,
        "wip_pct":      wip_pct,
        "avg_res_days": avg_res,
        # Risk components
        "sc_blocked":  sc_blocked,
        "sc_overdue":  sc_overdue,
        "sc_aging":    sc_aging,
        "blocked_n":   blocked,
        "overdue_n":   overdue_n,
        "aging_30_n":  aging_30_n,
    }


def get_sprint_metrics(df: pd.DataFrame) -> pd.DataFrame:
    if "sprint" not in df.columns:
        return pd.DataFrame()
    sprints = []
    for sprint_name, sdf in df.groupby("sprint"):
        total     = len(sdf)
        done      = int(sdf["is_done"].sum())
        sp_planned = int(sdf["original_estimate"].sum()) if "original_estimate" in sdf.columns else 0
        sp_done   = int(sdf.loc[sdf["is_done"], "story_points"].sum()) if "story_points" in sdf.columns else 0
        bugs      = int(sdf["is_bug"].sum())     if "is_bug"     in sdf.columns else 0
        reopened  = int(sdf["reopened"].sum())   if "reopened"   in sdf.columns else 0
        predictability = round(safe_div(done, total) * 100, 1)
        velocity  = sp_done
        otif      = round(safe_div(sp_done, sp_planned) * 100, 1) if sp_planned else predictability
        ftr       = round((1 - safe_div(reopened + bugs, total)) * 100, 1)
        sprints.append({
            "sprint":         sprint_name,
            "total_stories":  total,
            "done_stories":   done,
            "sp_planned":     sp_planned,
            "sp_done":        velocity,
            "predictability": predictability,
            "velocity":       velocity,
            "otif":           otif,
            "bugs":           bugs,
            "reopened":       reopened,
            "first_time_right": max(0.0, ftr),
        })
    return pd.DataFrame(sprints).sort_values("sprint").reset_index(drop=True)


def get_status_color(value: float, targets: dict, higher_is_better: bool = True) -> str:
    if value is None:
        return "blue"
    green_thresh = targets.get("green", 80)
    amber_thresh = targets.get("amber", 60)
    if higher_is_better:
        return "green" if value >= green_thresh else "amber" if value >= amber_thresh else "red"
    else:
        return "green" if value <= green_thresh else "amber" if value <= amber_thresh else "red"


KPI_THRESHOLDS = {
    "sprint_completion_pct": {"green": 85, "amber": 70, "higher": True},
    "sprint_otif":           {"green": 90, "amber": 75, "higher": True},
    "defect_leakage":        {"green": 5,  "amber": 10, "higher": False},
    "reopened_pct":          {"green": 5,  "amber": 10, "higher": False},
    "avg_resolution_days":   {"green": 3,  "amber": 7,  "higher": False},
    "estimation_accuracy":   {"green": 85, "amber": 70, "higher": True},
    "health_score":          {"green": 80, "amber": 60, "higher": True},
}
