
import pandas as pd
from pathlib import Path

# Define project paths
project_dir = Path(__file__).resolve().parent
file_path = project_dir / "Data" / "Raw" / "sepsis_event_log.csv"

# Load the dataset
df = pd.read_csv(file_path)

total_rows = len(df)
total_columns = len(df.columns)

# Handle empty dataset safely
if total_rows == 0:
    raise ValueError("The input dataset is empty. Data quality checks cannot continue.")

# Calculate missing-value statistics
missing_count = df.isnull().sum()
missing_percent = (missing_count / total_rows * 100).round(2)

# Create column-level quality report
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

# Dataset-level quality metrics
duplicate_count = int(df.duplicated().sum())
duplicate_percent = round((duplicate_count / total_rows) * 100, 2)

missing_case_id_count = (
    int(df["Case_ID"].isnull().sum())
    if "Case_ID" in df.columns
    else None
)

# Identify timestamp columns by their names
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

timestamp_report = pd.DataFrame(timestamp_results)

# Save reports
quality_report_path = project_dir / "data_quality_report.csv"
quality_report.to_csv(quality_report_path, index=False)

timestamp_report_path = project_dir / "timestamp_quality_report.csv"
timestamp_report.to_csv(timestamp_report_path, index=False)

# Display summary
print("===== DATA QUALITY SUMMARY =====")
print("Total rows:", total_rows)
print("Total columns:", total_columns)
print("Exact duplicate rows:", duplicate_count)
print("Duplicate percentage:", f"{duplicate_percent}%")

if missing_case_id_count is not None:
    print("Missing Case_ID records:", missing_case_id_count)

print("\n===== COLUMN-LEVEL QUALITY REPORT =====")
print(quality_report.head(10).to_string(index=False))

print("\n===== TIMESTAMP VALIDATION REPORT =====")
if timestamp_report.empty:
    print("No columns containing 'time' or 'date' were identified.")
else:
    print(timestamp_report.to_string(index=False))

print("\nReports saved:")
print(quality_report_path)
print(timestamp_report_path)

