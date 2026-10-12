
import pandas as pd
from pathlib import Path

file_path = Path(__file__).resolve().parent / "Data" / "Raw" / "sepsis_event_log.csv"

df = pd.read_csv(file_path)

print("===== DATASET OVERVIEW =====")
print("Rows:", df.shape[0])
print("Columns:", df.shape[1])

print("\n===== COLUMN NAMES =====")
print(df.columns.tolist())

print("\n===== MISSING VALUES =====")
print(df.isnull().sum().sort_values(ascending=False))

print("\n===== DUPLICATE ROWS =====")
print(df.duplicated().sum())

print("\n===== SAMPLE DATA =====")
print(df.head())


print("\n===== ROWS WITH MISSING CASE_ID =====")
print(df[df["Case_ID"].isna()].head(10))

print("\n===== EXACT DUPLICATE ROW =====")
print(df[df.duplicated(keep=False)])

print("\n===== MISSING VALUES BY ACTIVITY =====")
print(
    df.groupby("Activity_Name")["Case_ID"]
      .apply(lambda s: s.isna().sum())
      .sort_values(ascending=False)
      .head(10)
)
