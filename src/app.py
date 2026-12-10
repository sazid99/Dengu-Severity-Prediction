"""Streamlit interface for the dengue severity demonstration."""

from __future__ import annotations

from typing import Any

import streamlit as st

if __package__:
    from .predict import load_model, predict_dengue_severity
else:
    from predict import load_model, predict_dengue_severity


@st.cache_resource
def get_model() -> Any:
    """Cache the loaded pipeline for the lifetime of the Streamlit process."""
    return load_model()


st.set_page_config(
    page_title="Dengue Disease Severity Prediction System",
    page_icon="🩺",
    layout="wide",
)
st.title("Dengue Disease Severity Prediction System")
st.caption("Course: CSE 4357 — Principles and Techniques of Data Science")
st.warning(
    "Educational demonstration only. This model is not a diagnosis or a "
    "validated clinical decision tool. Always rely on qualified clinical "
    "assessment."
)
st.info(
    "The 0.40 threshold is for demonstration. The 100% held-out recall reported "
    "in the analysis came from a separate 10:1 cost-sensitive Random Forest; "
    "the saved pipeline served here is the CV-selected balanced Random Forest."
)

with st.form("patient_assessment"):
    st.subheader("Demographics & Environment")
    demographic_columns = st.columns(2)
    with demographic_columns[0]:
        gender = st.selectbox("Gender", ["Female", "Male"])
        age = st.number_input("Age (years)", min_value=0, max_value=120, value=30)
    with demographic_columns[1]:
        area_type = st.selectbox("Area Type", ["Developed", "Undeveloped"])
        house_type = st.selectbox(
            "House Type",
            ["Building", "Other", "Tinshed"],
        )

    st.subheader("Hematological & Serological Markers")
    marker_columns = st.columns(2)
    with marker_columns[0]:
        fever_duration = st.number_input(
            "Fever Duration (days)",
            min_value=0,
            max_value=60,
            value=3,
            help="The training sample contained values from 0 to 7 days.",
        )
        wbc_count = st.number_input(
            "WBC Count (cells/µL)",
            min_value=0,
            max_value=100_000,
            value=5_000,
        )
    with marker_columns[1]:
        ns1 = st.selectbox(
            "NS1",
            [0, 1],
            format_func=lambda value: "Positive" if value else "Negative",
        )
        igg = st.selectbox(
            "IgG",
            [0, 1],
            format_func=lambda value: "Positive" if value else "Negative",
        )
        igm = st.selectbox(
            "IgM",
            [0, 1],
            format_func=lambda value: "Positive" if value else "Negative",
        )

    st.subheader("Clinical Symptoms")
    symptom_columns = st.columns(2)
    with symptom_columns[0]:
        joint_pain = st.selectbox(
            "Joint Pain",
            ["Absent", "Moderate", "Severe"],
        )
        headache = st.selectbox(
            "Headache",
            [0, 1],
            format_func=lambda value: "Present" if value else "Absent",
        )
        retro_orbital_pain = st.selectbox(
            "Retro-orbital Pain",
            [0, 1],
            format_func=lambda value: "Present" if value else "Absent",
        )
    with symptom_columns[1]:
        myalgia = st.selectbox(
            "Myalgia",
            [0, 1],
            format_func=lambda value: "Present" if value else "Absent",
        )
        rash = st.selectbox(
            "Rash",
            [0, 1],
            format_func=lambda value: "Present" if value else "Absent",
        )

    submitted = st.form_submit_button(
        "Estimate severity risk",
        type="primary",
        use_container_width=True,
    )

if submitted:
    patient_data = {
        "Gender": gender,
        "Age": age,
        "AreaType": area_type,
        "HouseType": house_type,
        "Fever_Duration": fever_duration,
        "WBC_Count": wbc_count,
        "NS1": ns1,
        "IgG": igg,
        "IgM": igm,
        "Joint_Pain": joint_pain,
        "Headache": headache,
        "Retro_Orbital_Pain": retro_orbital_pain,
        "Myalgia": myalgia,
        "Rash": rash,
    }
    result = predict_dengue_severity(patient_data, model=get_model())
    st.subheader("Prediction")
    st.metric(
        "Predicted severe-label probability",
        f"{result['probability']:.1%}",
    )
    st.progress(result["probability"])
    st.caption(
        f"Demonstration threshold: {result['threshold']:.2f}. "
        "This probability is not a confirmed diagnosis."
    )

    if result["is_severe"]:
        st.error(
            "HIGH RISK — the model score meets the demonstration threshold. "
            "A qualified clinician must assess the patient."
        )
    else:
        st.success(
            "LOW RISK by the demonstration threshold. This result does not "
            "rule out dengue or severe disease; clinical assessment remains "
            "important."
        )
