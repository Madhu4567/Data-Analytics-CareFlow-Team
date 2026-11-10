
import pandas as pd
from pathlib import Path

# Define project paths
project_dir = Path(__file__).resolve().parent
file_path = project_dir / "Data" / "Raw" / "sepsis_event_log.csv"

# Load dataset
df = pd.read_csv(file_path)

total_rows = len(df)
total_columns = len(df.columns)

# Handle empty dataset safely
if total_rows == 0:
    raise ValueError("The input dataset is empty. Data quality checks cannot continue.")

# 1. Column-level missing value statistics
missing_count = df.isnull().sum()
missing_percent = (missing_count / total_rows * 100).round(2)

quality_report = pd.DataFrame({
    "Column": df.columns,
    "Missing_Count": missing_count.values,
    "Missing_Percentage": missing_percent.values
})

quality_report["Quality_Status"] = quality_report["Missing_Count"].apply(
    lambda count: "WARNING" if count > 0 else "PASS"
)

quality_report = quality_report.sort_values(
    by="Missing_Percentage",
    ascending=False
)

# 2. Dataset-level duplicate statistics
duplicate_count = int(df.duplicated().sum())
duplicate_percent = round((duplicate_count / total_rows) * 100, 2)

# 3. Case ID statistics
if "Case_ID" in df.columns:
    missing_case_id_count = int(df["Case_ID"].isnull().sum())
    unique_case_id_count = int(df["Case_ID"].nunique())
else:
    missing_case_id_count = None
    unique_case_id_count = None

# 4. Timestamp validation
timestamp_columns = [
    column for column in df.columns
    if "time" in column.lower() or "date" in column.lower()
]

timestamp_results = []

for column in timestamp_columns:
    parsed_timestamps = pd.to_datetime(
        df[column],
        errors="coerce",
        utc=True
    )

    invalid_count = int(
        (df[column].notna() & parsed_timestamps.isna()).sum()
    )

    timestamp_results.append({
        "Column": column,
        "Invalid_Timestamp_Count": invalid_count,
        "Invalid_Timestamp_Percentage": round(
            (invalid_count / total_rows) * 100, 2
        )
    })

timestamp_report = pd.DataFrame(
    timestamp_results,
    columns=[
        "Column",
        "Invalid_Timestamp_Count",
        "Invalid_Timestamp_Percentage"
    ]
)

# 5. Overall data quality summary
total_missing_values = int(df.isnull().sum().sum())
total_invalid_timestamps = int(
    timestamp_report["Invalid_Timestamp_Count"].sum()
)

summary_metrics = {
    "Metric": [
        "Total Rows",
        "Total Columns",
        "Total Missing Values",
        "Exact Duplicate Rows",
        "Duplicate Percentage",
        "Unique Case IDs",
        "Missing Case_ID Records",
        "Total Invalid Timestamps"
    ],
    "Value": [
        total_rows,
        total_columns,
        total_missing_values,
        duplicate_count,
        duplicate_percent,
        unique_case_id_count,
        missing_case_id_count,
        total_invalid_timestamps
    ]
}

summary_report = pd.DataFrame(summary_metrics)

# 6. Save reports
quality_report_path = project_dir / "data_quality_report.csv"
quality_report.to_csv(quality_report_path, index=False)

timestamp_report_path = project_dir / "timestamp_quality_report.csv"
timestamp_report.to_csv(timestamp_report_path, index=False)

summary_report_path = project_dir / "overall_data_quality_summary.csv"
summary_report.to_csv(summary_report_path, index=False)

# 7. Display summary
print("===== DATA QUALITY SUMMARY =====")
print("Total rows:", total_rows)
print("Total columns:", total_columns)
print("Total missing values:", total_missing_values)
print("Exact duplicate rows:", duplicate_count)
print("Duplicate percentage:", f"{duplicate_percent}%")

if unique_case_id_count is not None:
    print("Unique Case IDs:", unique_case_id_count)
    print("Missing Case_ID records:", missing_case_id_count)

print("Total invalid timestamps:", total_invalid_timestamps)

print("\n===== COLUMN-LEVEL QUALITY REPORT =====")
print(quality_report.head(10).to_string(index=False))

print("\n===== TIMESTAMP VALIDATION REPORT =====")
if timestamp_report.empty:
    print("No columns containing 'time' or 'date' were identified.")
else:
    print(timestamp_report.to_string(index=False))

print("\n===== OVERALL QUALITY REPORT =====")
print(summary_report.to_string(index=False))

print("\nReports saved:")
print(quality_report_path)
print(timestamp_report_path)
print(summary_report_path)
