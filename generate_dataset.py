"""Generate a reproducible synthetic hospital admissions dataset."""

from pathlib import Path

import numpy as np
import pandas as pd


OUTPUT_PATH = Path(__file__).parent / "data" / "hospital_patients.csv"
SEED = 42
ROWS = 2500


def generate_dataset(rows: int = ROWS, seed: int = SEED) -> pd.DataFrame:
    rng = np.random.default_rng(seed)

    departments = np.array(["Cardiology", "Neurology", "Orthopedics", "Pediatrics", "General Medicine", "Oncology"])
    department_prob = [0.17, 0.12, 0.18, 0.15, 0.28, 0.10]
    diagnosis_by_department = {
        "Cardiology": ["Hypertension", "Heart Disease", "Arrhythmia"],
        "Neurology": ["Migraine", "Stroke", "Epilepsy"],
        "Orthopedics": ["Fracture", "Arthritis", "Back Pain"],
        "Pediatrics": ["Viral Fever", "Asthma", "Gastroenteritis"],
        "General Medicine": ["Diabetes", "Pneumonia", "Viral Fever"],
        "Oncology": ["Breast Cancer", "Lung Cancer", "Lymphoma"],
    }
    doctors_by_department = {
        "Cardiology": ["Dr. A. Sharma", "Dr. P. Mehta"],
        "Neurology": ["Dr. N. Verma", "Dr. S. Kapoor"],
        "Orthopedics": ["Dr. R. Singh", "Dr. K. Nair"],
        "Pediatrics": ["Dr. M. Iyer", "Dr. T. Das"],
        "General Medicine": ["Dr. J. Gupta", "Dr. L. Khan"],
        "Oncology": ["Dr. V. Rao", "Dr. D. Bose"],
    }

    department = rng.choice(departments, rows, p=department_prob)
    diagnosis = np.array([rng.choice(diagnosis_by_department[d]) for d in department])
    doctor = np.array([rng.choice(doctors_by_department[d]) for d in department])
    admission_date = pd.to_datetime("2024-01-01") + pd.to_timedelta(rng.integers(0, 730, rows), unit="D")

    age = np.clip(np.rint(rng.normal(44, 22, rows)), 1, 92).astype(int)
    pediatric_mask = department == "Pediatrics"
    age[pediatric_mask] = rng.integers(1, 18, pediatric_mask.sum())

    emergency_probability = np.where(np.isin(diagnosis, ["Stroke", "Heart Disease", "Fracture", "Pneumonia"]), 0.68, 0.30)
    admission_type = np.where(rng.random(rows) < emergency_probability, "Emergency", "Scheduled")

    base_stay = {"Cardiology": 5, "Neurology": 6, "Orthopedics": 5, "Pediatrics": 3, "General Medicine": 4, "Oncology": 8}
    length_of_stay = np.array([max(1, int(rng.poisson(base_stay[d]))) for d in department])
    discharge_date = admission_date + pd.to_timedelta(length_of_stay, unit="D")

    daily_cost = {"Cardiology": 14500, "Neurology": 13200, "Orthopedics": 11000, "Pediatrics": 7200, "General Medicine": 8200, "Oncology": 18500}
    treatment_cost = np.array([
        max(5000, round(length_of_stay[i] * daily_cost[d] * rng.uniform(0.75, 1.35), 2))
        for i, d in enumerate(department)
    ])

    severity = rng.choice(["Mild", "Moderate", "Severe"], rows, p=[0.37, 0.44, 0.19])
    readmission_probability = 0.06 + (severity == "Severe") * 0.14 + (length_of_stay >= 8) * 0.05
    readmitted_30_days = np.where(rng.random(rows) < readmission_probability, "Yes", "No")
    satisfaction = np.clip(np.rint(rng.normal(4.15, 0.75, rows) - (readmitted_30_days == "Yes") * 0.45), 1, 5).astype(int)

    df = pd.DataFrame({
        "patient_id": [f"PAT{i:05d}" for i in range(1, rows + 1)],
        "age": age,
        "gender": rng.choice(["Male", "Female", "Other"], rows, p=[0.49, 0.49, 0.02]),
        "city": rng.choice(["Bhubaneswar", "Patna", "Kolkata", "Ranchi", "Cuttack", "Delhi"], rows),
        "blood_group": rng.choice(["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"], rows, p=[.25, .06, .23, .05, .09, .02, .26, .04]),
        "admission_date": admission_date,
        "discharge_date": discharge_date,
        "admission_type": admission_type,
        "department": department,
        "doctor": doctor,
        "diagnosis": diagnosis,
        "severity": severity,
        "length_of_stay": length_of_stay,
        "treatment_cost": treatment_cost,
        "insurance_provider": rng.choice(["Ayushman Bharat", "Star Health", "HDFC ERGO", "ICICI Lombard", "Self Pay"], rows, p=[.24, .18, .17, .16, .25]),
        "readmitted_30_days": readmitted_30_days,
        "patient_satisfaction": satisfaction,
    }).sort_values("admission_date").reset_index(drop=True)

    return df


if __name__ == "__main__":
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    data = generate_dataset()
    data.to_csv(OUTPUT_PATH, index=False, date_format="%Y-%m-%d")
    print(f"Created {len(data):,} rows at {OUTPUT_PATH}")

