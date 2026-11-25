
import pandas as pd
from pathlib import Path

base_path = Path(__file__).resolve().parent
file_path = base_path / "Data" / "Raw" / "sepsis_event_log.csv"

df = pd.read_csv(file_path)

# 1. Data preprocessing
df["Timestamp"] = pd.to_datetime(
    df["Timestamp"], errors="coerce", utc=True
)

df = df.dropna(
    subset=["Case_ID", "Activity_Name", "Timestamp"]
).copy()

df = df.sort_values(["Case_ID", "Timestamp"])

# 2. Activity transitions
df["Next_Activity"] = (
    df.groupby("Case_ID")["Activity_Name"].shift(-1)
)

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

# 3. Case duration
case_metrics = (
    df.groupby("Case_ID")["Timestamp"]
    .agg(First_Event="min", Last_Event="max")
    .reset_index()
)

case_metrics["Duration_Hours"] = (
    case_metrics["Last_Event"] - case_metrics["First_Event"]
).dt.total_seconds() / 3600

# 4. Events per case
events_per_case = (
    df.groupby("Case_ID")
    .size()
    .reset_index(name="Total_Events")
)

case_metrics = case_metrics.merge(
    events_per_case, on="Case_ID"
)

# 5. Duration categories based on observed duration
case_metrics["Duration_Category"] = pd.cut(
    case_metrics["Duration_Hours"],
    bins=[-float("inf"), 24, 168, float("inf")],
    labels=["Short", "Medium", "Long"]
)

case_metrics.to_csv(
    base_path / "case_duration.csv", index=False
)

# 6. Return ER analysis
return_er_cases = (
    df.loc[df["Activity_Name"] == "Return ER", "Case_ID"]
    .drop_duplicates()
)

total_cases = df["Case_ID"].nunique()
return_er_count = len(return_er_cases)

return_er_percentage = (
    return_er_count / total_cases * 100
    if total_cases else 0
)

# 7. Activity-wise analysis
activity_summary = (
    df.groupby("Activity_Name")
    .size()
    .reset_index(name="Event_Count")
)

activity_summary["Percentage"] = (
    activity_summary["Event_Count"] / len(df) * 100
).round(2)

activity_summary = activity_summary.sort_values(
    "Event_Count", ascending=False
)

activity_summary.to_csv(
    base_path / "activity_summary.csv", index=False
)

# 8. Overall process summary
summary = pd.DataFrame({
    "Metric": [
        "Total Cases",
        "Total Events",
        "Average Events Per Case",
        "Minimum Events Per Case",
        "Maximum Events Per Case",
        "Cases with Return ER",
        "Return ER Percentage",
        "Average Case Duration Hours",
        "Median Case Duration Hours",
        "Minimum Case Duration Hours",
        "Maximum Case Duration Hours"
    ],
    "Value": [
        total_cases,
        len(df),
        round(events_per_case["Total_Events"].mean(), 2),
        events_per_case["Total_Events"].min(),
        events_per_case["Total_Events"].max(),
        return_er_count,
        round(return_er_percentage, 2),
        round(case_metrics["Duration_Hours"].mean(), 2),
        round(case_metrics["Duration_Hours"].median(), 2),
        round(case_metrics["Duration_Hours"].min(), 2),
        round(case_metrics["Duration_Hours"].max(), 2)
    ]
})

summary.to_csv(
    base_path / "process_metrics_summary.csv", index=False
)

# 9. Display results
print("===== PROCESS METRICS =====")
print(summary.to_string(index=False))

print("\n===== TOP 10 ACTIVITY TRANSITIONS =====")
print(transitions.head(10).to_string(index=False))

print("\n===== ACTIVITY SUMMARY =====")
print(activity_summary.to_string(index=False))

print("\n===== DURATION CATEGORY SUMMARY =====")
print(case_metrics["Duration_Category"].value_counts())

print("\nAll output files generated successfully!")
print("1. activity_transitions.csv")
print("2. case_duration.csv")
print("3. activity_summary.csv")
print("4. process_metrics_summary.csv")
