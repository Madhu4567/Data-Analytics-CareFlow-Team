"""UI Components for CareFlow Dashboard.

Provides reusable presentation components:
- Modern healthcare styling and CSS injection (#142B4A Navy, #14B8A6 Teal, #F4F7FB Light Blue-Grey)
- Header and navigation banners with dataset status pills
- Dynamic healthcare KPI metric cards with icons and filter comparisons
- Activity frequency distribution charts (Plotly & Altair with healthcare palette)
- Single patient journey vertical timeline visualizer
- Clinical duration and event volume distribution analytics
- Exclusion warnings and data hygiene scorecards
- Bottleneck waiting time metrics, KPI cards, and highlight alert banners
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
import pandas as pd
import streamlit as st

try:
    import plotly.express as px
    import plotly.graph_objects as go
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

import altair as alt


def inject_custom_styles():
    """Inject custom CSS for premium healthcare analytics styling.
    
    Theme:
    - Primary: Deep navy blue (#142B4A)
    - Secondary: Healthcare teal (#14B8A6)
    - Background: Very light blue-grey (#F4F7FB)
    - Cards: White (#FFFFFF) with subtle border (#E2E8F0)
    - Text: Dark navy (#1E293B)
    - Muted text: Slate grey (#64748B)
    - Success: Green (#10B981)
    - Warning: Amber (#F59E0B)
    - Error: Soft red (#EF4444)
    """
    st.markdown(
        """
        <style>
        /* CareFlow Premium Healthcare Analytics Theme */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            color: #1E293B;
        }

        .stApp {
            background-color: #F4F7FB;
        }

        /* Sidebar Styling */
        section[data-testid="stSidebar"] {
            background-color: #FFFFFF;
            border-right: 1px solid #E2E8F0;
            box-shadow: 2px 0 6px rgba(20, 43, 74, 0.02);
        }

        section[data-testid="stSidebar"] .stMarkdown h2, 
        section[data-testid="stSidebar"] .stMarkdown h3 {
            color: #142B4A;
            font-weight: 700;
        }

        /* Main Header Banner */
        .main-header {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-left: 5px solid #14B8A6;
            border-radius: 12px;
            padding: 1.25rem 1.75rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 1px 3px rgba(20, 43, 74, 0.04);
        }
        .app-title {
            font-size: 1.95rem;
            font-weight: 700;
            color: #142B4A;
            margin: 0;
            display: flex;
            align-items: center;
            gap: 0.65rem;
            letter-spacing: -0.02em;
        }
        .app-subtitle {
            font-size: 0.95rem;
            color: #14B8A6;
            font-weight: 600;
            margin-top: 0.25rem;
            letter-spacing: 0.01em;
        }
        .app-desc {
            font-size: 0.85rem;
            color: #64748B;
            margin-top: 0.4rem;
            line-height: 1.45;
        }

        /* Status & Source Badges */
        .badge-synthetic {
            background-color: #FEF3C7;
            color: #92400E;
            padding: 0.35rem 0.75rem;
            border-radius: 6px;
            font-size: 0.78rem;
            font-weight: 600;
            border: 1px solid #FDE68A;
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
        }
        .badge-default {
            background-color: #CCFBF1;
            color: #0F766E;
            padding: 0.35rem 0.75rem;
            border-radius: 6px;
            font-size: 0.78rem;
            font-weight: 600;
            border: 1px solid #99F6E4;
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
        }
        .badge-uploaded {
            background-color: #E0E7FF;
            color: #3730A3;
            padding: 0.35rem 0.75rem;
            border-radius: 6px;
            font-size: 0.78rem;
            font-weight: 600;
            border: 1px solid #C7D2FE;
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
        }
        .badge-status-pill {
            background-color: #F0FDF4;
            color: #166534;
            padding: 0.25rem 0.65rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: 600;
            border: 1px solid #BBF7D0;
            display: inline-flex;
            align-items: center;
            gap: 0.3rem;
        }

        /* KPI Cards */
        .kpi-container {
            display: flex;
            gap: 1rem;
            margin-bottom: 1.5rem;
        }
        .kpi-card {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-left: 4px solid #14B8A6;
            border-radius: 10px;
            padding: 1.15rem 1.3rem;
            box-shadow: 0 1px 3px rgba(20, 43, 74, 0.04);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
            height: 100%;
        }
        .kpi-card:hover {
            box-shadow: 0 4px 10px -2px rgba(20, 43, 74, 0.08);
            transform: translateY(-2px);
        }
        .kpi-icon-pill {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 34px;
            height: 34px;
            border-radius: 8px;
            font-size: 1.15rem;
            margin-bottom: 0.4rem;
        }
        .kpi-title {
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #64748B;
            font-weight: 600;
            margin-bottom: 0.3rem;
        }
        .kpi-value {
            font-size: 1.95rem;
            font-weight: 700;
            color: #142B4A;
            line-height: 1.15;
        }
        .kpi-subtext {
            font-size: 0.78rem;
            color: #64748B;
            margin-top: 0.35rem;
            line-height: 1.35;
        }

        /* Sidebar Info Card */
        .sidebar-brand {
            padding: 0.75rem 0.25rem 1.1rem 0.25rem;
            border-bottom: 1px solid #E2E8F0;
            margin-bottom: 1rem;
        }
        .sidebar-brand-title {
            color: #142B4A;
            font-weight: 700;
            font-size: 1.35rem;
            margin: 0;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        .sidebar-brand-sub {
            color: #14B8A6;
            font-size: 0.8rem;
            font-weight: 600;
            margin-top: 0.15rem;
            letter-spacing: 0.02em;
        }
        .sidebar-brand-tag {
            display: inline-block;
            background: #F0FDFA;
            color: #0F766E;
            border: 1px solid #CCFBF1;
            padding: 0.15rem 0.45rem;
            border-radius: 4px;
            font-size: 0.68rem;
            font-weight: 600;
            margin-top: 0.35rem;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }
        .sidebar-card {
            background: #F8FAFC;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
            padding: 0.75rem 0.9rem;
            margin-bottom: 0.65rem;
        }
        .sidebar-card-label {
            font-size: 0.7rem;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #64748B;
            font-weight: 600;
        }
        .sidebar-card-val {
            font-size: 1.15rem;
            font-weight: 700;
            color: #142B4A;
            margin-top: 0.15rem;
        }

        /* Bottleneck Highlight Alert Card */
        .bottleneck-banner {
            background: #FFF1F2;
            border: 1px solid #FECDD3;
            border-left: 5px solid #EF4444;
            border-radius: 10px;
            padding: 1.1rem 1.35rem;
            margin: 1.15rem 0 1.5rem 0;
            box-shadow: 0 1px 3px rgba(239, 68, 68, 0.05);
        }
        .bottleneck-banner-title {
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.5rem;
            color: #9F1239;
            font-weight: 700;
            font-size: 1.05rem;
        }
        .bottleneck-tag {
            color: #BE123C;
            font-family: monospace;
            background: #FFE4E6;
            padding: 0.2rem 0.6rem;
            border-radius: 5px;
            font-size: 0.95rem;
            font-weight: 600;
            border: 1px solid #FECDD3;
        }
        .bottleneck-banner-desc {
            margin-top: 0.45rem;
            color: #475569;
            font-size: 0.9rem;
            line-height: 1.5;
        }

        /* Vertical Patient Timeline */
        .timeline-wrapper {
            position: relative;
            padding-left: 2.2rem;
            margin: 1.25rem 0;
            border-left: 2px solid #CBD5E1;
        }
        .timeline-item {
            position: relative;
            margin-bottom: 1.25rem;
        }
        .timeline-item:last-child {
            margin-bottom: 0;
        }
        .timeline-badge {
            position: absolute;
            left: -2.85rem;
            top: 0.25rem;
            width: 24px;
            height: 24px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 0.72rem;
            font-weight: 700;
            color: #FFFFFF;
        }
        .timeline-badge-first {
            background-color: #14B8A6;
            box-shadow: 0 0 0 4px #CCFBF1;
        }
        .timeline-badge-intermediate {
            background-color: #64748B;
            box-shadow: 0 0 0 3px #F1F5F9;
        }
        .timeline-badge-last {
            background-color: #142B4A;
            box-shadow: 0 0 0 4px #E2E8F0;
        }
        .timeline-card-content {
            background: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-radius: 8px;
            padding: 0.85rem 1.15rem;
            box-shadow: 0 1px 2px rgba(20, 43, 74, 0.03);
        }
        .timeline-title-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.5rem;
        }
        .timeline-act-name {
            font-size: 0.95rem;
            font-weight: 700;
            color: #142B4A;
        }
        .timeline-time {
            font-size: 0.8rem;
            color: #64748B;
            font-weight: 500;
        }
        .timeline-delta {
            font-size: 0.75rem;
            color: #0F766E;
            background: #F0FDFA;
            padding: 0.15rem 0.45rem;
            border-radius: 4px;
            border: 1px solid #CCFBF1;
            font-weight: 600;
            display: inline-block;
            margin-top: 0.35rem;
        }

        /* Coming Soon Card */
        .coming-soon-card {
            background: #FFFFFF;
            border: 2px dashed #CBD5E1;
            border-radius: 12px;
            padding: 3rem 2rem;
            text-align: center;
            margin: 2rem auto;
            max-width: 600px;
        }

        /* Streamlit UI Polish */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            border-bottom: 2px solid #E2E8F0;
        }
        .stTabs [data-baseweb="tab"] {
            padding: 8px 16px;
            font-weight: 600;
            color: #64748B;
            border-radius: 6px 6px 0 0;
        }
        .stTabs [aria-selected="true"] {
            color: #14B8A6 !important;
            border-bottom-color: #14B8A6 !important;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_brand():
    """Render CareFlow logo and branding in the sidebar."""
    st.sidebar.markdown(
        """
        <div class="sidebar-brand">
            <h2 class="sidebar-brand-title">
                <span>🏥</span> CareFlow
            </h2>
            <div class="sidebar-brand-sub">Clinical Pathway Intelligence</div>
            <div class="sidebar-brand-tag">Enterprise Healthcare Analytics</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar_dataset_info(
    stats: Optional[Dict[str, Any]],
    valid_df: Optional[pd.DataFrame],
    source_name: str,
    source_type: str,
):
    """Render structured dataset information and validation status in the sidebar."""
    st.sidebar.markdown("---")
    st.sidebar.markdown(
        '<p style="font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 700; color: #142B4A; margin-bottom: 0.5rem;">📊 Dataset Intelligence</p>',
        unsafe_allow_html=True,
    )

    if valid_df is not None and not valid_df.empty and stats:
        cases_count = f"{valid_df['case_id'].nunique():,}"
        events_count = f"{len(valid_df):,}"
        total_rows = stats.get("total_rows", len(valid_df))
        excluded_rows = stats.get("excluded_rows", 0)

        clean_pct = ((stats.get("valid_rows", len(valid_df)) / total_rows) * 100) if total_rows > 0 else 100.0

        if excluded_rows == 0:
            val_status = "✅ 100% Schema Valid"
            val_color = "#10B981"
        else:
            val_status = f"⚠️ {excluded_rows:,} Excluded ({clean_pct:.1f}% Clean)"
            val_color = "#F59E0B"

        st.sidebar.markdown(
            f"""
            <div class="sidebar-card">
                <div class="sidebar-card-label">Total Patient Cases</div>
                <div class="sidebar-card-val">{cases_count}</div>
            </div>
            <div class="sidebar-card">
                <div class="sidebar-card-label">Total Valid Events</div>
                <div class="sidebar-card-val">{events_count}</div>
            </div>
            <div class="sidebar-card">
                <div class="sidebar-card-label">Data Validation Status</div>
                <div style="font-size: 0.82rem; font-weight: 700; color: {val_color}; margin-top: 0.25rem;">
                    {val_status}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_header(
    source_name: str,
    source_type: str = "default",
    last_refresh: Optional[str] = None,
):
    """Render CareFlow title, subtitle, active dataset badge, and executive summary."""
    inject_custom_styles()

    badge_html = ""
    if source_type == "synthetic":
        badge_html = '<span class="badge-synthetic">⚠️ Synthetic Demo Dataset</span>'
    elif source_type == "uploaded":
        badge_html = f'<span class="badge-uploaded">📁 Uploaded File: {source_name}</span>'
    else:
        badge_html = f'<span class="badge-default">🏥 Dataset: {source_name}</span>'

    status_pill = '<span class="badge-status-pill">🟢 Live Clinical Analysis</span>'

    st.markdown(
        f"""
        <div class="main-header">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 0.75rem;">
                <div>
                    <h1 class="app-title">
                        <span>🏥</span> CareFlow Dashboard
                    </h1>
                    <div class="app-subtitle">Healthcare Process Intelligence & Clinical Pathway Analytics</div>
                    <div class="app-desc">
                        Enterprise clinical workflow mining platform analyzing patient trajectories, treatment delays, and operational bottlenecks across hospital departments.
                    </div>
                </div>
                <div style="display: flex; flex-direction: column; align-items: flex-end; gap: 0.4rem; margin-top: 0.2rem;">
                    <div>{badge_html}</div>
                    <div>{status_pill}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_kpi_cards(metrics: Dict[str, Any], total_unfiltered: Optional[Dict[str, Any]] = None):
    """Render the 4 core healthcare process mining KPI cards."""
    col1, col2, col3, col4 = st.columns(4)

    patient_val = f"{metrics['total_patient_journeys']:,}"
    events_val = f"{metrics['total_events']:,}"
    act_val = f"{metrics['unique_activities']:,}"
    duration_val = str(metrics.get("avg_journey_duration", "0.0 hrs"))

    sub1 = "Unique patient pathways (case_id)"
    sub2 = "Total recorded clinical events"
    sub3 = "Distinct clinical procedures"
    sub4 = "Avg elapsed time (start to end)"

    if total_unfiltered and total_unfiltered.get("total_events", 0) > metrics["total_events"]:
        sub1 = f"Filtered from {total_unfiltered['total_patient_journeys']:,} total"
        sub2 = f"Filtered from {total_unfiltered['total_events']:,} total"
        sub3 = f"Filtered from {total_unfiltered['unique_activities']:,} total"
        sub4 = f"Filtered (Total: {total_unfiltered.get('avg_journey_duration', '0.0 hrs')})"

    with col1:
        st.markdown(
            f"""
            <div class="kpi-card" style="border-left-color: #14B8A6;">
                <div class="kpi-icon-pill" style="background: #F0FDFA; color: #0D9488;">👥</div>
                <div class="kpi-title">Total Patient Journeys</div>
                <div class="kpi-value">{patient_val}</div>
                <div class="kpi-subtext">{sub1}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            f"""
            <div class="kpi-card" style="border-left-color: #142B4A;">
                <div class="kpi-icon-pill" style="background: #F1F5F9; color: #142B4A;">📋</div>
                <div class="kpi-title">Total Events</div>
                <div class="kpi-value">{events_val}</div>
                <div class="kpi-subtext">{sub2}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            f"""
            <div class="kpi-card" style="border-left-color: #3B82F6;">
                <div class="kpi-icon-pill" style="background: #EFF6FF; color: #2563EB;">🩺</div>
                <div class="kpi-title">Unique Activities</div>
                <div class="kpi-value">{act_val}</div>
                <div class="kpi-subtext">{sub3}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with col4:
        st.markdown(
            f"""
            <div class="kpi-card" style="border-left-color: #F59E0B;">
                <div class="kpi-icon-pill" style="background: #FFFBEB; color: #D97706;">⏱️</div>
                <div class="kpi-title">Avg Journey Duration</div>
                <div class="kpi-value">{duration_val}</div>
                <div class="kpi-subtext">{sub4}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_exclusion_notice(stats: Optional[Dict[str, Any]]):
    """Report excluded records cleanly without hiding them."""
    if not stats or stats.get("excluded_rows", 0) == 0:
        return

    excluded = stats["excluded_rows"]
    valid = stats["valid_rows"]
    total = stats["total_rows"]
    reasons = []
    if stats.get("missing_case_id", 0) > 0:
        reasons.append(f"{stats['missing_case_id']} missing patient/case ID")
    if stats.get("missing_activity", 0) > 0:
        reasons.append(f"{stats['missing_activity']} missing activity name")
    if stats.get("invalid_timestamp", 0) > 0:
        reasons.append(f"{stats['invalid_timestamp']} invalid timestamp")

    reason_str = ", ".join(reasons) if reasons else "data quality issues"

    st.warning(
        f"⚠️ **{excluded:,} invalid record(s) excluded** from analysis ({reason_str}). "
        f"Retained **{valid:,}** valid records out of **{total:,}** total rows. "
        "Inspect excluded rows in the Data Explorer tab.",
        icon="⚠️",
    )


def render_activity_frequency_chart(freq_df: pd.DataFrame):
    """Render interactive activity frequency bar chart using Plotly if available, Altair fallback."""
    if freq_df.empty:
        st.info("No activity data available to visualize.")
        return

    sorted_df = freq_df.sort_values(by="count", ascending=True).copy()

    if HAS_PLOTLY:
        fig = px.bar(
            sorted_df,
            x="count",
            y="activity",
            orientation="h",
            text="count",
            labels={"count": "Number of Events", "activity": "Clinical Activity"},
            title="",
            color="count",
            color_continuous_scale=[
                [0.0, "#99F6E4"],
                [0.4, "#14B8A6"],
                [0.8, "#0F766E"],
                [1.0, "#142B4A"],
            ],
        )
        fig.update_layout(
            font_family="Inter, -apple-system, sans-serif",
            font_color="#1E293B",
            yaxis_title="",
            xaxis_title="Event Count",
            margin=dict(l=20, r=30, t=10, b=30),
            height=max(360, len(sorted_df) * 30),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            coloraxis_showscale=False,
            xaxis=dict(
                showgrid=True,
                gridcolor="#E2E8F0",
                zeroline=False,
            ),
            yaxis=dict(
                showgrid=False,
                categoryorder="total ascending",
            ),
        )
        fig.update_traces(
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Event Count: %{x:,}<extra></extra>",
            marker=dict(line=dict(width=0)),
        )
        st.plotly_chart(fig, width="stretch")
    else:
        chart = (
            alt.Chart(sorted_df)
            .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
            .encode(
                x=alt.X("count:Q", title="Event Count", axis=alt.Axis(grid=True, gridColor="#E2E8F0")),
                y=alt.Y("activity:N", sort="-x", title=None),
                color=alt.Color(
                    "count:Q",
                    scale=alt.Scale(range=["#99F6E4", "#14B8A6", "#142B4A"]),
                    legend=None,
                ),
                tooltip=[
                    alt.Tooltip("activity:N", title="Clinical Activity"),
                    alt.Tooltip("count:Q", title="Occurrences", format=","),
                    alt.Tooltip("percentage:Q", title="Share (%)", format=".1f"),
                ],
            )
            .properties(
                height=max(360, len(sorted_df) * 30),
            )
            .configure_view(strokeWidth=0)
            .interactive()
        )
        st.altair_chart(chart, width="stretch")


def render_patient_timeline(patient_df: pd.DataFrame, case_id: str):
    """Render a clean, chronological vertical timeline for a single patient journey."""
    if patient_df.empty:
        st.info("No activity records available for this patient.")
        return

    sorted_p = patient_df.sort_values(by="timestamp").reset_index(drop=True)
    total_events = len(sorted_p)

    st.markdown(
        f"""
        <div style="margin: 0.5rem 0 1rem 0;">
            <span style="font-size: 1.1rem; font-weight: 700; color: #142B4A;">
                Chronological Care Trajectory: Patient {case_id}
            </span>
            <span style="font-size: 0.85rem; color: #64748B; margin-left: 0.5rem;">
                ({total_events} recorded procedures from admission to discharge)
            </span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    timeline_items_html = []
    timestamps = sorted_p["timestamp"].tolist()
    activities = sorted_p["activity"].tolist()

    for idx, (act, ts) in enumerate(zip(activities, timestamps)):
        ts_str = ts.strftime("%Y-%m-%d %H:%M:%S UTC") if hasattr(ts, "strftime") else str(ts)

        if idx == 0:
            badge_class = "timeline-badge timeline-badge-first"
            badge_icon = "🏁"
            stage_label = '<span style="font-size: 0.72rem; font-weight: 700; color: #0F766E; background: #CCFBF1; padding: 0.15rem 0.45rem; border-radius: 4px;">ENTRY / ADMISSION</span>'
            delta_str = "Initial Entry"
        elif idx == total_events - 1:
            badge_class = "timeline-badge timeline-badge-last"
            badge_icon = "🏁"
            stage_label = '<span style="font-size: 0.72rem; font-weight: 700; color: #142B4A; background: #E2E8F0; padding: 0.15rem 0.45rem; border-radius: 4px;">EXIT / DISCHARGE</span>'
            prev_ts = timestamps[idx - 1]
            elapsed_sec = max(0.0, (ts - prev_ts).total_seconds())
            delta_str = f"+{format_elapsed_seconds(elapsed_sec)} from previous step"
        else:
            badge_class = "timeline-badge timeline-badge-intermediate"
            badge_icon = f"{idx + 1}"
            stage_label = f'<span style="font-size: 0.72rem; font-weight: 600; color: #64748B; background: #F1F5F9; padding: 0.15rem 0.45rem; border-radius: 4px;">STAGE {idx + 1}</span>'
            prev_ts = timestamps[idx - 1]
            elapsed_sec = max(0.0, (ts - prev_ts).total_seconds())
            delta_str = f"+{format_elapsed_seconds(elapsed_sec)} from previous step"

        item_html = f"""
        <div class="timeline-item">
            <div class="{badge_class}">{badge_icon}</div>
            <div class="timeline-card-content">
                <div class="timeline-title-row">
                    <div style="display: flex; align-items: center; gap: 0.5rem;">
                        <span class="timeline-act-name">{act}</span>
                        {stage_label}
                    </div>
                    <span class="timeline-time">🕒 {ts_str}</span>
                </div>
                <div>
                    <span class="timeline-delta">⏱️ {delta_str}</span>
                </div>
            </div>
        </div>
        """
        timeline_items_html.append(item_html)

    timeline_full_html = f"""
    <div class="timeline-wrapper">
        {''.join(timeline_items_html)}
    </div>
    """
    st.markdown(timeline_full_html, unsafe_allow_html=True)


def format_elapsed_seconds(seconds: float) -> str:
    """Format duration in seconds into a human-readable string."""
    if seconds <= 0:
        return "0 mins"
    days = seconds / 86400.0
    if days >= 1.0:
        return f"{days:.1f} days"
    hours = seconds / 3600.0
    if hours >= 1.0:
        return f"{hours:.1f} hrs"
    minutes = seconds / 60.0
    return f"{minutes:.1f} mins"


def render_duration_distribution_chart(valid_df: pd.DataFrame):
    """Render patient journey duration distribution histogram."""
    if valid_df.empty:
        return

    # Calculate duration per case_id in hours
    case_spans = valid_df.groupby("case_id")["timestamp"].agg(["min", "max"])
    durations = (case_spans["max"] - case_spans["min"]).dt.total_seconds() / 3600.0
    dur_df = pd.DataFrame({"duration_hours": durations}).reset_index()

    if HAS_PLOTLY:
        fig = px.histogram(
            dur_df,
            x="duration_hours",
            nbins=25,
            labels={"duration_hours": "Journey Duration (Hours)"},
            title="Patient Pathway Duration Distribution",
            color_discrete_sequence=["#14B8A6"],
        )
        fig.update_layout(
            font_family="Inter, -apple-system, sans-serif",
            font_color="#1E293B",
            margin=dict(l=20, r=20, t=40, b=20),
            height=300,
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            yaxis_title="Number of Patients",
            xaxis_title="Elapsed Duration (Hours)",
            xaxis=dict(showgrid=True, gridcolor="#E2E8F0"),
            yaxis=dict(showgrid=True, gridcolor="#E2E8F0"),
        )
        st.plotly_chart(fig, width="stretch")
    else:
        chart = (
            alt.Chart(dur_df)
            .mark_bar(color="#14B8A6", cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
            .encode(
                x=alt.X("duration_hours:Q", bin=alt.Bin(maxbins=25), title="Journey Duration (Hours)"),
                y=alt.Y("count():Q", title="Number of Patients"),
                tooltip=[
                    alt.Tooltip("count():Q", title="Patient Count"),
                ],
            )
            .properties(height=300, title="Patient Pathway Duration Distribution")
            .configure_view(strokeWidth=0)
            .interactive()
        )
        st.altair_chart(chart, width="stretch")


def render_coming_soon(page_name: str, expected_milestone: str, description: str):
    """Render consistent, professional placeholder for unbuilt milestone pages."""
    st.markdown(
        f"""
        <div class="coming-soon-card">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🚧</div>
            <h2 style="color: #142B4A; margin-bottom: 0.5rem;">{page_name}</h2>
            <div style="color: #14B8A6; font-weight: 600; margin-bottom: 1rem;">
                Scheduled for {expected_milestone}
            </div>
            <p style="color: #64748B; font-size: 0.95rem; max-width: 440px; margin: 0 auto; line-height: 1.5;">
                {description}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_dfg_metrics(dfg_results: Dict[str, Any]):
    """Render summary metrics for the discovered process map."""
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Discovered Activities", len(dfg_results.get("activities", [])))
    with c2:
        st.metric("Discovered Transitions", f"{dfg_results.get('total_transitions', 0):,}")
    with c3:
        st.metric("Entry Points (Start)", len(dfg_results.get("start_activities", {})))
    with c4:
        st.metric("Exit Points (End)", len(dfg_results.get("end_activities", {})))


def render_bottleneck_kpis(summary: Dict[str, Any]):
    """Render the 4 KPI cards for bottleneck waiting time metrics."""
    c1, c2, c3, c4 = st.columns(4)
    top_b = summary.get("top_bottleneck")

    top_name = top_b["transition"] if top_b else "None Detected"
    top_time = top_b["avg_duration_str"] if top_b else "0.0 mins"
    top_cases = f"{top_b['cases_affected']:,}" if top_b else "0"
    overall_avg = summary.get("overall_avg_duration_str", "0.0 mins")

    with c1:
        st.markdown(
            f"""
            <div class="kpi-card" style="border-left-color: #EF4444;">
                <div class="kpi-icon-pill" style="background: #FEF2F2; color: #DC2626;">🚨</div>
                <div class="kpi-title">Worst Bottleneck Transition</div>
                <div class="kpi-value" style="font-size: 1.15rem; word-break: break-word;">{top_name}</div>
                <div class="kpi-subtext">Highest average delay between clinical steps</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            f"""
            <div class="kpi-card" style="border-left-color: #F97316;">
                <div class="kpi-icon-pill" style="background: #FFF7ED; color: #EA580C;">⏳</div>
                <div class="kpi-title">Worst Avg Waiting Time</div>
                <div class="kpi-value" style="color: #C2410C;">{top_time}</div>
                <div class="kpi-subtext">Median: {top_b['median_duration_str'] if top_b else '0.0 mins'}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c3:
        st.markdown(
            f"""
            <div class="kpi-card" style="border-left-color: #6366F1;">
                <div class="kpi-icon-pill" style="background: #EEF2FF; color: #4F46E5;">👥</div>
                <div class="kpi-title">Patients Affected (Bottleneck)</div>
                <div class="kpi-value">{top_cases}</div>
                <div class="kpi-subtext">Patients delayed by #1 bottleneck</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c4:
        st.markdown(
            f"""
            <div class="kpi-card" style="border-left-color: #14B8A6;">
                <div class="kpi-icon-pill" style="background: #F0FDFA; color: #0D9488;">⏱️</div>
                <div class="kpi-title">Overall Avg Step Waiting Time</div>
                <div class="kpi-value">{overall_avg}</div>
                <div class="kpi-subtext">Across {summary.get('total_transitions', 0):,} total step transitions</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_bottleneck_highlight_card(top_b: Optional[Dict[str, Any]]):
    """Render an alert highlight banner for the primary bottleneck."""
    if not top_b:
        return
    st.markdown(
        f"""
        <div class="bottleneck-banner">
            <div class="bottleneck-banner-title">
                <span>🚨 Primary Clinical Bottleneck Identified:</span>
                <span class="bottleneck-tag">
                    {top_b['transition']}
                </span>
            </div>
            <div class="bottleneck-banner-desc">
                Patients experience an average waiting time of <b>{top_b['avg_duration_str']}</b>
                (median <b>{top_b['median_duration_str']}</b>) across <b>{top_b['occurrence_count']:,}</b> recorded instances,
                impacting <b>{top_b['cases_affected']:,}</b> unique patient pathways.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_bottleneck_chart(transitions_df: pd.DataFrame, top_n: int = 10):
    """Render horizontal bar chart comparing average waiting times across transitions."""
    if transitions_df is None or transitions_df.empty:
        st.info("No transition waiting time data available to display.")
        return

    top_df = transitions_df.head(top_n).copy()
    top_df = top_df.sort_values(by="avg_duration_seconds", ascending=True)

    max_sec = top_df["avg_duration_seconds"].max()
    if max_sec >= 86400:
        top_df["display_value"] = (top_df["avg_duration_seconds"] / 86400.0).round(2)
        unit_label = "Days"
    else:
        top_df["display_value"] = (top_df["avg_duration_seconds"] / 3600.0).round(2)
        unit_label = "Hours"

    colors = ["#EF4444" if i == len(top_df) - 1 else "#14B8A6" for i in range(len(top_df))]

    if HAS_PLOTLY:
        fig = px.bar(
            top_df,
            x="display_value",
            y="transition",
            orientation="h",
            text="avg_duration_str",
            labels={"display_value": f"Average Waiting Time ({unit_label})", "transition": "Process Transition"},
            title=f"Top {len(top_df)} Clinical Pathway Bottlenecks (Average Waiting Time)",
        )
        fig.update_traces(
            marker_color=colors,
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Average Waiting Time: %{text}<br>Duration: %{x} " + unit_label + "<extra></extra>",
        )
        fig.update_layout(
            font_family="Inter, -apple-system, sans-serif",
            font_color="#1E293B",
            margin=dict(l=20, r=40, t=40, b=20),
            height=max(360, len(top_df) * 34),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis_title=f"Average Waiting Time ({unit_label})",
            yaxis_title="Process Transition",
            xaxis=dict(showgrid=True, gridcolor="#E2E8F0"),
            yaxis=dict(showgrid=False),
        )
        st.plotly_chart(fig, width="stretch")
    else:
        chart = (
            alt.Chart(top_df)
            .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
            .encode(
                x=alt.X("display_value:Q", title=f"Average Waiting Time ({unit_label})", axis=alt.Axis(grid=True, gridColor="#E2E8F0")),
                y=alt.Y("transition:N", sort="-x", title="Process Transition"),
                color=alt.Color("display_value:Q", scale=alt.Scale(range=["#14B8A6", "#EF4444"]), legend=None),
                tooltip=[
                    alt.Tooltip("transition:N", title="Transition"),
                    alt.Tooltip("avg_duration_str:N", title="Avg Waiting Time"),
                    alt.Tooltip("occurrence_count:Q", title="Occurrences"),
                    alt.Tooltip("cases_affected:Q", title="Patients Affected"),
                ],
            )
            .properties(
                title=f"Top {len(top_df)} Clinical Pathway Bottlenecks",
                height=max(360, len(top_df) * 34),
            )
            .configure_view(strokeWidth=0)
            .interactive()
        )
        st.altair_chart(chart, width="stretch")
