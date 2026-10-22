
from pathlib import Path
import pandas as pd
import pm4py

# Project paths
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "Data" / "Processed" / "sepsis_event_log_processed.csv"
OUTPUT_DIR = BASE_DIR / "Data" / "Processed"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# Load processed data
df = pd.read_csv(DATA_PATH)
df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="coerce", utc=True)
df = df.dropna(subset=["Case_ID", "Activity_Name", "Timestamp"]).copy()
df = df.sort_values(["Case_ID", "Timestamp"])

# Prepare event log for PM4Py
event_log = pm4py.format_dataframe(
    df,
    case_id="Case_ID",
    activity_key="Activity_Name",
    timestamp_key="Timestamp"
)

# Discover process model
net, initial_marking, final_marking = pm4py.discover_petri_net_inductive(
    event_log
)

# Save process map
pm4py.save_vis_petri_net(
    net,
    initial_marking,
    final_marking,
    str(OUTPUT_DIR / "process_map.png")
)

# Export activity counts and case variants
activity_counts = (
    df["Activity_Name"]
    .value_counts()
    .rename_axis("Activity_Name")
    .reset_index(name="Event_Count")
)
activity_counts.to_csv(OUTPUT_DIR / "pm_activity_counts.csv", index=False)

variants = pm4py.get_variants_as_tuples(event_log)
variant_rows = [
    {
        "Variant": " -> ".join(variant),
        "Case_Count": cases
    }
    for variant, cases in variants.items()
]
pd.DataFrame(variant_rows).sort_values(
    "Case_Count", ascending=False
).to_csv(OUTPUT_DIR / "process_variants.csv", index=False)

print("Process mining completed.")
print("Events analyzed:", len(df))
print("Cases analyzed:", df["Case_ID"].nunique())
print("Activities:", df["Activity_Name"].nunique())
print("Process map:", OUTPUT_DIR / "process_map.png")
print("Activity counts and process variants saved.")
