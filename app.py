"""CareFlow - Clinical Pathway Process Mining.

Member 4: Dashboard UI and Integration (Days 1–3).
Main Streamlit Application.
"""

from pathlib import Path
from typing import Optional, Tuple
import pandas as pd
import streamlit as st

from src.data_loader import (
    load_event_log,
    calculate_metrics,
    get_activity_frequencies,
    filter_event_log,
    get_synthetic_demo_data,
)
<<<<<<< HEAD
from src.process_mining import (
    is_pm4py_available,
    discover_directly_follows_graph,
    generate_dfg_dot_string,
    get_common_patient_pathways,
)
=======
>>>>>>> b79358d (CareFlow Day 1-3: Streamlit dashboard, CSV validation, metrics overview, data explorer)
from src.components import (
    render_header,
    render_kpi_cards,
    render_exclusion_notice,
    render_activity_frequency_chart,
    render_coming_soon,
<<<<<<< HEAD
    render_dfg_metrics,
=======
>>>>>>> b79358d (CareFlow Day 1-3: Streamlit dashboard, CSV validation, metrics overview, data explorer)
)

# Application Configuration
st.set_page_config(
    page_title="CareFlow - Clinical Pathway Process Mining",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)

DEFAULT_DATA_PATH = Path("data/hospital_events.csv")
FALLBACK_DATA_PATH = Path("data/hospital_events.csv.csv")


def get_default_data_path() -> Optional[Path]:
    """Find default hospital dataset if available."""
    if DEFAULT_DATA_PATH.exists():
        return DEFAULT_DATA_PATH
    if FALLBACK_DATA_PATH.exists():
        return FALLBACK_DATA_PATH
    return None


def main():
    # ---------------------------------------------------------
    # 1. Sidebar: Navigation & Data Ingestion
    # ---------------------------------------------------------
    st.sidebar.markdown(
        """
        <div style="padding: 0.5rem 0 1rem 0;">
            <h2 style="margin: 0; color: #0f172a; font-weight: 700;">🏥 CareFlow</h2>
            <p style="margin: 0.2rem 0 0 0; color: #0d9488; font-size: 0.85rem; font-weight: 500;">
                Clinical Pathway Process Mining
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    page = st.sidebar.radio(
        "Navigation",
        [
            "📊 Overview",
            "🗺️ Patient Journey",
            "⏱️ Bottleneck Analysis",
            "🔍 Data Explorer",
        ],
        index=0,
    )

    st.sidebar.markdown("---")
    st.sidebar.subheader("📁 Event Log Ingestion")

    # CSV File Upload Control
    uploaded_file = st.sidebar.file_uploader(
        "Upload Hospital Event Log (CSV)",
        type=["csv"],
        help="Upload CSV event log with required columns: case_id, activity, timestamp.",
    )

    # State tracking for data source
    valid_df: Optional[pd.DataFrame] = None
    excluded_df: Optional[pd.DataFrame] = None
    stats: Optional[dict] = None
    source_name = ""
    source_type = "default"  # 'uploaded', 'default', or 'synthetic'
    load_error: Optional[str] = None

    default_path = get_default_data_path()

    if uploaded_file is not None:
        source_name = uploaded_file.name
        source_type = "uploaded"
        success, err, v_df, ex_df, st_info = load_event_log(uploaded_file)
        if success:
            valid_df = v_df
            excluded_df = ex_df
            stats = st_info
        else:
            load_error = err
    elif default_path is not None:
        source_name = default_path.name
        source_type = "default"
        success, err, v_df, ex_df, st_info = load_event_log(default_path)
        if success:
            valid_df = v_df
            excluded_df = ex_df
            stats = st_info
        else:
            load_error = f"Error reading default dataset '{default_path}': {err}"
    else:
        # No file uploaded and no default file found
        st.sidebar.info("No default dataset found.")
        if st.sidebar.button("Load Synthetic Demo Dataset", width="stretch"):
            st.session_state["use_synthetic"] = True

        if st.session_state.get("use_synthetic", False):
            valid_df = get_synthetic_demo_data()
            excluded_df = pd.DataFrame()
            stats = {
                "total_rows": len(valid_df),
                "valid_rows": len(valid_df),
                "excluded_rows": 0,
                "missing_case_id": 0,
                "missing_activity": 0,
                "invalid_timestamp": 0,
            }
            source_name = "synthetic_clinical_demo.csv"
            source_type = "synthetic"

    # Display error if CSV load failed
    if load_error:
        render_header("No valid dataset loaded", source_type="default")
        st.error(f"❌ **Validation / Upload Error**: {load_error}")
        st.markdown(
            """
            ### Expected CSV Specification:
            Each event row must contain:
            - **`case_id`**: Unique patient or case identifier (e.g. `P001`, `Case-A`)
            - **`activity`**: Clinical procedure, step, or triage event
            - **`timestamp`**: ISO 8601 or standard datetime format

            *Optional columns:* `resource`, `status`
            """
        )
        return

    # If no data at all
    if valid_df is None or valid_df.empty:
        render_header("Welcome to CareFlow", source_type="default")
        st.info("👋 **Welcome to CareFlow!** Please upload a hospital CSV event log in the sidebar to begin process mining.")
        st.markdown(
            """
            #### Getting Started
            1. Use the file uploader on the left sidebar to select your CSV event log.
            2. The dataset will be automatically validated for required columns (`case_id`, `activity`, `timestamp`).
            3. Explore key metrics on the **Overview** page or inspect patient records in the **Data Explorer**.
            """
        )
        if default_path is None and not st.session_state.get("use_synthetic", False):
            if st.button("🧪 Click here to load synthetic clinical demo data"):
                st.session_state["use_synthetic"] = True
                st.rerun()
        return

    # ---------------------------------------------------------
    # 2. Sidebar Filters (Patient ID & Activity)
    # ---------------------------------------------------------
    st.sidebar.markdown("---")
    st.sidebar.subheader("🔍 Filters")

    # Patient ID Filter
    all_patients = sorted(valid_df["case_id"].unique().tolist())
    selected_patients = st.sidebar.multiselect(
        "Filter by Patient ID (case_id)",
        options=all_patients,
        default=[],
        help="Select specific patients to analyze, or leave blank to include all.",
    )

    # Activity Filter
    all_activities = sorted(valid_df["activity"].unique().tolist())
    selected_activities = st.sidebar.multiselect(
        "Filter by Activity",
        options=all_activities,
        default=[],
        help="Select specific activities to include, or leave blank for all.",
    )

    if selected_patients or selected_activities:
        if st.sidebar.button("Clear Filters", width="stretch"):
            st.rerun()

    # Apply Filters
    filtered_df = filter_event_log(
        valid_df,
        patient_ids=selected_patients if selected_patients else None,
        activities=selected_activities if selected_activities else None,
    )

    # Total unfiltered metrics for comparison
    total_metrics = calculate_metrics(valid_df)
    active_metrics = calculate_metrics(filtered_df)

    # ---------------------------------------------------------
    # 3. Main Content Router
    # ---------------------------------------------------------
    render_header(source_name, source_type=source_type)
    render_exclusion_notice(stats)

    if page == "📊 Overview":
        # Metric Cards
        render_kpi_cards(active_metrics, total_unfiltered=total_metrics)

        st.markdown("---")

        # Visualizations & Distribution
        col_chart, col_table = st.columns([3, 2])

        freq_df = get_activity_frequencies(filtered_df)

        with col_chart:
            st.subheader("Activity Frequency")
            render_activity_frequency_chart(freq_df)

        with col_table:
            st.subheader("Activity Breakdown")
            if not freq_df.empty:
                display_freq = freq_df.rename(
                    columns={
                        "activity": "Clinical Activity",
                        "count": "Events",
                        "percentage": "Share (%)",
                    }
                )
                st.dataframe(
                    display_freq,
                    hide_index=True,
                    width="stretch",
                    height=max(360, len(display_freq) * 28),
                )
            else:
                st.info("No activities match current filters.")

<<<<<<< HEAD
<<<<<<< HEAD
=======
>>>>>>> 15c3636 (CareFlow Days 4-6: Data-driven KPI cards with average journey duration, Plotly chart, and event preview table)
        st.markdown("---")
        st.subheader("📋 Hospital Event Data Preview")
        st.caption(
            f"Displaying recent records from active selection ({len(filtered_df):,} total valid events). "
            "Navigate to the Data Explorer page for comprehensive filtering, schema inspection, and CSV export."
        )
        st.dataframe(
            filtered_df.head(100),
            width="stretch",
            height=300,
        )

<<<<<<< HEAD
=======
>>>>>>> b79358d (CareFlow Day 1-3: Streamlit dashboard, CSV validation, metrics overview, data explorer)
=======
>>>>>>> 15c3636 (CareFlow Days 4-6: Data-driven KPI cards with average journey duration, Plotly chart, and event preview table)
    elif page == "🔍 Data Explorer":
        st.subheader("Event Log Explorer")
        st.caption(
            f"Displaying **{len(filtered_df):,}** of **{len(valid_df):,}** valid records "
            f"across **{filtered_df['case_id'].nunique():,}** patient pathways."
        )

        tab_records, tab_schema, tab_excluded = st.tabs(
            ["📋 Filtered Records", "📊 Column Schema & Types", f"⚠️ Excluded Records ({stats.get('excluded_rows', 0)})"]
        )

        with tab_records:
            st.dataframe(
                filtered_df,
                width="stretch",
                height=450,
            )
            # Download filtered data
            csv_export = filtered_df.to_csv(index=False).encode("utf-8")
            st.download_button(
                label="📥 Download Filtered CSV",
                data=csv_export,
                file_name=f"careflow_filtered_{source_name}",
                mime="text/csv",
            )

        with tab_schema:
            schema_info = []
            for col in filtered_df.columns:
                schema_info.append(
                    {
                        "Column": col,
                        "Data Type": str(filtered_df[col].dtype),
                        "Non-Null Count": int(filtered_df[col].notna().sum()),
                        "Null Count": int(filtered_df[col].isna().sum()),
                        "Unique Values": int(filtered_df[col].nunique()),
                    }
                )
            st.dataframe(pd.DataFrame(schema_info), hide_index=True, width="stretch")

        with tab_excluded:
            if excluded_df is not None and not excluded_df.empty:
                st.warning(
                    f"**{len(excluded_df)} records** were safely excluded during ingestion due to data quality defects. "
                    "Review below for data cleaning audit trail."
                )
                st.dataframe(excluded_df, width="stretch", height=350)
            else:
                st.success("✅ Zero records excluded. All event records satisfied schema and quality checks.")

    elif page == "🗺️ Patient Journey":
<<<<<<< HEAD
        st.subheader("🗺️ Patient Journey & Process Discovery")
        st.caption(
            f"Process discovery model based on **{len(filtered_df):,}** events across "
            f"**{filtered_df['case_id'].nunique():,}** patient pathways."
        )

        if not is_pm4py_available():
            st.warning(
                "⚠️ **PM4Py Integration Notice**: The PM4Py library is not installed or Member 2's "
                "module is unavailable. Install `pm4py` to enable full automated process map discovery."
            )

        # Process Discovery Controls
        col_ctrl1, col_ctrl2 = st.columns([1, 1])
        with col_ctrl1:
            min_count = st.slider(
                "Transition Frequency Filter (Minimum Occurrences)",
                min_value=1,
                max_value=100,
                value=5,
                help="Filters out rare transition noise to highlight predominant clinical pathways.",
            )
        with col_ctrl2:
            max_edges = st.slider(
                "Maximum Transitions to Display",
                min_value=5,
                max_value=100,
                value=40,
                help="Limits the complexity of the rendered process map.",
            )

        # Discover Process Map using PM4Py / Member 2 module
        with st.spinner("Discovering clinical process model..."):
            dfg_success, dfg_err, dfg_results = discover_directly_follows_graph(filtered_df)

        if dfg_success and dfg_results:
            # Render Process Map Metrics
            render_dfg_metrics(dfg_results)
            st.markdown("---")

            # Render Graphviz Process Map
            st.markdown("#### 🔄 Directly-Follows Process Map (DFG)")
            dot_code = generate_dfg_dot_string(
                dfg=dfg_results["dfg"],
                start_activities=dfg_results["start_activities"],
                end_activities=dfg_results["end_activities"],
                min_transition_count=min_count,
                max_edges=max_edges,
            )
            st.graphviz_chart(dot_code, width="stretch")
        else:
            st.error(f"❌ Process discovery error: {dfg_err or 'Could not generate process model for current data.'}")

        # Common Patient Pathways (Clinical Variants)
        st.markdown("---")
        st.markdown("#### 📋 Common Patient Pathways (Clinical Variants)")
        st.caption("Most frequent complete clinical pathway sequences from admission to discharge.")

        top_n = st.selectbox(
            "Display Top Pathways",
            options=[5, 10, 20, 50],
            index=1,
        )

        pathway_success, pathway_err, pathways_df = get_common_patient_pathways(filtered_df, top_n=top_n)
        if pathway_success and pathways_df is not None and not pathways_df.empty:
            st.dataframe(
                pathways_df,
                hide_index=True,
                width="stretch",
            )
        else:
            st.info(f"No clinical pathway sequences detected ({pathway_err or 'Insufficient trace data'}).")

=======
        render_coming_soon(
            page_name="Patient Journey & Process Map",
            expected_milestone="Days 7–9",
            description="Interactive PM4Py process discovery, directly-follows graphs (DFG), and patient transition pathways.",
        )

>>>>>>> b79358d (CareFlow Day 1-3: Streamlit dashboard, CSV validation, metrics overview, data explorer)
    elif page == "⏱️ Bottleneck Analysis":
        render_coming_soon(
            page_name="Bottleneck Analysis",
            expected_milestone="Days 10–12",
            description="Clinical stage duration metrics, transition waiting times, and throughput bottleneck detection.",
        )


if __name__ == "__main__":
    main()
