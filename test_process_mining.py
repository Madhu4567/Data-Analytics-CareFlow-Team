"""Unit tests for CareFlow Process Mining Module (Member 2 integration).

Tests:
1. Event log formatting for PM4Py.
2. Handling missing columns or empty DataFrames.
3. Directly-Follows Graph (DFG) discovery.
4. DOT graph string generation.
5. Patient pathway variant extraction and frequency calculation.
6. DFG discovery on hospital_events dataset.
"""

from pathlib import Path
import pytest
import pandas as pd

from src.data_loader import get_synthetic_demo_data, load_event_log
from src.process_mining import (
    is_pm4py_available,
    format_event_log_for_pm4py,
    discover_directly_follows_graph,
    generate_dfg_dot_string,
    get_common_patient_pathways,
)


def test_format_event_log_valid():
    """Verify formatting valid event log for PM4Py."""
    demo_df = get_synthetic_demo_data()
    success, err, formatted = format_event_log_for_pm4py(demo_df)
    assert success is True
    assert err is None
    assert formatted is not None
    assert len(formatted) == len(demo_df)
    assert "case_id" in formatted.columns
    assert "activity" in formatted.columns
    assert "timestamp" in formatted.columns


def test_format_event_log_missing_columns():
    """Verify error when required columns are missing."""
    invalid_df = pd.DataFrame({"patient": [1, 2], "event": ["A", "B"]})
    success, err, formatted = format_event_log_for_pm4py(invalid_df)
    assert success is False
    assert formatted is None
    assert "Missing required columns" in err


def test_format_event_log_empty():
    """Verify handling of empty DataFrame."""
    empty_df = pd.DataFrame()
    success, err, formatted = format_event_log_for_pm4py(empty_df)
    assert success is False
    assert formatted is None
    assert "empty" in err.lower()


def test_discover_dfg_synthetic_data():
    """Verify DFG discovery on synthetic demo data."""
    demo_df = get_synthetic_demo_data()
    success, err, results = discover_directly_follows_graph(demo_df)

    if is_pm4py_available():
        assert success is True
        assert err is None
        assert results is not None
        assert "dfg" in results
        assert "start_activities" in results
        assert "end_activities" in results
        assert results["num_cases"] == 5
        assert results["total_transitions"] > 0
        # Check start activity
        assert "ER Registration" in results["start_activities"]
    else:
        # If pm4py not available, reports dependency
        assert success is False
        assert "PM4Py is not installed" in err


def test_generate_dfg_dot_string():
    """Verify DOT string generation for Graphviz visualization."""
    dfg = {("A", "B"): 10, ("B", "C"): 8}
    starts = {"A": 10}
    ends = {"C": 8}
    dot_str = generate_dfg_dot_string(dfg, starts, ends)
    assert "digraph ProcessMap" in dot_str
    assert '__start__ -> "A"' in dot_str
    assert '"C" -> __end__' in dot_str
    assert '"A" -> "B"' in dot_str
    assert '"B" -> "C"' in dot_str


def test_get_common_patient_pathways():
    """Verify patient pathway variant extraction."""
    demo_df = get_synthetic_demo_data()
    success, err, pathways_df = get_common_patient_pathways(demo_df, top_n=5)
    assert success is True
    assert err is None
    assert pathways_df is not None
    assert len(pathways_df) > 0
    assert "Clinical Pathway Sequence" in pathways_df.columns
    assert "Patient Count" in pathways_df.columns
    assert "Share (%)" in pathways_df.columns


def test_hospital_events_process_discovery():
    """Verify DFG discovery on the real hospital_events dataset."""
    csv_path = Path("data/hospital_events.csv")
    assert csv_path.exists()
    _, _, valid_df, _, _ = load_event_log(csv_path)

    success, err, results = discover_directly_follows_graph(valid_df)
    if is_pm4py_available():
        assert success is True
        assert results["num_cases"] == 1049
        assert results["total_transitions"] == 14141
        assert len(results["activities"]) == 16
        assert "ER Registration" in results["start_activities"]

        dot_str = generate_dfg_dot_string(
            results["dfg"],
            results["start_activities"],
            results["end_activities"],
            min_transition_count=50,
        )
        assert len(dot_str) > 100
        assert "digraph ProcessMap" in dot_str
