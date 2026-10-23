"""Unit tests for CareFlow Bottleneck Analysis (Member 3 interface).

Tests:
1. Extracting transitions and waiting times with known timestamps.
2. Bottleneck identification and KPI calculations.
3. Repeated activities and self-loop detection.
4. Handling empty or single-event datasets safely.
5. Testing bottleneck metrics on hospital_events.csv dataset.
"""

from pathlib import Path
import pytest
import pandas as pd

from src.data_loader import get_synthetic_demo_data, load_event_log
from src.bottleneck_analysis import (
    extract_transitions_with_durations,
    compute_bottleneck_metrics,
    detect_repeated_activities,
    format_duration,
)


def test_extract_transitions_known_timestamps():
    """Verify exact transition duration calculation on known timestamps."""
    # Patient 1: A at 10:00 -> B at 10:30 (1800s / 30m) -> C at 12:00 (5400s / 90m)
    # Patient 2: A at 08:00 -> B at 09:00 (3600s / 60m)
    test_df = pd.DataFrame({
        "case_id": ["P1", "P1", "P1", "P2", "P2"],
        "activity": ["A", "B", "C", "A", "B"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00:00",
            "2024-01-01 10:30:00",
            "2024-01-01 12:00:00",
            "2024-01-01 08:00:00",
            "2024-01-01 09:00:00",
        ], utc=True),
    })

    transitions = extract_transitions_with_durations(test_df)
    assert len(transitions) == 3
    assert set(transitions["transition"].unique()) == {"A ➜ B", "B ➜ C"}

    # A -> B has 2 occurrences: 1800s and 3600s (avg = 2700s = 45 mins)
    ab_trans = transitions[transitions["transition"] == "A ➜ B"]
    assert len(ab_trans) == 2
    assert ab_trans["duration_seconds"].mean() == pytest.approx(2700.0)

    # B -> C has 1 occurrence: 5400s = 90 mins
    bc_trans = transitions[transitions["transition"] == "B ➜ C"]
    assert len(bc_trans) == 1
    assert bc_trans["duration_seconds"].iloc[0] == pytest.approx(5400.0)


def test_compute_bottleneck_metrics():
    """Verify top bottleneck identification and KPI calculations."""
    test_df = pd.DataFrame({
        "case_id": ["P1", "P1", "P1", "P2", "P2"],
        "activity": ["A", "B", "C", "A", "B"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00:00",
            "2024-01-01 10:30:00",
            "2024-01-01 12:00:00",
            "2024-01-01 08:00:00",
            "2024-01-01 09:00:00",
        ], utc=True),
    })

    summary = compute_bottleneck_metrics(test_df, min_occurrence_threshold=1)
    assert summary["total_transitions"] == 3
    # B -> C is the top bottleneck with 5400s (90 mins = 1.5 hrs)
    top_b = summary["top_bottleneck"]
    assert top_b is not None
    assert top_b["transition"] == "B ➜ C"
    assert top_b["avg_duration_seconds"] == pytest.approx(5400.0)
    assert top_b["occurrence_count"] == 1
    assert top_b["cases_affected"] == 1
    assert "1.5 hrs" in top_b["avg_duration_str"] or "90" in top_b["avg_duration_str"]


def test_repeated_activities_and_self_loops():
    """Verify detection of repeated activities and consecutive self-loops."""
    # Patient with Blood Test repeated twice, including a direct self-loop
    test_df = pd.DataFrame({
        "case_id": ["P1", "P1", "P1", "P1"],
        "activity": ["Triage", "Blood Test", "Blood Test", "Discharge"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00:00",
            "2024-01-01 10:15:00",
            "2024-01-01 10:30:00",
            "2024-01-01 11:00:00",
        ], utc=True),
    })

    rework = detect_repeated_activities(test_df)
    assert len(rework) == 1
    assert rework.iloc[0]["activity"] == "Blood Test"
    assert rework.iloc[0]["total_repetitions"] == 1
    assert rework.iloc[0]["cases_affected"] == 1
    assert rework.iloc[0]["self_loops"] == 1


def test_empty_and_single_event_datasets():
    """Verify graceful handling of empty or single-event datasets."""
    # Empty DataFrame
    empty_summary = compute_bottleneck_metrics(pd.DataFrame())
    assert empty_summary["total_transitions"] == 0
    assert empty_summary["top_bottleneck"] is None

    # Single event (no consecutive transitions possible)
    single_df = pd.DataFrame({
        "case_id": ["P1"],
        "activity": ["Triage"],
        "timestamp": pd.to_datetime(["2024-01-01 10:00:00"], utc=True),
    })
    single_summary = compute_bottleneck_metrics(single_df)
    assert single_summary["total_transitions"] == 0
    assert single_summary["top_bottleneck"] is None


def test_hospital_events_bottleneck_analytics():
    """Verify bottleneck analytics on real hospital dataset."""
    csv_path = Path("data/hospital_events.csv")
    assert csv_path.exists()
    _, _, valid_df, _, _ = load_event_log(csv_path)

    summary = compute_bottleneck_metrics(valid_df, min_occurrence_threshold=2)
    assert summary["total_transitions"] == 14141
    assert summary["top_bottleneck"] is not None
    assert summary["top_bottleneck"]["occurrence_count"] >= 2
    assert summary["overall_avg_duration_seconds"] > 0

    trans_df = summary["transitions_df"]
    assert len(trans_df) > 0
    assert "transition" in trans_df.columns
    assert "avg_duration_seconds" in trans_df.columns
    assert "cases_affected" in trans_df.columns

    rework_df = summary["repeated_activities_df"]
    assert len(rework_df) > 0
    assert "activity" in rework_df.columns
