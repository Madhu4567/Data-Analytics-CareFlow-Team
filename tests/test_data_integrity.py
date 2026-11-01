"""Data Integrity Tests for CareFlow Event Logs.

Verifies:
1. Patient IDs and activity names are preserved accurately without corruption.
2. Timestamps are parsed consistently and events are strictly chronologically sorted per patient.
3. Data cleaning does not silently remove valid records.
4. Calculations match manually verifiable ground truth.
5. Source CSV files are never modified by the loader or analytics.
6. Synthetic demonstration data is clearly identified.
"""

import hashlib
import io
from pathlib import Path
import pytest
import pandas as pd

from src.data_loader import (
    load_event_log,
    calculate_metrics,
    filter_event_log,
    get_synthetic_demo_data,
)
from src.bottleneck_analysis import (
    extract_transitions_with_durations,
    compute_bottleneck_metrics,
)


def test_patient_ids_and_activities_preserved():
    """Verify that case_id and activity text, whitespace, and case sensitivity are preserved."""
    csv_data = """case_id,activity,timestamp
 Patient-Alpha-001 , ER Triage Assessment ,2024-01-01 10:00:00
 Patient-Alpha-001 , Blood Culture & Analysis ,2024-01-01 11:00:00
 Patient-Beta-002  , CT Scan - Abdomen        ,2024-01-01 12:00:00
"""
    success, err, valid_df, excluded_df, stats = load_event_log(io.StringIO(csv_data))
    assert success is True
    assert set(valid_df["case_id"].unique()) == {"Patient-Alpha-001", "Patient-Beta-002"}
    assert set(valid_df["activity"].unique()) == {
        "ER Triage Assessment",
        "Blood Culture & Analysis",
        "CT Scan - Abdomen",
    }


def test_chronological_sorting_within_patient_journeys():
    """Verify events submitted out-of-order are strictly sorted chronologically."""
    # Patient 1 arrives with events out of order: 12:00, 10:00, 14:00
    csv_out_of_order = """case_id,activity,timestamp
P1,Discharge,2024-01-01 14:00:00
P1,Registration,2024-01-01 10:00:00
P1,Triage,2024-01-01 12:00:00
P2,Registration,2024-01-01 11:00:00
"""
    success, err, valid_df, excluded_df, stats = load_event_log(io.StringIO(csv_out_of_order))
    assert success is True
    p1_events = valid_df[valid_df["case_id"] == "P1"]
    assert list(p1_events["activity"]) == ["Registration", "Triage", "Discharge"]
    assert p1_events["timestamp"].is_monotonic_increasing


def test_cleaning_does_not_silently_drop_valid_records():
    """Verify sum of valid_rows and excluded_rows exactly equals total_rows."""
    csv_data = """case_id,activity,timestamp
P1,Registration,2024-01-01 10:00:00
,Unknown Activity,2024-01-01 11:00:00
P2,,2024-01-01 12:00:00
P3,Triage,bad-timestamp
P4,Discharge,2024-01-01 13:00:00
"""
    success, err, valid_df, excluded_df, stats = load_event_log(io.StringIO(csv_data))
    assert success is True
    assert len(valid_df) + len(excluded_df) == stats["total_rows"]
    assert stats["valid_rows"] == 2
    assert stats["excluded_rows"] == 3


def test_source_file_is_not_modified():
    """Verify reading a CSV file does not modify its content, byte size, or hash."""
    hospital_csv = Path("data/hospital_events.csv")
    if not hospital_csv.exists():
        pytest.skip("data/hospital_events.csv not present")

    original_bytes = hospital_csv.read_bytes()
    original_hash = hashlib.sha256(original_bytes).hexdigest()

    # Load and process data
    success, err, valid_df, excluded_df, stats = load_event_log(hospital_csv)
    assert success is True

    # Re-verify file has not changed
    current_bytes = hospital_csv.read_bytes()
    current_hash = hashlib.sha256(current_bytes).hexdigest()
    assert original_hash == current_hash
    assert len(original_bytes) == len(current_bytes)


def test_displayed_kpis_match_manual_calculations():
    """Verify calculated metrics match exact mathematical ground truth."""
    # 2 patients, 4 events, 3 unique activities
    # P1: 10:00 to 12:00 = 2 hours (7200s)
    # P2: 08:00 to 14:00 = 6 hours (21600s)
    # Avg duration = (7200 + 21600) / 2 = 14400s = 4.0 hrs
    df = pd.DataFrame({
        "case_id": ["P1", "P1", "P2", "P2"],
        "activity": ["Admission", "Discharge", "Admission", "Lab"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00:00",
            "2024-01-01 12:00:00",
            "2024-01-01 08:00:00",
            "2024-01-01 14:00:00",
        ], utc=True),
    })

    metrics = calculate_metrics(df)
    assert metrics["total_patient_journeys"] == 2
    assert metrics["total_events"] == 4
    assert metrics["unique_activities"] == 3
    assert metrics["avg_journey_duration"] == "4.0 hrs"
    assert metrics["avg_journey_duration_seconds"] == 14400.0


def test_synthetic_demo_data_clearly_identified():
    """Verify that synthetic demonstration data follows explicit naming conventions."""
    demo_df = get_synthetic_demo_data()
    assert not demo_df.empty
    # All case IDs in synthetic demo data have SYN- prefix
    assert all(cid.startswith("SYN-") for cid in demo_df["case_id"])
    assert "activity" in demo_df.columns
    assert "timestamp" in demo_df.columns


def test_transitions_do_not_cross_case_boundaries():
    """Verify transitions NEVER connect the last event of Case A with the first event of Case B."""
    # Case 1: Triage -> Discharge
    # Case 2: ER Admission -> Surgery
    df = pd.DataFrame({
        "case_id": ["P1", "P1", "P2", "P2"],
        "activity": ["Triage", "Discharge", "ER Admission", "Surgery"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00:00",
            "2024-01-01 11:00:00",
            "2024-01-01 11:30:00",
            "2024-01-01 12:30:00",
        ], utc=True),
    })
    transitions = extract_transitions_with_durations(df)
    assert len(transitions) == 2
    trans_list = transitions["transition"].tolist()
    assert "Triage ➜ Discharge" in trans_list
    assert "ER Admission ➜ Surgery" in trans_list
    # Ensure NO spurious transition crossing patient boundaries exists!
    assert "Discharge ➜ ER Admission" not in trans_list


def test_dataframe_immutability_preservation():
    """Verify analysis functions never mutate the input DataFrame in-place."""
    original_df = pd.DataFrame({
        "case_id": ["C1", "C1", "C2"],
        "activity": ["ActA", "ActB", "ActA"],
        "timestamp": pd.to_datetime(["2024-01-01 10:00", "2024-01-01 11:00", "2024-01-01 10:30"], utc=True),
    })
    before_copy = original_df.copy(deep=True)

    # 1. extract_transitions_with_durations
    _ = extract_transitions_with_durations(original_df)
    pd.testing.assert_frame_equal(original_df, before_copy)

    # 2. compute_bottleneck_metrics
    _ = compute_bottleneck_metrics(original_df)
    pd.testing.assert_frame_equal(original_df, before_copy)

    # 3. filter_event_log
    _ = filter_event_log(original_df, patient_ids=["C1"])
    pd.testing.assert_frame_equal(original_df, before_copy)


def test_synthetic_multicase_fixture_integrity():
    """Verify test_synthetic_multicase.csv fixture loads with multiple cases and repeated activities."""
    fixture_path = Path("tests/fixtures/test_synthetic_multicase.csv")
    assert fixture_path.exists()
    success, err, valid_df, excluded_df, stats = load_event_log(fixture_path)
    assert success is True
    assert stats["valid_rows"] == 17
    assert stats["excluded_rows"] == 0
    assert valid_df["case_id"].nunique() == 4
    assert valid_df["activity"].nunique() >= 6

    # Verify repeated activity detected
    rework = compute_bottleneck_metrics(valid_df)["repeated_activities_df"]
    assert not rework.empty
    assert "Blood Test" in rework["activity"].values

