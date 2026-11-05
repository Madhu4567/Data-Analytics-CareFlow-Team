# CareFlow — Clinical Pathway Process Mining Dashboard

[![Python 3.11](https://img.shields.io/badge/python-3.11-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.62+-FF4B4B.svg)](https://streamlit.io/)
[![PM4Py](https://img.shields.io/badge/PM4Py-2.7+-green.svg)](https://pm4py.fit.fraunhofer.de/)
[![Tests](https://img.shields.io/badge/pytest-70%20passed-brightgreen.svg)](https://pytest.org/)
[![Code Style](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

**CareFlow** is an enterprise-grade clinical process intelligence and healthcare analytics SaaS platform designed to ingest hospital event logs, discover patient care pathways, detect stage-to-stage workflow bottlenecks, and measure clinical transit delays across hospital departments.

---

## 1. Project Introduction

Modern hospital departments—from emergency triage to inpatient wards and intensive care units—handle thousands of complex patient journeys daily. Operating rooms, diagnostic imaging suites, and laboratory services frequently experience non-linear clinical flows, hidden transit delays, and resource constraints that are difficult to diagnose from static spreadsheets or isolated departmental reports.

CareFlow bridges the gap between clinical operations and computational process science by transforming raw hospital event logs into interactive process models, waiting time distributions, and individualized patient care trajectories.

---

## 2. Problem Statement

Healthcare administrators and clinical department heads face significant operational challenges:
1. **Hidden Workflow Deviations**: Patients do not follow uniform pathways; clinical exceptions, rework cycles, and repeated procedures often go undetected.
2. **Unmeasured Waiting Times**: Static electronic health record (EHR) reports measure total length of stay (LOS) but fail to identify which specific departmental handoffs cause the longest transit delays.
3. **Data Quality Defects**: Hospital event logs commonly contain missing identifiers, corrupted timestamps, or duplicate entries that distort operational key performance indicators (KPIs) if dropped blindly or included uncritically.
4. **Complex Tooling Barriers**: Existing process mining tools often require steep learning curves, expensive enterprise licenses, or complex command-line configurations that clinical decision-makers cannot readily adopt.

---

## 3. Project Objectives

- **Automated Process Discovery**: Generate directly-follows graphs (DFG) and multi-stage Sankey diagrams directly from event logs using PM4Py.
- **Accurate Waiting Time & Bottleneck Detection**: Calculate exact stage-to-stage waiting times, distinguish transit delays from procedure durations, and rank systemic clinical bottlenecks.
- **Individual Patient Trajectory Exploration**: Provide clinicians with searchable, chronological vertical timelines highlighting admission, intermediate care stages, and discharge events.
- **Non-Destructive Data Hygiene**: Implement transparent data validation, filtering, and quarantine audit trails that never silently discard valid repeated clinical events.
- **Modern Healthcare Analytics Experience**: Deliver a responsive, high-contrast, professional SaaS dashboard built on a Modern Deep Navy & Soft Mint theme.

---

## 4. Main Features

### 1. 📊 Executive Overview Dashboard
- **Executive Header & Provenance Tracking**: Live operational status, dataset provenance badges (Default / Uploaded / Synthetic), and record counters.
- **Four Core Healthcare KPI Cards**:
  - **Total Patient Journeys**: Distinct count of unique patient cases (`case_id`).
  - **Total Clinical Events**: Total valid recorded procedure steps.
  - **Unique Clinical Activities**: Number of distinct clinical procedures performed.
  - **Average Journey Duration**: Mean elapsed duration from patient admission to discharge.
- **Activity Frequency & Proportion Analysis**:
  - Horizontal bar ranking chart with event counts and responsive hover details.
  - Interactive donut chart showing percentage share of clinical procedures.
  - Sortable clinical activity breakdown data table.
- **Pathway Duration & Operational Patterns**:
  - Patient pathway duration distribution histogram with dynamic hours/days binning.
  - 7x24 Clinical Event Heatmap mapping event frequency across weekdays and UTC hours.
- **Data Ingestion Health Summary**: Patient cohort size, event counts, mean procedures per patient, and data hygiene percentage.
- **Hospital Event Data Preview**: Fast scrollable preview of active cohort records.

### 2. 🗺️ Patient Journey & Process Discovery
- **👤 Individual Patient Trajectory Explorer**:
  - Searchable Patient Case ID selector.
  - Patient Summary KPI cards: Case ID, Total Care Steps, Total Journey Duration, Admission vs. Discharge Stage.
  - **Chronological Vertical Timeline**:
    - **Entry / Admission**: Prominent mint badge (`#64FFDA`) labeled `ENTRY / ADMISSION`.
    - **Intermediate Stages**: Sequential stage badges with exact timestamp and elapsed waiting time from previous procedure (`+X hrs/mins from previous step`).
    - **Exit / Discharge**: Distinct crisp white badge (`#F8FAFC`) labeled `EXIT / DISCHARGE`.
  - Chronological procedure details table.
- **🗺️ Cohort Process Discovery & Process Map**:
  - Automated Directly-Follows Graph (DFG) process map discovery powered by PM4Py and rendered via Graphviz.
  - Interactive transition frequency filter slider (`min_count`) to filter rare transition noise.
  - Maximum transitions slider (`max_edges`) to tune process map density.
  - **Clinical Workflow Sankey Diagram**: Visualizes multi-stage patient transitions where link widths strictly correspond to real event frequencies.
  - **Common Patient Pathways (Clinical Variants)**: Ranked table of complete end-to-end clinical sequences from admission to discharge.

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
- **Instant Keyword Search**: Search records by Patient Case ID or Activity Name.
- **Multi-Tab Exploration**:
  - **Filtered Records**: Searchable data table with instant CSV export.
  - **Column Schema & Types**: Data type, non-null count, null count, and unique value diagnostics.
  - **Excluded Records Audit Trail**: Dedicated quarantine view detailing reasons for exclusions (`Missing case_id`, `Missing activity`, `Invalid timestamp`).
  - **Data Hygiene Scorecard**: Data health scorecard displaying total ingested rows, valid events, hygiene rate %, and breakdown of defect categories.

---

## 5. Technology Stack

| Layer | Technologies |
|:---|:---|
| **Programming Language** | Python 3.11 |
| **Web Application Framework** | Streamlit (>= 1.35.0, tested on 1.62.0) |
| **Data Manipulation & Analytics** | Pandas (>= 2.0.0, tested on 3.0.5) |
| **Process Mining Engine** | PM4Py (>= 2.7.0, tested on 2.7.23.11) |
| **Data Visualizations** | Plotly Express & Graph Objects (>= 5.20.0), Altair (>= 5.0.0), Graphviz |
| **Test Automation** | Pytest (>= 8.0.0) with `streamlit.testing.v1.AppTest` |

---

## 6. Repository Structure

```
careflow/
├── .streamlit/
│   └── config.toml             # Streamlit base dark theme & brand colors
├── data/
│   ├── hospital_events.csv     # Primary hospital event log dataset (15,214 records)
│   └── hospital_events.csv.csv # Fallback copy of dataset
├── src/
│   ├── __init__.py             # Package init & Windows MAX_PATH venv injection
│   ├── data_loader.py          # CSV ingestion, header aliasing, cleaning, KPI calculation
│   ├── process_mining.py       # PM4Py DFG discovery, Graphviz DOT generator, variant analysis
│   ├── bottleneck_analysis.py  # Waiting time metrics, transition statistics, rework loops
│   └── components.py           # Custom CSS, KPI cards, vertical timeline, charts, modals
├── tests/
│   ├── fixtures/
│   │   ├── test_valid.csv              # Valid standard event log fixture
│   │   ├── test_alternative_headers.csv# Event log with alternative column aliases
│   │   ├── test_duplicates.csv         # Event log with duplicate records
│   │   ├── test_empty.csv              # Empty CSV fixture
│   │   ├── test_invalid_ts.csv         # Event log with unparseable timestamps
│   │   ├── test_missing_cols.csv       # Event log missing required columns
│   │   ├── test_missing_values.csv     # Event log with nulls in critical fields
│   │   └── test_synthetic_multicase.csv# Multi-patient clinical trajectory fixture
│   ├── test_app_integration.py     # Streamlit AppTest navigation & integration tests (9 tests)
│   ├── test_bottleneck_analysis.py # Waiting time, transition, & loop calculation tests (8 tests)
│   ├── test_components.py          # Component styling & rendering tests (10 tests)
│   ├── test_data_integrity.py      # Non-destructive cleaning & data immutability tests (9 tests)
│   ├── test_data_loader.py         # Ingestion, validation, aliasing, & KPI tests (15 tests)
│   ├── test_end_to_end_pipeline.py # End-to-end multi-dataset pipeline tests (7 tests)
│   └── test_process_mining.py      # PM4Py formatting, DFG, & variant tests (12 tests)
├── app.py                      # Main Streamlit application entry point
├── components.py               # Root module alias synchronized with src/
├── data_loader.py              # Root module alias synchronized with src/
├── process_mining.py           # Root module alias synchronized with src/
├── bottleneck_analysis.py      # Root module alias synchronized with src/
├── pytest.ini                  # Pytest configuration
├── requirements.txt            # Production dependencies
└── README.md                   # Complete platform documentation
```

---

## 7. Installation Instructions

### Step 1: Clone the Repository
```bash
git clone https://github.com/Madhu4567/Data-Analytics-CareFlow-Team.git
cd Data-Analytics-CareFlow-Team
git checkout yash97-cyber-patch-1
```

### Step 2: Create and Activate a Virtual Environment
```bash
# Windows (PowerShell)
python -m venv .venv
.venv\Scripts\Activate.ps1

# Linux / macOS
python3 -m venv .venv
source .venv/bin/activate
```

### Step 3: Install Required Dependencies
```bash
pip install -r requirements.txt
```

---

## 8. Dependency Requirements

CareFlow requires Python 3.11 and the following packages specified in `requirements.txt`:

```text
streamlit>=1.35.0
pandas>=2.0.0
altair>=5.0.0
plotly>=5.20.0
pm4py>=2.7.0
pytest>=8.0.0
```

### Windows MAX_PATH Handling for PM4Py
On Windows operating systems where Win32 Long Path support (`LongPathsEnabled`) is disabled, installing PM4Py into Microsoft Store Python user directories (`AppData\Local\Packages\...`) can trigger `[Errno 2] No such file or directory` because internal PM4Py relative module paths exceed the Windows 260-character `MAX_PATH` limit.

CareFlow resolves this automatically:
1. Installing into the project's local virtual environment (`.venv/Lib/site-packages`) maintains path lengths under 210 characters.
2. In `src/__init__.py`, the application automatically prepends `.venv/Lib/site-packages` to `sys.path`.
3. Optionally enable Long Paths via PowerShell (Administrator):
   ```powershell
   New-ItemProperty -Path "HKLM:\SYSTEM\CurrentControlSet\Control\FileSystem" `
     -Name "LongPathsEnabled" -Value 1 -PropertyType DWORD -Force
   ```

---

## 9. Dashboard Startup Command

Launch the interactive dashboard with Streamlit:

```bash
python -m streamlit run app.py
```

Open your browser at `http://localhost:8501`.

- **Default Dataset**: Automatically loads `data/hospital_events.csv` on launch.
- **Custom CSV Upload**: Use the file uploader in the sidebar to ingest any CSV.
- **Synthetic Demo Data**: Click "Load Synthetic Demo Dataset" if no CSV is available.

---

## 10. Input CSV Schema & Requirements

CareFlow accepts standard CSV event logs and automatically normalizes headers:

| Canonical Field | Expected Data Type | Recognized Aliases | Required? | Description |
|:---|:---|:---|:---:|:---|
| `case_id` | String / Numeric | `case_id`, `patient_id`, `caseid`, `casenumber`, `case_no`, `caseno`, `case:concept:name` | **Yes** | Unique patient or journey identifier. |
| `activity` | String | `activity`, `activity_name`, `event_name`, `event`, `task`, `procedure`, `action`, `concept:name` | **Yes** | Clinical procedure or triage stage name. |
| `timestamp` | Datetime / ISO 8601 | `timestamp`, `datetime`, `date_time`, `time`, `event_time`, `eventtime`, `date`, `time:timestamp` | **Yes** | Date and time when the event occurred. |
| `resource` | String | `resource`, `org:resource`, `staff`, `user`, `role` | *Optional* | Staff member or department executing the step. |
| `status` | String | `status`, `lifecycle:transition`, `state`, `event_status` | *Optional* | Completion status (e.g., `completed`). |

---

## 11. Testing Instructions & Automated Results

Run the full automated test suite:

```bash
python -m pytest -v
```

### Actual Test Suite Execution Results

All 70 tests pass with 100% success rate:

| Test Suite | File | Tests | Passed | Failed | Skipped | Pass Rate |
|:---|:---|:---:|:---:|:---:|:---:|:---:|
| **Data Ingestion & Validation** | `tests/test_data_loader.py` | 15 | 15 | 0 | 0 | **100%** |
| **Process Mining & Discovery** | `tests/test_process_mining.py` | 12 | 12 | 0 | 0 | **100%** |
| **Bottleneck & Waiting Times** | `tests/test_bottleneck_analysis.py` | 8 | 8 | 0 | 0 | **100%** |
| **Component Rendering & Theme**| `tests/test_components.py` | 10 | 10 | 0 | 0 | **100%** |
| **Data Integrity & Immutability**| `tests/test_data_integrity.py` | 9 | 9 | 0 | 0 | **100%** |
| **End-to-End Pipeline** | `tests/test_end_to_end_pipeline.py` | 7 | 7 | 0 | 0 | **100%** |
| **Streamlit App Integration** | `tests/test_app_integration.py` | 9 | 9 | 0 | 0 | **100%** |
| **TOTAL** | **7 Test Suites** | **70** | **70** | **0** | **0** | **100%** |

---

## 12. Known Limitations & Methodological Assumptions

1. **Sequential Timestamp Transit Calculation**: Waiting times between sequential activities represent elapsed transit time between recorded timestamps ($T_{i+1} - T_i$). If the source event log does not record separate start and completion timestamps for individual procedures, the metric reflects inter-procedure elapsed time rather than clinical execution duration.
2. **Single-Event Patient Journeys**: Patient cases containing only one recorded event (e.g., triage without further recorded follow-up) have an elapsed duration of 0 seconds and contribute zero transitions to the bottleneck analysis.
3. **PM4Py AGPL License Compliance**: PM4Py is distributed under the GNU Affero General Public License (AGPL v3). If CareFlow is deployed as a commercial closed-source service, appropriate commercial licensing or dependency abstraction should be considered.
4. **Browser-Level Graphviz Rendering**: Directly-Follows Graphs are rendered using Streamlit's native `st.graphviz_chart`. For extremely dense logs (>100 distinct activities), filtering rare transitions via the `min_count` slider is recommended to maintain visual clarity.
