# Hospital Patient Analytics Dashboard

A portfolio-ready Data Analytics project that explores hospital admissions, patient demographics, treatment costs, length of stay, readmissions, diagnoses, department performance and patient satisfaction.

> **Privacy note:** All 2,500 patient records in this repository are synthetic. They do not represent real people and are safe for public portfolio use.

## Project Objective

Hospital administrators need a simple way to monitor operational, clinical and financial performance. This dashboard answers questions such as:

- Which departments receive the most patients?
- How do monthly admission volumes change?
- Which diagnoses are most frequent?
- What is the 30-day readmission rate?
- Which departments generate the most treatment revenue?
- How do severity and length of stay affect satisfaction?

## Features

- Interactive filters for date, department, gender, admission type and severity
- Five KPI cards: admissions, revenue, average stay, readmission rate and satisfaction
- Monthly admission trend and department analysis
- Diagnosis and patient demographic analysis
- Readmission and clinical outcome analysis
- Revenue analysis by department and insurance provider
- Searchable patient table with CSV download
- Reproducible synthetic dataset generator
- Command-line summary analysis with exported CSV results

## Technology Stack

- Python
- Pandas and NumPy
- Streamlit
- Plotly
- CSV

## Project Structure

```text
hospital_patient_analytics/
├── app.py
├── analysis.py
├── generate_dataset.py
├── validate_project.py
├── requirements.txt
├── data/
│   └── hospital_patients.csv
├── outputs/                 # Created after running analysis.py
├── .gitignore
├── LICENSE
└── README.md
```

## Run in VS Code

### 1. Open the project folder

Extract the downloaded ZIP and open `hospital_patient_analytics` in VS Code.

### 2. Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows PowerShell:

```powershell
venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this once:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the dashboard

```bash
streamlit run app.py
```

The dashboard opens automatically in your browser, normally at `http://localhost:8501`.

## Optional Commands

Regenerate the same reproducible dataset:

```bash
python generate_dataset.py
```

Create department and diagnosis summary files:

```bash
python analysis.py
```

Validate dataset quality:

```bash
python validate_project.py
```

## Upload to GitHub

Create a new empty GitHub repository named `hospital-patient-analytics`, then run:

```bash
git init
git add .
git commit -m "Add Hospital Patient Analytics dashboard"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/hospital-patient-analytics.git
git push -u origin main
```

Replace `YOUR_USERNAME` with your GitHub username.

## Dataset Columns

| Column | Meaning |
|---|---|
| patient_id | Anonymous synthetic patient identifier |
| age, gender, city | Patient demographic fields |
| admission_date, discharge_date | Hospital visit dates |
| admission_type | Emergency or scheduled admission |
| department, doctor | Care assignment |
| diagnosis, severity | Clinical classification |
| length_of_stay | Number of admitted days |
| treatment_cost | Synthetic treatment cost in INR |
| insurance_provider | Payment or insurance category |
| readmitted_30_days | Whether readmitted within 30 days |
| patient_satisfaction | Rating from 1 to 5 |

## Resume Description

**Hospital Patient Analytics Dashboard | Python, Pandas, Streamlit, Plotly**

- Developed an interactive analytics dashboard for 2,500 synthetic hospital admission records.
- Analyzed department performance, patient demographics, treatment revenue, length of stay and 30-day readmissions.
- Implemented dynamic filters, KPI reporting, interactive charts and downloadable patient-level results.
- Built a reproducible data-generation and summary-analysis pipeline using Pandas and NumPy.

## Interview Explanation

**Problem:** Hospital decision-makers cannot easily understand patterns hidden in patient records.

**Solution:** I created an interactive Streamlit dashboard that cleans and aggregates admission data, calculates operational KPIs, and presents insights using Plotly visualizations.

**Important finding to discuss:** Departments with more severe cases generally have a longer average stay and higher treatment cost. Readmission rate must be compared with severity and case volume rather than interpreted alone.

**Future improvements:** Connect the dashboard to MySQL, add role-based login, deploy it on Streamlit Community Cloud, and build a readmission prediction model.

## Author

Rahul Raj
