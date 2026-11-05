"""CareFlow Process Mining Integration Module (Member 2 Interface).

Provides PM4Py process discovery integration:
- Event log conversion for PM4Py
- Directly-Follows Graph (DFG) discovery
- DOT graph generation for Streamlit visualization
- Patient pathway variant analysis and frequency distribution
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple, Union
import pandas as pd

try:
    import pm4py
    HAS_PM4PY = True
except ImportError:
    HAS_PM4PY = False


def is_pm4py_available() -> bool:
    """Check whether PM4Py library is installed and available."""
    return HAS_PM4PY


def format_event_log_for_pm4py(
    df: pd.DataFrame,
) -> Tuple[bool, Optional[str], Optional[pd.DataFrame]]:
    """Format and validate a CareFlow event log DataFrame for PM4Py ingestion.

    Requires: case_id, activity, timestamp.
    Returns:
        (success, error_message, formatted_df)
    """
    if df is None or df.empty:
        return False, "The provided event log is empty.", None

    required = ["case_id", "activity", "timestamp"]
    missing = [c for c in required if c not in df.columns]
    if missing:
        return (
            False,
            f"Missing required columns for PM4Py: {', '.join(missing)}. Available: {', '.join(df.columns)}",
            None,
        )

    try:
        # Create a clean working copy
        formatted = df.copy()

        # Ensure correct types
        formatted["case_id"] = formatted["case_id"].astype(str).str.strip()
        formatted["activity"] = formatted["activity"].astype(str).str.strip()
        formatted["timestamp"] = pd.to_datetime(formatted["timestamp"], utc=True)

        # Filter out any null or empty entries
        valid_mask = (
            (formatted["case_id"] != "")
            & (formatted["case_id"].notna())
            & (formatted["activity"] != "")
            & (formatted["activity"].notna())
            & (formatted["timestamp"].notna())
        )
        formatted = formatted[valid_mask].copy()

        if formatted.empty:
            return False, "No valid records remaining after PM4Py pre-validation.", None

        # Sort chronologically per patient journey
        formatted = formatted.sort_values(by=["case_id", "timestamp"]).reset_index(drop=True)

        # If PM4Py is installed, run official format_dataframe
        if HAS_PM4PY:
            try:
                formatted = pm4py.format_dataframe(
                    formatted,
                    case_id="case_id",
                    activity_key="activity",
                    timestamp_key="timestamp",
                )
            except Exception as e:
                # If format_dataframe raises warning or error, fallback to standard df
                pass

        return True, None, formatted

    except Exception as exc:
        return False, f"Error formatting event log for PM4Py: {str(exc)}", None


def discover_directly_follows_graph(
    df: pd.DataFrame,
) -> Tuple[bool, Optional[str], Optional[Dict[str, Any]]]:
    """Discover the Directly-Follows Graph (DFG) from event log using PM4Py.

    Returns:
        (success, error_message, dfg_results_dict)
        where dfg_results_dict contains:
            - 'dfg': Dict[Tuple[str, str], int]
            - 'start_activities': Dict[str, int]
            - 'end_activities': Dict[str, int]
            - 'activities': List[str]
            - 'total_transitions': int
    """
    success, err, formatted_df = format_event_log_for_pm4py(df)
    if not success or formatted_df is None:
        return False, err, None

    if not HAS_PM4PY:
        return (
            False,
            "PM4Py is not installed. Please install pm4py using 'pip install pm4py' to enable process mining.",
            None,
        )

    try:
        dfg, start_activities, end_activities = pm4py.discover_dfg(formatted_df)

        all_activities = sorted(
            list(
                set(formatted_df["activity"].unique())
                | set(start_activities.keys())
                | set(end_activities.keys())
            )
        )

        total_transitions = sum(dfg.values()) if dfg else 0

        results = {
            "dfg": dfg,
            "start_activities": start_activities,
            "end_activities": end_activities,
            "activities": all_activities,
            "total_transitions": total_transitions,
            "num_cases": int(formatted_df["case_id"].nunique()),
            "num_events": len(formatted_df),
        }
        return True, None, results

    except Exception as exc:
        return False, f"PM4Py process discovery failed: {str(exc)}", None


def generate_dfg_dot_string(
    dfg: Dict[Tuple[str, str], int],
    start_activities: Dict[str, int],
    end_activities: Dict[str, int],
    min_transition_count: int = 1,
    max_edges: Optional[int] = None,
) -> str:
    """Generate a clean Graphviz DOT representation of the Directly-Follows Graph.

    Renders cleanly via Streamlit's st.graphviz_chart.
    """
    if not dfg:
        return 'digraph EmptyDFG { "No transitions found" [shape=plaintext]; }'

    # Filter edges by threshold
    filtered_edges = [
        (edge, count) for edge, count in dfg.items() if count >= min_transition_count
    ]

    if not filtered_edges:
        return 'digraph EmptyDFG { "No transitions meet the filter threshold (lower the minimum frequency slider)" [shape=plaintext]; }'

    # Sort descending by count
    filtered_edges.sort(key=lambda x: x[1], reverse=True)

    if max_edges and len(filtered_edges) > max_edges:
        filtered_edges = filtered_edges[:max_edges]

    max_count = max([c for _, c in filtered_edges]) if filtered_edges else 1

    # Collect nodes present in edges or start/end
    active_nodes = set()
    for (src, dst), _ in filtered_edges:
        active_nodes.add(src)
        active_nodes.add(dst)

    # DOT specification
    lines = [
        'digraph ProcessMap {',
        '  bgcolor="transparent";',
        '  rankdir=LR;',
        '  splines=ortho;',
        '  nodesep=0.4;',
        '  ranksep=0.6;',
        '  node [fontname="Arial", fontsize=11, shape=box, style="filled,rounded", height=0.45, margin="0.2,0.1"];',
        '  edge [fontname="Arial", fontsize=9, arrowsize=0.8];',
    ]

    # Add artificial Start and End marker nodes if start/end activities exist
    lines.append('  __start__ [label="START", shape=circle, style=filled, fillcolor="#64FFDA", fontcolor="#0A192F", fontsize=9, width=0.6, fixedsize=true];')
    lines.append('  __end__ [label="END", shape=doublecircle, style=filled, fillcolor="#F8FAFC", fontcolor="#0A192F", fontsize=9, width=0.6, fixedsize=true];')

    # Start connections
    for act, count in start_activities.items():
        if act in active_nodes:
            lines.append(f'  __start__ -> "{act}" [label="{count:,}", color="#64FFDA", fontcolor="#64FFDA", penwidth=1.8];')

    # Node styling
    for node in active_nodes:
        # Default style
        fillcolor = "#112240"
        bordercolor = "#233554"
        fontcolor = "#F8FAFC"

        is_start = node in start_activities
        is_end = node in end_activities

        if is_start and is_end:
            fillcolor = "#112240"
            bordercolor = "#64FFDA"
            fontcolor = "#64FFDA"
        elif is_start:
            fillcolor = "#112240"
            bordercolor = "#64FFDA"
            fontcolor = "#64FFDA"
        elif is_end:
            fillcolor = "#112240"
            bordercolor = "#38BDF8"
            fontcolor = "#38BDF8"

        lines.append(
            f'  "{node}" [label="{node}", fillcolor="{fillcolor}", color="{bordercolor}", fontcolor="{fontcolor}", penwidth=1.5];'
        )

    # Edge styling with dynamic penwidth
    for (src, dst), count in filtered_edges:
        penwidth = 1.0 + (count / max_count) * 3.5
        lines.append(
            f'  "{src}" -> "{dst}" [label=" {count:,}", penwidth={penwidth:.1f}, color="#8892B0", fontcolor="#64FFDA"];'
        )

    # End connections
    for act, count in end_activities.items():
        if act in active_nodes:
            lines.append(f'  "{act}" -> __end__ [label="{count:,}", color="#F8FAFC", fontcolor="#F8FAFC", penwidth=1.8];')

    lines.append('}')
    return "\n".join(lines)


def get_common_patient_pathways(
    df: pd.DataFrame, top_n: int = 10
) -> Tuple[bool, Optional[str], Optional[pd.DataFrame]]:
    """Extract distinct patient journey pathways (variants) and calculate frequencies.

    Returns:
        (success, error_message, variants_df)
    """
    success, err, formatted = format_event_log_for_pm4py(df)
    if not success or formatted is None:
        return False, err, None

    try:
        # Group activities by patient journey in chronological order
        grouped = (
            formatted.sort_values(by=["case_id", "timestamp"])
            .groupby("case_id")["activity"]
            .agg(tuple)
        )

        total_patients = len(grouped)
        if total_patients == 0:
            return False, "No patient pathways detected.", None

        counts = grouped.value_counts().reset_index()
        counts.columns = ["pathway", "patient_count"]

        counts["percentage"] = ((counts["patient_count"] / total_patients) * 100).round(2)
        counts["pathway_str"] = counts["pathway"].apply(lambda seq: "  ➜  ".join(seq))
        counts["num_steps"] = counts["pathway"].apply(len)

        # Structure display DataFrame
        display_df = counts.head(top_n).copy()
        display_df["Variant #"] = [f"Pathway #{i+1}" for i in range(len(display_df))]

        output_df = display_df[
            ["Variant #", "pathway_str", "num_steps", "patient_count", "percentage"]
        ].rename(
            columns={
                "pathway_str": "Clinical Pathway Sequence",
                "num_steps": "Steps",
                "patient_count": "Patient Count",
                "percentage": "Share (%)",
            }
        )

        return True, None, output_df

    except Exception as exc:
        return False, f"Error computing patient pathways: {str(exc)}", None
