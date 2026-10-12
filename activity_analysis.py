
import pandas as pd
from pathlib import Path

base_path = Path(__file__).resolve().parent
file_path = base_path / "Data" / "Raw" / "sepsis_event_log.csv"

df = pd.read_csv(file_path)

# Convert timestamps to datetime
df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce", utc=True)

# Basic case and activity analysis
print("===== ACTIVITY FREQUENCY =====")
activity_counts = df["Activity_Name"].value_counts()
print(activity_counts.to_string())

print("\n===== CASE SUMMARY =====")
valid_cases = df.dropna(subset=["Case_ID"]).copy()

print("Unique cases:", valid_cases["Case_ID"].nunique())
print("Rows without Case_ID:", df["Case_ID"].isna().sum())
print("Invalid timestamps:", df["Timestamp"].isna().sum())

# Sort events to inspect process order
valid_cases = valid_cases.sort_values(
    ["Case_ID", "Timestamp"]
)

case_sequences = (
    valid_cases.groupby("Case_ID")["Activity_Name"]
    .agg(" -> ".join)
    .reset_index(name="Activity_Sequence")
)

print("\n===== SAMPLE CASE SEQUENCES =====")
print(case_sequences.head(5).to_string(index=False))

# Save outputs
activity_counts.rename_axis("Activity_Name").reset_index(
    name="Event_Count"
).to_csv(base_path / "activity_frequency.csv", index=False)

case_sequences.to_csv(
    base_path / "case_activity_sequences.csv", index=False
)

print("\nSaved activity_frequency.csv")
print("Saved case_activity_sequences.csv")
