import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

base_path = Path(__file__).resolve().parent

# Read activity frequency data
df = pd.read_csv(base_path / "activity_frequency.csv")

# Find Return ER activity
return_er = df[
    df["Activity_Name"].str.strip() == "Return ER"
]

if return_er.empty:
    print("Return ER activity not found in the dataset.")
else:
    count = return_er["Event_Count"].iloc[0]

    # Create bar chart
    plt.figure(figsize=(7, 5))

    plt.bar(["Return ER"], [count])

    plt.ylabel("Number of Events")
    plt.title("CareFlow - Return ER Activity Frequency")

    plt.text(
        0, count, str(count),
        ha="center", va="bottom"
    )

    plt.tight_layout()

    output_path = base_path / "return_er_analysis.png"
    plt.savefig(output_path, dpi=150)
    plt.show()

    print("Graph saved to:", output_path)