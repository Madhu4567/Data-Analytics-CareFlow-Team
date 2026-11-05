"""CareFlow Bottleneck Analytics Module (Member 3 Interface).

Calculates clinical pathway waiting times, transition durations,
top process bottlenecks, and repeated activity / rework deviations.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple
import pandas as pd


def format_duration(seconds: float) -> str:
    """Format duration in seconds into a clean human-readable healthcare string."""
    if pd.isna(seconds) or seconds <= 0:
        return "0.0 mins"
    days = seconds / 86400.0
    if days >= 1.0:
        return f"{days:.1f} days"
    hours = seconds / 3600.0
    if hours >= 1.0:
        return f"{hours:.1f} hrs"
    minutes = seconds / 60.0
    return f"{minutes:.1f} mins"


def extract_transitions_with_durations(df: pd.DataFrame) -> pd.DataFrame:
    """Extract consecutive event transitions and elapsed waiting times per patient journey.

    Requires: case_id, activity, timestamp.
    Returns:
        DataFrame with columns: [case_id, source_activity, target_activity, transition, duration_seconds]
    """
    if df is None or df.empty or "case_id" not in df.columns or "activity" not in df.columns or "timestamp" not in df.columns:
        return pd.DataFrame(columns=["case_id", "source_activity", "target_activity", "transition", "duration_seconds"])

    # Ensure sorted chronologically per patient
    sorted_df = df.copy()
    sorted_df["case_id"] = sorted_df["case_id"].astype(str).str.strip()
    sorted_df["activity"] = sorted_df["activity"].astype(str).str.strip()
    sorted_df["timestamp"] = pd.to_datetime(sorted_df["timestamp"], utc=True)
    sorted_df = sorted_df.sort_values(by=["case_id", "timestamp"]).reset_index(drop=True)

    records = []
    for case_id, group in sorted_df.groupby("case_id", sort=False):
        acts = group["activity"].tolist()
        ts = group["timestamp"].tolist()
        for i in range(len(acts) - 1):
            dur = max(0.0, (ts[i + 1] - ts[i]).total_seconds())
            records.append({
                "case_id": case_id,
                "source_activity": acts[i],
                "target_activity": acts[i + 1],
                "transition": f"{acts[i]} ➜ {acts[i + 1]}",
                "duration_seconds": dur,
            })

    if not records:
        return pd.DataFrame(columns=["case_id", "source_activity", "target_activity", "transition", "duration_seconds"])

    return pd.DataFrame(records)


def compute_bottleneck_metrics(
    df: pd.DataFrame,
    min_occurrence_threshold: int = 1,
) -> Dict[str, Any]:
    """Compute comprehensive bottleneck waiting-time metrics and transition summaries.

    Returns:
        Dict containing:
        - 'transitions_df': aggregated transition statistics
        - 'total_transitions': int
        - 'overall_avg_duration_seconds': float
        - 'overall_avg_duration_str': str
        - 'top_bottleneck': Dict with details of the longest waiting-time transition
        - 'repeated_activities_df': repeated / rework activities
    """
    if df is None or df.empty:
        return {
            "transitions_df": pd.DataFrame(),
            "total_transitions": 0,
            "overall_avg_duration_seconds": 0.0,
            "overall_avg_duration_str": "0.0 mins",
            "top_bottleneck": None,
            "repeated_activities_df": pd.DataFrame(),
        }

    trans_df = extract_transitions_with_durations(df)
    if trans_df.empty:
        return {
            "transitions_df": pd.DataFrame(),
            "total_transitions": 0,
            "overall_avg_duration_seconds": 0.0,
            "overall_avg_duration_str": "0.0 mins",
            "top_bottleneck": None,
            "repeated_activities_df": pd.DataFrame(),
        }

    overall_avg_sec = float(trans_df["duration_seconds"].mean())

    # Aggregate by transition
    grouped = trans_df.groupby(["transition", "source_activity", "target_activity"]).agg(
        occurrence_count=("duration_seconds", "count"),
        cases_affected=("case_id", "nunique"),
        avg_duration_seconds=("duration_seconds", "mean"),
        median_duration_seconds=("duration_seconds", "median"),
        min_duration_seconds=("duration_seconds", "min"),
        max_duration_seconds=("duration_seconds", "max"),
        total_duration_seconds=("duration_seconds", "sum"),
    ).reset_index()

    # Filter by minimum occurrence threshold
    filtered_grouped = grouped[grouped["occurrence_count"] >= min_occurrence_threshold].copy()
    if filtered_grouped.empty:
        filtered_grouped = grouped.copy()

    # Sort by average waiting time descending
    filtered_grouped = filtered_grouped.sort_values(by="avg_duration_seconds", ascending=False).reset_index(drop=True)

    # Format human-readable duration strings
    filtered_grouped["avg_duration_str"] = filtered_grouped["avg_duration_seconds"].apply(format_duration)
    filtered_grouped["median_duration_str"] = filtered_grouped["median_duration_seconds"].apply(format_duration)
    filtered_grouped["max_duration_str"] = filtered_grouped["max_duration_seconds"].apply(format_duration)
    filtered_grouped["avg_hours"] = (filtered_grouped["avg_duration_seconds"] / 3600.0).round(2)
    filtered_grouped["avg_days"] = (filtered_grouped["avg_duration_seconds"] / 86400.0).round(2)

    # Identify top bottleneck
    top_bottleneck = None
    if not filtered_grouped.empty:
        top_row = filtered_grouped.iloc[0]
        top_bottleneck = {
            "transition": top_row["transition"],
            "source_activity": top_row["source_activity"],
            "target_activity": top_row["target_activity"],
            "avg_duration_seconds": float(top_row["avg_duration_seconds"]),
            "avg_duration_str": top_row["avg_duration_str"],
            "median_duration_str": top_row["median_duration_str"],
            "occurrence_count": int(top_row["occurrence_count"]),
            "cases_affected": int(top_row["cases_affected"]),
        }

    # Repeated activities (rework / loops)
    repeated_df = detect_repeated_activities(df)

    return {
        "transitions_df": filtered_grouped,
        "total_transitions": len(trans_df),
        "overall_avg_duration_seconds": overall_avg_sec,
        "overall_avg_duration_str": format_duration(overall_avg_sec),
        "top_bottleneck": top_bottleneck,
        "repeated_activities_df": repeated_df,
    }


def detect_repeated_activities(df: pd.DataFrame) -> pd.DataFrame:
    """Identify repeated procedures and self-loops (rework deviations).

    Returns:
        DataFrame: [Activity, Total Repetitions, Patients Affected, Direct Self-Loops]
    """
    if df is None or df.empty or "case_id" not in df.columns or "activity" not in df.columns:
        return pd.DataFrame(columns=["activity", "total_repetitions", "cases_affected", "self_loops"])

    sorted_df = df.copy()
    if "timestamp" in sorted_df.columns:
        sorted_df = sorted_df.sort_values(by=["case_id", "timestamp"]).reset_index(drop=True)
    else:
        sorted_df = sorted_df.sort_values(by=["case_id"]).reset_index(drop=True)

    rework_stats: Dict[str, Dict[str, Any]] = {}

    for case_id, group in sorted_df.groupby("case_id", sort=False):
        acts = group["activity"].tolist()
        act_counts = pd.Series(acts).value_counts()

        for act, count in act_counts.items():
            if count > 1:
                # Activity occurs more than once in this patient's journey
                extra = count - 1
                if act not in rework_stats:
                    rework_stats[act] = {"extra_occurrences": 0, "cases": set(), "self_loops": 0}
                rework_stats[act]["extra_occurrences"] += extra
                rework_stats[act]["cases"].add(case_id)

        # Check direct self-loops (consecutive identical activity)
        for i in range(len(acts) - 1):
            if acts[i] == acts[i + 1]:
                act = acts[i]
                if act not in rework_stats:
                    rework_stats[act] = {"extra_occurrences": 0, "cases": set(), "self_loops": 0}
                rework_stats[act]["self_loops"] += 1

    if not rework_stats:
        return pd.DataFrame(columns=["activity", "total_repetitions", "cases_affected", "self_loops"])

    rework_list = []
    for act, data in rework_stats.items():
        rework_list.append({
            "activity": act,
            "total_repetitions": data["extra_occurrences"],
            "cases_affected": len(data["cases"]),
            "self_loops": data["self_loops"],
        })

    rework_df = pd.DataFrame(rework_list).sort_values(by="total_repetitions", ascending=False).reset_index(drop=True)
    return rework_df
