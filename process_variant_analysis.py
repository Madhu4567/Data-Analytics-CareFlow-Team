import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

DATA_PATH = (
    BASE_DIR
    / "Data"
    / "Processed"
    / "sepsis_event_log_processed.csv"
)

SUMMARY_PATH = BASE_DIR / "process_variant_summary.csv"
DETAIL_PATH = BASE_DIR / "case_process_variants.csv"


def analyze_process_variants():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)

    required_columns = {"Case_ID", "Activity_Name", "Timestamp"}
    missing_columns = required_columns - set(df.columns)

    if missing_columns:
        raise ValueError(
            f"Required columns missing: {sorted(missing_columns)}"
        )

    initial_rows = len(df)

    df["Timestamp"] = pd.to_datetime(
    df["Timestamp"],
    errors="coerce",
    utc=True
)

    df = df.dropna(
        subset=["Case_ID", "Activity_Name", "Timestamp"]
    ).copy()

    excluded_rows = initial_rows - len(df)

    # Preserve original row order when timestamps are equal.
    df["_original_order"] = range(len(df))

    df = df.sort_values(
        ["Case_ID", "Timestamp", "_original_order"],
        kind="stable"
    )

    # Represent each case as its chronological activity sequence.
    case_variants = (
        df.groupby("Case_ID", sort=False)["Activity_Name"]
        .agg(list)
        .reset_index(name="Activities")
    )

    case_variants["Variant"] = case_variants["Activities"].apply(
        lambda activities: " -> ".join(map(str, activities))
    )

    case_variants["Event_Count"] = case_variants["Activities"].apply(
        len
    )

    case_variants["Variant_ID"] = (
        case_variants["Variant"].map(
            {variant: f"V{i:03d}" for i, variant in enumerate(
                case_variants["Variant"].drop_duplicates(), start=1
            )}
        )
    )

    # Count cases following each unique pathway.
    summary = (
        case_variants.groupby(
            ["Variant_ID", "Variant"], as_index=False
        )
        .agg(
            Case_Count=("Case_ID", "nunique"),
            Activity_Count=("Event_Count", "first")
        )
    )

    total_cases = case_variants["Case_ID"].nunique()

    summary["Percentage_of_Cases"] = (
        summary["Case_Count"] / total_cases * 100
    ).round(2)

    summary = summary.sort_values(
        ["Case_Count", "Variant_ID"],
        ascending=[False, True]
    ).reset_index(drop=True)

    case_variants.drop(columns=["Activities"]).to_csv(
        DETAIL_PATH, index=False
    )
    summary.to_csv(SUMMARY_PATH, index=False)

    print("===== PROCESS VARIANT ANALYSIS =====")
    print("Cases analyzed:", total_cases)
    print("Unique process variants:", summary["Variant"].nunique())
    print("Rows excluded:", excluded_rows)

    print("\nTop 10 most common pathways:")
    print(summary.head(10).to_string(index=False))

    print("\nTop pathway percentage:")
    print(f"{summary.iloc[0]['Percentage_of_Cases']}%")

    print("\nFiles saved:")
    print(SUMMARY_PATH)
    print(DETAIL_PATH)


if __name__ == "__main__":
    analyze_process_variants()