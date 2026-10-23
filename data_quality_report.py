
import pandas as pd
from pathlib import Path

# Load the dataset
file_path = Path(__file__).resolve().parent / "Data" / "Raw" / "sepsis_event_log.csv"
df = pd.read_csv(file_path)

total_rows = len(df)

# Calculate missing-value statistics
missing_count = df.isnull().sum()
missing_percent = (missing_count / total_rows * 100).round(2)

quality_report = pd.DataFrame({
    "Column": df.columns,
    "Missing_Count": missing_count.values,
    "Missing_Percentage": missing_percent.values
})

quality_report = quality_report.sort_values(
    by="Missing_Percentage",
    ascending=False
)

# Save the report
output_path = Path(__file__).resolve().parent / "data_quality_report.csv"
quality_report.to_csv(output_path, index=False)

print("===== DATA QUALITY REPORT =====")
print("Total rows:", total_rows)
print("Total columns:", len(df.columns))
print("Exact duplicate rows:", df.duplicated().sum())
print("\nTop 10 columns with missing values:")
print(quality_report.head(10).to_string(index=False))
print("\nReport saved to:", output_path)

