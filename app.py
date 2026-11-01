"""CareFlow - Clinical Pathway Process Mining Dashboard.

Enterprise Healthcare Process Intelligence & Clinical Analytics Platform.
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
from src.process_mining import (
    is_pm4py_available,
    discover_directly_follows_graph,
    generate_dfg_dot_string,
    get_common_patient_pathways,
)
from src.bottleneck_analysis import (
    compute_bottleneck_metrics,
)
from src.components import (
    inject_custom_styles,
    render_sidebar_brand,
    render_sidebar_dataset_info,
    render_header,
    render_kpi_cards,
    render_exclusion_notice,
    render_activity_frequency_chart,
    render_patient_timeline,
    render_duration_distribution_chart,
    render_coming_soon,
    render_dfg_metrics,
    render_bottleneck_kpis,
    render_bottleneck_highlight_card,
    render_bottleneck_chart,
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
    # 1. Global Custom Healthcare Styling
    # ---------------------------------------------------------
    inject_custom_styles()

    # ---------------------------------------------------------
    # 2. Sidebar: Branding & Navigation
    # ---------------------------------------------------------
    render_sidebar_brand()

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
    st.sidebar.markdown(
        '<p style="font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 700; color: #142B4A; margin-bottom: 0.5rem;">📁 Event Log Ingestion</p>',
        unsafe_allow_html=True,
    )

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

    # Render sidebar dataset intelligence summary
    render_sidebar_dataset_info(stats, valid_df, source_name, source_type)

    # ---------------------------------------------------------
    # 3. Sidebar Filters (Patient ID & Activity)
    # ---------------------------------------------------------
    st.sidebar.markdown("---")
    st.sidebar.markdown(
        '<p style="font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 700; color: #142B4A; margin-bottom: 0.5rem;">🔍 Clinical Filters</p>',
        unsafe_allow_html=True,
    )

    # Prevent stale filter state if user switched or uploaded a new dataset
    if "current_dataset_source" not in st.session_state:
        st.session_state["current_dataset_source"] = source_name
    elif st.session_state["current_dataset_source"] != source_name:
        st.session_state["current_dataset_source"] = source_name
        st.session_state.pop("patient_filter", None)
        st.session_state.pop("activity_filter", None)

    # Patient ID Filter
    all_patients = sorted(valid_df["case_id"].unique().tolist())
    selected_patients = st.sidebar.multiselect(
        "Filter by Patient ID (case_id)",
        options=all_patients,
        key="patient_filter",
        help="Select specific patients to analyze, or leave blank to include all.",
    )

    # Activity Filter
    all_activities = sorted(valid_df["activity"].unique().tolist())
    selected_activities = st.sidebar.multiselect(
        "Filter by Activity",
        options=all_activities,
        key="activity_filter",
        help="Select specific activities to include, or leave blank for all.",
    )

    if selected_patients or selected_activities:
        if st.sidebar.button("Clear Filters", width="stretch"):
            st.session_state.pop("patient_filter", None)
            st.session_state.pop("activity_filter", None)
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
    # 4. Header & Exclusion Notice
    # ---------------------------------------------------------
    render_header(source_name, source_type=source_type)
    render_exclusion_notice(stats)

    # ---------------------------------------------------------
    # 5. Main Content Router
    # ---------------------------------------------------------
    if page == "📊 Overview":
        # 4 Core Healthcare KPI Metric Cards
        render_kpi_cards(active_metrics, total_unfiltered=total_metrics)

        st.markdown("---")

        # Visualizations & Activity Distribution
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
                    height=max(360, len(display_freq) * 30),
                )
            else:
                st.info("No activities match current filters.")

        st.markdown("---")

        # Additional Clinical Pathway Analytics
        st.subheader("📈 Clinical Pathway Duration & Workload Analytics")
        col_dur, col_summary = st.columns([3, 2])

        with col_dur:
            render_duration_distribution_chart(filtered_df)

        with col_summary:
            st.markdown(
                """
                <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 10px; padding: 1.25rem 1.5rem; height: 100%;">
                    <div style="font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.05em; color: #64748B; font-weight: 700;">
                        Clinical Ingestion & Validation Summary
                    </div>
                """,
                unsafe_allow_html=True,
            )

            total_cases = filtered_df["case_id"].nunique()
            total_evts = len(filtered_df)
            avg_evts_per_case = (total_evts / total_cases) if total_cases > 0 else 0.0

            st.markdown(
                f"""
                <div style="margin-top: 1rem; display: flex; flex-direction: column; gap: 0.75rem;">
                    <div style="display: flex; justify-content: space-between; border-bottom: 1px solid #F1F5F9; padding-bottom: 0.4rem;">
                        <span style="color: #64748B; font-size: 0.88rem;">Active Patient Cohort:</span>
                        <span style="font-weight: 700; color: #142B4A; font-size: 0.92rem;">{total_cases:,} cases</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; border-bottom: 1px solid #F1F5F9; padding-bottom: 0.4rem;">
                        <span style="color: #64748B; font-size: 0.88rem;">Total Event Steps:</span>
                        <span style="font-weight: 700; color: #142B4A; font-size: 0.92rem;">{total_evts:,} events</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; border-bottom: 1px solid #F1F5F9; padding-bottom: 0.4rem;">
                        <span style="color: #64748B; font-size: 0.88rem;">Mean Procedures / Patient:</span>
                        <span style="font-weight: 700; color: #14B8A6; font-size: 0.92rem;">{avg_evts_per_case:.1f} steps</span>
                    </div>
                    <div style="display: flex; justify-content: space-between; border-bottom: 1px solid #F1F5F9; padding-bottom: 0.4rem;">
                        <span style="color: #64748B; font-size: 0.88rem;">Data Ingestion Hygiene:</span>
                        <span style="font-weight: 700; color: #10B981; font-size: 0.92rem;">
                            {((stats.get('valid_rows', total_evts) / stats.get('total_rows', total_evts)) * 100):.1f}% Clean
                        </span>
                    </div>
                </div>
                </div>
                """,
                unsafe_allow_html=True,
            )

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

    elif page == "🗺️ Patient Journey":
        st.subheader("🗺️ Patient Journey & Process Discovery")
        st.caption(
            f"Process discovery model and patient trajectory inspection based on **{len(filtered_df):,}** events across "
            f"**{filtered_df['case_id'].nunique():,}** patient pathways."
        )

        tab_individual, tab_cohort = st.tabs(
            ["👤 Individual Patient Journey Explorer", "🗺️ Cohort Process Discovery & Process Map"]
        )

        with tab_individual:
            st.markdown("#### 👤 Individual Patient Trajectory Analysis")
            patient_case_options = sorted(filtered_df["case_id"].unique().tolist())

            if not patient_case_options:
                st.info("No patient pathways available for the selected filters.")
            else:
                col_sel1, col_sel2 = st.columns([1, 2])
                with col_sel1:
                    selected_case = st.selectbox(
                        "Select Patient Case ID",
                        options=patient_case_options,
                        help="Choose a specific patient to visualize their complete chronological pathway from admission to discharge.",
                    )

                # Filter events for selected patient
                patient_records = filtered_df[filtered_df["case_id"] == selected_case].sort_values(by="timestamp").reset_index(drop=True)

                if not patient_records.empty:
                    # Patient Summary Metrics
                    start_ts = patient_records["timestamp"].min()
                    end_ts = patient_records["timestamp"].max()
                    dur_sec = max(0.0, (end_ts - start_ts).total_seconds())

                    days = dur_sec / 86400.0
                    hours = dur_sec / 3600.0
                    if days >= 1.0:
                        patient_dur_str = f"{days:.1f} days"
                    elif hours >= 1.0:
                        patient_dur_str = f"{hours:.1f} hrs"
                    else:
                        patient_dur_str = f"{dur_sec / 60.0:.1f} mins"

                    c_p1, c_p2, c_p3, c_p4 = st.columns(4)
                    with c_p1:
                        st.markdown(
                            f"""
                            <div class="kpi-card" style="border-left-color: #14B8A6;">
                                <div class="kpi-title">Patient Case ID</div>
                                <div class="kpi-value" style="font-size: 1.4rem;">{selected_case}</div>
                                <div class="kpi-subtext">Active trajectory</div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                    with c_p2:
                        st.markdown(
                            f"""
                            <div class="kpi-card" style="border-left-color: #142B4A;">
                                <div class="kpi-title">Total Care Steps</div>
                                <div class="kpi-value" style="font-size: 1.4rem;">{len(patient_records)}</div>
                                <div class="kpi-subtext">Clinical procedures</div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                    with c_p3:
                        st.markdown(
                            f"""
                            <div class="kpi-card" style="border-left-color: #F59E0B;">
                                <div class="kpi-title">Total Journey Duration</div>
                                <div class="kpi-value" style="font-size: 1.4rem; color: #D97706;">{patient_dur_str}</div>
                                <div class="kpi-subtext">Elapsed admission to discharge</div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                    with c_p4:
                        first_act = patient_records["activity"].iloc[0]
                        last_act = patient_records["activity"].iloc[-1]
                        st.markdown(
                            f"""
                            <div class="kpi-card" style="border-left-color: #10B981;">
                                <div class="kpi-title">Discharge Stage</div>
                                <div class="kpi-value" style="font-size: 1.15rem; word-break: break-word;">{last_act}</div>
                                <div class="kpi-subtext">Entry: {first_act}</div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

                    st.markdown("---")
                    # Visual Chronological Timeline
                    render_patient_timeline(patient_records, selected_case)

                    # Patient Event Dataframe
                    st.markdown("##### 📋 Patient Event Log Details")
                    st.dataframe(patient_records, width="stretch", hide_index=True)

        with tab_cohort:
            if not is_pm4py_available():
                st.warning(
                    "⚠️ **Automated Process Discovery Notice**: The PM4Py process mining engine is unavailable "
                    "in this environment. To enable full automated Directly-Follows Graph discovery, install `pm4py` (`pip install pm4py`). "
                    "Manual clinical pathway sequence analysis and waiting time analytics remain fully operational."
                )

            # Process Discovery Controls
            col_ctrl1, col_ctrl2 = st.columns([1, 1])
            with col_ctrl1:
                default_min_count = 1 if len(filtered_df) < 50 else 5
                max_slider = max(10, min(100, len(filtered_df)))
                min_count = st.slider(
                    "Transition Frequency Filter (Minimum Occurrences)",
                    min_value=1,
                    max_value=max_slider,
                    value=default_min_count,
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

            # Discover Process Map using PM4Py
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
                st.info(f"ℹ️ Process discovery information: {dfg_err or 'Automated process map requires PM4Py installation.'}")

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

    elif page == "⏱️ Bottleneck Analysis":
        st.subheader("⏱️ Bottleneck Analysis & Waiting Times")
        st.caption(
            f"Analyzing clinical stage-to-stage waiting times across **{len(filtered_df):,}** events and "
            f"**{filtered_df['case_id'].nunique():,}** patient pathways."
        )

        # Bottleneck Filtering & Threshold Controls
        col_b1, col_b2 = st.columns([1, 1])
        with col_b1:
            default_min_occ = 1 if len(filtered_df) < 20 else 2
            max_occ = max(10, min(50, len(filtered_df)))
            min_trans_occ = st.slider(
                "Filter Transitions by Minimum Occurrences",
                min_value=1,
                max_value=max_occ,
                value=default_min_occ,
                help="Filters out rare transition outliers to highlight systemic clinical delays.",
            )
        with col_b2:
            top_bottlenecks_n = st.selectbox(
                "Number of Bottlenecks to Highlight",
                options=[5, 10, 15, 20],
                index=1,
                help="Select how many transition delays to display in the chart and summary.",
            )

        with st.spinner("Calculating transition waiting times and bottlenecks..."):
            bottleneck_summary = compute_bottleneck_metrics(
                filtered_df, min_occurrence_threshold=min_trans_occ
            )

        if bottleneck_summary["total_transitions"] == 0 or bottleneck_summary["transitions_df"].empty:
            st.info("Insufficient consecutive events to calculate waiting time metrics for the selected filters.")
        else:
            # Render 4 Bottleneck KPI Cards
            render_bottleneck_kpis(bottleneck_summary)

            # Render Alert Banner for #1 Primary Bottleneck
            render_bottleneck_highlight_card(bottleneck_summary["top_bottleneck"])

            st.markdown("---")

            # Chart and Table of Waiting Times
            col_b_chart, col_b_table = st.columns([3, 2])

            trans_df = bottleneck_summary["transitions_df"]

            with col_b_chart:
                st.markdown("#### 📊 Transition Waiting Time Distribution")
                render_bottleneck_chart(trans_df, top_n=top_bottlenecks_n)

            with col_b_table:
                st.markdown("#### 📋 Top Delay Transitions")
                display_cols = [
                    "transition",
                    "occurrence_count",
                    "cases_affected",
                    "avg_duration_str",
                    "median_duration_str",
                ]
                renamed_cols = {
                    "transition": "Transition",
                    "occurrence_count": "Occurrences",
                    "cases_affected": "Patients",
                    "avg_duration_str": "Avg Wait",
                    "median_duration_str": "Median Wait",
                }
                table_display = trans_df[display_cols].head(top_bottlenecks_n).rename(columns=renamed_cols)
                st.dataframe(
                    table_display,
                    hide_index=True,
                    width="stretch",
                    height=max(360, len(table_display) * 34),
                )

            st.markdown("---")

            # Detailed All-Transitions Explorer & Export
            st.markdown("#### 🔍 All Clinical Stage Transitions")
            st.caption(f"Showing all {len(trans_df):,} detected transitions satisfying the {min_trans_occ}+ occurrences filter.")

            tab_trans, tab_rework, tab_guidelines = st.tabs(
                [
                    "📊 Transition Statistics Table",
                    "🔄 Process Deviations & Rework Loops",
                    "💡 Clinical Delay Insights & Guidelines",
                ]
            )

            with tab_trans:
                full_display = trans_df.rename(
                    columns={
                        "transition": "Process Transition",
                        "source_activity": "From Stage",
                        "target_activity": "To Stage",
                        "occurrence_count": "Total Transitions",
                        "cases_affected": "Patients Affected",
                        "avg_duration_str": "Average Waiting Time",
                        "median_duration_str": "Median Waiting Time",
                        "max_duration_str": "Max Waiting Time",
                    }
                )[
                    [
                        "Process Transition",
                        "From Stage",
                        "To Stage",
                        "Total Transitions",
                        "Patients Affected",
                        "Average Waiting Time",
                        "Median Waiting Time",
                        "Max Waiting Time",
                    ]
                ]
                st.dataframe(full_display, hide_index=True, width="stretch", height=320)

                # Export waiting time metrics
                trans_csv = trans_df.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="📥 Download Transition Waiting Times CSV",
                    data=trans_csv,
                    file_name=f"careflow_bottlenecks_{source_name}",
                    mime="text/csv",
                )

            with tab_rework:
                rework_df = bottleneck_summary["repeated_activities_df"]
                if rework_df is not None and not rework_df.empty:
                    st.caption("Procedures repeated multiple times within the same patient journey (rework cycles and self-loops).")
                    display_rework = rework_df.rename(
                        columns={
                            "activity": "Clinical Activity",
                            "total_repetitions": "Repeated Occurrences",
                            "cases_affected": "Patients Affected",
                            "self_loops": "Direct Consecutive Repeats",
                        }
                    )
                    st.dataframe(display_rework, hide_index=True, width="stretch", height=280)
                else:
                    st.success("✅ Zero rework or repeated procedures detected in the selected patient journeys.")

            with tab_guidelines:
                st.markdown(
                    """
                    <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; padding: 1.25rem 1.5rem;">
                        <h4 style="color: #142B4A; margin-top: 0;">Clinical Delay Metric Definitions & Best Practices</h4>
                        <ul style="color: #475569; font-size: 0.9rem; line-height: 1.6;">
                            <li><b>Average Waiting Time:</b> Arithmetic mean of elapsed seconds between sequential activity timestamps. Reflects overall departmental transit velocity.</li>
                            <li><b>Median Waiting Time:</b> Robust central tendency metric less sensitive to outlier cases (e.g., weekend delays, ICU holdover).</li>
                            <li><b>Patients Affected:</b> Distinct count of unique <code>case_id</code> patients experiencing the specified transition.</li>
                            <li><b>Rework Cycles:</b> Identification of patients who underwent the exact same clinical procedure multiple times during a single admission.</li>
                        </ul>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    elif page == "🔍 Data Explorer":
        st.subheader("🔍 Clinical Event Log Explorer")
        st.caption(
            f"Displaying **{len(filtered_df):,}** of **{len(valid_df):,}** valid records "
            f"across **{filtered_df['case_id'].nunique():,}** patient pathways."
        )

        # Quick keyword filter
        search_kw = st.text_input(
            "🔎 Search Records by Patient Case ID or Activity",
            placeholder="Type patient ID or procedure name to filter instantly...",
        )
        display_records = filtered_df
        if search_kw:
            kw_mask = (
                filtered_df["case_id"].str.contains(search_kw, case=False, na=False)
                | filtered_df["activity"].str.contains(search_kw, case=False, na=False)
            )
            display_records = filtered_df[kw_mask]
            st.caption(f"Showing {len(display_records):,} matching records.")

        tab_records, tab_schema, tab_excluded, tab_quality = st.tabs(
            [
                "📋 Filtered Records",
                "📊 Column Schema & Types",
                f"⚠️ Excluded Records ({stats.get('excluded_rows', 0)})",
                "🛡️ Data Quality & Audit Summary",
            ]
        )

        with tab_records:
            st.dataframe(
                display_records,
                width="stretch",
                height=450,
            )

            # Download filtered data
            csv_export = display_records.to_csv(index=False).encode("utf-8")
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

        with tab_quality:
            total_r = stats.get("total_rows", len(valid_df))
            valid_r = stats.get("valid_rows", len(valid_df))
            excl_r = stats.get("excluded_rows", 0)
            clean_rate = ((valid_r / total_r) * 100) if total_r > 0 else 100.0

            q1, q2, q3, q4 = st.columns(4)
            with q1:
                st.metric("Total Ingested Rows", f"{total_r:,}")
            with q2:
                st.metric("Valid Clinical Events", f"{valid_r:,}")
            with q3:
                st.metric("Data Hygiene Rate", f"{clean_rate:.2f}%")
            with q4:
                st.metric("Excluded Records", f"{excl_r:,}")

            st.markdown(
                f"""
                <div style="background: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; padding: 1.25rem 1.5rem; margin-top: 1rem;">
                    <div style="font-weight: 700; color: #142B4A; font-size: 0.95rem; margin-bottom: 0.5rem;">
                        Data Cleaning Audit Metrics
                    </div>
                    <ul style="color: #64748B; font-size: 0.88rem; line-height: 1.6; margin: 0; padding-left: 1.25rem;">
                        <li>Missing Patient / Case Identifiers: <b>{stats.get('missing_case_id', 0):,}</b></li>
                        <li>Missing Clinical Activity Labels: <b>{stats.get('missing_activity', 0):,}</b></li>
                        <li>Unparseable or Invalid Timestamps: <b>{stats.get('invalid_timestamp', 0):,}</b></li>
                        <li>Duplicate Row Entries: <b>{stats.get('duplicate_rows', 0):,}</b></li>
                    </ul>
                </div>
                """,
                unsafe_allow_html=True,
            )


if __name__ == "__main__":
    main()
