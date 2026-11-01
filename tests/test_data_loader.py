"""Unit tests for CareFlow Data Loader and Validation.

Tests all required edge cases:
1. Valid CSV upload.
2. CSV missing required columns.
3. Empty or malformed CSV.
4. Invalid timestamps.
5. Patient and activity filters.
6. Correct calculation of all displayed metrics.
7. Real hospital_events dataset loading.
"""

import io
from pathlib import Path
import pytest
import pandas as pd

from src.data_loader import (
    load_event_log,
    calculate_metrics,
    get_activity_frequencies,
    filter_event_log,
    resolve_column_mapping,
    get_synthetic_demo_data,
)


def test_valid_csv_upload():
    """Test 1: Valid CSV upload parses correctly and returns canonical columns."""
    csv_data = """case_id,activity,timestamp,resource,status
P101,Registration,2024-01-01 10:00:00,Nurse A,completed
P101,Triage,2024-01-01 10:30:00,Nurse B,completed
P102,Registration,2024-01-01 11:00:00,Nurse A,completed
"""
    success, err, valid_df, excluded_df, stats = load_event_log(io.StringIO(csv_data))
    assert success is True
    assert err is None
    assert valid_df is not None
    assert len(valid_df) == 3
    assert stats["valid_rows"] == 3
    assert stats["excluded_rows"] == 0
    assert list(valid_df["case_id"]) == ["P101", "P101", "P102"]
    assert "activity" in valid_df.columns
    assert "timestamp" in valid_df.columns
    assert "resource" in valid_df.columns
    assert "status" in valid_df.columns


def test_csv_missing_required_columns():
    """Test 2: CSV missing required columns raises clear, descriptive error."""
    # Missing 'timestamp'
    csv_missing_ts = """case_id,activity,department
P101,Registration,ER
P102,Triage,ER
"""
    success, err, valid_df, excluded_df, stats = load_event_log(io.StringIO(csv_missing_ts))
    assert success is False
    assert valid_df is None
    assert "Missing required process mining column(s)" in err
    assert "'timestamp'" in err

    # Completely wrong columns
    csv_random = """patient_name,city,diagnosis
Alice,New York,Flu
Bob,Boston,Cold
"""
    success2, err2, valid_df2, excluded_df2, stats2 = load_event_log(io.StringIO(csv_random))
    assert success2 is False
    assert "Missing required process mining column(s)" in err2
    assert "'case_id'" in err2
    assert "'activity'" in err2
    assert "'timestamp'" in err2


def test_empty_or_malformed_csv():
    """Test 3: Empty or malformed CSV handles gracefully without crashing."""
    # Empty string
    success, err, valid_df, excluded_df, stats = load_event_log(io.StringIO(""))
    assert success is False
    assert "empty" in err.lower()

    # Headers only, no rows
    csv_headers_only = "case_id,activity,timestamp\n"
    success2, err2, valid_df2, excluded_df2, stats2 = load_event_log(io.StringIO(csv_headers_only))
    assert success2 is False
    assert "no data rows" in err2.lower()

    # Malformed lines with mismatching commas
    csv_malformed = """case_id,activity,timestamp
P101,Registration,2024-01-01 10:00:00
P102,Triage,2024-01-01 10:30:00,extra,unexpected,columns
"""
    success3, err3, valid_df3, excluded_df3, stats3 = load_event_log(io.StringIO(csv_malformed))
    assert success3 is False
    assert "syntax error" in err3.lower() or "error reading" in err3.lower()


def test_invalid_timestamps_and_missing_values():
    """Test 4: Invalid timestamps and missing values are safely excluded and reported."""
    csv_data = """case_id,activity,timestamp
P101,Registration,2024-01-01 10:00:00
P101,Triage,invalid-timestamp-string
P102,,2024-01-01 11:00:00
,Blood Test,2024-01-01 11:30:00
P103,Discharge,2024-01-01 12:00:00
"""
    success, err, valid_df, excluded_df, stats = load_event_log(io.StringIO(csv_data))
    assert success is True
    assert stats["total_rows"] == 5
    assert stats["valid_rows"] == 2  # P101 Reg, P103 Discharge
    assert stats["excluded_rows"] == 3
    assert stats["missing_case_id"] == 1
    assert stats["missing_activity"] == 1
    assert stats["invalid_timestamp"] == 1

    # Check that excluded_df has reasons
    assert "_exclusion_reason" in excluded_df.columns
    reasons = excluded_df["_exclusion_reason"].tolist()
    assert any("timestamp" in r for r in reasons)
    assert any("activity" in r for r in reasons)
    assert any("case_id" in r for r in reasons)


def test_patient_and_activity_filters():
    """Test 5: Patient and activity filters work accurately."""
    demo_df = get_synthetic_demo_data()

    # Filter by specific patient
    filtered_patients = filter_event_log(demo_df, patient_ids=["SYN-P001", "SYN-P002"])
    assert set(filtered_patients["case_id"].unique()) == {"SYN-P001", "SYN-P002"}
    assert len(filtered_patients) == 11

    # Filter by specific activity
    filtered_act = filter_event_log(demo_df, activities=["ER Registration"])
    assert len(filtered_act) == 5
    assert set(filtered_act["activity"].unique()) == {"ER Registration"}

    # Combined filter
    filtered_both = filter_event_log(demo_df, patient_ids=["SYN-P001"], activities=["ER Registration", "Chest X-Ray"])
    assert len(filtered_both) == 2


def test_metrics_calculation():
    """Test 6: Correct calculation of all displayed metrics."""
    demo_df = get_synthetic_demo_data()
    metrics = calculate_metrics(demo_df)

    assert metrics["total_patient_journeys"] == 5
    assert metrics["total_events"] == 25
    assert metrics["unique_activities"] == 9

    # Activity frequencies
    freq_df = get_activity_frequencies(demo_df)
    assert len(freq_df) == 9
    assert "activity" in freq_df.columns
    assert "count" in freq_df.columns
    assert "percentage" in freq_df.columns
    assert freq_df.iloc[0]["activity"] == "ER Registration"
    assert freq_df.iloc[0]["count"] == 5
    assert freq_df["percentage"].sum() == pytest.approx(100.0, abs=0.1)

    # Empty metrics
    empty_metrics = calculate_metrics(pd.DataFrame())
    assert empty_metrics["total_patient_journeys"] == 0
    assert empty_metrics["total_events"] == 0
    assert empty_metrics["unique_activities"] == 0
    assert empty_metrics["avg_journey_duration"] == "0.0 hrs"


def test_journey_duration_calculation():
    """Test 7: Verify journey duration calculation against manually calculated results."""
    # Patient A: 10:00 to 12:00 = 2 hours (7200s)
    # Patient B: 08:00 to 16:00 = 8 hours (28800s)
    # Patient C: single event at 09:00 = 0 hours (0s)
    # Average = (7200 + 28800 + 0) / 3 = 12000s = 3.33 hours -> "3.3 hrs"
    manual_df = pd.DataFrame({
        "case_id": ["Patient-A", "Patient-A", "Patient-B", "Patient-B", "Patient-C"],
        "activity": ["Admission", "Discharge", "Admission", "Discharge", "Triage"],
        "timestamp": pd.to_datetime([
            "2024-01-01 10:00:00",
            "2024-01-01 12:00:00",
            "2024-01-01 08:00:00",
            "2024-01-01 16:00:00",
            "2024-01-01 09:00:00",
        ], utc=True),
    })
    metrics = calculate_metrics(manual_df)
    assert metrics["total_patient_journeys"] == 3
    assert metrics["total_events"] == 5
    assert metrics["unique_activities"] == 3
    assert metrics["avg_journey_duration_seconds"] == pytest.approx(12000.0)
    assert metrics["avg_journey_duration"] == "3.3 hrs"


def test_hospital_events_csv_dataset():
    """Test 8: Verify data/hospital_events.csv loads, validates, and calculates metrics."""
    hospital_csv_path = Path("data/hospital_events.csv")
    assert hospital_csv_path.exists(), "data/hospital_events.csv should exist"

    success, err, valid_df, excluded_df, stats = load_event_log(hospital_csv_path)
    assert success is True
    assert err is None
    assert stats["total_rows"] == 15214
    assert stats["excluded_rows"] == 24
    assert stats["valid_rows"] == 15190
    assert stats["missing_case_id"] == 24
    assert stats["invalid_timestamp"] == 0
    assert "duplicate_rows" in stats

    metrics = calculate_metrics(valid_df)
    assert metrics["total_events"] == 15190
    assert metrics["total_patient_journeys"] == 1049  # 1050 minus null case
    assert metrics["unique_activities"] == 16
    assert "days" in metrics["avg_journey_duration"]
    assert metrics["avg_journey_duration_seconds"] > 86400  # Multi-day average for sepsis patients


def test_duplicate_records_handling():
    """Test 9: Verify duplicate row tracking and non-destructive valid handling."""
    csv_data = """case_id,activity,timestamp
P101,Registration,2024-01-01 10:00:00
P101,Registration,2024-01-01 10:00:00
P101,Triage,2024-01-01 10:30:00
"""
    success, err, valid_df, excluded_df, stats = load_event_log(io.StringIO(csv_data))
    assert success is True
    assert stats["total_rows"] == 3
    assert stats["duplicate_rows"] == 1
    assert stats["valid_rows"] == 3
    assert len(valid_df) == 3


def test_csv_missing_case_id_column():
    """Test 10: CSV specifically missing case_id column fails with informative error."""
    csv_data = """activity,timestamp\nTriage,2024-01-01 10:00:00\nDischarge,2024-01-01 11:00:00\n"""
    success, err, valid_df, excluded_df, stats = load_event_log(io.StringIO(csv_data))
    assert success is False
    assert valid_df is None
    assert "'case_id'" in err


def test_csv_missing_activity_column():
    """Test 11: CSV specifically missing activity column fails with informative error."""
    csv_data = """case_id,timestamp\nP101,2024-01-01 10:00:00\nP102,2024-01-01 11:00:00\n"""
    success, err, valid_df, excluded_df, stats = load_event_log(io.StringIO(csv_data))
    assert success is False
    assert valid_df is None
    assert "'activity'" in err


def test_csv_missing_timestamp_column():
    """Test 12: CSV specifically missing timestamp column fails with informative error."""
    csv_data = """case_id,activity\nP101,Triage\nP102,Discharge\n"""
    success, err, valid_df, excluded_df, stats = load_event_log(io.StringIO(csv_data))
    assert success is False
    assert valid_df is None
    assert "'timestamp'" in err


def test_alternative_column_aliases():
    """Test 13: Flexible column header aliases map accurately to canonical columns."""
    # Test fixture with non-standard names: PatientID, EventName, DateTime
    fixture_path = Path("tests/fixtures/test_alternative_headers.csv")
    assert fixture_path.exists()
    success, err, valid_df, excluded_df, stats = load_event_log(fixture_path)
    assert success is True
    assert valid_df is not None
    assert "case_id" in valid_df.columns
    assert "activity" in valid_df.columns
    assert "timestamp" in valid_df.columns
    assert len(valid_df) == 4
    assert valid_df.iloc[0]["case_id"] == "CASE-901"
    assert valid_df.iloc[0]["activity"] == "Triage"

    # Test direct alias resolution with clinical names: caseno, procedure, eventtime
    cols = ["caseno", "procedure", "eventtime"]
    mapping, missing = resolve_column_mapping(cols)
    assert missing == []
    assert mapping["case_id"] == "caseno"
    assert mapping["activity"] == "procedure"
    assert mapping["timestamp"] == "eventtime"


def test_timestamp_data_type_integrity():
    """Test 14: Valid records have timezone-aware UTC datetime timestamps."""
    csv_data = """case_id,activity,timestamp
P1,Admission,2024-01-01T08:00:00+00:00
P1,Discharge,2024-01-01 12:00:00
"""
    success, err, valid_df, excluded_df, stats = load_event_log(io.StringIO(csv_data))
    assert success is True
    assert pd.api.types.is_datetime64_any_dtype(valid_df["timestamp"])
    assert valid_df["timestamp"].dt.tz is not None


def test_rejected_records_detailed_reasons():
    """Test 15: Excluded records track exact defect reasons."""
    fixture_path = Path("tests/fixtures/test_missing_values.csv")
    assert fixture_path.exists()
    success, err, valid_df, excluded_df, stats = load_event_log(fixture_path)
    assert success is True
    assert stats["total_rows"] == 5
    assert stats["valid_rows"] == 2
    assert stats["excluded_rows"] == 3
    assert stats["missing_case_id"] == 1
    assert stats["missing_activity"] == 1
    assert stats["invalid_timestamp"] == 1

    reasons = excluded_df["_exclusion_reason"].tolist()
    assert any("Missing case_id" in r for r in reasons)
    assert any("Missing activity" in r for r in reasons)
    assert any("Invalid or unparseable timestamp" in r for r in reasons)


