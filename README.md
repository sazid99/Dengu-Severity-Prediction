# Machine Learning-Based Prediction of Dengue Disease Severity Using Clinical and Hematological Features

An exploratory, reproducible machine-learning project for dengue severity risk assessment using a Dhaka-region dataset. The repository includes the analysis notebook, a Streamlit demonstration, trained model artifact, technical reports, CEP justification form, and presentation.

> **Clinical-use notice:** This project is an educational research prototype, not a medical device or diagnostic tool. The target is a study-defined proxy, the data provenance and sampling frame are undocumented in the supplied materials, and no external or prospective clinical validation has been performed. Predictions must not replace clinical assessment.

## Overview and Clinical Motivation

Dengue triage in Dhaka, Bangladesh is challenging because early symptoms can overlap while severe cases are a minority in the analyzed records. This project investigates whether routine demographic, symptom, hematological, and serological features can help identify records meeting a study-defined severity rule.

The binary target is derived from `Outcome`, `Platelet_Count`, and `Body_Temperature`. These target-defining fields are excluded from model predictors to prevent deterministic target leakage. The analysis uses a stratified 80/20 split before learned preprocessing, with scaling and one-hot encoding fitted inside cross-validation pipelines.

A separate 10:1 cost-sensitive Random Forest reached **100% recall (27/27 severe-proxy-positive records; zero false negatives)** at a score threshold of **τ = 0.40** on the held-out test sample. It flagged 102 of 200 records and had 0.265 precision. This is a sample-specific result, not evidence of clinical effectiveness or mortality reduction. Importantly, the threshold-analysis estimator is **not** the same as the bundled CV-selected balanced Random Forest used by the app; the 100% recall result must not be attributed to the saved model or Streamlit demo.

## Dataset and Target

- `data/dhaka_region_dataset.csv`: 1,000 records and 19 source attributes.
- `data/dhaka_dengue_cleaned.csv`: additional cleaned dataset file.
- Target proxy: `Severity = 1` when `Outcome == 1`, `Platelet_Count < 80,000`, and `Body_Temperature >= 39.0 °C`; otherwise `Severity = 0`.
- Class distribution: **86.3% non-severe proxy labels** and **13.7% severe proxy labels**.

The target rule is WHO-inspired but is not an official WHO classification or clinician-adjudicated outcome. The dataset files do not document patient-level provenance, data collection timing, or sampling procedures. The project maintainer has confirmed that the included data and model are authorized for public release.

## Key Results

The following table reports held-out test metrics at the default 0.50 threshold; CV ROC-AUC is the best mean ROC-AUC from the five-fold model search.

| Model | CV ROC-AUC | Test ROC-AUC | PR-AUC | Recall | F1-Score |
|---|---:|---:|---:|---:|---:|
| Random Forest (`class_weight="balanced"`) | 0.803 | 0.775 | 0.263 | 0.593 | 0.348 |
| Gradient Boosting | 0.801 | 0.780 | 0.262 | 0.000 | 0.000 |
| Logistic Regression (`class_weight="balanced"`) | 0.788 | 0.770 | 0.253 | 0.815 | 0.376 |
| Dummy baseline | 0.500 | 0.500 | 0.135 | 0.000 | 0.000 |

### Threshold and Ablation Results

| Analysis | Threshold | Recall | Precision | F1-Score | Flagged |
|---|---:|---:|---:|---:|---:|
| Separate 10:1 cost-sensitive Random Forest | 0.50 | 0.852 | 0.261 | 0.400 | 88/200 |
| Separate 10:1 cost-sensitive Random Forest | 0.40 | **1.000** | 0.265 | 0.419 | 102/200 |
| Separate 10:1 cost-sensitive Random Forest | 0.35 | **1.000** | 0.265 | 0.419 | 102/200 |

The final pipeline's controlled ablation at threshold 0.35 reports recall of **0.074** for raw, unweighted Random Forest, **0.111** for engineered, unweighted Random Forest, and **1.000** for both cost-sensitive variants. A separate comparison in the earlier `notebooks/modeling.ipynb` reports **0.037 → 1.000** for raw, unweighted versus engineered, cost-sensitive Random Forest. These are distinct workflows and should not be combined into one estimate; in the final controlled ablation, the raw cost-sensitive model also reaches 1.000, indicating that cost weighting—not feature engineering alone—is associated with the large recall change.

The Streamlit app applies a 0.40 demonstration threshold to the bundled CV-selected balanced pipeline. The separate 10:1 model's 100% recall result does not validate that app configuration.

## Repository Structure

```text
.
├── data/
│   ├── dhaka_region_dataset.csv
│   └── dhaka_dengue_cleaned.csv
├── notebooks/
│   ├── CSE_4357_Dengue_Severity_Pipeline.ipynb
│   ├── eda.ipynb
│   ├── modeling.ipynb
│   └── prepocessing.ipynb
├── src/
│   ├── __init__.py
│   ├── app.py
│   ├── predict.py
│   ├── build_report.py
│   ├── build_cep_form.py
│   └── generate_arch_diagrams.py
├── trained_models/
│   └── dengue_severity_rf_pipeline.joblib
├── report/
│   ├── CSE_4357_IEEE_Report.pdf
│   ├── CSE_4357_CEP_Justification.pdf
│   ├── CSE_4357_Technical_Report.md
│   └── figures/
├── presentation/
│   ├── CSE_4357_Dengue_Severity_Presentation.pptx
│   └── generate_presentation.py
├── pyproject.toml
├── requirements.txt
└── uv.lock
```

## Quickstart

### Prerequisites

- Python 3.14 or newer
- [`uv`](https://docs.astral.sh/uv/)

### Clone and install dependencies

```bash
git clone https://github.com/sazid99/Dengu-Severity-Prediction.git
cd Dengu-Severity-Prediction
uv sync
```

### Run the Jupyter analysis

The project dependencies do not include a notebook user interface; this command supplies it for the run without adding it to the project dependency manifest:

```bash
uv run --with notebook jupyter notebook notebooks/CSE_4357_Dengue_Severity_Pipeline.ipynb
```

### Launch the Streamlit demonstration

```bash
uv run streamlit run src/app.py
```

The app loads `trained_models/dengue_severity_rf_pipeline.joblib` and accepts demographics, environment, hematological/serological markers, and symptoms. The displayed probability and high/low risk category are for demonstration only.

## Authors and Course Metadata

- **Md Mahmuduzzaman Sazid** — Student ID: `23303400` · GitHub: [@sazid99](https://github.com/sazid99) · [mahmuduzzamansazid@gmail.com](mailto:mahmuduzzamansazid@gmail.com)
- **Md Shoaibul Islam** — Student ID: `23303377` · [sashoaib777@gmail.com](mailto:sashoaib777@gmail.com)

Department of Computer Science and Engineering, International University of Business Agriculture and Technology (IUBAT)

- **Course:** CSE 4357 — Principles and Techniques of Data Science
- **Instructor:** Ferdaus Anam Jibon
