import pandas as pd
from pathlib import Path

# Locate the processed dataset
BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "Data" / "Processed" / "sepsis_event_log_processed.csv"
OUTPUT_PATH = BASE_DIR / "case_complexity_summary.csv"


def generate_case_complexity_summary():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Processed dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)

    # Validate required columns
    required_columns = {"Case_ID", "Activity_Name"}
    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Required columns missing from dataset: {sorted(missing_columns)}"
        )

    # Exclude records without a case identifier
    df = df.dropna(subset=["Case_ID"]).copy()

    # Calculate case-level metrics
    summary = (
    df.groupby("Case_ID")
    .agg(
        Total_Events=("Activity_Name", "size"),
        Distinct_Activities=("Activity_Name", "nunique"),
        Repeated_Activity_Events=(
            "Activity_Name",
            lambda activities: len(activities) - activities.nunique()
        )
    )
    .reset_index()
)

    # Categorize cases by observed event volume
    summary["Case_Complexity"] = pd.cut(
        summary["Total_Events"],
        bins=[0, 5, 15, float("inf")],
        labels=["Low", "Medium", "High"],
        include_lowest=True
    )

    summary = summary.sort_values(
        by="Total_Events",
        ascending=False
    )

    summary.to_csv(OUTPUT_PATH, index=False)

    print("===== CASE COMPLEXITY ANALYSIS =====")
    print("Cases analyzed:", len(summary))
    print("Total events analyzed:", int(summary["Total_Events"].sum()))
    print(
        "Average events per case:",
        round(summary["Total_Events"].mean(), 2)
    )
    print("\nCase complexity distribution:")
    print(summary["Case_Complexity"].value_counts().to_string())
    print("\nTop 10 cases by event count:")
    print(summary.head(10).to_string(index=False))
    print("\nSummary saved to:", OUTPUT_PATH)


if __name__ == "__main__":
    generate_case_complexity_summary()
