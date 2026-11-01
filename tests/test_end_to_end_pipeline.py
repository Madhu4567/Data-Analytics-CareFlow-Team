"""End-to-End Pipeline & Integration Tests for CareFlow.

Tests complete module-to-module flow:
CSV Ingestion -> Validation -> PM4Py Process Mining -> Bottleneck Analytics -> KPI Presentation
Edge cases:
- Single-event journeys (zero consecutive transitions).
- Single-patient datasets.
- Dataset switching and filter refresh.
"""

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
from src.process_mining import (
    discover_directly_follows_graph,
    generate_dfg_dot_string,
    get_common_patient_pathways,
)
from src.bottleneck_analysis import (
    compute_bottleneck_metrics,
    extract_transitions_with_durations,
)


def test_end_to_end_synthetic_pipeline():
    """Verify complete end-to-end pipeline with synthetic clinical event log."""
    # 1. Ingest demo CSV
    demo_df = get_synthetic_demo_data()
    csv_buf = io.StringIO(demo_df.to_csv(index=False))

    # 2. Validation & Cleaning
    success, err, valid_df, excluded_df, stats = load_event_log(csv_buf)
    assert success is True
    assert err is None
    assert len(valid_df) == len(demo_df)

    # 3. Process Overview Metrics
    metrics = calculate_metrics(valid_df)
    assert metrics["total_patient_journeys"] == 5  # SYN-P001 to SYN-P005
    assert metrics["total_events"] == len(demo_df)
    assert metrics["unique_activities"] >= 7

    # 4. Process Mining (DFG & Pathways)
    pm_success, pm_err, dfg_results = discover_directly_follows_graph(valid_df)
    assert pm_success is True
    assert "dfg" in dfg_results
    assert dfg_results["num_cases"] == 5

    dot_code = generate_dfg_dot_string(
        dfg=dfg_results["dfg"],
        start_activities=dfg_results["start_activities"],
        end_activities=dfg_results["end_activities"],
    )
    assert "digraph ProcessMap" in dot_code

    pathway_success, _, pathways_df = get_common_patient_pathways(valid_df)
    assert pathway_success is True
    assert not pathways_df.empty

    # 5. Bottleneck Analysis & Waiting Times
    bottleneck_summary = compute_bottleneck_metrics(valid_df, min_occurrence_threshold=1)
    assert bottleneck_summary["total_transitions"] > 0
    assert bottleneck_summary["top_bottleneck"] is not None
    assert "transition" in bottleneck_summary["top_bottleneck"]
    assert "avg_duration_str" in bottleneck_summary["top_bottleneck"]


def test_end_to_end_hospital_dataset_pipeline():
    """Verify full end-to-end pipeline on real hospital dataset."""
    hospital_csv = Path("data/hospital_events.csv")
    if not hospital_csv.exists():
        pytest.skip("data/hospital_events.csv not found")

    # 1. Load
    success, err, valid_df, excluded_df, stats = load_event_log(hospital_csv)
    assert success is True
    assert stats["valid_rows"] == 15190
    assert stats["excluded_rows"] == 24

    # 2. Metrics
    metrics = calculate_metrics(valid_df)
    assert metrics["total_patient_journeys"] == 1049
    assert metrics["total_events"] == 15190
    assert metrics["unique_activities"] == 16

    # 3. PM4Py DFG
    pm_success, pm_err, dfg_results = discover_directly_follows_graph(valid_df)
    assert pm_success is True
    assert dfg_results["num_cases"] == 1049

    # 4. Bottleneck Analytics
    bottleneck_summary = compute_bottleneck_metrics(valid_df, min_occurrence_threshold=2)
    assert bottleneck_summary["total_transitions"] == 14141
    top_b = bottleneck_summary["top_bottleneck"]
    assert top_b is not None
    assert "Release A ➜ Return ER" in top_b["transition"]
    assert top_b["cases_affected"] == 276


def test_single_event_patient_journeys_graceful_handling():
    """Verify that patients with single events (0 transitions) do not crash any module."""
    single_event_csv = """case_id,activity,timestamp
P001,Registration,2024-01-01 10:00:00
P002,Registration,2024-01-01 11:00:00
"""
    success, err, valid_df, excluded_df, stats = load_event_log(io.StringIO(single_event_csv))
    assert success is True

    # Overview metrics
    metrics = calculate_metrics(valid_df)
    assert metrics["total_patient_journeys"] == 2
    assert metrics["total_events"] == 2
    assert metrics["avg_journey_duration"] == "0.0 hrs"

    # Process mining DFG should have 0 transitions
    pm_success, pm_err, dfg_results = discover_directly_follows_graph(valid_df)
    assert pm_success is True
    assert len(dfg_results["dfg"]) == 0

    # Bottleneck metrics should return 0 transitions gracefully
    bottlenecks = compute_bottleneck_metrics(valid_df)
    assert bottlenecks["total_transitions"] == 0
    assert bottlenecks["top_bottleneck"] is None
    assert bottlenecks["transitions_df"].empty


def test_one_patient_dataset_pipeline():
    """Verify one-patient dataset flows through all analytics without error."""
    one_patient_csv = """case_id,activity,timestamp
P001,Admission,2024-01-01 09:00:00
P001,Assessment,2024-01-01 10:00:00
P001,Discharge,2024-01-01 12:00:00
"""
    success, err, valid_df, excluded_df, stats = load_event_log(io.StringIO(one_patient_csv))
    assert success is True

    metrics = calculate_metrics(valid_df)
    assert metrics["total_patient_journeys"] == 1
    assert metrics["total_events"] == 3
    assert metrics["avg_journey_duration"] == "3.0 hrs"

    bottlenecks = compute_bottleneck_metrics(valid_df, min_occurrence_threshold=1)
    assert bottlenecks["total_transitions"] == 2
    assert bottlenecks["top_bottleneck"]["transition"] == "Assessment ➜ Discharge"
    assert bottlenecks["top_bottleneck"]["avg_duration_seconds"] == 7200.0


def test_dataset_switch_resets_and_refreshes_results():
    """Verify that switching datasets yields distinct, un-polluted metrics."""
    dataset_a = pd.DataFrame({
        "case_id": ["A1", "A1"],
        "activity": ["Start_A", "End_A"],
        "timestamp": pd.to_datetime(["2024-01-01 10:00:00", "2024-01-01 11:00:00"], utc=True),
    })
    dataset_b = pd.DataFrame({
        "case_id": ["B1", "B2"],
        "activity": ["Start_B", "Start_B"],
        "timestamp": pd.to_datetime(["2024-02-01 10:00:00", "2024-02-01 11:00:00"], utc=True),
    })

    metrics_a = calculate_metrics(dataset_a)
    metrics_b = calculate_metrics(dataset_b)

    assert metrics_a["total_patient_journeys"] == 1
    assert metrics_b["total_patient_journeys"] == 2
    assert metrics_a["unique_activities"] == 2
    assert metrics_b["unique_activities"] == 1


def test_multicase_fixture_end_to_end():
    """Verify end-to-end flow with test_synthetic_multicase.csv fixture."""
    fixture_path = Path("tests/fixtures/test_synthetic_multicase.csv")
    assert fixture_path.exists()

    success, err, valid_df, excluded_df, stats = load_event_log(fixture_path)
    assert success is True
    assert stats["valid_rows"] == 17

    metrics = calculate_metrics(valid_df)
    assert metrics["total_patient_journeys"] == 4
    assert metrics["total_events"] == 17

    pm_success, _, dfg_res = discover_directly_follows_graph(valid_df)
    assert pm_success is True
    assert dfg_res["total_transitions"] > 0

    bottleneck_res = compute_bottleneck_metrics(valid_df, min_occurrence_threshold=1)
    assert bottleneck_res["total_transitions"] == 13
    assert bottleneck_res["top_bottleneck"] is not None


def test_all_core_dependencies_and_modules_importable():
    """Verify all required CareFlow modules and dependencies resolve without error."""
    import streamlit
    import pandas
    import altair
    import plotly
    import pm4py
    import pytest

    import src.data_loader
    import src.process_mining
    import src.bottleneck_analysis
    import src.components
    import app

    assert callable(src.data_loader.load_event_log)
    assert callable(src.process_mining.discover_directly_follows_graph)
    assert callable(src.bottleneck_analysis.compute_bottleneck_metrics)
    assert callable(src.components.render_kpi_cards)
    assert callable(app.main)

