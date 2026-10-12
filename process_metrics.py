
import pandas as pd
from pathlib import Path

base_path = Path(__file__).resolve().parent
file_path = base_path / "Data" / "Raw" / "sepsis_event_log.csv"

df = pd.read_csv(file_path)

# Standardize timestamps to a common timezone
df["Timestamp"] = pd.to_datetime(
    df["Timestamp"], errors="coerce", utc=True
)

# Keep records with a valid case ID, activity and timestamp
df = df.dropna(
    subset=["Case_ID", "Activity_Name", "Timestamp"]
).copy()

# Sort events in chronological order within each case
df = df.sort_values(["Case_ID", "Timestamp"])

# 1. Count transitions between consecutive activities
df["Next_Activity"] = df.groupby("Case_ID")["Activity_Name"].shift(-1)

transitions = (
    df.dropna(subset=["Next_Activity"])
    .groupby(["Activity_Name", "Next_Activity"])
    .size()
    .reset_index(name="Transition_Count")
    .sort_values("Transition_Count", ascending=False)
)

transitions.to_csv(
    base_path / "activity_transitions.csv", index=False
)

# 2. Calculate observed duration for each case
case_metrics = (
    df.groupby("Case_ID")["Timestamp"]
    .agg(First_Event="min", Last_Event="max")
    .reset_index()
)

case_metrics["Duration_Hours"] = (
    case_metrics["Last_Event"] - case_metrics["First_Event"]
).dt.total_seconds() / 3600

case_metrics.to_csv(
    base_path / "case_duration.csv", index=False
)

# 3. Identify cases with a Return ER activity
return_er_cases = (
    df.loc[df["Activity_Name"] == "Return ER", "Case_ID"]
    .drop_duplicates()
)

print("===== PROCESS METRICS =====")
print("Cases analyzed:", df["Case_ID"].nunique())
print("Cases with Return ER:", len(return_er_cases))

print("\n===== TOP 10 ACTIVITY TRANSITIONS =====")
print(transitions.head(10).to_string(index=False))

print("\n===== CASE DURATION (HOURS) =====")
print(case_metrics["Duration_Hours"].describe().round(2))

print("\nSaved activity_transitions.csv")
print("Saved case_duration.csv")
