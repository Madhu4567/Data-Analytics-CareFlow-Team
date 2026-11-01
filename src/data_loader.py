"""CareFlow Data Loader and Validation Module.

Handles hospital event log ingestion, schema validation, timestamp parsing,
invalid record handling, and dataset metrics calculation.
"""

from __future__ import annotations

import io
from pathlib import Path
from typing import Any, BinaryIO, Dict, List, Optional, Tuple, Union

import pandas as pd

# Canonical column names required/optional for process mining
REQUIRED_COLUMNS = ["case_id", "activity", "timestamp"]
OPTIONAL_COLUMNS = ["resource", "status"]

# Flexible column aliases (lowercased, stripped of spaces/underscores)
COLUMN_ALIASES: Dict[str, List[str]] = {
    "case_id": [
        "case_id",
        "caseid",
        "patient_id",
        "patientid",
        "case:concept:name",
        "case",
        "casenumber",
        "case_no",
        "caseno",
    ],
    "activity": [
        "activity",
        "activity_name",
        "activityname",
        "concept:name",
        "event_name",
        "eventname",
        "event",
        "task",
        "procedure",
        "action",
    ],
    "timestamp": [
        "timestamp",
        "time:timestamp",
        "datetime",
        "date_time",
        "time",
        "event_time",
        "eventtime",
        "date",
    ],
    "resource": [
        "resource",
        "org:group",
        "org:resource",
        "user",
        "role",
        "staff",
    ],
    "status": [
        "status",
        "lifecycle:transition",
        "lifecycle",
        "state",
        "event_status",
    ],
}


def _normalize_col_name(col: str) -> str:
    """Normalize column header for alias matching (lowercase, alphanumeric)."""
    return "".join(c.lower() for c in str(col) if c.isalnum() or c in ("_", ":"))


def resolve_column_mapping(df_columns: List[str]) -> Tuple[Dict[str, str], List[str]]:
    """Map DataFrame columns to standard CareFlow canonical names.

    Returns:
        Tuple of (mapping_dict: canonical -> original_col_name, missing_required_cols).
    """
    mapping: Dict[str, str] = {}
    normalized_cols = {_normalize_col_name(c): c for c in df_columns}

    # Match required columns
    for canonical in REQUIRED_COLUMNS:
        matched = False
        aliases = COLUMN_ALIASES.get(canonical, [canonical])
        for alias in aliases:
            norm_alias = _normalize_col_name(alias)
            if norm_alias in normalized_cols:
                mapping[canonical] = normalized_cols[norm_alias]
                matched = True
                break
        if not matched:
            pass

    # Match optional columns
    for canonical in OPTIONAL_COLUMNS:
        aliases = COLUMN_ALIASES.get(canonical, [canonical])
        for alias in aliases:
            norm_alias = _normalize_col_name(alias)
            if norm_alias in normalized_cols and canonical not in mapping:
                mapping[canonical] = normalized_cols[norm_alias]
                break

    missing = [c for c in REQUIRED_COLUMNS if c not in mapping]
    return mapping, missing


def clean_and_validate_event_log(
    df: pd.DataFrame, column_mapping: Dict[str, str]
) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, Any]]:
    """Clean and validate event log records.

    - Renames mapped columns to canonical names.
    - Safely parses timestamps with UTC conversion.
    - Identifies and separates invalid records (missing case_id, missing activity, invalid timestamp).
    - Preserves all original metadata columns.

    Returns:
        (valid_df, excluded_df, statistics_dict)
    """
    # Create working copy to guarantee we never mutate or overwrite original data
    clean_df = df.copy()

    # Invert mapping: original_col -> canonical
    rename_dict = {orig: canonical for canonical, orig in column_mapping.items()}
    clean_df = clean_df.rename(columns=rename_dict)

    total_rows = len(clean_df)
    if total_rows == 0:
        return (
            clean_df,
            pd.DataFrame(),
            {
                "total_rows": 0,
                "valid_rows": 0,
                "excluded_rows": 0,
                "missing_case_id": 0,
                "missing_activity": 0,
                "invalid_timestamp": 0,
            },
        )

    # Safe timestamp parsing with UTC conversion (handles mixed daylight saving timezones safely)
    clean_df["timestamp"] = pd.to_datetime(clean_df["timestamp"], utc=True, errors="coerce")

    # Ensure case_id and activity are strings where present
    clean_df["case_id"] = clean_df["case_id"].astype(object)
    clean_df["activity"] = clean_df["activity"].astype(object)

    # Detect invalid records
    missing_case_id_mask = (
        clean_df["case_id"].isna()
        | (clean_df["case_id"].astype(str).str.strip().isin(["", "nan", "None", "NaT", "NaN"]))
    )
    missing_activity_mask = (
        clean_df["activity"].isna()
        | (clean_df["activity"].astype(str).str.strip().isin(["", "nan", "None", "NaT", "NaN"]))
    )
    invalid_ts_mask = clean_df["timestamp"].isna()

    # Track exclusion reasons
    exclusion_reasons = []
    for idx in clean_df.index:
        reasons = []
        if missing_case_id_mask.loc[idx]:
            reasons.append("Missing case_id")
        if missing_activity_mask.loc[idx]:
            reasons.append("Missing activity")
        if invalid_ts_mask.loc[idx]:
            reasons.append("Invalid or unparseable timestamp")
        exclusion_reasons.append("; ".join(reasons) if reasons else "")

    clean_df["_exclusion_reason"] = exclusion_reasons
    invalid_mask = clean_df["_exclusion_reason"] != ""

    excluded_df = clean_df[invalid_mask].copy()
    valid_df = clean_df[~invalid_mask].copy()

    # Clean up internal column and normalize types for valid data
    valid_df = valid_df.drop(columns=["_exclusion_reason"])
    valid_df["case_id"] = valid_df["case_id"].astype(str).str.strip()
    valid_df["activity"] = valid_df["activity"].astype(str).str.strip()

    # Sort valid records chronologically by case_id and timestamp
    valid_df = valid_df.sort_values(by=["case_id", "timestamp"]).reset_index(drop=True)

    stats = {
        "total_rows": total_rows,
        "valid_rows": len(valid_df),
        "excluded_rows": len(excluded_df),
        "missing_case_id": int(missing_case_id_mask.sum()),
        "missing_activity": int(missing_activity_mask.sum()),
        "invalid_timestamp": int(invalid_ts_mask.sum()),
        "duplicate_rows": int(clean_df.duplicated().sum()),
    }

    return valid_df, excluded_df, stats


def format_duration(seconds: float) -> str:
    """Format duration in seconds into a clean human-readable healthcare string."""
    if pd.isna(seconds) or seconds <= 0:
        return "0.0 hrs"
    days = seconds / 86400.0
    if days >= 1.0:
        return f"{days:.1f} days"
    hours = seconds / 3600.0
    if hours >= 1.0:
        return f"{hours:.1f} hrs"
    minutes = seconds / 60.0
    return f"{minutes:.1f} mins"


def calculate_journey_duration(df: Optional[pd.DataFrame]) -> Tuple[float, str]:
    """Calculate the average journey duration across all patients.

    For each patient journey (case_id):
        duration = max(timestamp) - min(timestamp)
    Returns:
        (avg_duration_in_seconds, formatted_string_representation)
    """
    if df is None or df.empty or "case_id" not in df.columns or "timestamp" not in df.columns:
        return 0.0, "0.0 hrs"

    grouped = df.groupby("case_id")["timestamp"].agg(["min", "max"])
    durations = (grouped["max"] - grouped["min"]).dt.total_seconds()

    if durations.empty:
        return 0.0, "0.0 hrs"

    avg_seconds = float(durations.mean())
    return avg_seconds, format_duration(avg_seconds)


def load_event_log(
    source: Union[str, Path, io.BytesIO, io.StringIO, BinaryIO]
) -> Tuple[bool, Optional[str], Optional[pd.DataFrame], Optional[pd.DataFrame], Optional[Dict[str, Any]]]:
    """Load, validate, and clean a CSV event log from path, bytes, or file-like object.

    Returns:
        (success, error_message, valid_df, excluded_df, stats)
    """
    try:
        # Check for empty path or buffer
        if isinstance(source, (str, Path)):
            path = Path(source)
            if not path.exists():
                return False, f"File not found at: {path}", None, None, None
            if path.stat().st_size == 0:
                return False, f"The file '{path.name}' is completely empty (0 bytes).", None, None, None
            raw_df = pd.read_csv(path)
        else:
            # File-like object (e.g., Streamlit UploadedFile)
            # Check if empty
            if hasattr(source, "size") and source.size == 0:
                return False, "The uploaded file is empty (0 bytes).", None, None, None
            raw_df = pd.read_csv(source)

        if raw_df.empty:
            return False, "The CSV file contains no data rows.", None, None, None

    except pd.errors.EmptyDataError:
        return False, "The CSV file is empty or contains no parseable columns.", None, None, None
    except pd.errors.ParserError as pe:
        return False, f"CSV syntax error: Could not parse file format ({pe}).", None, None, None
    except Exception as exc:
        return False, f"Error reading CSV file: {str(exc)}", None, None, None

    # Check columns
    column_mapping, missing_cols = resolve_column_mapping(list(raw_df.columns))
    if missing_cols:
        available = ", ".join(f"'{c}'" for c in raw_df.columns[:10])
        if len(raw_df.columns) > 10:
            available += f", ... (+{len(raw_df.columns) - 10} more)"
        missing_str = ", ".join(f"'{c}'" for c in missing_cols)
        return (
            False,
            f"Missing required process mining column(s): {missing_str}. Found columns: {available}.",
            None,
            None,
            None,
        )

    # Clean and validate records
    valid_df, excluded_df, stats = clean_and_validate_event_log(raw_df, column_mapping)

    if len(valid_df) == 0:
        return (
            False,
            f"All {stats['total_rows']} record(s) in the file were excluded due to missing case_id, "
            f"missing activity, or invalid timestamps.",
            None,
            excluded_df,
            stats,
        )

    return True, None, valid_df, excluded_df, stats


def calculate_metrics(df: Optional[pd.DataFrame]) -> Dict[str, Any]:
    """Calculate core process mining overview metrics including average journey duration."""
    if df is None or df.empty:
        return {
            "total_patient_journeys": 0,
            "total_events": 0,
            "unique_activities": 0,
            "avg_journey_duration": "0.0 hrs",
            "avg_journey_duration_seconds": 0.0,
        }

    avg_seconds, formatted_duration = calculate_journey_duration(df)

    return {
        "total_patient_journeys": int(df["case_id"].nunique()),
        "total_events": int(len(df)),
        "unique_activities": int(df["activity"].nunique()),
        "avg_journey_duration": formatted_duration,
        "avg_journey_duration_seconds": avg_seconds,
    }


def get_activity_frequencies(df: Optional[pd.DataFrame]) -> pd.DataFrame:
    """Calculate frequency and proportion of each activity."""
    if df is None or df.empty:
        return pd.DataFrame(columns=["activity", "count", "percentage"])

    counts = df["activity"].value_counts().reset_index()
    counts.columns = ["activity", "count"]
    total = counts["count"].sum()
    counts["percentage"] = (counts["count"] / total * 100).round(2)
    return counts


def filter_event_log(
    df: pd.DataFrame,
    patient_ids: Optional[List[str]] = None,
    activities: Optional[List[str]] = None,
) -> pd.DataFrame:
    """Filter event log by patient IDs (case_id) and/or activities."""
    if df.empty:
        return df

    filtered = df
    if patient_ids:
        filtered = filtered[filtered["case_id"].isin(patient_ids)]
    if activities:
        filtered = filtered[filtered["activity"].isin(activities)]

    return filtered


def get_synthetic_demo_data() -> pd.DataFrame:
    """Generate a clean, self-contained synthetic clinical demo dataset.

    Note: This is strictly synthetic demo data for demonstration purposes
    when no real hospital dataset is provided.
    """
    synthetic_records = [
        {"case_id": "SYN-P001", "activity": "ER Registration", "timestamp": "2024-03-01T08:15:00Z", "resource": "Nurse Smith", "status": "completed"},
        {"case_id": "SYN-P001", "activity": "Triage Assessment", "timestamp": "2024-03-01T08:30:00Z", "resource": "Dr. Davis", "status": "completed"},
        {"case_id": "SYN-P001", "activity": "Blood Draw", "timestamp": "2024-03-01T09:00:00Z", "resource": "Lab Tech Johnson", "status": "completed"},
        {"case_id": "SYN-P001", "activity": "Chest X-Ray", "timestamp": "2024-03-01T10:15:00Z", "resource": "Radiologist Lee", "status": "completed"},
        {"case_id": "SYN-P001", "activity": "Consultation", "timestamp": "2024-03-01T11:45:00Z", "resource": "Dr. Davis", "status": "completed"},
        {"case_id": "SYN-P001", "activity": "Discharge", "timestamp": "2024-03-01T13:00:00Z", "resource": "Nurse Smith", "status": "completed"},

        {"case_id": "SYN-P002", "activity": "ER Registration", "timestamp": "2024-03-01T09:10:00Z", "resource": "Nurse Adams", "status": "completed"},
        {"case_id": "SYN-P002", "activity": "Triage Assessment", "timestamp": "2024-03-01T09:25:00Z", "resource": "Dr. Taylor", "status": "completed"},
        {"case_id": "SYN-P002", "activity": "ECG", "timestamp": "2024-03-01T09:50:00Z", "resource": "Cardio Tech Patel", "status": "completed"},
        {"case_id": "SYN-P002", "activity": "Blood Draw", "timestamp": "2024-03-01T10:20:00Z", "resource": "Lab Tech Johnson", "status": "completed"},
        {"case_id": "SYN-P002", "activity": "Inpatient Admission", "timestamp": "2024-03-01T12:00:00Z", "resource": "Ward Nurse Miller", "status": "completed"},

        {"case_id": "SYN-P003", "activity": "ER Registration", "timestamp": "2024-03-01T10:00:00Z", "resource": "Nurse Smith", "status": "completed"},
        {"case_id": "SYN-P003", "activity": "Triage Assessment", "timestamp": "2024-03-01T10:15:00Z", "resource": "Dr. Davis", "status": "completed"},
        {"case_id": "SYN-P003", "activity": "Medication Administered", "timestamp": "2024-03-01T10:45:00Z", "resource": "Nurse Smith", "status": "completed"},
        {"case_id": "SYN-P003", "activity": "Discharge", "timestamp": "2024-03-01T12:30:00Z", "resource": "Nurse Smith", "status": "completed"},

        {"case_id": "SYN-P004", "activity": "ER Registration", "timestamp": "2024-03-01T11:05:00Z", "resource": "Nurse Adams", "status": "completed"},
        {"case_id": "SYN-P004", "activity": "Triage Assessment", "timestamp": "2024-03-01T11:20:00Z", "resource": "Dr. Taylor", "status": "completed"},
        {"case_id": "SYN-P004", "activity": "Chest X-Ray", "timestamp": "2024-03-01T12:00:00Z", "resource": "Radiologist Lee", "status": "completed"},
        {"case_id": "SYN-P004", "activity": "Consultation", "timestamp": "2024-03-01T13:30:00Z", "resource": "Dr. Taylor", "status": "completed"},
        {"case_id": "SYN-P004", "activity": "Discharge", "timestamp": "2024-03-01T14:15:00Z", "resource": "Nurse Adams", "status": "completed"},

        {"case_id": "SYN-P005", "activity": "ER Registration", "timestamp": "2024-03-01T12:30:00Z", "resource": "Nurse Smith", "status": "completed"},
        {"case_id": "SYN-P005", "activity": "Triage Assessment", "timestamp": "2024-03-01T12:50:00Z", "resource": "Dr. Davis", "status": "completed"},
        {"case_id": "SYN-P005", "activity": "Blood Draw", "timestamp": "2024-03-01T13:15:00Z", "resource": "Lab Tech Johnson", "status": "completed"},
        {"case_id": "SYN-P005", "activity": "Medication Administered", "timestamp": "2024-03-01T13:45:00Z", "resource": "Nurse Smith", "status": "completed"},
        {"case_id": "SYN-P005", "activity": "Inpatient Admission", "timestamp": "2024-03-01T15:00:00Z", "resource": "Ward Nurse Miller", "status": "completed"},
    ]
    df = pd.DataFrame(synthetic_records)
    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True)
    return df
