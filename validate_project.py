"""Quick data-quality checks for the portfolio project."""

from pathlib import Path

import pandas as pd


DATA_PATH = Path(__file__).parent / "data" / "hospital_patients.csv"
REQUIRED_COLUMNS = {
    "patient_id", "age", "gender", "admission_date", "discharge_date",
    "department", "diagnosis", "length_of_stay", "treatment_cost",
    "readmitted_30_days", "patient_satisfaction",
}


def main() -> None:
    df = pd.read_csv(DATA_PATH, parse_dates=["admission_date", "discharge_date"])
    missing_columns = REQUIRED_COLUMNS.difference(df.columns)
    assert not missing_columns, f"Missing columns: {sorted(missing_columns)}"
    assert not df["patient_id"].duplicated().any(), "Patient IDs must be unique"
    assert df[list(REQUIRED_COLUMNS)].notna().all().all(), "Required fields contain null values"
    assert (df["discharge_date"] >= df["admission_date"]).all(), "Invalid discharge date"
    assert df["age"].between(1, 120).all(), "Invalid patient age"
    assert df["patient_satisfaction"].between(1, 5).all(), "Invalid satisfaction score"
    assert (df["length_of_stay"] >= 1).all(), "Invalid length of stay"
    assert (df["treatment_cost"] > 0).all(), "Invalid treatment cost"
    print(f"All validation checks passed for {len(df):,} records.")


if __name__ == "__main__":
    main()
