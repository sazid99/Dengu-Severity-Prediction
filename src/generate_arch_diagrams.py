"""Generate publication-ready methodology diagrams for the IEEE report."""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

PROJECT_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_DIR = PROJECT_ROOT / "report" / "figures"
OUTPUTS = {
    "system": OUTPUT_DIR / "fig1_system_architecture.png",
    "model": OUTPUT_DIR / "fig2_model_architecture.png",
    "flow": OUTPUT_DIR / "fig3_input_output_flow.png",
}

NAVY = "#17365D"
BLUE = "#DCE8F5"
TEAL = "#DDF0EC"
GOLD = "#FFF0CE"
GRAY = "#F0F2F4"
INK = "#17212B"


def add_box(
    ax,
    center: tuple[float, float],
    width: float,
    height: float,
    text: str,
    *,
    fill: str = BLUE,
    fontsize: float = 10,
    bold: bool = False,
) -> None:
    x, y = center
    patch = FancyBboxPatch(
        (x - width / 2, y - height / 2),
        width,
        height,
        boxstyle="round,pad=0.025,rounding_size=0.06",
        facecolor=fill,
        edgecolor=NAVY,
        linewidth=1.3,
    )
    ax.add_patch(patch)
    ax.text(
        x,
        y,
        text,
        ha="center",
        va="center",
        color=INK,
        fontsize=fontsize,
        fontweight="bold" if bold else "normal",
        wrap=True,
        linespacing=1.25,
    )


def add_arrow(ax, start: tuple[float, float], end: tuple[float, float]) -> None:
    ax.add_patch(
        FancyArrowPatch(
            start,
            end,
            arrowstyle="-|>",
            mutation_scale=13,
            color=NAVY,
            linewidth=1.35,
            shrinkA=2,
            shrinkB=2,
        )
    )


def save_figure(fig, destination: Path) -> None:
    destination.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(destination, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def create_system_architecture() -> None:
    fig, ax = plt.subplots(figsize=(5.4, 7.0))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    boxes = [
        (
            0.89,
            "Tabular record acquisition\n19 source attributes\nProvenance and sampling frame undocumented",
            GRAY,
        ),
        (
            0.73,
            "Study-defined severity target\nOutcome = 1 AND Platelets < 80,000\nAND temperature ≥ 39 °C",
            GOLD,
        ),
        (
            0.57,
            "Leakage control and feature engineering\nExclude Outcome, Platelet_Count,\nBody_Temperature; derive study features",
            TEAL,
        ),
        (
            0.41,
            "Stratified 80/20 train–test split\nRANDOM_STATE = 42\nBefore fold-fitted transformations",
            BLUE,
        ),
        (
            0.25,
            "Pipeline modeling and validation\nColumnTransformer; 5-fold StratifiedKFold\nGridSearchCV; class-weighted estimators",
            BLUE,
        ),
        (
            0.09,
            "Separate threshold analysis\n10:1 cost-sensitive Random Forest\nτ = 0.40; report sensitivity and alert burden",
            GOLD,
        ),
    ]
    for y, text, fill in boxes:
        add_box(ax, (0.5, y), 0.88, 0.12, text, fill=fill, fontsize=11)
    for upper, lower in zip(boxes, boxes[1:]):
        add_arrow(ax, (0.5, upper[0] - 0.063), (0.5, lower[0] + 0.063))

    ax.set_title(
        "End-to-End Analysis Architecture",
        fontsize=14,
        fontweight="bold",
        color=NAVY,
        pad=10,
    )
    save_figure(fig, OUTPUTS["system"])


def create_model_architecture() -> None:
    fig, ax = plt.subplots(figsize=(6.1, 5.8))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    add_box(
        ax,
        (0.5, 0.91),
        0.82,
        0.10,
        "Leakage-excluded training features",
        fill=GRAY,
        fontsize=11,
        bold=True,
    )
    add_arrow(ax, (0.5, 0.86), (0.5, 0.81))
    add_box(
        ax,
        (0.5, 0.75),
        0.88,
        0.14,
        "ColumnTransformer\nNumeric → StandardScaler\nCategorical → OneHotEncoder",
        fill=TEAL,
        fontsize=11,
    )
    add_arrow(ax, (0.5, 0.68), (0.5, 0.63))

    add_box(
        ax,
        (0.28, 0.49),
        0.43,
        0.23,
        "CROSS-VALIDATED MODEL\nRandom Forest\nclass_weight='balanced'\n5-fold StratifiedKFold\nGridSearchCV, ROC-AUC",
        fill=BLUE,
        fontsize=10.5,
    )
    add_box(
        ax,
        (0.74, 0.49),
        0.43,
        0.23,
        "THRESHOLD ANALYSIS\nSeparate Random Forest\npositive:negative = 10:1\nNot the balanced CV estimator",
        fill=GOLD,
        fontsize=10.5,
    )
    add_arrow(ax, (0.48, 0.64), (0.30, 0.61))
    add_arrow(ax, (0.52, 0.64), (0.72, 0.61))
    add_arrow(ax, (0.74, 0.37), (0.74, 0.35))
    add_box(
        ax,
        (0.74, 0.27),
        0.43,
        0.16,
        "Predicted score\nCalibration not assessed",
        fill=GRAY,
        fontsize=10,
    )
    add_arrow(ax, (0.74, 0.19), (0.74, 0.17))
    add_box(
        ax,
        (0.74, 0.105),
        0.43,
        0.12,
        "Threshold decision\nτ = 0.40",
        fill=GOLD,
        fontsize=10,
        bold=True,
    )
    add_box(
        ax,
        (0.28, 0.27),
        0.43,
        0.13,
        "CV-selected balanced pipeline\nreported separately",
        fill=TEAL,
        fontsize=10,
    )
    add_arrow(ax, (0.28, 0.375), (0.28, 0.335))

    ax.set_title(
        "Model Selection and Threshold Analysis",
        fontsize=13,
        fontweight="bold",
        color=NAVY,
        pad=8,
    )
    save_figure(fig, OUTPUTS["model"])


def create_input_output_flow() -> None:
    fig, ax = plt.subplots(figsize=(5.5, 7.2))
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    add_box(
        ax,
        (0.5, 0.88),
        0.9,
        0.17,
        "Raw record fields\nAge, Gender, AreaType, HouseType\nFever_Duration, WBC_Count, NS1, IgG, IgM\nJoint_Pain, Headache, Retro_Orbital_Pain, Myalgia, Rash",
        fill=GRAY,
        fontsize=10,
    )
    add_arrow(ax, (0.5, 0.79), (0.5, 0.73))
    add_box(
        ax,
        (0.5, 0.64),
        0.9,
        0.17,
        "Leakage exclusion and derived features\nExclude Outcome, Platelet_Count, Body_Temperature,\nJoint_Pain, Area\nDerive Joint_Pain_Score, Symptom_Score,\nSerology_Index, Leukopenia_Flag, Prolonged_Leukopenia",
        fill=TEAL,
        fontsize=9.6,
    )
    add_arrow(ax, (0.5, 0.55), (0.5, 0.49))
    add_box(
        ax,
        (0.5, 0.41),
        0.72,
        0.13,
        "10:1 cost-sensitive Random Forest\npredicted severity score",
        fill=BLUE,
        fontsize=10,
    )
    add_arrow(ax, (0.5, 0.34), (0.5, 0.28))
    add_box(
        ax,
        (0.5, 0.20),
        0.82,
        0.16,
        "P(Severity = 1) compared with τ = 0.40\nscore calibration not assessed",
        fill=GOLD,
        fontsize=10,
    )
    add_arrow(ax, (0.5, 0.12), (0.5, 0.08))
    add_box(
        ax,
        (0.5, 0.035),
        0.68,
        0.07,
        "High Risk  |  Low Risk",
        fill=TEAL,
        fontsize=10,
        bold=True,
    )
    ax.set_title(
        "Input–Feature–Output Mapping",
        fontsize=14,
        fontweight="bold",
        color=NAVY,
        pad=10,
    )
    save_figure(fig, OUTPUTS["flow"])


def main() -> None:
    create_system_architecture()
    create_model_architecture()
    create_input_output_flow()
    for destination in OUTPUTS.values():
        print(f"Created {destination}")


if __name__ == "__main__":
    main()
