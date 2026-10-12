import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

base_path = Path(__file__).resolve().parent

# Read activity transition data
df = pd.read_csv(base_path / "activity_transitions.csv")

# Create transition labels
df["Transition"] = (
    df["Activity_Name"] + " → " + df["Next_Activity"]
)

# Select top 10 transitions
df = df.sort_values(
    "Transition_Count", ascending=True
).tail(10)

# Create horizontal bar chart
plt.figure(figsize=(12, 7))

plt.barh(
    df["Transition"],
    df["Transition_Count"]
)

plt.xlabel("Number of Transitions")
plt.ylabel("Activity Transition")
plt.title("CareFlow - Top 10 Activity Transitions")

plt.tight_layout()

output_path = base_path / "activity_transitions.png"
plt.savefig(output_path, dpi=150)
plt.show()

print("Graph saved to:", output_path)