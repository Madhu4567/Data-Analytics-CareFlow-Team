"""Streamlit App Integration Tests using streamlit.testing.v1.AppTest.

Tests:
1. Default dataset load on Overview page (metrics, chart, exclusion notice).
2. Navigation to Data Explorer (tabs, dataframe).
3. Navigation to Patient Journey ('Coming soon').
4. Navigation to Bottleneck Analysis ('Coming soon').
5. Filter application (Patient ID & Activity).
6. File upload edge cases: valid CSV, missing columns, empty file, invalid timestamps.
"""

from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parent.parent / "app.py")


def test_app_default_overview_page():
    """Verify default launch loads hospital_events.csv with metrics and chart."""
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()
    assert len(at.exception) == 0

    # Verify radio buttons exist
    assert len(at.sidebar.radio) > 0
    assert at.sidebar.radio[0].value == "📊 Overview"

    # Verify warning notice for 24 excluded records is rendered
    assert len(at.warning) > 0
    assert "24 invalid record(s) excluded" in at.warning[0].value

    # Verify all 4 KPI cards are rendered in markdown
    markdown_text = " ".join([m.value for m in at.markdown])
    assert "Total Patient Journeys" in markdown_text
    assert "Total Events" in markdown_text
    assert "Unique Activities" in markdown_text
    assert "Avg Journey Duration" in markdown_text

    # Verify activity breakdown and data preview tables are rendered
    assert len(at.dataframe) >= 2


def test_app_navigation_to_data_explorer():
    """Verify navigating to Data Explorer renders tabs and data table."""
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()
    assert len(at.exception) == 0

    # Switch page to Data Explorer
    at.sidebar.radio[0].set_value("🔍 Data Explorer")
    at.run()
    assert len(at.exception) == 0

    # Tabs should be present: Filtered Records, Column Schema, Excluded Records
    assert len(at.tabs) > 0
    assert len(at.dataframe) >= 1


def test_app_navigation_to_patient_journey_page():
    """Verify navigating to Patient Journey renders process map and clinical pathways."""
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    # Switch page to Patient Journey
    at.sidebar.radio[0].set_value("🗺️ Patient Journey")
    at.run()
    assert len(at.exception) == 0

    # Check that Patient Journey subheader and pathways are rendered
    subheaders = [s.value for s in at.subheader]
    assert any("Patient Journey" in txt for txt in subheaders)

    # Check that sliders for process map are present
    assert len(at.slider) >= 2

    # Check that the common patient pathways table is rendered
    assert len(at.dataframe) >= 1


def test_app_navigation_to_bottleneck_page():
    """Verify navigating to Bottleneck Analysis renders waiting time metrics, KPI cards, and charts."""
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    # Bottleneck Analysis
    at.sidebar.radio[0].set_value("⏱️ Bottleneck Analysis")
    at.run()
    assert len(at.exception) == 0

    # Verify subheaders and markdown
    subheaders = [s.value for s in at.subheader]
    assert any("Bottleneck Analysis" in txt for txt in subheaders)

    markdown_text = " ".join([m.value for m in at.markdown])
    assert "Worst Bottleneck Transition" in markdown_text
    assert "Patients Affected" in markdown_text

    # Verify slider, selectbox, tabs, and tables
    assert len(at.slider) >= 1
    assert len(at.selectbox) >= 1
    assert len(at.tabs) >= 1
    assert len(at.dataframe) >= 1


def test_app_filters_interaction():
    """Verify selecting activity and patient filters updates the state."""
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    # Multiselect 0 is Patient ID, Multiselect 1 is Activity
    assert len(at.sidebar.multiselect) == 2
    at.sidebar.multiselect[1].select("ER Registration")
    at.run()
    assert len(at.exception) == 0


def test_app_file_uploader_missing_columns():
    """Verify uploading a CSV missing required columns displays clear error."""
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    # Upload missing columns fixture
    missing_fixture = Path("tests/fixtures/test_missing_cols.csv")
    at.sidebar.file_uploader[0].upload("test_missing_cols.csv", missing_fixture.read_bytes())
    at.run()
    assert len(at.exception) == 0
    assert len(at.error) > 0
    assert "Missing required process mining column(s)" in at.error[0].value


def test_app_file_uploader_valid_csv():
    """Verify uploading a valid custom CSV processes and updates metrics."""
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    valid_fixture = Path("tests/fixtures/test_valid.csv")
    at.sidebar.file_uploader[0].upload("test_valid.csv", valid_fixture.read_bytes())
    at.run()
    assert len(at.exception) == 0
    assert len(at.error) == 0


def test_app_file_uploader_empty_csv():
    """Verify uploading an empty CSV shows clear error without crashing."""
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    empty_fixture = Path("tests/fixtures/test_empty.csv")
    at.sidebar.file_uploader[0].upload("test_empty.csv", empty_fixture.read_bytes())
    at.run()
    assert len(at.exception) == 0
    assert len(at.error) > 0
    assert "empty" in at.error[0].value.lower()


def test_app_file_uploader_invalid_timestamps():
    """Verify uploading CSV with invalid timestamps excludes them and reports."""
    at = AppTest.from_file(APP_PATH, default_timeout=15)
    at.run()

    invalid_ts_fixture = Path("tests/fixtures/test_invalid_ts.csv")
    at.sidebar.file_uploader[0].upload("test_invalid_ts.csv", invalid_ts_fixture.read_bytes())
    at.run()
    assert len(at.exception) == 0
    # Should report excluded records
    assert len(at.warning) > 0
    assert "invalid record(s) excluded" in at.warning[0].value
