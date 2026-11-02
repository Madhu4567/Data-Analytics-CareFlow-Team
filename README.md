# CareFlow — Clinical Pathway Process Mining Dashboard

[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.35+-FF4B4B.svg)](https://streamlit.io/)
[![PM4Py](https://img.shields.io/badge/PM4Py-2.7+-green.svg)](https://pm4py.fit.fraunhofer.de/)
[![Tests](https://img.shields.io/badge/pytest-69%20passed-brightgreen.svg)](https://pytest.org/)

**CareFlow** is an enterprise-grade clinical process intelligence and healthcare analytics SaaS platform designed to ingest hospital event logs, discover patient treatment pathways, detect stage-to-stage workflow bottlenecks, and measure clinical transit delays across hospital departments.

---

## 1. Project Overview

Clinical pathways in emergency departments, inpatient wards, and intensive care units often suffer from hidden delays, non-standard workflow deviations, and resource bottlenecks. CareFlow provides hospital operations and clinical teams with:
- **Automated Directly-Follows Graph (DFG)** process discovery powered by PM4Py.
- **Dynamic Transition Waiting Time & Bottleneck Analytics** with average and median duration tracking.
- **Clinical Workflow Sankey Diagram** showing true multi-stage patient transition flows.
- **Activity Time-of-Day vs. Day-of-Week Heatmap** revealing operational surges.
- **Individual Patient Journey Visualizer** featuring a chronological vertical timeline with admission and discharge indicators.
- **Real-time Data Quality Validation & Non-destructive Exclusion Tracking** for auditing quarantined records.
- **Multi-criteria Cohort Filtering** by patient identifier and clinical activity.
- **Data Exploration & CSV Export** across all filtered records and bottleneck summaries.

---

## 2. Key Dashboard Sections

### 1. 📊 Overview Dashboard
- **Executive Header**: Real-time operational telemetry pill and dataset provenance badge.
- **Four Dynamic KPI Cards**: *Total Patient Journeys*, *Total Events*, *Unique Activities*, and *Average Journey Duration*.
- **Activity Frequency & Proportions**:
  - Horizontal bar chart with ranking, event count, and teal-to-navy healthcare gradient.
  - Proportional donut chart displaying clinical activity market share.
  - Formatted breakdown table with percentage shares.
- **Pathway Duration & Operational Patterns**:
  - Patient journey duration distribution histogram (hours/days scaling).
  - 7x24 Clinical Event Heatmap mapping event volume across weekdays and UTC hours.
- **Data Ingestion Health Summary**: Active cohort count, total events, mean procedures per patient, and data hygiene percentage.
- **Hospital Event Data Preview**: Quick-look preview table.

### 2. 🗺️ Patient Journey & Process Discovery
- **👤 Individual Patient Trajectory Explorer**:
  - Searchable Patient Case ID selector.
  - Summary KPI cards: Case ID, Total Care Steps, Total Journey Duration, Admission vs. Discharge Stage.
  - **Interactive Chronological Vertical Timeline**:
    - **First Activity (Admission)**: Prominent teal badge (`#14B8A6`) labeled `ENTRY / ADMISSION`.
    - **Intermediate Activities**: Sequential stage dots displaying step number, exact timestamp, and time elapsed from prior step (`+X hrs/mins from previous step`).
    - **Final Activity (Discharge)**: Distinct deep navy badge (`#142B4A`) labeled `EXIT / DISCHARGE`.
  - Chronological event details table.
- **🗺️ Cohort Process Discovery & Process Map**:
  - Automated Directly-Follows Graph (DFG) process map discovery powered by PM4Py and rendered via Graphviz.
  - Interactive frequency threshold slider (`min_count`) and maximum transitions slider (`max_edges`).
  - **Clinical Workflow Sankey Diagram**: Visualizes multi-stage patient transitions where connection widths strictly correspond to real event transition counts.
  - Common Clinical Pathway Sequences (Clinical Variants) breakdown with patient counts, steps, and percentage shares.

### 3. ⏱️ Bottleneck Analytics & Waiting Times
- **Algorithmic Waiting Time Calculation**: Calculates elapsed seconds between sequential activity timestamps per patient case.
- **Primary Bottleneck Highlight Alert Card**: Identifies the #1 delay transition with average wait, median wait, occurrence count, and impacted patient cohort size.
- **Four Bottleneck KPI Cards**: *Worst Bottleneck Transition*, *Worst Avg Waiting Time*, *Patients Affected*, and *Overall Avg Step Waiting Time*.
- **Interactive Waiting Time Bar Chart**: Highlights top delay transitions with amber/red severity markers.
- **Multi-Tab Deep Dive**:
  - **Transition Statistics Table**: Full transition metrics with CSV export.
  - **Process Deviations & Rework Loops**: Analysis of repeated procedures and self-loops within individual patient journeys.
  - **Clinical Delay Insights & Guidelines**: Operational definitions explaining average vs. median waiting times and clinical mitigation strategies.

### 4. 🔍 Clinical Data Explorer
- **Instant Search**: Search records by Patient Case ID or Activity Name.
- **Multi-Tab Exploration**:
  - **Filtered Records**: Searchable data table with instant CSV export.
  - **Column Schema & Types**: Data type, non-null count, null count, and unique value diagnostics.
  - **Excluded Records Audit Trail**: Dedicated quarantine view detailing reasons for exclusions (`Missing case_id`, `Missing activity`, `Invalid timestamp`).
  - **Data Hygiene Scorecard**: Data health scorecard displaying total ingested rows, valid events, hygiene rate %, and breakdown of defect categories.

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

---

## 5. PM4Py Installation & Windows MAX_PATH Handling

### Background
On Windows operating systems where Win32 Long Path support (`LongPathsEnabled`) is disabled, installing PM4Py into Microsoft Store Python user directories (`AppData\Local\Packages\...`) can trigger `[Errno 2] No such file or directory` because internal PM4Py relative module paths exceed the Windows 260-character `MAX_PATH` limit (e.g., `pm4py\algo\discovery\powl\inductive\variants\dynamic_clustering_frequency\dynamic_clustering_frequency_partial_order_cut.py`).

### Clean Resolution
CareFlow resolves this automatically:
1. PM4Py is installed into the project's local virtual environment (`.venv/Lib/site-packages`), which has a short path of ~45 characters, ensuring full module path lengths remain well under 210 characters.
2. In `src/__init__.py`, the application automatically adds the local `.venv/Lib/site-packages` to `sys.path` if present.
3. If installing globally on Windows, enable Long Paths via PowerShell (run as Administrator):
   ```powershell
   New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" `
     -Name "LongPathsEnabled" -Value 1 -PropertyType DWORD -Force
   ```

---

## 6. How to Run the Dashboard

To launch the Streamlit application:

```bash
python -m streamlit run app.py
```

Once launched, navigate to `http://localhost:8501`.

- **Default Dataset**: `data/hospital_events.csv` loads automatically on startup if present.
- **Custom CSV Upload**: Upload any hospital event log CSV in the left sidebar.
- **Synthetic Demo Data**: Click **Load Synthetic Demo Dataset** in the sidebar if no CSV is available.

---

## 7. How to Execute Tests

CareFlow includes a comprehensive 69-test automated test suite:

```bash
python -m pytest -v
```

All 69 tests pass with 100% success rate across data loading, PM4Py process discovery, waiting time calculation, component rendering, data integrity, and end-to-end integration.
