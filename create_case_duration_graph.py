import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

base_path = Path(__file__).resolve().parent

# Read case duration data
df = pd.read_csv(base_path / "case_duration.csv")

# Convert duration to numeric
df["Duration_Hours"] = pd.to_numeric(
    df["Duration_Hours"], errors="coerce"
)

df = df.dropna(subset=["Duration_Hours"])
df = df[df["Duration_Hours"] >= 0]

# Create histogram
plt.figure(figsize=(10, 6))

plt.hist(
    df["Duration_Hours"],
    bins=30,
    edgecolor="black"
)

plt.xlabel("Case Duration (Hours)")
plt.ylabel("Number of Cases")
plt.title("CareFlow - Case Duration Distribution")

plt.tight_layout()

output_path = base_path / "case_duration_distribution.png"
plt.savefig(output_path, dpi=150)
plt.show()

print("Graph saved to:", output_path)
