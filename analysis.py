"""Command-line analysis that exports summary tables."""

from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "hospital_patients.csv"
OUTPUT_DIR = BASE_DIR / "outputs"


def load_data() -> pd.DataFrame:
    return pd.read_csv(DATA_PATH, parse_dates=["admission_date", "discharge_date"])


def run_analysis(df: pd.DataFrame) -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    department_summary = (
        df.groupby("department")
        .agg(
            admissions=("patient_id", "count"),
            average_stay_days=("length_of_stay", "mean"),
            total_revenue=("treatment_cost", "sum"),
            average_satisfaction=("patient_satisfaction", "mean"),
            readmissions=("readmitted_30_days", lambda x: (x == "Yes").sum()),
        )
        .reset_index()
    )
    department_summary["readmission_rate_pct"] = (
        department_summary["readmissions"] / department_summary["admissions"] * 100
    ).round(2)
    department_summary.to_csv(OUTPUT_DIR / "department_summary.csv", index=False)

    diagnosis_summary = (
        df.groupby("diagnosis")
        .agg(admissions=("patient_id", "count"), average_cost=("treatment_cost", "mean"))
        .sort_values("admissions", ascending=False)
        .reset_index()
    )
    diagnosis_summary.to_csv(OUTPUT_DIR / "diagnosis_summary.csv", index=False)

    print("Analysis completed successfully.")
    print(f"Total admissions: {len(df):,}")
    print(f"Total treatment revenue: INR {df['treatment_cost'].sum():,.0f}")
    print(f"30-day readmission rate: {(df['readmitted_30_days'].eq('Yes').mean() * 100):.2f}%")
    print(f"Results saved in: {OUTPUT_DIR}")


if __name__ == "__main__":
    run_analysis(load_data())

