
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

base_path = Path(__file__).resolve().parent

df = pd.read_csv(base_path / "activity_frequency.csv")
df = df.sort_values("Event_Count", ascending=True)

plt.figure(figsize=(10, 6))
plt.barh(df["Activity_Name"], df["Event_Count"])
plt.xlabel("Number of Events")
plt.ylabel("Activity")
plt.title("CareFlow - Activity Frequency")
plt.tight_layout()

output_path = base_path / "activity_frequency.png"
plt.savefig(output_path, dpi=150)
plt.show()

print("Graph saved to:", output_path)
