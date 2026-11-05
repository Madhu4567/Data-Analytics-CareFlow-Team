"""Unit tests for CareFlow UI Components (src/components.py).

Tests:
1. Custom style injection.
2. Header rendering with different dataset source badges.
3. Healthcare KPI cards rendering and comparison formatting.
4. Data quality exclusion notices.
5. Activity frequency charts (Plotly & Altair fallback).
6. Coming soon placeholder cards.
7. DFG process discovery summary metrics.
8. Bottleneck KPI cards and primary bottleneck alert highlight banner.
9. Bottleneck waiting time horizontal bar chart.
"""

from unittest.mock import patch
import pandas as pd
import pytest

from src.components import (
    inject_custom_styles,
    render_header,
    render_kpi_cards,
    render_exclusion_notice,
    render_activity_frequency_chart,
    render_coming_soon,
    render_dfg_metrics,
    render_bottleneck_kpis,
    render_bottleneck_highlight_card,
    render_bottleneck_chart,
    render_patient_sequence_chain,
)


@pytest.fixture
def sample_metrics():
    return {
        "total_patient_journeys": 100,
        "total_events": 1500,
        "unique_activities": 12,
        "avg_journey_duration": "4.5 hrs",
        "avg_journey_duration_seconds": 16200.0,
    }


@pytest.fixture
def sample_bottleneck_summary():
    transitions_data = pd.DataFrame([
        {
            "transition": "Triage ➜ Blood Test",
            "source_activity": "Triage",
            "target_activity": "Blood Test",
            "occurrence_count": 45,
            "cases_affected": 40,
            "avg_duration_seconds": 3600.0,
            "avg_duration_str": "1.0 hrs",
            "median_duration_seconds": 3300.0,
            "median_duration_str": "55.0 mins",
            "min_duration_seconds": 600.0,
            "max_duration_seconds": 7200.0,
            "total_duration_seconds": 162000.0,
        },
        {
            "transition": "Blood Test ➜ Consultation",
            "source_activity": "Blood Test",
            "target_activity": "Consultation",
            "occurrence_count": 42,
            "cases_affected": 38,
            "avg_duration_seconds": 7200.0,
            "avg_duration_str": "2.0 hrs",
            "median_duration_seconds": 6900.0,
            "median_duration_str": "1.9 hrs",
            "min_duration_seconds": 1200.0,
            "max_duration_seconds": 14400.0,
            "total_duration_seconds": 302400.0,
        },
    ])
    return {
        "transitions_df": transitions_data,
        "total_transitions": 87,
        "overall_avg_duration_seconds": 5400.0,
        "overall_avg_duration_str": "1.5 hrs",
        "top_bottleneck": {
            "transition": "Blood Test ➜ Consultation",
            "source_activity": "Blood Test",
            "target_activity": "Consultation",
            "avg_duration_seconds": 7200.0,
            "avg_duration_str": "2.0 hrs",
            "median_duration_str": "1.9 hrs",
            "occurrence_count": 42,
            "cases_affected": 38,
        },
        "repeated_activities_df": pd.DataFrame(),
    }


def test_inject_custom_styles():
    """Verify CSS style injection calls st.markdown safely."""
    with patch("streamlit.markdown") as mock_markdown:
        inject_custom_styles()
        mock_markdown.assert_called_once()
        css_text = mock_markdown.call_args[0][0]
        assert ".main-header" in css_text
        assert ".kpi-card" in css_text


def test_render_header_badges():
    """Verify header rendering for synthetic, uploaded, and default sources."""
    with patch("streamlit.markdown") as mock_markdown:
        # Synthetic badge
        render_header("test_file.csv", source_type="synthetic")
        calls = [c[0][0] for c in mock_markdown.call_args_list]
        assert any("badge-synthetic" in c for c in calls)

        # Uploaded badge
        mock_markdown.reset_mock()
        render_header("my_upload.csv", source_type="uploaded")
        calls = [c[0][0] for c in mock_markdown.call_args_list]
        assert any("badge-uploaded" in c and "my_upload.csv" in c for c in calls)

        # Default badge
        mock_markdown.reset_mock()
        render_header("hospital_events.csv", source_type="default")
        calls = [c[0][0] for c in mock_markdown.call_args_list]
        assert any("badge-default" in c and "hospital_events.csv" in c for c in calls)


def test_render_kpi_cards(sample_metrics):
    """Verify 4 KPI cards render values correctly with and without filter baseline."""
    with patch("streamlit.markdown") as mock_markdown:
        # Standard unfiltered rendering
        render_kpi_cards(sample_metrics)
        calls = " ".join([c[0][0] for c in mock_markdown.call_args_list])
        assert "100" in calls
        assert "1,500" in calls
        assert "12" in calls
        assert "4.5 hrs" in calls

        # Filtered comparison rendering
        mock_markdown.reset_mock()
        unfiltered_metrics = {
            "total_patient_journeys": 500,
            "total_events": 5000,
            "unique_activities": 16,
            "avg_journey_duration": "6.0 hrs",
        }
        render_kpi_cards(sample_metrics, total_unfiltered=unfiltered_metrics)
        calls_filtered = " ".join([c[0][0] for c in mock_markdown.call_args_list])
        assert "Filtered from 500 total" in calls_filtered
        assert "Filtered from 5,000 total" in calls_filtered


def test_render_exclusion_notice():
    """Verify exclusion notice renders on dirty data and stays silent on clean data."""
    with patch("streamlit.warning") as mock_warning:
        # Clean data (0 exclusions)
        clean_stats = {"total_rows": 100, "valid_rows": 100, "excluded_rows": 0}
        render_exclusion_notice(clean_stats)
        mock_warning.assert_not_called()

        # None stats
        render_exclusion_notice(None)
        mock_warning.assert_not_called()

        # Defective data (25 exclusions)
        dirty_stats = {
            "total_rows": 100,
            "valid_rows": 75,
            "excluded_rows": 25,
            "missing_case_id": 10,
            "missing_activity": 5,
            "invalid_timestamp": 10,
        }
        render_exclusion_notice(dirty_stats)
        mock_warning.assert_called_once()
        warning_msg = mock_warning.call_args[0][0]
        assert "25 invalid record(s) excluded" in warning_msg
        assert "10 missing patient/case ID" in warning_msg
        assert "5 missing activity name" in warning_msg
        assert "10 invalid timestamp" in warning_msg


def test_render_activity_frequency_chart():
    """Verify activity chart rendering with populated and empty DataFrames."""
    freq_df = pd.DataFrame({
        "activity": ["Triage", "Blood Test", "Consultation"],
        "count": [100, 80, 75],
        "percentage": [39.2, 31.4, 29.4],
    })

    with patch("streamlit.plotly_chart") as mock_plotly, patch("streamlit.altair_chart") as mock_altair:
        render_activity_frequency_chart(freq_df)
        assert mock_plotly.called or mock_altair.called

    with patch("streamlit.info") as mock_info:
        render_activity_frequency_chart(pd.DataFrame())
        mock_info.assert_called_once()
        assert "No activity data available" in mock_info.call_args[0][0]


def test_render_coming_soon():
    """Verify coming soon card outputs specified milestone text."""
    with patch("streamlit.markdown") as mock_markdown:
        render_coming_soon("Future Module", "Days 20-22", "Advanced predictive ML analytics.")
        content = mock_markdown.call_args[0][0]
        assert "Future Module" in content
        assert "Days 20-22" in content
        assert "Advanced predictive ML analytics." in content


def test_render_dfg_metrics():
    """Verify DFG summary metrics display counts."""
    dfg_results = {
        "activities": ["A", "B", "C"],
        "total_transitions": 150,
        "start_activities": {"A": 50},
        "end_activities": {"C": 48},
    }
    with patch("streamlit.metric") as mock_metric:
        render_dfg_metrics(dfg_results)
        assert mock_metric.call_count == 4


def test_render_bottleneck_kpis_and_banner(sample_bottleneck_summary):
    """Verify bottleneck KPI cards and alert highlight banner."""
    with patch("streamlit.markdown") as mock_markdown:
        render_bottleneck_kpis(sample_bottleneck_summary)
        calls = " ".join([c[0][0] for c in mock_markdown.call_args_list])
        assert "Blood Test ➜ Consultation" in calls
        assert "2.0 hrs" in calls
        assert "38" in calls
        assert "1.5 hrs" in calls

    with patch("streamlit.markdown") as mock_markdown:
        render_bottleneck_highlight_card(sample_bottleneck_summary["top_bottleneck"])
        banner_html = mock_markdown.call_args[0][0]
        assert "Primary Clinical Bottleneck Identified" in banner_html
        assert "Blood Test ➜ Consultation" in banner_html
        assert "2.0 hrs" in banner_html
        assert "38" in banner_html


def test_render_bottleneck_chart(sample_bottleneck_summary):
    """Verify bottleneck bar chart rendering."""
    with patch("streamlit.plotly_chart") as mock_plotly, patch("streamlit.altair_chart") as mock_altair:
        render_bottleneck_chart(sample_bottleneck_summary["transitions_df"])
        assert mock_plotly.called or mock_altair.called

    with patch("streamlit.info") as mock_info:
        render_bottleneck_chart(pd.DataFrame())
        mock_info.assert_called_once()


def test_render_patient_sequence_chain():
    """Verify patient sequence flow chain renders step badges and arrow separators."""
    with patch("streamlit.markdown") as mock_markdown:
        render_patient_sequence_chain(["ER Registration", "Triage Assessment", "Blood Draw", "Discharge"])
        mock_markdown.assert_called_once()
        html = mock_markdown.call_args[0][0]
        assert "Clinical Sequence Flow (4 Steps)" in html
        assert "ER Registration" in html
        assert "Triage Assessment" in html
        assert "Blood Draw" in html
        assert "Discharge" in html
        assert "➜" in html

    # Empty list test
    with patch("streamlit.markdown") as mock_markdown_empty:
        render_patient_sequence_chain([])
        mock_markdown_empty.assert_not_called()
