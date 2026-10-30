import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
INPUT_PATH = BASE_DIR / "case_duration.csv"
OUTLIERS_PATH = BASE_DIR / "case_duration_outliers.csv"
SUMMARY_PATH = BASE_DIR / "case_duration_outlier_summary.csv"


def analyze_case_duration_outliers():
    if not INPUT_PATH.exists():
        raise FileNotFoundError(f"Input file not found: {INPUT_PATH}")

    df = pd.read_csv(INPUT_PATH)

    required_columns = {"Case_ID", "Duration_Hours"}
    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Required columns missing: {sorted(missing_columns)}"
        )

    original_count = len(df)

    df["Duration_Hours"] = pd.to_numeric(
        df["Duration_Hours"], errors="coerce"
    )

    df = df.dropna(subset=["Case_ID", "Duration_Hours"]).copy()
    df = df[df["Duration_Hours"] >= 0].copy()

    if df.empty:
        raise ValueError("No valid case duration records available.")

    q1 = df["Duration_Hours"].quantile(0.25)
    q3 = df["Duration_Hours"].quantile(0.75)
    iqr = q3 - q1
    lower_bound = max(0, q1 - 1.5 * iqr)
    upper_bound = q3 + 1.5 * iqr

    df["Outlier_Type"] = "Normal"
    df.loc[df["Duration_Hours"] < lower_bound, "Outlier_Type"] = (
        "Lower Outlier"
    )
    df.loc[df["Duration_Hours"] > upper_bound, "Outlier_Type"] = (
        "Upper Outlier"
    )

    outliers = df[df["Outlier_Type"] != "Normal"].copy()
    outliers = outliers.sort_values(
        "Duration_Hours", ascending=False
    )

    total_cases = len(df)
    outlier_count = len(outliers)
    upper_outlier_count = int(
        (outliers["Outlier_Type"] == "Upper Outlier").sum()
    )
    lower_outlier_count = int(
        (outliers["Outlier_Type"] == "Lower Outlier").sum()
    )

    summary = pd.DataFrame([{
        "Original_Records": original_count,
        "Valid_Cases_Analyzed": total_cases,
        "Excluded_Records": original_count - total_cases,
        "Q1_Hours": round(q1, 2),
        "Q3_Hours": round(q3, 2),
        "IQR_Hours": round(iqr, 2),
        "Lower_Bound_Hours": round(lower_bound, 2),
        "Upper_Bound_Hours": round(upper_bound, 2),
        "Total_Outliers": outlier_count,
        "Lower_Outliers": lower_outlier_count,
        "Upper_Outliers": upper_outlier_count,
        "Outlier_Percentage": round(
            outlier_count / total_cases * 100, 2
        ),
        "Median_Duration_Hours": round(
            df["Duration_Hours"].median(), 2
        ),
        "Maximum_Duration_Hours": round(
            df["Duration_Hours"].max(), 2
        )
    }])

    outliers.to_csv(OUTLIERS_PATH, index=False)
    summary.to_csv(SUMMARY_PATH, index=False)

    print("===== CASE DURATION OUTLIER ANALYSIS =====")
    print("Valid cases analyzed:", total_cases)
    print("Excluded records:", original_count - total_cases)
    print("Q1 (hours):", round(q1, 2))
    print("Q3 (hours):", round(q3, 2))
    print("IQR (hours):", round(iqr, 2))
    print("Upper outlier threshold (hours):", round(upper_bound, 2))
    print("Total outliers:", outlier_count)
    print("Lower outliers:", lower_outlier_count)
    print("Upper outliers:", upper_outlier_count)
    print(
        "Outlier percentage:",
        round(outlier_count / total_cases * 100, 2), "%"
    )
    print("\nTop 10 longest-duration cases:")
    print(
        df.sort_values("Duration_Hours", ascending=False)
        .head(10)[["Case_ID", "Duration_Hours"]]
        .to_string(index=False)
    )
    print("\nOutlier details saved to:", OUTLIERS_PATH)
    print("Summary saved to:", SUMMARY_PATH)


if __name__ == "__main__":
    analyze_case_duration_outliers()
