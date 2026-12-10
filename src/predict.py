"""Inference helpers for the trained dengue severity pipeline."""

from __future__ import annotations

import math
from numbers import Real
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = (
    PROJECT_ROOT
    / "trained_models"
    / "dengue_severity_rf_pipeline.joblib"
)
SENSITIVITY_THRESHOLD = 0.40

JOINT_PAIN_SCORES = {"Absent": 0, "Moderate": 1, "Severe": 2}
NUMERIC_FEATURES = (
    "Age",
    "Fever_Duration",
    "WBC_Count",
    "NS1",
    "IgG",
    "IgM",
    "Headache",
    "Retro_Orbital_Pain",
    "Myalgia",
    "Rash",
)
BINARY_FEATURES = {
    "NS1",
    "IgG",
    "IgM",
    "Headache",
    "Retro_Orbital_Pain",
    "Myalgia",
    "Rash",
}
CATEGORICAL_FEATURES = ("Gender", "AreaType", "HouseType")
REQUIRED_FEATURES = {
    *NUMERIC_FEATURES,
    *CATEGORICAL_FEATURES,
    "Joint_Pain",
}


def load_model() -> Any:
    """Load the serialized pipeline from the project's trained_models folder."""
    if not MODEL_PATH.is_file():
        raise FileNotFoundError(
            f"Trained dengue severity model was not found: {MODEL_PATH}"
        )
    return joblib.load(MODEL_PATH)


def _validated_number(
    feature_name: str,
    value: object,
    *,
    binary: bool = False,
) -> int | float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ValueError(f"{feature_name} must be a numeric value.")

    number = float(value)
    if not math.isfinite(number) or number < 0:
        raise ValueError(f"{feature_name} must be a finite, non-negative value.")
    if binary and number not in (0.0, 1.0):
        raise ValueError(f"{feature_name} must be either 0 or 1.")

    return int(number) if number.is_integer() else number


def predict_dengue_severity(
    patient_data: dict,
    model: Any | None = None,
) -> dict[str, float | bool | str]:
    """Return a demo probability and threshold-based severity label."""
    if not isinstance(patient_data, dict):
        raise TypeError("patient_data must be a dictionary.")

    missing_features = sorted(REQUIRED_FEATURES.difference(patient_data))
    if missing_features:
        raise ValueError(
            "Missing required patient fields: " + ", ".join(missing_features)
        )

    joint_pain = patient_data["Joint_Pain"]
    if joint_pain not in JOINT_PAIN_SCORES:
        allowed_values = ", ".join(JOINT_PAIN_SCORES)
        raise ValueError(
            f"Joint_Pain must be one of: {allowed_values}."
        )

    validated = {
        name: _validated_number(
            name,
            patient_data[name],
            binary=name in BINARY_FEATURES,
        )
        for name in NUMERIC_FEATURES
    }

    for name in CATEGORICAL_FEATURES:
        value = patient_data[name]
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{name} must be a non-empty string.")

    joint_pain_score = JOINT_PAIN_SCORES[joint_pain]
    leukopenia_flag = int(validated["WBC_Count"] < 4_000)
    model_features: dict[str, str | int | float] = {
        **{name: patient_data[name] for name in CATEGORICAL_FEATURES},
        **validated,
        "Joint_Pain_Score": joint_pain_score,
        "Symptom_Score": sum(
            validated[name]
            for name in (
                "Headache",
                "Retro_Orbital_Pain",
                "Myalgia",
                "Rash",
            )
        ),
        "Serology_Index": sum(validated[name] for name in ("NS1", "IgG", "IgM")),
        "Leukopenia_Flag": leukopenia_flag,
        "Prolonged_Leukopenia": (
            validated["Fever_Duration"] * leukopenia_flag
        ),
    }

    estimator = load_model() if model is None else model
    if not hasattr(estimator, "predict_proba"):
        raise TypeError("The supplied model must implement predict_proba().")

    class_labels = getattr(estimator, "classes_", None)
    if class_labels is None or 1 not in class_labels:
        raise ValueError("The supplied model must expose a positive class labeled 1.")
    positive_class_index = list(class_labels).index(1)

    feature_names = getattr(estimator, "feature_names_in_", None)
    if feature_names is not None:
        missing_model_features = [
            name for name in feature_names if name not in model_features
        ]
        if missing_model_features:
            raise ValueError(
                "The model requires unsupported features: "
                + ", ".join(missing_model_features)
            )
        model_row = {
            name: model_features[name]
            for name in feature_names
        }
    else:
        model_row = model_features

    probabilities = estimator.predict_proba(pd.DataFrame([model_row]))
    probability = float(probabilities[0][positive_class_index])
    if not math.isfinite(probability) or not 0.0 <= probability <= 1.0:
        raise ValueError("The model returned an invalid probability.")

    is_severe = probability >= SENSITIVITY_THRESHOLD
    return {
        "probability": probability,
        "is_severe": is_severe,
        "label": "High Risk" if is_severe else "Low Risk",
        "threshold": SENSITIVITY_THRESHOLD,
    }
