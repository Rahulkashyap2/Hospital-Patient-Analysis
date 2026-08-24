"""Interactive Hospital Patient Analytics dashboard."""

from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "data" / "hospital_patients.csv"

st.set_page_config(page_title="Hospital Patient Analytics", page_icon="🏥", layout="wide")

st.markdown(
    """
    <style>
    .block-container {padding-top: 1.4rem; padding-bottom: 2rem;}
    [data-testid="stMetric"] {background: #ffffff; border: 1px solid #e6edf5; padding: 14px; border-radius: 12px;}
    .main-title {font-size: 2.2rem; font-weight: 750; color: #123b5d; margin-bottom: 0;}
    .subtitle {color: #61758a; margin-top: 0;}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    data = pd.read_csv(path, parse_dates=["admission_date", "discharge_date"])
    data["month"] = data["admission_date"].dt.to_period("M").astype(str)
    data["age_group"] = pd.cut(
        data["age"], bins=[0, 17, 35, 50, 65, 120], labels=["0-17", "18-35", "36-50", "51-65", "66+"]
    )
    return data


df = load_data(DATA_PATH)

st.markdown('<p class="main-title">🏥 Hospital Patient Analytics</p>', unsafe_allow_html=True)
st.markdown('<p class="subtitle">Admissions, clinical operations, revenue and patient outcome insights</p>', unsafe_allow_html=True)

with st.sidebar:
    st.header("Dashboard Filters")
    min_date, max_date = df["admission_date"].min().date(), df["admission_date"].max().date()
    date_range = st.date_input("Admission date", value=(min_date, max_date), min_value=min_date, max_value=max_date)
    selected_departments = st.multiselect("Department", sorted(df["department"].unique()), default=sorted(df["department"].unique()))
    selected_genders = st.multiselect("Gender", sorted(df["gender"].unique()), default=sorted(df["gender"].unique()))
    selected_types = st.multiselect("Admission type", sorted(df["admission_type"].unique()), default=sorted(df["admission_type"].unique()))
    selected_severity = st.multiselect("Severity", sorted(df["severity"].unique()), default=sorted(df["severity"].unique()))
    st.caption("Dataset is synthetic and intended for learning and portfolio use.")

start_date, end_date = (date_range if len(date_range) == 2 else (min_date, max_date))
filtered = df[
    df["admission_date"].dt.date.between(start_date, end_date)
    & df["department"].isin(selected_departments)
    & df["gender"].isin(selected_genders)
    & df["admission_type"].isin(selected_types)
    & df["severity"].isin(selected_severity)
].copy()

if filtered.empty:
    st.warning("No records match the selected filters. Please change your filter selection.")
    st.stop()

admissions = len(filtered)
revenue = filtered["treatment_cost"].sum()
avg_stay = filtered["length_of_stay"].mean()
readmission_rate = filtered["readmitted_30_days"].eq("Yes").mean() * 100
avg_satisfaction = filtered["patient_satisfaction"].mean()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Admissions", f"{admissions:,}")
k2.metric("Treatment Revenue", f"₹{revenue / 10_000_000:.2f} Cr")
k3.metric("Average Stay", f"{avg_stay:.1f} days")
k4.metric("Readmission Rate", f"{readmission_rate:.1f}%")
k5.metric("Satisfaction", f"{avg_satisfaction:.2f}/5")

tab1, tab2, tab3, tab4 = st.tabs(["Overview", "Clinical Insights", "Financial Insights", "Patient Records"])

COLOR_SEQUENCE = ["#176B87", "#64CCC5", "#DAFFFB", "#F4A261", "#E76F51", "#6D597A"]

with tab1:
    monthly = filtered.groupby("month", as_index=False).agg(admissions=("patient_id", "count"), revenue=("treatment_cost", "sum"))
    c1, c2 = st.columns([1.6, 1])
    with c1:
        fig = px.line(monthly, x="month", y="admissions", markers=True, title="Monthly Admission Trend", color_discrete_sequence=["#176B87"])
        fig.update_layout(xaxis_title="Month", yaxis_title="Admissions", hovermode="x unified")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        dept = filtered["department"].value_counts().rename_axis("department").reset_index(name="admissions")
        fig = px.bar(dept, x="admissions", y="department", orientation="h", title="Admissions by Department", color="department", color_discrete_sequence=COLOR_SEQUENCE)
        fig.update_layout(showlegend=False, yaxis_title="", xaxis_title="Admissions")
        st.plotly_chart(fig, use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        fig = px.pie(filtered, names="admission_type", hole=0.55, title="Emergency vs Scheduled Admissions", color_discrete_sequence=COLOR_SEQUENCE)
        st.plotly_chart(fig, use_container_width=True)
    with c4:
        age_gender = filtered.groupby(["age_group", "gender"], observed=True).size().reset_index(name="patients")
        fig = px.bar(age_gender, x="age_group", y="patients", color="gender", barmode="group", title="Patients by Age Group and Gender", color_discrete_sequence=COLOR_SEQUENCE)
        fig.update_layout(xaxis_title="Age Group", yaxis_title="Patients")
        st.plotly_chart(fig, use_container_width=True)

with tab2:
    c1, c2 = st.columns(2)
    with c1:
        diagnoses = filtered["diagnosis"].value_counts().head(10).rename_axis("diagnosis").reset_index(name="patients")
        fig = px.bar(diagnoses, x="patients", y="diagnosis", orientation="h", title="Top 10 Diagnoses", color="patients", color_continuous_scale="Teal")
        fig.update_layout(yaxis={"categoryorder": "total ascending"}, xaxis_title="Patients", yaxis_title="")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        readmit = filtered.groupby("department").agg(total=("patient_id", "count"), readmitted=("readmitted_30_days", lambda x: x.eq("Yes").sum())).reset_index()
        readmit["rate"] = readmit["readmitted"] / readmit["total"] * 100
        fig = px.bar(readmit, x="department", y="rate", title="30-Day Readmission Rate by Department", color="rate", color_continuous_scale="OrRd")
        fig.update_layout(xaxis_title="", yaxis_title="Readmission Rate (%)")
        st.plotly_chart(fig, use_container_width=True)

    outcome = filtered.groupby("severity").agg(avg_stay=("length_of_stay", "mean"), avg_satisfaction=("patient_satisfaction", "mean"), patients=("patient_id", "count")).reset_index()
    fig = go.Figure()
    fig.add_bar(x=outcome["severity"], y=outcome["avg_stay"], name="Average Stay (days)", marker_color="#176B87")
    fig.add_scatter(x=outcome["severity"], y=outcome["avg_satisfaction"], name="Satisfaction (/5)", mode="lines+markers", yaxis="y2", marker_color="#E76F51")
    fig.update_layout(title="Length of Stay and Satisfaction by Severity", yaxis=dict(title="Average Stay"), yaxis2=dict(title="Satisfaction", overlaying="y", side="right", range=[0, 5.5]), legend=dict(orientation="h"))
    st.plotly_chart(fig, use_container_width=True)

with tab3:
    c1, c2 = st.columns(2)
    with c1:
        dept_revenue = filtered.groupby("department", as_index=False)["treatment_cost"].sum().sort_values("treatment_cost", ascending=False)
        fig = px.bar(dept_revenue, x="department", y="treatment_cost", title="Revenue by Department", color="department", color_discrete_sequence=COLOR_SEQUENCE)
        fig.update_layout(showlegend=False, xaxis_title="", yaxis_title="Revenue (₹)")
        st.plotly_chart(fig, use_container_width=True)
    with c2:
        insurer = filtered.groupby("insurance_provider", as_index=False)["treatment_cost"].sum().sort_values("treatment_cost", ascending=False)
        fig = px.pie(insurer, names="insurance_provider", values="treatment_cost", hole=.45, title="Revenue by Payment Provider", color_discrete_sequence=COLOR_SEQUENCE)
        st.plotly_chart(fig, use_container_width=True)

    fig = px.scatter(filtered, x="length_of_stay", y="treatment_cost", color="department", size="patient_satisfaction", hover_data=["diagnosis", "severity"], title="Treatment Cost vs Length of Stay", color_discrete_sequence=COLOR_SEQUENCE)
    fig.update_layout(xaxis_title="Length of Stay (days)", yaxis_title="Treatment Cost (₹)")
    st.plotly_chart(fig, use_container_width=True)

with tab4:
    st.subheader("Filtered Patient Records")
    search = st.text_input("Search patient ID, diagnosis, doctor or city")
    records = filtered.copy()
    if search:
        mask = records[["patient_id", "diagnosis", "doctor", "city"]].astype(str).apply(lambda col: col.str.contains(search, case=False, na=False)).any(axis=1)
        records = records[mask]
    display_columns = ["patient_id", "age", "gender", "city", "admission_date", "department", "doctor", "diagnosis", "severity", "length_of_stay", "treatment_cost", "readmitted_30_days", "patient_satisfaction"]
    st.dataframe(records[display_columns], use_container_width=True, hide_index=True)
    st.download_button("Download filtered data", records[display_columns].to_csv(index=False), "filtered_hospital_data.csv", "text/csv")

