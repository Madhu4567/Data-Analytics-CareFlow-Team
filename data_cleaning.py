import pandas as pd
from pathlib import Path

# Project folder path
base_path = Path(__file__).resolve().parent

# Read the original dataset
file_path = base_path / "Data" / "Raw" / "sepsis_event_log.csv"
df = pd.read_csv(file_path)

print("========== DATASET OVERVIEW ==========")
print("Total rows:", len(df))
print("Total columns:", len(df.columns))
print("Unique cases:", df["Case_ID"].nunique())

print("\n========== MISSING VALUES ==========")
missing = df.isnull().sum()
missing = missing[missing > 0].sort_values(ascending=False)
print(missing)


print("\n========== MISSING VALUE PERCENTAGE ==========")

missing_count = df.isnull().sum()
missing_percent = (missing_count / len(df)) * 100

missing_summary = pd.DataFrame({
    "Missing_Count": missing_count,
    "Missing_Percentage": missing_percent.round(2)
})

missing_summary = missing_summary[
    missing_summary["Missing_Count"] > 0
].sort_values("Missing_Percentage", ascending=False)

print(missing_summary.to_string())


print("\n========== MISSING VALUES BY ACTIVITY ==========")

columns_to_check = [
    "Age",
    "Diagnose",
    "CRP",
    "LacticAcid",
    "Leucocytes"
]

activity_missing = df.groupby("Activity_Name")[columns_to_check].apply(
    lambda group: group.isnull().sum()
)

print(activity_missing.to_string())

print("\n========== NON-MISSING VALUES BY ACTIVITY ==========")

activity_present = df.groupby("Activity_Name")[columns_to_check].apply(
    lambda group: group.notnull().sum()
)

print(activity_present.to_string())

print("\n========== DUPLICATE CHECK ==========")
print("Exact duplicate rows:", df.duplicated().sum())

print("\n========== MISSING CASE IDs ==========")
print("Rows with missing Case_ID:", df["Case_ID"].isnull().sum())

print("\n========== TIMESTAMP CHECK ==========")
timestamps = pd.to_datetime(
    df["Timestamp"], errors="coerce", utc=True
)
print("Invalid timestamps:", timestamps.isnull().sum())

print("\n========== ACTIVITY COUNTS ==========")
print(df["Activity_Name"].value_counts())

print("\nInspection completed. Original dataset was not modified.")

print("\n========== EXACT DUPLICATE ROWS ==========")
duplicate_rows = df[df.duplicated(keep=False)]
print(duplicate_rows.to_string(index=True))


print("\nInspection completed. Original dataset was not modified.")
print("\n========== MISSING CASE ID DETAILS ==========")

missing_case_rows = df[df["Case_ID"].isna()]

print("Total rows with missing Case_ID:", len(missing_case_rows))

print("\nActivity counts:")
print(missing_case_rows["Activity_Name"].value_counts(dropna=False))

print("\nDetailed records:")
print(
    missing_case_rows[
        ["Case_ID", "Activity_Name", "Timestamp",
         "Age", "CRP", "LacticAcid", "Leucocytes",
         "lifecycle:transition", "org:group"]
    ].to_string(index=True)
)


# Save records that need further investigation
output_dir = base_path / "Data" / "Processed"
output_dir.mkdir(parents=True, exist_ok=True)

missing_case_path = output_dir / "missing_case_id_records.csv"

missing_case_rows.to_csv(missing_case_path, index=False)

print("\n========== INVESTIGATION REPORT ==========")
print("Missing Case_ID records saved to:", missing_case_path)
print("Records saved:", len(missing_case_rows))
print("Original dataset was not modified.")


# Document data-quality findings and pending decisions
report_path = output_dir / "data_quality_decisions.txt"

with open(report_path, "w", encoding="utf-8") as report:
    report.write("CARE FLOW - DATA QUALITY DECISIONS\n")
    report.write("==================================\n\n")

    report.write("1. Original dataset\n")
    report.write(f"Rows: {len(df)}\n")
    report.write(f"Columns: {len(df.columns)}\n\n")

    report.write("2. Missing Case_ID\n")
    report.write("Affected records: 24\n")
    report.write(
        "Decision: Preserve records in a separate investigation report. "
        "Do not assign artificial Case_ID values without evidence.\n\n"
    )

    report.write("3. Exact duplicate\n")
    report.write("Duplicate rows: 7160 and 7161\n")
    report.write(
        "Decision: Keep pending investigation; do not delete automatically.\n\n"
    )

    report.write("4. Timestamps\n")
    report.write("Invalid timestamps: 0\n\n")

    report.write("5. Missing clinical values\n")
    report.write(
        "Missing values vary by column. Investigate their meaning before "
        "imputation or removal; do not fill all missing values blindly.\n"
    )

print("Data-quality decisions saved to:", report_path)


# Create a separate dataset for case-level process mining
cleaned_df = df[df["Case_ID"].notna()].copy()

processed_path = output_dir / "sepsis_event_log_processed.csv"
cleaned_df.to_csv(processed_path, index=False)

print("\n========== PROCESSED DATASET ==========")
print("Original rows:", len(df))
print("Processed rows:", len(cleaned_df))
print("Rows excluded due to missing Case_ID:", len(df) - len(cleaned_df))
print("Remaining unique cases:", cleaned_df["Case_ID"].nunique())
print("Exact duplicate rows retained:", cleaned_df.duplicated().sum())
print("Processed dataset saved to:", processed_path)
print("Original CSV remains unchanged.")



print("\nInspection completed. Original dataset was not modified.")





# Ee code em chesthundhi aante ?
# - Dataset overview: Enni rows, columns, unique cases unnayo chupisthundhi.
# - Missing values: Ye columns lo data missing ayindho count chesthundhi.
# - Duplicate check: Exact duplicate rows count chesthundhi.
# - Timestamp check: Date/time values parse avuthunnayo test chesthundhi.
# - Activity counts: Prathi hospital activity enni saarlu record ayindho chupisthundhi.
