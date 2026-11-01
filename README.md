# CareFlow — Clinical Pathway Process Mining Dashboard

[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B.svg)](https://streamlit.io/)
[![PM4Py](https://img.shields.io/badge/PM4Py-2.7+-green.svg)](https://pm4py.fit.fraunhofer.de/)
[![Tests](https://img.shields.io/badge/pytest-69%20passed-brightgreen.svg)](https://pytest.org/)

**CareFlow** is an interactive healthcare data analytics and process-mining platform designed to analyze patient journey event logs, discover clinical care pathways, detect workflow bottlenecks, and measure stage-to-stage waiting times across hospital departments.

---

## 1. Project Overview

Clinical pathways in emergency departments, inpatient wards, and intensive care units often suffer from hidden delays, non-standard workflow deviations, and resource bottlenecks. CareFlow provides hospital operations and clinical teams with:
- Automated Directly-Follows Graph (DFG) process discovery using PM4Py.
- Dynamic transition waiting time and bottleneck analytics.
- Real-time data quality validation and non-destructive record exclusion tracking.
- Interactive multi-criteria cohort filtering by patient identifier and clinical activity.
- Complete data exploration and filtered CSV export capabilities.

---

## 2. Key Features

- **📊 Overview Dashboard**:
  - Four dynamically calculated KPI metric cards: *Total Patient Journeys*, *Total Events*, *Unique Activities*, and *Average Journey Duration*.
  - Activity frequency distribution with interactive horizontal bar charts and frequency tables.
  - Quick-look hospital event preview table with active selection counters.

- **🗺️ Patient Journey & Process Discovery**:
  - Automated Directly-Follows Graph (DFG) process map discovery powered by PM4Py and rendered via Graphviz.
  - Interactive frequency threshold sliders to filter out rare transition noise and highlight predominant pathways.
  - Common clinical pathway sequences (variants) breakdown with patient counts, steps, and percentage shares.

- **⏱️ Bottleneck Analytics & Waiting Times**:
  - Algorithmic calculation of stage-to-stage elapsed waiting times per patient journey.
  - Primary bottleneck highlight card identifying the highest-delay clinical transition.
  - Four bottleneck KPI cards: *Worst Bottleneck Transition*, *Worst Avg Waiting Time*, *Patients Affected*, and *Overall Avg Step Waiting Time*.
  - Interactive waiting time distribution bar charts (hours/days scaling).
  - Detailed transitions table with CSV export.
  - Process deviations and rework loop detection (identifying repeated procedures and self-loops).

- **🔍 Data Explorer**:
  - Filtered event log viewer with instant CSV export.
  - Automated column schema and type audit table (null counts, data types, unique values).
  - Dedicated Excluded Records audit tab displaying exact reason(s) why invalid records were quarantined.

- **🛡️ Enterprise Data Quality & Validation**:
  - Flexible canonical column mapping (supports aliases such as `case_id`, `patient_id`, `case:concept:name`, `activity`, `event_name`, `timestamp`, `datetime`, etc.).
  - ISO 8601 & RFC 3339 timezone-aware UTC datetime parsing.
  - Non-destructive data cleaning: valid rows are kept, defective rows are tracked in `excluded_df` with explicit exclusion reasons, and valid duplicate events are preserved.

---

## 3. Technology Stack

- **Core Language**: Python 3.11
- **User Interface**: Streamlit (>= 1.35.0)
- **Data Analysis**: Pandas (>= 2.0.0)
- **Visualizations**: Plotly (>= 5.20.0), Altair (>= 5.0.0), Graphviz
- **Process Mining**: PM4Py (>= 2.7.0)
- **Testing & Verification**: Pytest (>= 8.0.0) with `streamlit.testing.v1.AppTest`

---

## 4. Input CSV Schema & Requirements

CareFlow accepts standard CSV event logs. The loader automatically identifies and normalizes column headers using flexible alias matching:

| Canonical Field | Expected Data Type | Supported Aliases | Required? | Description |
|:---|:---|:---|:---:|:---|
| `case_id` | String / Numeric | `case_id`, `patient_id`, `caseid`, `casenumber`, `case_no`, `caseno`, `case:concept:name` | **Yes** | Unique patient or journey identifier. |
| `activity` | String | `activity`, `activity_name`, `event_name`, `event`, `task`, `procedure`, `action`, `concept:name` | **Yes** | Clinical procedure or triage stage name. |
| `timestamp` | Datetime / ISO 8601 | `timestamp`, `datetime`, `date_time`, `time`, `event_time`, `eventtime`, `date`, `time:timestamp` | **Yes** | Exact date and time when the event occurred. |
| `resource` | String | `resource`, `org:resource`, `staff`, `user`, `role` | *Optional* | Staff member or department executing the step. |
| `status` | String | `status`, `lifecycle:transition`, `state`, `event_status` | *Optional* | Completion status (e.g., `completed`). |

### Example Valid CSV Format

```csv
case_id,activity,timestamp,resource,status
PATIENT-101,ER Triage,2024-06-01T08:00:00Z,Nurse Adams,completed
PATIENT-101,Blood Test,2024-06-01T08:30:00Z,Lab Tech Clark,completed
PATIENT-101,Chest X-Ray,2024-06-01T09:30:00Z,Radiologist Lee,completed
PATIENT-101,Consultation,2024-06-01T11:00:00Z,Dr. Evans,completed
PATIENT-101,Discharge,2024-06-01T12:30:00Z,Nurse Adams,completed
```

---

## 5. Installation Instructions

### Prerequisites
- Python 3.11 installed.
- Git (optional, for repository management).
- Virtual environment tool (`venv`).

### Setup Steps

1. **Clone or navigate to the project directory**:
   ```bash
   cd careflow
   ```

2. **Create and activate a virtual environment**:
   - **Windows (PowerShell)**:
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **Linux / macOS**:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

---

## 6. How to Run the Dashboard

To launch the Streamlit application:

```bash
python -m streamlit run app.py
```

Once launched, open your web browser to the displayed URL (typically `http://localhost:8501`).

- **Default Dataset**: If `data/hospital_events.csv` is present in the repository, it loads automatically on initial startup.
- **Custom CSV Upload**: Use the file uploader located in the left sidebar to upload any clinical event log CSV.
- **Synthetic Demo Data**: If no file is provided or the default file is missing, click **Load Synthetic Demo Dataset** in the sidebar.

---

## 7. How to Execute Tests

CareFlow features a comprehensive 69-test automated test suite across unit, integration, data integrity, and end-to-end scenarios.

### Run All Tests
```bash
python -m pytest -v
```

### Run Specific Test Modules
- **Data Loader & Validation**:
  ```bash
  python -m pytest tests/test_data_loader.py -v
  ```
- **PM4Py Process Mining**:
  ```bash
  python -m pytest tests/test_process_mining.py -v
  ```
- **Bottleneck Analysis**:
  ```bash
  python -m pytest tests/test_bottleneck_analysis.py -v
  ```
- **UI Components & Visualizations**:
  ```bash
  python -m pytest tests/test_components.py -v
  ```
- **Data Integrity & Immutability**:
  ```bash
  python -m pytest tests/test_data_integrity.py -v
  ```
- **Streamlit App Integration**:
  ```bash
  python -m pytest tests/test_app_integration.py -v
  ```
- **End-to-End Pipeline**:
  ```bash
  python -m pytest tests/test_end_to_end_pipeline.py -v
  ```

---

## 8. Test Data & Fixtures

Pre-configured synthetic fixtures are available under `tests/fixtures/` for testing edge cases:

- `test_valid.csv`: Standard multi-patient clinical log with completed pathways.
- `test_synthetic_multicase.csv`: 4-patient clinical dataset with repeated procedures (`Blood Test`) and varying journey lengths.
- `test_missing_cols.csv`: CSV missing canonical process mining headers.
- `test_missing_values.csv`: CSV containing missing `case_id`, missing `activity`, and unparseable timestamps.
- `test_invalid_ts.csv`: Malformed timestamp records.
- `test_duplicates.csv`: Repeated event rows to verify duplicate detection.
- `test_alternative_headers.csv`: Headers named `PatientID`, `EventName`, `DateTime`, `Role`, `State`.
- `test_empty.csv`: 0-byte file to test empty upload error handling.

---

## 9. Known Limitations & Architectural Notes

1. **PM4Py Optional Dependency**:
   - If PM4Py is not installed, Directly-Follows Graph discovery displays a graceful setup notice, while variant pathway frequency extraction continues to operate independently using pandas sequence aggregation.
2. **Graphviz Rendering**:
   - Complex process models with hundreds of concurrent activities can become dense. Use the **Transition Frequency Filter** slider in the sidebar to prune low-frequency transitions and focus on dominant clinical routes.
3. **Single-Event Journeys**:
   - A patient case with only one event has an elapsed duration of 0.0 seconds and generates zero stage-to-stage transitions. CareFlow gracefully handles these single-event cases without mathematical zero-division errors.
