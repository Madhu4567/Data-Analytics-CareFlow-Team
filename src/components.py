"""UI Components for CareFlow Dashboard.

Provides reusable presentation components:
- Header and navigation banners
- Healthcare KPI metric cards
- Activity frequency distribution charts (Plotly / Altair)
- Exclusion warnings and data quality banners
- Coming soon placeholders
"""

from __future__ import annotations

from typing import Any, Dict, Optional
import pandas as pd
import streamlit as st

try:
    import plotly.express as px
    HAS_PLOTLY = True
except ImportError:
    HAS_PLOTLY = False

import altair as alt


def inject_custom_styles():
    """Inject custom CSS for clean healthcare analytics styling."""
    st.markdown(
        """
        <style>
        /* Modern Healthcare Analytics Theme */
        .main-header {
            padding: 0.5rem 0 1.25rem 0;
            border-bottom: 1px solid rgba(13, 148, 136, 0.2);
            margin-bottom: 1.5rem;
        }
        .app-title {
            font-size: 2.1rem;
            font-weight: 700;
            color: #0f172a;
            margin: 0;
            display: flex;
            align-items: center;
            gap: 0.6rem;
        }
        .app-subtitle {
            font-size: 1.05rem;
            color: #0d9488;
            font-weight: 500;
            margin-top: 0.25rem;
            letter-spacing: 0.02em;
        }
        .kpi-container {
            display: flex;
            gap: 1rem;
            margin-bottom: 1.5rem;
        }
        .kpi-card {
            background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
            border: 1px solid #e2e8f0;
            border-left: 4px solid #0d9488;
            border-radius: 8px;
            padding: 1.1rem 1.25rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.05);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
        }
        .kpi-card:hover {
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.08);
            transform: translateY(-1px);
        }
        .kpi-title {
            font-size: 0.82rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #64748b;
            font-weight: 600;
            margin-bottom: 0.35rem;
        }
        .kpi-value {
            font-size: 1.9rem;
            font-weight: 700;
            color: #0f172a;
            line-height: 1.1;
        }
        .kpi-subtext {
            font-size: 0.78rem;
            color: #94a3b8;
            margin-top: 0.35rem;
        }
        .badge-synthetic {
            background-color: #fef3c7;
            color: #92400e;
            padding: 0.3rem 0.6rem;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 600;
            border: 1px solid #fde68a;
            display: inline-block;
        }
        .badge-default {
            background-color: #ccfbf1;
            color: #115e59;
            padding: 0.3rem 0.6rem;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 600;
            border: 1px solid #99f6e4;
            display: inline-block;
        }
        .badge-uploaded {
            background-color: #e0e7ff;
            color: #3730a3;
            padding: 0.3rem 0.6rem;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: 600;
            border: 1px solid #c7d2fe;
            display: inline-block;
        }
        .coming-soon-card {
            background: #f8fafc;
            border: 2px dashed #cbd5e1;
            border-radius: 12px;
            padding: 3rem 2rem;
            text-align: center;
            margin: 2rem auto;
            max-width: 600px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_header(source_name: str, source_type: str = "default"):
    """Render CareFlow title, subtitle, and active dataset badge."""
    inject_custom_styles()
    
    badge_html = ""
    if source_type == "synthetic":
        badge_html = '<span class="badge-synthetic">⚠️ Synthetic Demo Dataset</span>'
    elif source_type == "uploaded":
        badge_html = f'<span class="badge-uploaded">📁 Uploaded File: {source_name}</span>'
    else:
        badge_html = f'<span class="badge-default">🏥 Dataset: {source_name}</span>'

    st.markdown(
        f"""
        <div class="main-header">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 0.5rem;">
                <div>
                    <h1 class="app-title">CareFlow</h1>
                    <div class="app-subtitle">Clinical Pathway Process Mining</div>
                </div>
                <div style="margin-top: 0.4rem;">
                    {badge_html}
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
            <div class="kpi-card" style="border-left-color: #0d9488;">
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
            <div class="kpi-card" style="border-left-color: #2563eb;">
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
            <div class="kpi-card" style="border-left-color: #6366f1;">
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
            <div class="kpi-card" style="border-left-color: #f59e0b;">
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

    if HAS_PLOTLY:
        fig = px.bar(
            freq_df,
            x="count",
            y="activity",
            orientation="h",
            text="count",
            labels={"count": "Number of Events", "activity": "Activity Name"},
            title="Activity Frequency Distribution",
            color="count",
            color_continuous_scale="Teal",
        )
        fig.update_layout(
            yaxis={"categoryorder": "total ascending"},
            xaxis_title="Event Count",
            yaxis_title="Clinical Activity",
            margin=dict(l=20, r=20, t=40, b=20),
            height=max(360, len(freq_df) * 28),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            coloraxis_showscale=False,
        )
        fig.update_traces(
            textposition="outside",
            hovertemplate="<b>%{y}</b><br>Count: %{x:,}<extra></extra>",
        )
        st.plotly_chart(fig, width="stretch")
    else:
        # Altair implementation
        chart = (
            alt.Chart(freq_df)
            .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
            .encode(
                x=alt.X("count:Q", title="Event Count", axis=alt.Axis(grid=True)),
                y=alt.Y("activity:N", sort="-x", title="Activity"),
                color=alt.Color(
                    "count:Q",
                    scale=alt.Scale(scheme="tealblues"),
                    legend=None,
                ),
                tooltip=[
                    alt.Tooltip("activity:N", title="Clinical Activity"),
                    alt.Tooltip("count:Q", title="Occurrences", format=","),
                    alt.Tooltip("percentage:Q", title="Share (%)", format=".1f"),
                ],
            )
            .properties(
                title="Activity Frequency Distribution",
                height=max(360, len(freq_df) * 28),
            )
            .interactive()
        )
        st.altair_chart(chart, width="stretch")


def render_coming_soon(page_name: str, expected_milestone: str, description: str):
    """Render consistent, professional placeholder for unbuilt milestone pages."""
    st.markdown(
        f"""
        <div class="coming-soon-card">
            <div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🚧</div>
            <h2 style="color: #0f172a; margin-bottom: 0.5rem;">{page_name}</h2>
            <div style="color: #0d9488; font-weight: 600; margin-bottom: 1rem;">
                Scheduled for {expected_milestone}
            </div>
            <p style="color: #64748b; font-size: 0.95rem; max-width: 440px; margin: 0 auto; line-height: 1.5;">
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
