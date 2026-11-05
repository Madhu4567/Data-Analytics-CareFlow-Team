"""UI Components for CareFlow Dashboard.

Theme: Modern & Tech-Forward
- Background: Deep Navy (#0A192F / #0F172A)
- Card Containers: Sleek Deep Navy (#112240)
- Accents: Soft Mint Green (#64FFDA)
- Text: Crisp White (#F8FAFC) & Soft Cyan-Slate (#8892B0)
- Borders: Subtle Slate Navy (#233554)
- Success: Mint Green (#64FFDA)
- Warning: Amber (#FBBF24)
- Error / Delay: Soft Red / Crimson (#FF5370 / #EF4444)
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple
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
    """Inject custom CSS for modern & tech-forward Deep Navy and Soft Mint styling."""
    st.markdown(
        """
        <style>
        /* CareFlow Modern & Tech-Forward Theme */
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        html, body, [class*="css"] {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            color: #F8FAFC;
        }

        .stApp {
            background-color: #0A192F;
            color: #F8FAFC;
        }

        /* Sidebar Styling */
        section[data-testid="stSidebar"] {
            background-color: #0F172A !important;
            border-right: 1px solid #1E293B !important;
            box-shadow: 2px 0 12px rgba(2, 12, 27, 0.7);
        }

        section[data-testid="stSidebar"] .stMarkdown h2, 
        section[data-testid="stSidebar"] .stMarkdown h3 {
            color: #F8FAFC;
            font-weight: 700;
        }

        /* Main Header Banner */
        .main-header {
            background: #112240;
            border: 1px solid #233554;
            border-left: 5px solid #64FFDA;
            border-radius: 12px;
            padding: 1.25rem 1.75rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 4px 20px rgba(2, 12, 27, 0.6);
        }
        .app-title {
            font-size: 1.95rem;
            font-weight: 700;
            color: #F8FAFC;
            margin: 0;
            display: flex;
            align-items: center;
            gap: 0.65rem;
            letter-spacing: -0.02em;
        }
        .app-subtitle {
            font-size: 0.95rem;
            color: #64FFDA;
            font-weight: 600;
            margin-top: 0.25rem;
            letter-spacing: 0.01em;
        }
        .app-desc {
            font-size: 0.85rem;
            color: #8892B0;
            margin-top: 0.4rem;
            line-height: 1.45;
        }

        /* Status & Source Badges */
        .badge-synthetic {
            background-color: rgba(245, 158, 11, 0.15);
            color: #FBBF24;
            padding: 0.35rem 0.75rem;
            border-radius: 6px;
            font-size: 0.78rem;
            font-weight: 600;
            border: 1px solid rgba(245, 158, 11, 0.4);
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
        }
        .badge-default {
            background-color: rgba(100, 255, 218, 0.12);
            color: #64FFDA;
            padding: 0.35rem 0.75rem;
            border-radius: 6px;
            font-size: 0.78rem;
            font-weight: 600;
            border: 1px solid rgba(100, 255, 218, 0.35);
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
        }
        .badge-uploaded {
            background-color: rgba(56, 189, 248, 0.15);
            color: #38BDF8;
            padding: 0.35rem 0.75rem;
            border-radius: 6px;
            font-size: 0.78rem;
            font-weight: 600;
            border: 1px solid rgba(56, 189, 248, 0.4);
            display: inline-flex;
            align-items: center;
            gap: 0.35rem;
        }
        .badge-status-pill {
            background-color: rgba(100, 255, 218, 0.12);
            color: #64FFDA;
            padding: 0.25rem 0.65rem;
            border-radius: 9999px;
            font-size: 0.75rem;
            font-weight: 600;
            border: 1px solid rgba(100, 255, 218, 0.35);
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
            background: #112240;
            border: 1px solid #233554;
            border-left: 4px solid #64FFDA;
            border-radius: 10px;
            padding: 1.15rem 1.3rem;
            box-shadow: 0 4px 16px rgba(2, 12, 27, 0.5);
            transition: transform 0.15s ease, box-shadow 0.15s ease;
            height: 100%;
        }
        .kpi-card:hover {
            box-shadow: 0 6px 20px rgba(100, 255, 218, 0.15);
            transform: translateY(-2px);
        }
        .kpi-icon-pill {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            width: 36px;
            height: 36px;
            border-radius: 8px;
            font-size: 1.15rem;
            margin-bottom: 0.4rem;
        }
        .kpi-title {
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #8892B0;
            font-weight: 600;
            margin-bottom: 0.3rem;
        }
        .kpi-value {
            font-size: 1.95rem;
            font-weight: 700;
            color: #F8FAFC;
            line-height: 1.15;
        }
        .kpi-subtext {
            font-size: 0.78rem;
            color: #8892B0;
            margin-top: 0.35rem;
            line-height: 1.35;
        }

        /* Sidebar Info Card */
        .sidebar-brand {
            padding: 0.75rem 0.25rem 1.1rem 0.25rem;
            border-bottom: 1px solid #1E293B;
            margin-bottom: 1rem;
        }
        .sidebar-brand-title {
            color: #F8FAFC;
            font-weight: 700;
            font-size: 1.35rem;
            margin: 0;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }
        .sidebar-brand-sub {
            color: #64FFDA;
            font-size: 0.8rem;
            font-weight: 600;
            margin-top: 0.15rem;
            letter-spacing: 0.02em;
        }
        .sidebar-brand-tag {
            display: inline-block;
            background: rgba(100, 255, 218, 0.12);
            color: #64FFDA;
            border: 1px solid rgba(100, 255, 218, 0.3);
            padding: 0.15rem 0.45rem;
            border-radius: 4px;
            font-size: 0.68rem;
            font-weight: 600;
            margin-top: 0.35rem;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }
        .sidebar-card {
            background: #112240;
            border: 1px solid #233554;
            border-radius: 8px;
            padding: 0.75rem 0.9rem;
            margin-bottom: 0.65rem;
        }
        .sidebar-card-label {
            font-size: 0.7rem;
            text-transform: uppercase;
            letter-spacing: 0.04em;
            color: #8892B0;
            font-weight: 600;
        }
        .sidebar-card-val {
            font-size: 1.15rem;
            font-weight: 700;
            color: #F8FAFC;
            margin-top: 0.15rem;
        }

        /* Bottleneck Highlight Alert Card */
        .bottleneck-banner {
            background: rgba(239, 68, 68, 0.12);
            border: 1px solid rgba(239, 68, 68, 0.4);
            border-left: 5px solid #EF4444;
            border-radius: 10px;
            padding: 1.1rem 1.35rem;
            margin: 1.15rem 0 1.5rem 0;
            box-shadow: 0 4px 16px rgba(239, 68, 68, 0.15);
        }
        .bottleneck-banner-title {
            display: flex;
            align-items: center;
            flex-wrap: wrap;
            gap: 0.5rem;
            color: #FCA5A5;
            font-weight: 700;
            font-size: 1.05rem;
        }
        .bottleneck-tag {
            color: #EF4444;
            font-family: monospace;
            background: rgba(239, 68, 68, 0.2);
            padding: 0.2rem 0.6rem;
            border-radius: 5px;
            font-size: 0.95rem;
            font-weight: 600;
            border: 1px solid rgba(239, 68, 68, 0.4);
        }
        .bottleneck-banner-desc {
            margin-top: 0.45rem;
            color: #E2E8F0;
            font-size: 0.9rem;
            line-height: 1.5;
        }

        /* Vertical Patient Timeline */
        .timeline-wrapper {
            position: relative;
            padding-left: 2.2rem;
            margin: 1.25rem 0;
            border-left: 2px solid #233554;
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
            color: #0A192F;
        }
        .timeline-badge-first {
            background-color: #64FFDA;
            box-shadow: 0 0 12px rgba(100, 255, 218, 0.5);
        }
        .timeline-badge-intermediate {
            background-color: #233554;
            color: #64FFDA;
            border: 1px solid #64FFDA;
            box-shadow: 0 0 6px rgba(100, 255, 218, 0.2);
        }
        .timeline-badge-last {
            background-color: #F8FAFC;
            box-shadow: 0 0 12px rgba(248, 250, 252, 0.5);
        }
        .timeline-card-content {
            background: #112240;
            border: 1px solid #233554;
            border-radius: 8px;
            padding: 0.85rem 1.15rem;
            box-shadow: 0 4px 12px rgba(2, 12, 27, 0.4);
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
            color: #F8FAFC;
        }
        .timeline-time {
            font-size: 0.8rem;
            color: #8892B0;
            font-weight: 500;
        }
        .timeline-delta {
            font-size: 0.75rem;
            color: #64FFDA;
            background: rgba(100, 255, 218, 0.12);
            padding: 0.15rem 0.45rem;
            border-radius: 4px;
            border: 1px solid rgba(100, 255, 218, 0.3);
            font-weight: 600;
            display: inline-block;
            margin-top: 0.35rem;
        }

        /* Coming Soon Card */
        .coming-soon-card {
            background: #112240;
            border: 2px dashed #233554;
            border-radius: 12px;
            padding: 3rem 2rem;
            text-align: center;
            margin: 2rem auto;
            max-width: 600px;
        }

        /* Streamlit UI Polish */
        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
            border-bottom: 2px solid #233554;
            background-color: transparent;
        }
        .stTabs [data-baseweb="tab"] {
            padding: 8px 16px;
            font-weight: 600;
            color: #8892B0;
            border-radius: 6px 6px 0 0;
        }
        .stTabs [aria-selected="true"] {
            color: #64FFDA !important;
            border-bottom-color: #64FFDA !important;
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
            <div class="sidebar-brand-tag">Tech-Forward Healthcare Analytics</div>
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
        '<p style="font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 700; color: #64FFDA; margin-bottom: 0.5rem;">📊 Dataset Intelligence</p>',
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
            val_color = "#64FFDA"
        else:
            val_status = f"⚠️ {excluded_rows:,} Excluded ({clean_pct:.1f}% Clean)"
            val_color = "#FBBF24"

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

    header_html = (
        f'<div class="main-header">'
        f'<div style="display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap; gap: 0.75rem;">'
        f'<div>'
        f'<h1 class="app-title"><span>🏥</span> CareFlow Dashboard</h1>'
        f'<div class="app-subtitle">Clinical Pathway Intelligence & Hospital Workflow Analytics</div>'
        f'<div class="app-desc">Enterprise clinical process mining platform analyzing patient pathways, transit delays, and workflow bottlenecks across hospital departments.</div>'
        f'</div>'
        f'<div style="display: flex; flex-direction: column; align-items: flex-end; gap: 0.4rem; margin-top: 0.2rem;">'
        f'<div>{badge_html}</div>'
        f'<div>{status_pill}</div>'
        f'</div>'
        f'</div>'
        f'</div>'
    )
    st.markdown(header_html, unsafe_allow_html=True)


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
            f'<div class="kpi-card" style="border-left-color: #64FFDA;">'
            f'<div class="kpi-icon-pill" style="background: rgba(100, 255, 218, 0.12); color: #64FFDA;">👥</div>'
            f'<div class="kpi-title">Total Patient Journeys</div>'
            f'<div class="kpi-value">{patient_val}</div>'
            f'<div class="kpi-subtext">{sub1}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            f'<div class="kpi-card" style="border-left-color: #38BDF8;">'
            f'<div class="kpi-icon-pill" style="background: rgba(56, 189, 248, 0.12); color: #38BDF8;">📋</div>'
            f'<div class="kpi-title">Total Events</div>'
            f'<div class="kpi-value">{events_val}</div>'
            f'<div class="kpi-subtext">{sub2}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with col3:
        st.markdown(
            f'<div class="kpi-card" style="border-left-color: #818CF8;">'
            f'<div class="kpi-icon-pill" style="background: rgba(129, 140, 248, 0.12); color: #818CF8;">🩺</div>'
            f'<div class="kpi-title">Unique Activities</div>'
            f'<div class="kpi-value">{act_val}</div>'
            f'<div class="kpi-subtext">{sub3}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with col4:
        st.markdown(
            f'<div class="kpi-card" style="border-left-color: #FBBF24;">'
            f'<div class="kpi-icon-pill" style="background: rgba(251, 191, 36, 0.12); color: #FBBF24;">⏱️</div>'
            f'<div class="kpi-title">Avg Journey Duration</div>'
            f'<div class="kpi-value">{duration_val}</div>'
            f'<div class="kpi-subtext">{sub4}</div>'
            f'</div>',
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
                [0.0, "#112240"],
                [0.4, "#14B8A6"],
                [1.0, "#64FFDA"],
            ],
        )
        fig.update_layout(
            font_family="Inter, -apple-system, sans-serif",
            font_color="#F8FAFC",
            yaxis_title="",
            xaxis_title="Event Count",
            margin=dict(l=20, r=30, t=10, b=30),
            height=max(360, len(sorted_df) * 30),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            coloraxis_showscale=False,
            xaxis=dict(
                showgrid=True,
                gridcolor="#233554",
                zeroline=False,
                tickfont=dict(color="#8892B0"),
            ),
            yaxis=dict(
                showgrid=False,
                categoryorder="total ascending",
                tickfont=dict(color="#F8FAFC"),
            ),
        )
        fig.update_traces(
            textposition="outside",
            textfont=dict(color="#64FFDA"),
            hovertemplate="<b>%{y}</b><br>Event Count: %{x:,}<extra></extra>",
            marker=dict(line=dict(width=0)),
        )
        st.plotly_chart(fig, width="stretch")
    else:
        chart = (
            alt.Chart(sorted_df)
            .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
            .encode(
                x=alt.X("count:Q", title="Event Count", axis=alt.Axis(grid=True, gridColor="#233554", labelColor="#8892B0", titleColor="#F8FAFC")),
                y=alt.Y("activity:N", sort="-x", title=None, axis=alt.Axis(labelColor="#F8FAFC")),
                color=alt.Color(
                    "count:Q",
                    scale=alt.Scale(range=["#14B8A6", "#64FFDA"]),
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


def render_activity_donut_chart(freq_df: pd.DataFrame, top_n: int = 7):
    """Render interactive donut chart of activity distribution."""
    if freq_df.empty:
        return

    top_df = freq_df.head(top_n).copy()
    other_count = freq_df["count"].iloc[top_n:].sum() if len(freq_df) > top_n else 0
    if other_count > 0:
        other_row = pd.DataFrame([{"activity": "Other Activities", "count": other_count, "percentage": (other_count / freq_df["count"].sum()) * 100}])
        top_df = pd.concat([top_df, other_row], ignore_index=True)

    colors = ["#64FFDA", "#38BDF8", "#818CF8", "#2DD4BF", "#FBBF24", "#F472B6", "#94A3B8", "#475569"]

    if HAS_PLOTLY:
        fig = go.Figure(
            data=[
                go.Pie(
                    labels=top_df["activity"],
                    values=top_df["count"],
                    hole=0.6,
                    textinfo="percent",
                    textfont=dict(color="#F8FAFC"),
                    hoverinfo="label+value+percent",
                    marker=dict(colors=colors[: len(top_df)], line=dict(color="#0A192F", width=2)),
                )
            ]
        )
        fig.update_layout(
            font_family="Inter, -apple-system, sans-serif",
            font_color="#F8FAFC",
            margin=dict(l=20, r=20, t=20, b=20),
            height=300,
            showlegend=True,
            legend=dict(orientation="h", yanchor="bottom", y=-0.3, xanchor="center", x=0.5, font=dict(color="#8892B0")),
            paper_bgcolor="rgba(0,0,0,0)",
        )
        st.plotly_chart(fig, width="stretch")
    else:
        chart = (
            alt.Chart(top_df)
            .mark_arc(innerRadius=55)
            .encode(
                theta=alt.Theta("count:Q"),
                color=alt.Color("activity:N", scale=alt.Scale(range=colors[: len(top_df)])),
                tooltip=[
                    alt.Tooltip("activity:N", title="Activity"),
                    alt.Tooltip("count:Q", title="Events", format=","),
                    alt.Tooltip("percentage:Q", title="Share (%)", format=".1f"),
                ],
            )
            .properties(height=300)
        )
        st.altair_chart(chart, width="stretch")


def render_activity_time_heatmap(valid_df: pd.DataFrame):
    """Render clinical activity event heatmap by Day of Week and Hour of Day."""
    if valid_df.empty or "timestamp" not in valid_df.columns:
        return

    temp_df = valid_df.copy()
    temp_df["hour"] = temp_df["timestamp"].dt.hour
    temp_df["day_name"] = temp_df["timestamp"].dt.day_name()

    day_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    agg = temp_df.groupby(["day_name", "hour"]).size().reset_index(name="event_count")
    agg["day_name"] = pd.Categorical(agg["day_name"], categories=day_order, ordered=True)

    if HAS_PLOTLY:
        # Guarantee 7x24 grid dimensions regardless of input sample size
        pivot = agg.pivot(index="day_name", columns="hour", values="event_count").fillna(0)
        pivot = pivot.reindex(index=day_order, columns=range(24), fill_value=0)
        fig = px.imshow(
            pivot.values,
            labels=dict(x="Hour of Day (UTC)", y="Day of Week", color="Event Volume"),
            x=list(range(24)),
            y=day_order,
            color_continuous_scale=[
                [0.0, "#0A192F"],
                [0.2, "#112240"],
                [0.5, "#14B8A6"],
                [1.0, "#64FFDA"],
            ],
            aspect="auto",
        )
        fig.update_layout(
            font_family="Inter, -apple-system, sans-serif",
            font_color="#F8FAFC",
            margin=dict(l=20, r=20, t=10, b=20),
            height=280,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(tickfont=dict(color="#8892B0")),
            yaxis=dict(tickfont=dict(color="#F8FAFC")),
        )
        st.plotly_chart(fig, width="stretch")
    else:
        chart = (
            alt.Chart(agg)
            .mark_rect()
            .encode(
                x=alt.X("hour:O", title="Hour of Day (UTC)", axis=alt.Axis(labelColor="#8892B0", titleColor="#F8FAFC")),
                y=alt.Y("day_name:O", title="Day of Week", sort=day_order, axis=alt.Axis(labelColor="#F8FAFC")),
                color=alt.Color("event_count:Q", scale=alt.Scale(range=["#112240", "#64FFDA"]), title="Events"),
                tooltip=["day_name:O", "hour:O", "event_count:Q"],
            )
            .properties(height=280)
        )
        st.altair_chart(chart, width="stretch")


def render_sankey_diagram(transitions_df: pd.DataFrame, top_n: int = 15):
    """Render an interactive Sankey diagram showing patient transition flows.
    
    The width of each link corresponds to actual transition frequencies.
    """
    if transitions_df is None or transitions_df.empty or not HAS_PLOTLY:
        return

    top = transitions_df.head(top_n).copy()
    labels = sorted(list(set(top["source_activity"]).union(set(top["target_activity"]))))
    label_to_id = {label: i for i, label in enumerate(labels)}

    sources = [label_to_id[s] for s in top["source_activity"]]
    targets = [label_to_id[t] for t in top["target_activity"]]
    values = top["occurrence_count"].tolist()

    node_colors = ["#64FFDA" if i % 2 == 0 else "#38BDF8" for i in range(len(labels))]

    fig = go.Figure(
        data=[
            go.Sankey(
                node=dict(
                    pad=16,
                    thickness=20,
                    line=dict(color="#0A192F", width=1),
                    label=labels,
                    color=node_colors,
                ),
                link=dict(
                    source=sources,
                    target=targets,
                    value=values,
                    color="rgba(100, 255, 218, 0.3)",
                    hovertemplate="From: %{source.label}<br>To: %{target.label}<br>Patient Transitions: %{value:,}<extra></extra>",
                ),
            )
        ]
    )
    fig.update_layout(
        font_family="Inter, -apple-system, sans-serif",
        font_color="#F8FAFC",
        title_text="Clinical Workflow Transition Flows (Sankey)",
        font_size=11,
        height=380,
        margin=dict(l=20, r=20, t=40, b=20),
        paper_bgcolor="rgba(0,0,0,0)",
    )
    st.plotly_chart(fig, width="stretch")


def render_patient_timeline(patient_df: pd.DataFrame, case_id: str):
    """Render a clean, chronological vertical timeline for a single patient journey."""
    if patient_df.empty:
        st.info("No activity records available for this patient.")
        return

    sorted_p = patient_df.sort_values(by="timestamp").reset_index(drop=True)
    total_events = len(sorted_p)

    header_html = (
        f'<div style="margin: 0.5rem 0 1.25rem 0;">'
        f'<span style="font-size: 1.1rem; font-weight: 700; color: #F8FAFC;">'
        f'Chronological Care Trajectory: Patient {case_id}</span> '
        f'<span style="font-size: 0.85rem; color: #64FFDA; margin-left: 0.5rem;">'
        f'({total_events} recorded procedures from admission to discharge)</span>'
        f'</div>'
    )
    st.markdown(header_html, unsafe_allow_html=True)

    timeline_items_html = []
    timestamps = sorted_p["timestamp"].tolist()
    activities = sorted_p["activity"].tolist()

    for idx, (act, ts) in enumerate(zip(activities, timestamps)):
        ts_str = ts.strftime("%Y-%m-%d %H:%M:%S UTC") if hasattr(ts, "strftime") else str(ts)

        if idx == 0:
            badge_class = "timeline-badge timeline-badge-first"
            badge_icon = "🏁"
            stage_label = '<span style="font-size: 0.72rem; font-weight: 700; color: #0A192F; background: #64FFDA; padding: 0.15rem 0.45rem; border-radius: 4px;">ENTRY / ADMISSION</span>'
            delta_str = "Initial Entry"
        elif idx == total_events - 1:
            badge_class = "timeline-badge timeline-badge-last"
            badge_icon = "🏁"
            stage_label = '<span style="font-size: 0.72rem; font-weight: 700; color: #0A192F; background: #F8FAFC; padding: 0.15rem 0.45rem; border-radius: 4px;">EXIT / DISCHARGE</span>'
            prev_ts = timestamps[idx - 1]
            elapsed_sec = max(0.0, (ts - prev_ts).total_seconds())
            delta_str = f"+{format_elapsed_seconds(elapsed_sec)} from previous step"
        else:
            badge_class = "timeline-badge timeline-badge-intermediate"
            badge_icon = f"{idx + 1}"
            stage_label = f'<span style="font-size: 0.72rem; font-weight: 600; color: #38BDF8; background: rgba(56, 189, 248, 0.12); padding: 0.15rem 0.45rem; border-radius: 4px; border: 1px solid rgba(56, 189, 248, 0.3);">STAGE {idx + 1}</span>'
            prev_ts = timestamps[idx - 1]
            elapsed_sec = max(0.0, (ts - prev_ts).total_seconds())
            delta_str = f"+{format_elapsed_seconds(elapsed_sec)} from previous step"

        item_html = (
            f'<div class="timeline-item">'
            f'<div class="{badge_class}">{badge_icon}</div>'
            f'<div class="timeline-card-content">'
            f'<div class="timeline-title-row">'
            f'<div style="display: flex; align-items: center; gap: 0.5rem;">'
            f'<span class="timeline-act-name">{act}</span>'
            f'{stage_label}'
            f'</div>'
            f'<span class="timeline-time">🕒 {ts_str}</span>'
            f'</div>'
            f'<div><span class="timeline-delta">⏱️ {delta_str}</span></div>'
            f'</div>'
            f'</div>'
        )
        timeline_items_html.append(item_html)

    timeline_full_html = f'<div class="timeline-wrapper">{"".join(timeline_items_html)}</div>'
    st.markdown(timeline_full_html, unsafe_allow_html=True)




def render_patient_sequence_chain(activities: List[str]):
    """Render a clean horizontal sequence flow chain for a patient care trajectory."""
    if not activities:
        return

    chips = []
    total = len(activities)
    for idx, act in enumerate(activities):
        if idx == 0:
            color = "#0A192F"
            bg = "#64FFDA"
            border = "transparent"
        elif idx == total - 1:
            color = "#0A192F"
            bg = "#F8FAFC"
            border = "transparent"
        else:
            color = "#38BDF8"
            bg = "rgba(56, 189, 248, 0.12)"
            border = "rgba(56, 189, 248, 0.3)"

        chip = (
            f'<span style="display: inline-flex; align-items: center; background: {bg}; color: {color}; '
            f'padding: 0.3rem 0.65rem; border-radius: 6px; font-size: 0.8rem; font-weight: 600; '
            f'border: 1px solid {border}; white-space: nowrap;">'
            f'<span style="opacity: 0.75; margin-right: 0.35rem; font-size: 0.72rem;">{idx + 1}.</span> {act}'
            f'</span>'
        )
        chips.append(chip)

    sep = ' <span style="color: #64FFDA; margin: 0 0.35rem; font-weight: 700;">➜</span> '
    chain_html = (
        f'<div style="background: #112240; border: 1px solid #233554; border-radius: 8px; padding: 0.85rem 1.15rem; '
        f'margin: 0.75rem 0 1.25rem 0; overflow-x: auto; display: flex; align-items: center; flex-wrap: wrap; gap: 0.4rem;">'
        f'<div style="width: 100%; font-size: 0.75rem; font-weight: 700; color: #8892B0; text-transform: uppercase; '
        f'letter-spacing: 0.05em; margin-bottom: 0.35rem;">🛤️ Clinical Sequence Flow ({total} Steps)</div>'
        f'{sep.join(chips)}'
        f'</div>'
    )
    st.markdown(chain_html, unsafe_allow_html=True)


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
            color_discrete_sequence=["#64FFDA"],
        )
        fig.update_layout(
            font_family="Inter, -apple-system, sans-serif",
            font_color="#F8FAFC",
            margin=dict(l=20, r=20, t=40, b=20),
            height=300,
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            yaxis_title="Number of Patients",
            xaxis_title="Elapsed Duration (Hours)",
            xaxis=dict(showgrid=True, gridcolor="#233554", tickfont=dict(color="#8892B0")),
            yaxis=dict(showgrid=True, gridcolor="#233554", tickfont=dict(color="#8892B0")),
        )
        st.plotly_chart(fig, width="stretch")
    else:
        chart = (
            alt.Chart(dur_df)
            .mark_bar(color="#64FFDA", cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
            .encode(
                x=alt.X("duration_hours:Q", bin=alt.Bin(maxbins=25), title="Journey Duration (Hours)", axis=alt.Axis(gridColor="#233554", labelColor="#8892B0", titleColor="#F8FAFC")),
                y=alt.Y("count():Q", title="Number of Patients", axis=alt.Axis(gridColor="#233554", labelColor="#8892B0", titleColor="#F8FAFC")),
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
    card_html = (
        f'<div class="coming-soon-card">'
        f'<div style="font-size: 2.5rem; margin-bottom: 0.5rem;">🚧</div>'
        f'<h2 style="color: #F8FAFC; margin-bottom: 0.5rem;">{page_name}</h2>'
        f'<div style="color: #64FFDA; font-weight: 600; margin-bottom: 1rem;">Scheduled for {expected_milestone}</div>'
        f'<p style="color: #8892B0; font-size: 0.95rem; max-width: 440px; margin: 0 auto; line-height: 1.5;">{description}</p>'
        f'</div>'
    )
    st.markdown(card_html, unsafe_allow_html=True)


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
            f'<div class="kpi-card" style="border-left-color: #EF4444;">'
            f'<div class="kpi-icon-pill" style="background: rgba(239, 68, 68, 0.15); color: #EF4444;">🚨</div>'
            f'<div class="kpi-title">Worst Bottleneck Transition</div>'
            f'<div class="kpi-value" style="font-size: 1.15rem; word-break: break-word;">{top_name}</div>'
            f'<div class="kpi-subtext">Highest average delay between clinical steps</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            f'<div class="kpi-card" style="border-left-color: #F97316;">'
            f'<div class="kpi-icon-pill" style="background: rgba(249, 115, 22, 0.15); color: #FB923C;">⏳</div>'
            f'<div class="kpi-title">Worst Avg Waiting Time</div>'
            f'<div class="kpi-value" style="color: #FB923C;">{top_time}</div>'
            f'<div class="kpi-subtext">Median: {top_b["median_duration_str"] if top_b else "0.0 mins"}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with c3:
        st.markdown(
            f'<div class="kpi-card" style="border-left-color: #64FFDA;">'
            f'<div class="kpi-icon-pill" style="background: rgba(100, 255, 218, 0.12); color: #64FFDA;">👥</div>'
            f'<div class="kpi-title">Patients Affected (Bottleneck)</div>'
            f'<div class="kpi-value">{top_cases}</div>'
            f'<div class="kpi-subtext">Patients delayed by #1 bottleneck</div>'
            f'</div>',
            unsafe_allow_html=True,
        )

    with c4:
        st.markdown(
            f'<div class="kpi-card" style="border-left-color: #38BDF8;">'
            f'<div class="kpi-icon-pill" style="background: rgba(56, 189, 248, 0.12); color: #38BDF8;">⏱️</div>'
            f'<div class="kpi-title">Overall Avg Step Waiting Time</div>'
            f'<div class="kpi-value">{overall_avg}</div>'
            f'<div class="kpi-subtext">Across {summary.get("total_transitions", 0):,} total step transitions</div>'
            f'</div>',
            unsafe_allow_html=True,
        )


def render_bottleneck_highlight_card(top_b: Optional[Dict[str, Any]]):
    """Render an alert highlight banner for the primary bottleneck."""
    if not top_b:
        return
    banner_html = (
        f'<div class="bottleneck-banner">'
        f'<div class="bottleneck-banner-title">'
        f'<span>🚨 Primary Clinical Bottleneck Identified:</span> '
        f'<span class="bottleneck-tag">{top_b["transition"]}</span>'
        f'</div>'
        f'<div class="bottleneck-banner-desc">'
        f'Patients experience an average waiting time of <b>{top_b["avg_duration_str"]}</b> '
        f'(median <b>{top_b["median_duration_str"]}</b>) across <b>{top_b["occurrence_count"]:,}</b> recorded instances, '
        f'impacting <b>{top_b["cases_affected"]:,}</b> unique patient pathways.'
        f'</div>'
        f'</div>'
    )
    st.markdown(banner_html, unsafe_allow_html=True)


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

    colors = ["#EF4444" if i == len(top_df) - 1 else "#64FFDA" for i in range(len(top_df))]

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
            textfont=dict(color="#F8FAFC"),
            hovertemplate="<b>%{y}</b><br>Average Waiting Time: %{text}<br>Duration: %{x} " + unit_label + "<extra></extra>",
        )
        fig.update_layout(
            font_family="Inter, -apple-system, sans-serif",
            font_color="#F8FAFC",
            margin=dict(l=20, r=40, t=40, b=20),
            height=max(360, len(top_df) * 34),
            plot_bgcolor="rgba(0,0,0,0)",
            paper_bgcolor="rgba(0,0,0,0)",
            xaxis_title=f"Average Waiting Time ({unit_label})",
            yaxis_title="Process Transition",
            xaxis=dict(showgrid=True, gridcolor="#233554", tickfont=dict(color="#8892B0")),
            yaxis=dict(showgrid=False, tickfont=dict(color="#F8FAFC")),
        )
        st.plotly_chart(fig, width="stretch")
    else:
        chart = (
            alt.Chart(top_df)
            .mark_bar(cornerRadiusTopRight=4, cornerRadiusBottomRight=4)
            .encode(
                x=alt.X("display_value:Q", title=f"Average Waiting Time ({unit_label})", axis=alt.Axis(grid=True, gridColor="#233554", labelColor="#8892B0", titleColor="#F8FAFC")),
                y=alt.Y("transition:N", sort="-x", title="Process Transition", axis=alt.Axis(labelColor="#F8FAFC")),
                color=alt.Color("display_value:Q", scale=alt.Scale(range=["#64FFDA", "#EF4444"]), legend=None),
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
