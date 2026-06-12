import pandas as pd
import numpy as np
import streamlit as st
from datetime import datetime, timedelta
import random
import io


JIRA_COLUMN_MAP = {
    "issue key": "issue_key",
    "key": "issue_key",
    "issue type": "issue_type",
    "issuetype": "issue_type",
    "type": "issue_type",
    "summary": "summary",
    "status": "status",
    "priority": "priority",
    "assignee": "assignee",
    "reporter": "reporter",
    "created": "created",
    "updated": "updated",
    "resolved": "resolved",
    "resolution date": "resolved",
    "sprint": "sprint",
    "story points": "story_points",
    "story point estimate": "story_points",
    "estimate": "story_points",
    "original estimate": "original_estimate",
    "labels": "labels",
    "epic link": "epic",
    "epic name": "epic",
    "epic": "epic",
    "components": "component",
    "fix version/s": "release",
    "fix versions": "release",
    "version": "release",
    "custom field (story points)": "story_points",
    "custom field (sprint)": "sprint",
    "custom field (epic link)": "epic",
    "team": "team",
    "customer": "customer",
    "severity": "severity",
    "days open": "days_open",
}

STATUSES_DONE = {"done", "closed", "resolved", "complete", "completed"}
STATUSES_BLOCKED = {"blocked", "impediment", "on hold"}
STATUSES_INPROG = {"in progress", "in development", "in review", "in testing", "dev in progress"}


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    df.columns = [c.strip().lower() for c in df.columns]
    rename = {}
    for col in df.columns:
        if col in JIRA_COLUMN_MAP:
            rename[col] = JIRA_COLUMN_MAP[col]
    df = df.rename(columns=rename)
    return df


def parse_dates(df: pd.DataFrame) -> pd.DataFrame:
    for col in ["created", "updated", "resolved"]:
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], errors="coerce")
    return df


def parse_story_points(df: pd.DataFrame) -> pd.DataFrame:
    if "story_points" in df.columns:
        df["story_points"] = pd.to_numeric(df["story_points"], errors="coerce").fillna(0)
    else:
        df["story_points"] = 0
    if "original_estimate" not in df.columns:
        df["original_estimate"] = df["story_points"]
    else:
        df["original_estimate"] = pd.to_numeric(df["original_estimate"], errors="coerce").fillna(0)
    return df


def enrich(df: pd.DataFrame) -> pd.DataFrame:
    if "status" in df.columns:
        df["status_lower"] = df["status"].str.lower().str.strip()
        df["is_done"] = df["status_lower"].isin(STATUSES_DONE)
        df["is_blocked"] = df["status_lower"].isin(STATUSES_BLOCKED)
        df["is_open"] = ~df["is_done"]
    else:
        df["is_done"] = False
        df["is_blocked"] = False
        df["is_open"] = True

    if "issue_type" in df.columns:
        df["is_bug"] = df["issue_type"].str.lower().str.contains("bug", na=False)
        df["is_story"] = df["issue_type"].str.lower().str.contains("story|feature", na=False)
    else:
        df["is_bug"] = False
        df["is_story"] = True

    if "created" in df.columns and "resolved" in df.columns:
        df["resolution_days"] = (df["resolved"] - df["created"]).dt.days
    else:
        df["resolution_days"] = np.nan

    return df


def load_file(file_bytes: bytes, filename: str) -> pd.DataFrame:
    name = filename.lower()
    buf = io.BytesIO(file_bytes)
    try:
        if name.endswith(".csv"):
            try:
                df = pd.read_csv(buf, encoding="utf-8")
            except UnicodeDecodeError:
                buf.seek(0)
                df = pd.read_csv(buf, encoding="latin-1")
        elif name.endswith((".xlsx", ".xls")):
            df = pd.read_excel(buf, engine="openpyxl")
        else:
            st.error("Unsupported file format. Please upload CSV or Excel.")
            return pd.DataFrame()
    except Exception as e:
        st.error(f"Failed to parse file: {e}")
        return pd.DataFrame()
    df = normalize_columns(df)
    df = parse_dates(df)
    df = parse_story_points(df)
    df = enrich(df)
    return df


def generate_mock_data() -> pd.DataFrame:
    random.seed(42)
    np.random.seed(42)

    sprints = ["Sprint 1", "Sprint 2", "Sprint 3", "Sprint 4", "Sprint 5"]
    assignees = ["Ravi Kumar", "Priya Sharma", "Amit Singh", "Neha Gupta", "Deepak Rao",
                 "Sonal Mehta", "Vijay Nair", "Lakshmi Patel"]
    epics = ["Fleet Management", "Route Optimization", "Driver App", "Analytics Platform",
             "Customer Portal", "API Gateway", "Reporting Module"]
    issue_types = ["Story"] * 55 + ["Bug"] * 20 + ["Task"] * 15 + ["Epic"] * 5 + ["Sub-task"] * 5
    priorities = ["P0"] * 10 + ["P1"] * 30 + ["P2"] * 40 + ["P3"] * 20
    statuses = ["Done"] * 50 + ["In Progress"] * 20 + ["To Do"] * 15 + ["Blocked"] * 8 + ["In Review"] * 7
    customers = ["Mahindra Logistics", "BlueDart", "Delhivery", "Ecom Express", "XpressBees", "DTDC"]
    releases = ["v2.1", "v2.2", "v2.3", "v3.0"]
    severities = ["Critical", "High", "Medium", "Low"]
    teams = ["Backend", "Frontend", "Mobile", "Data", "DevOps"]

    n = 150
    now = datetime.now()

    records = []
    for i in range(1, n + 1):
        sprint = random.choice(sprints)
        sprint_num = int(sprint.split()[-1])
        sprint_start = now - timedelta(days=(6 - sprint_num) * 14 + 14)
        created = sprint_start - timedelta(days=random.randint(0, 5))
        status = random.choice(statuses)
        resolved = None
        if status == "Done":
            resolved = created + timedelta(days=random.randint(1, 12))
        sp = random.choice([1, 2, 3, 5, 8, 13])
        orig_est = sp + random.choice([-1, 0, 0, 1, 2, 3])
        orig_est = max(1, orig_est)
        reopened = random.random() < 0.08
        records.append({
            "issue_key": f"TAABI-{i:03d}",
            "issue_type": random.choice(issue_types),
            "summary": f"[{sprint}] Implement feature #{i} for {random.choice(epics)}",
            "status": status,
            "priority": random.choice(priorities),
            "assignee": random.choice(assignees),
            "reporter": random.choice(assignees),
            "created": created,
            "updated": created + timedelta(days=random.randint(0, 10)),
            "resolved": resolved,
            "sprint": sprint,
            "story_points": sp,
            "original_estimate": orig_est,
            "labels": random.choice(["backend,api", "frontend", "mobile", "data", "", "regression"]),
            "epic": random.choice(epics),
            "release": random.choice(releases),
            "customer": random.choice(customers) if random.random() < 0.3 else "",
            "severity": random.choice(severities) if "Bug" in random.choice(issue_types) else "",
            "team": random.choice(teams),
            "reopened": reopened,
            "days_open": (now - created).days if status != "Done" else 0,
        })

    df = pd.DataFrame(records)
    df = parse_dates(df)
    df = parse_story_points(df)
    df = enrich(df)
    return df


def get_data() -> pd.DataFrame:
    if "df" in st.session_state and st.session_state["df"] is not None:
        return st.session_state["df"]
    if "mock_df" not in st.session_state:
        st.session_state["mock_df"] = generate_mock_data()
    return st.session_state["mock_df"]


def apply_global_filters(df: pd.DataFrame) -> pd.DataFrame:
    filters = st.session_state.get("global_filters", {})
    if not filters:
        return df

    sprints = filters.get("sprint", [])
    if sprints:
        df = df[df.get("sprint", pd.Series(dtype=str)).isin(sprints)] if "sprint" in df.columns else df

    releases = filters.get("release", [])
    if releases:
        df = df[df.get("release", pd.Series(dtype=str)).isin(releases)] if "release" in df.columns else df

    assignees = filters.get("assignee", [])
    if assignees:
        df = df[df.get("assignee", pd.Series(dtype=str)).isin(assignees)] if "assignee" in df.columns else df

    priorities = filters.get("priority", [])
    if priorities:
        df = df[df.get("priority", pd.Series(dtype=str)).isin(priorities)] if "priority" in df.columns else df

    statuses = filters.get("status", [])
    if statuses:
        df = df[df.get("status", pd.Series(dtype=str)).isin(statuses)] if "status" in df.columns else df

    return df
