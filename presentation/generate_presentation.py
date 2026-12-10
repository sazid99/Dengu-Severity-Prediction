"""Generate the CSE 4357 dengue severity executive presentation."""

from __future__ import annotations

import base64
import json
from io import BytesIO
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

PROJECT_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = PROJECT_ROOT / "notebooks" / "CSE_4357_Dengue_Severity_Pipeline.ipynb"
REPORT_PATH = PROJECT_ROOT / "report" / "CSE_4357_Technical_Report.md"
OUTPUT_PATH = (
    PROJECT_ROOT
    / "presentation"
    / "CSE_4357_Dengue_Severity_Presentation.pptx"
)

NAVY = RGBColor(20, 43, 69)
NAVY_LIGHT = RGBColor(33, 63, 91)
TEAL = RGBColor(23, 154, 145)
ORANGE = RGBColor(238, 137, 83)
GOLD = RGBColor(237, 185, 74)
INK = RGBColor(39, 52, 65)
MUTED = RGBColor(95, 110, 125)
PAPER = RGBColor(247, 249, 251)
WHITE = RGBColor(255, 255, 255)
PALE_TEAL = RGBColor(228, 244, 241)
PALE_ORANGE = RGBColor(253, 239, 230)
PALE_BLUE = RGBColor(232, 239, 246)
PALE_GOLD = RGBColor(251, 246, 225)
GREEN = RGBColor(53, 134, 101)
RED = RGBColor(178, 69, 63)

SLIDE_WIDTH = 13.333
SLIDE_HEIGHT = 7.5
FONT = "Aptos"


def load_sources() -> tuple[dict, str]:
    notebook = json.loads(NOTEBOOK_PATH.read_text(encoding="utf-8"))
    report = REPORT_PATH.read_text(encoding="utf-8")
    if "100% recall" not in report or "0.803" not in report:
        raise ValueError("The technical report is missing expected notebook results.")
    if len(notebook.get("cells", [])) != 20:
        raise ValueError("Unexpected notebook cell layout; review slide cell references.")
    return notebook, report


def cell_png(notebook: dict, cell_number: int, image_number: int = 0) -> bytes:
    cell = notebook["cells"][cell_number - 1]
    images = [
        output["data"]["image/png"]
        for output in cell.get("outputs", [])
        if "image/png" in output.get("data", {})
    ]
    try:
        encoded = images[image_number]
    except IndexError as error:
        raise ValueError(
            f"Notebook cell {cell_number} has no plot at index {image_number}."
        ) from error
    if isinstance(encoded, list):
        encoded = "".join(encoded)
    return base64.b64decode(encoded)


def crop_target_distribution(plot: bytes) -> bytes:
    with Image.open(BytesIO(plot)) as image:
        width, height = image.size
        cropped = image.crop((0, 0, width // 2, height // 2))
        buffer = BytesIO()
        cropped.save(buffer, format="PNG")
        return buffer.getvalue()


def add_box(
    slide,
    x: float,
    y: float,
    width: float,
    height: float,
    fill: RGBColor = WHITE,
    line: RGBColor | None = None,
    radius: bool = True,
):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(
        kind,
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line or fill
    return shape


def add_text(
    slide,
    text: str,
    x: float,
    y: float,
    width: float,
    height: float,
    size: float = 18,
    color: RGBColor = INK,
    bold: bool = False,
    align: PP_ALIGN = PP_ALIGN.LEFT,
    valign: MSO_ANCHOR = MSO_ANCHOR.TOP,
):
    shape = slide.shapes.add_textbox(
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.02)
    frame.margin_right = Inches(0.02)
    frame.margin_top = Inches(0.01)
    frame.margin_bottom = Inches(0.01)
    frame.vertical_anchor = valign
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    paragraph.alignment = align
    paragraph.font.name = FONT
    paragraph.font.size = Pt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = color
    return shape


def add_bullets(
    slide,
    items: list[str],
    x: float,
    y: float,
    width: float,
    item_height: float = 0.62,
    size: float = 17,
    color: RGBColor = INK,
    bullet_color: RGBColor = TEAL,
):
    for index, item in enumerate(items):
        top = y + index * item_height
        dot = slide.shapes.add_shape(
            MSO_SHAPE.OVAL,
            Inches(x),
            Inches(top + 0.13),
            Inches(0.12),
            Inches(0.12),
        )
        dot.fill.solid()
        dot.fill.fore_color.rgb = bullet_color
        dot.line.color.rgb = bullet_color
        add_text(
            slide,
            item,
            x + 0.24,
            top,
            width - 0.24,
            item_height - 0.03,
            size=size,
            color=color,
        )


def add_picture_contain(slide, image_bytes: bytes, x: float, y: float, width: float, height: float):
    with Image.open(BytesIO(image_bytes)) as image:
        image_width, image_height = image.size
    scale = min(width / image_width, height / image_height)
    rendered_width = image_width * scale
    rendered_height = image_height * scale
    left = x + (width - rendered_width) / 2
    top = y + (height - rendered_height) / 2
    slide.shapes.add_picture(
        BytesIO(image_bytes),
        Inches(left),
        Inches(top),
        width=Inches(rendered_width),
        height=Inches(rendered_height),
    )


def add_title(slide, title: str, slide_number: int):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = PAPER
    add_text(slide, "IUBAT  |  CSE 4357", 0.58, 0.2, 4.0, 0.26, 10, TEAL, True)
    add_text(slide, title, 0.58, 0.48, 12.2, 0.52, 25, NAVY, True)
    rule = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0.58),
        Inches(1.09),
        Inches(12.18),
        Inches(0.035),
    )
    rule.fill.solid()
    rule.fill.fore_color.rgb = TEAL
    rule.line.color.rgb = TEAL
    add_text(
        slide,
        "Md Mahmuduzzaman Sazid & Md Shoaibul Islam  •  23303400 / 23303377",
        0.58,
        7.14,
        8.5,
        0.2,
        9,
        MUTED,
    )
    add_text(
        slide,
        f"{slide_number:02d} / 11",
        11.6,
        7.14,
        1.15,
        0.2,
        9,
        MUTED,
        align=PP_ALIGN.RIGHT,
    )


def add_label(slide, text: str, x: float, y: float, width: float, color: RGBColor = TEAL):
    add_text(slide, text.upper(), x, y, width, 0.25, 10, color, True)


def add_metric_card(
    slide,
    x: float,
    y: float,
    width: float,
    height: float,
    value: str,
    label: str,
    accent: RGBColor = TEAL,
):
    add_box(slide, x, y, width, height, WHITE, RGBColor(224, 231, 236))
    add_box(slide, x, y, 0.08, height, accent, accent, radius=False)
    add_text(slide, value, x + 0.2, y + 0.15, width - 0.35, 0.5, 25, accent, True)
    add_text(slide, label, x + 0.2, y + 0.69, width - 0.35, height - 0.76, 12, MUTED)


def add_table(
    slide,
    headers: list[str],
    rows: list[list[str]],
    x: float,
    y: float,
    width: float,
    height: float,
    column_widths: list[float] | None = None,
    font_size: float = 12,
    first_column_bold: bool = False,
):
    table_shape = slide.shapes.add_table(
        len(rows) + 1,
        len(headers),
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )
    table = table_shape.table
    if column_widths:
        total = sum(column_widths)
        for column, fraction in enumerate(column_widths):
            table.columns[column].width = Inches(width * fraction / total)
    for row_index, values in enumerate([headers, *rows]):
        for column_index, value in enumerate(values):
            cell = table.cell(row_index, column_index)
            cell.text = value
            cell.margin_left = Inches(0.07)
            cell.margin_right = Inches(0.05)
            cell.margin_top = Inches(0.03)
            cell.margin_bottom = Inches(0.02)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if row_index == 0 else (
                WHITE if row_index % 2 else PALE_BLUE
            )
            for paragraph in cell.text_frame.paragraphs:
                paragraph.font.name = FONT
                paragraph.font.size = Pt(font_size if row_index else font_size - 0.5)
                paragraph.font.bold = row_index == 0 or (
                    first_column_bold and column_index == 0
                )
                paragraph.font.color.rgb = WHITE if row_index == 0 else INK
    return table_shape


def new_slide(prs: Presentation):
    return prs.slides.add_slide(prs.slide_layouts[6])


def build_deck(notebook: dict, report: str) -> Presentation:
    plot_target = crop_target_distribution(cell_png(notebook, 8, 0))
    plot_prevalence = cell_png(notebook, 8, 1)
    plot_correlation = cell_png(notebook, 9, 0)
    plot_importance = cell_png(notebook, 18, 2)

    prs = Presentation()
    prs.slide_width = Inches(SLIDE_WIDTH)
    prs.slide_height = Inches(SLIDE_HEIGHT)
    prs.core_properties.title = (
        "Machine Learning-Based Prediction of Dengue Disease Severity"
    )
    prs.core_properties.subject = "IUBAT CSE 4357 executive project presentation"
    prs.core_properties.author = (
        "Md Mahmuduzzaman Sazid; Md Shoaibul Islam"
    )
    prs.core_properties.keywords = "dengue, triage, machine learning, CSE 4357"

    # Slide 1: Title.
    slide = new_slide(prs)
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = NAVY
    accent = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(0),
        Inches(0),
        Inches(0.22),
        Inches(SLIDE_HEIGHT),
    )
    accent.fill.solid()
    accent.fill.fore_color.rgb = TEAL
    accent.line.color.rgb = TEAL
    add_text(slide, "IUBAT  •  PRINCIPLES AND TECHNIQUES OF DATA SCIENCE", 0.78, 0.65, 11.5, 0.35, 13, RGBColor(154, 223, 215), True)
    add_text(
        slide,
        "Machine Learning-Based Prediction\nof Dengue Disease Severity",
        0.78,
        1.5,
        11.7,
        1.55,
        34,
        WHITE,
        True,
    )
    add_text(
        slide,
        "Using Clinical and Hematological Features",
        0.8,
        3.23,
        10.6,
        0.55,
        22,
        RGBColor(205, 220, 232),
    )
    add_box(slide, 0.8, 4.25, 11.7, 0.025, NAVY_LIGHT, NAVY_LIGHT, radius=False)
    add_text(slide, "Course", 0.82, 4.58, 1.2, 0.25, 11, RGBColor(154, 223, 215), True)
    add_text(slide, "CSE 4357", 0.82, 4.9, 2.5, 0.35, 16, WHITE, True)
    add_text(slide, "Instructor", 3.8, 4.58, 1.5, 0.25, 11, RGBColor(154, 223, 215), True)
    add_text(slide, "Ferdaus Anam Jibon", 3.8, 4.9, 3.2, 0.35, 16, WHITE, True)
    add_text(slide, "Presenters", 7.35, 4.58, 1.5, 0.25, 11, RGBColor(154, 223, 215), True)
    add_text(
        slide,
        "Md Mahmuduzzaman Sazid\nMd Shoaibul Islam",
        7.35,
        4.9,
        4.7,
        0.58,
        14,
        WHITE,
        True,
    )
    add_text(
        slide,
        "Student IDs: 23303400  •  23303377",
        7.35,
        5.55,
        4.6,
        0.3,
        12,
        RGBColor(205, 220, 232),
    )
    add_text(slide, "EDUCATIONAL DECISION-SUPPORT DEMONSTRATION • NOT A CLINICAL DEVICE", 0.82, 6.85, 11.8, 0.25, 10, RGBColor(205, 220, 232), True)

    # Slide 2: Problem statement.
    slide = new_slide(prs)
    add_title(slide, "Problem Statement & Clinical Motivation", 2)
    add_label(slide, "Dengue triage in Dhaka", 0.7, 1.38, 4.8)
    add_text(
        slide,
        "High patient volumes and limited clinical capacity can make timely risk assessment difficult during dengue outbreaks.",
        0.7,
        1.72,
        5.3,
        1.15,
        20,
        NAVY,
        True,
    )
    add_bullets(
        slide,
        [
            "Identify records that may warrant closer clinician review.",
            "Use routine demographic, symptom, hematology, and serology fields.",
            "Evaluate missed-case risk together with false-alert burden.",
            "Keep clinical judgment and escalation protocols in control.",
        ],
        0.75,
        3.12,
        5.5,
        item_height=0.67,
        size=16,
    )
    add_box(slide, 6.65, 1.45, 5.95, 4.9, WHITE, RGBColor(224, 231, 236))
    add_label(slide, "System objective", 7.0, 1.82, 4.8)
    steps = [
        ("01", "Structured patient inputs", PALE_BLUE, NAVY_LIGHT),
        ("02", "Leakage-aware risk model", PALE_TEAL, TEAL),
        ("03", "Clinician-led review", PALE_GOLD, RGBColor(171, 126, 28)),
    ]
    for index, (number, label, fill, accent_color) in enumerate(steps):
        y = 2.35 + index * 1.05
        add_box(slide, 7.0, y, 5.15, 0.76, fill, fill)
        add_text(slide, number, 7.2, y + 0.19, 0.55, 0.3, 14, accent_color, True)
        add_text(slide, label, 7.9, y + 0.18, 3.9, 0.34, 17, NAVY, True)
        if index < 2:
            add_text(slide, "↓", 9.2, y + 0.75, 0.5, 0.28, 16, TEAL, True, PP_ALIGN.CENTER)
    add_text(
        slide,
        "The project evaluates a course-defined severity proxy; it does not establish a clinical intervention effect or predict mortality.",
        7.0,
        5.65,
        5.0,
        0.52,
        12,
        MUTED,
    )

    # Slide 3: Literature and gap.
    slide = new_slide(prs)
    add_title(slide, "Literature Review & Research Gap", 3)
    cards = [
        (
            "HUANG ET AL. (2020)",
            "Severe-dengue prognosis",
            "798 patients • 138 severe",
            "ANN ROC-AUC 0.8324 ± 0.0268",
            "Day-one features; called for external validation.",
            PALE_BLUE,
        ),
        (
            "HO ET AL. (2020)",
            "Dengue diagnosis",
            "4,894 ED patients",
            "ROC-AUC ≈ 0.838–0.859",
            "Confirmed dengue endpoint—not severity prognosis.",
            PALE_TEAL,
        ),
        (
            "SARWAR & AL MAMUN (2022)",
            "Dhaka-focused dengue prediction",
            "ICECTE proceedings",
            "Local context; different endpoint",
            "Dengue prediction is not the course severity proxy.",
            PALE_GOLD,
        ),
    ]
    card_width = 3.88
    for index, (author, scope, cohort, result, note, fill) in enumerate(cards):
        x = 0.62 + index * 4.08
        add_box(slide, x, 1.42, card_width, 3.45, WHITE, RGBColor(224, 231, 236))
        add_box(slide, x, 1.42, card_width, 0.12, fill, fill, radius=False)
        add_text(slide, author, x + 0.22, 1.76, card_width - 0.44, 0.3, 12, TEAL, True)
        add_text(slide, scope, x + 0.22, 2.15, card_width - 0.44, 0.5, 18, NAVY, True)
        add_text(slide, cohort, x + 0.22, 2.9, card_width - 0.44, 0.3, 14, MUTED, True)
        add_text(slide, result, x + 0.22, 3.35, card_width - 0.44, 0.4, 17, NAVY, True)
        add_text(slide, note, x + 0.22, 4.0, card_width - 0.44, 0.65, 13, MUTED)
    add_box(slide, 0.62, 5.18, 12.12, 1.25, NAVY, NAVY)
    add_text(slide, "KEY GAP", 0.9, 5.42, 1.45, 0.25, 11, RGBColor(154, 223, 215), True)
    add_text(
        slide,
        "Direct target leakage from label-defining labs + insufficient threshold-specific sensitivity reporting for imbalanced triage.",
        2.38,
        5.35,
        9.9,
        0.55,
        18,
        WHITE,
        True,
    )
    add_text(
        slide,
        "A 100% recall result on one small held-out set is not a clinical guarantee.",
        0.9,
        6.05,
        11.4,
        0.25,
        11,
        RGBColor(205, 220, 232),
    )

    # Slide 4: Dataset and target.
    slide = new_slide(prs)
    add_title(slide, "Dataset Overview & Target Construction", 4)
    add_box(slide, 0.58, 1.36, 7.42, 5.55, WHITE, RGBColor(224, 231, 236))
    add_picture_contain(slide, plot_target, 0.78, 1.58, 7.02, 5.12)
    add_text(slide, "Notebook EDA • target class distribution (cell 8)", 0.82, 6.63, 6.9, 0.2, 9, MUTED)
    add_text(slide, "1,000", 8.42, 1.57, 2.0, 0.56, 32, NAVY, True)
    add_text(slide, "records • 19 source features", 8.43, 2.15, 3.8, 0.32, 13, MUTED)
    add_text(slide, "Course-supplied CSV • detailed provenance unavailable", 8.43, 2.48, 4.0, 0.18, 9, MUTED)
    add_metric_card(slide, 8.4, 2.75, 1.85, 1.22, "86.3%", "Non-severe • 863", TEAL)
    add_metric_card(slide, 10.52, 2.75, 1.85, 1.22, "13.7%", "Severe • 137", ORANGE)
    add_box(slide, 8.4, 4.25, 3.98, 1.82, WHITE, RGBColor(224, 231, 236))
    add_label(slide, "Course-defined label", 8.65, 4.52, 3.3)
    add_text(
        slide,
        "Outcome = 1\nPlatelets < 80,000\nTemperature ≥ 39.0 °C",
        8.65,
        4.88,
        3.3,
        0.95,
        16,
        NAVY,
        True,
    )
    add_text(
        slide,
        "WHO-inspired proxy only—not an official WHO definition or clinician-adjudicated outcome.",
        8.43,
        6.28,
        4.0,
        0.52,
        11,
        MUTED,
    )

    # Slide 5: Preprocessing and leakage.
    slide = new_slide(prs)
    add_title(slide, "Preprocessing & Target-Leakage Prevention", 5)
    add_metric_card(slide, 0.62, 1.35, 3.7, 1.23, "0", "Missing values across source + target fields", TEAL)
    add_metric_card(slide, 4.8, 1.35, 3.7, 1.23, "0", "Exact duplicate rows", TEAL)
    add_metric_card(slide, 8.98, 1.35, 3.7, 1.23, "1", "Constant field removed: District = Dhaka", GOLD)
    add_box(slide, 0.62, 2.95, 5.9, 3.55, WHITE, RGBColor(224, 231, 236))
    add_label(slide, "IQR diagnosis • no automatic clipping", 0.86, 3.2, 5.2)
    add_table(
        slide,
        ["Field", "IQR flags", "Treatment"],
        [
            ["Body temp", "7", "Retained"],
            ["Platelets", "9", "Retained"],
            ["WBC count", "19", "Retained"],
            ["Age / fever", "0 / 0", "No flags"],
        ],
        0.85,
        3.64,
        5.42,
        2.36,
        [1.35, 0.85, 1.35],
        12,
    )
    add_text(
        slide,
        "Outliers are diagnostic flags; biologically plausible extremes stay in the data.",
        0.86,
        6.12,
        5.3,
        0.3,
        11,
        MUTED,
    )
    add_box(slide, 6.82, 2.95, 5.86, 3.55, WHITE, RGBColor(224, 231, 236))
    add_label(slide, "Excluded from predictor matrix", 7.08, 3.2, 5.0)
    leak_rows = [
        ["Outcome", "Used in target definition"],
        ["Platelet_Count", "Target threshold component"],
        ["Body_Temperature", "Target threshold component"],
        ["Joint_Pain", "Ordinal score used instead"],
        ["Area", "High-cardinality locality field"],
    ]
    add_table(
        slide,
        ["Field", "Reason"],
        leak_rows,
        7.06,
        3.64,
        5.38,
        2.52,
        [1.55, 3.6],
        11.5,
        first_column_bold=True,
    )

    # Slide 6: EDA and correlations.
    slide = new_slide(prs)
    add_title(slide, "Key EDA Findings & Clinical Correlations", 6)
    add_box(slide, 0.58, 1.34, 6.05, 3.05, WHITE, RGBColor(224, 231, 236))
    add_picture_contain(slide, plot_prevalence, 0.72, 1.47, 5.77, 2.56)
    add_text(slide, "Notebook EDA • symptom / serology prevalence (cell 8)", 0.78, 4.15, 5.6, 0.18, 9, MUTED)
    add_box(slide, 0.58, 4.58, 6.05, 2.1, WHITE, RGBColor(224, 231, 236))
    add_bullets(
        slide,
        [
            "Age distributions overlap; means 35.9 vs 36.2 years.",
            "Severe-label WBC median 3,600 vs 5,200 cells (non-severe).",
            "Mean fever: 4.46 vs 3.12 days; symptom/serology positivity is higher.",
        ],
        0.82,
        4.83,
        5.5,
        item_height=0.52,
        size=12,
    )
    add_box(slide, 6.85, 1.34, 5.86, 5.34, WHITE, RGBColor(224, 231, 236))
    add_picture_contain(slide, plot_correlation, 6.98, 1.48, 5.6, 4.89)
    add_text(slide, "Notebook lower-triangle heatmap • cell 9", 7.08, 6.42, 5.3, 0.18, 9, MUTED)
    add_box(slide, 0.58, 6.83, 12.13, 0.25, PALE_GOLD, PALE_GOLD, radius=False)
    add_text(
        slide,
        "Leakage: Severity r = −0.41 with platelets, +0.38 temperature, +0.37 Outcome; all three define the label.",
        0.75,
        6.84,
        11.8,
        0.19,
        10,
        NAVY,
        True,
    )

    # Slide 7: Feature engineering and validation.
    slide = new_slide(prs)
    add_title(slide, "Feature Engineering & Leak-Free Validation", 7)
    add_box(slide, 0.62, 1.37, 5.45, 5.33, WHITE, RGBColor(224, 231, 236))
    add_label(slide, "Engineered predictors", 0.9, 1.68, 4.8)
    add_bullets(
        slide,
        [
            "Joint_Pain_Score: Absent 0 / Moderate 1 / Severe 2",
            "Symptom_Score: headache + orbital pain + myalgia + rash",
            "Serology_Index: NS1 + IgG + IgM",
            "Leukopenia_Flag: 1 when WBC < 4,000",
            "Prolonged_Leukopenia: fever days × leukopenia flag",
        ],
        0.92,
        2.08,
        4.8,
        item_height=0.68,
        size=14,
    )
    add_text(
        slide,
        "18 predictors • no resampling before the split",
        0.91,
        5.88,
        4.8,
        0.35,
        13,
        TEAL,
        True,
    )
    add_box(slide, 6.38, 1.37, 6.32, 5.33, WHITE, RGBColor(224, 231, 236))
    add_label(slide, "Validation design", 6.68, 1.68, 4.8)
    flow = [
        ("1", "Stratified split", "800 train  |  200 test", PALE_BLUE, NAVY_LIGHT),
        ("2", "Fold-local pipeline", "Scale numeric • one-hot categorical", PALE_TEAL, TEAL),
        ("3", "5-fold GridSearchCV", "ROC-AUC selection • seed 42", PALE_GOLD, RGBColor(171, 126, 28)),
    ]
    for index, (number, heading, detail, fill, accent_color) in enumerate(flow):
        y = 2.15 + index * 1.16
        add_box(slide, 6.72, y, 5.62, 0.88, fill, fill)
        add_text(slide, number, 6.95, y + 0.23, 0.38, 0.3, 15, accent_color, True)
        add_text(slide, heading, 7.5, y + 0.12, 4.45, 0.27, 16, NAVY, True)
        add_text(slide, detail, 7.5, y + 0.48, 4.45, 0.22, 11, MUTED)
        if index < 2:
            add_text(slide, "↓", 9.1, y + 0.85, 0.4, 0.27, 15, TEAL, True, PP_ALIGN.CENTER)
    add_text(
        slide,
        "Target leakage excluded: Outcome • Platelets • Temperature • raw Joint_Pain • Area",
        6.73,
        5.98,
        5.55,
        0.55,
        12,
        RED,
        True,
    )

    # Slide 8: Model comparison.
    slide = new_slide(prs)
    add_title(slide, "Model Comparison & Hyperparameter Tuning", 8)
    metric_headers = ["Model", "CV AUC", "Test Acc.", "Precision", "Recall", "F1", "ROC-AUC", "PR-AUC"]
    metric_rows = [
        ["Random Forest", "0.803", "0.700", "0.246", "0.593", "0.348", "0.775", "0.263"],
        ["Gradient Boosting", "0.801", "0.865", "0.000", "0.000", "0.000", "0.780", "0.262"],
        ["Logistic Regression", "0.788", "0.635", "0.244", "0.815", "0.376", "0.770", "0.253"],
        ["Dummy", "0.500", "0.865", "0.000", "0.000", "0.000", "0.500", "0.135"],
    ]
    add_table(
        slide,
        metric_headers,
        metric_rows,
        0.58,
        1.52,
        12.15,
        2.55,
        [2.55, 1.2, 1.35, 1.35, 1.15, 0.85, 1.4, 1.25],
        12.2,
        first_column_bold=True,
    )
    add_box(slide, 0.62, 4.42, 5.92, 1.95, PALE_TEAL, PALE_TEAL)
    add_label(slide, "Selected by CV ROC-AUC", 0.9, 4.68, 4.8)
    add_text(slide, "Random Forest • CV AUC 0.803", 0.9, 5.06, 5.15, 0.34, 19, NAVY, True)
    add_text(slide, "400 trees • max depth None • min leaf 3 • sqrt features", 0.9, 5.54, 5.2, 0.48, 12, MUTED)
    add_box(slide, 6.82, 4.42, 5.88, 1.95, WHITE, RGBColor(224, 231, 236))
    add_label(slide, "Best configurations & key reading", 7.08, 4.68, 5.0)
    add_bullets(
        slide,
        [
            "Best: Dummy prior • LR C=10 • RF 400 trees / leaf 3.",
            "GB: 100 trees • depth 1 • learning rate 0.03.",
            "Dummy + Gradient Boosting: zero recall at 0.50.",
        ],
        7.1,
        5.02,
        5.1,
        item_height=0.4,
        size=11,
    )
    add_text(
        slide,
        "GridSearchCV: five-fold StratifiedKFold • ROC-AUC • fold-local preprocessing • class metrics at 0.50",
        0.68,
        6.62,
        12.0,
        0.25,
        11,
        MUTED,
    )

    # Slide 9: Threshold and ablation results.
    slide = new_slide(prs)
    add_title(slide, "Clinical Threshold Tuning: 100% Recall & Ablation", 9)
    add_box(slide, 0.58, 1.34, 6.0, 4.95, WHITE, RGBColor(224, 231, 236))
    add_label(slide, "10:1 cost-sensitive RF • held-out set", 0.84, 1.62, 5.2)
    add_table(
        slide,
        ["Threshold", "Recall", "Precision", "F1", "Flagged", "Alert"],
        [
            ["0.50", "0.852", "0.261", "0.400", "88", "44.0%"],
            ["0.40", "1.000", "0.265", "0.419", "102", "51.0%"],
            ["0.35", "1.000", "0.265", "0.419", "102", "51.0%"],
            ["0.30", "1.000", "0.262", "0.415", "103", "51.5%"],
        ],
        0.82,
        2.05,
        5.48,
        2.45,
        [1.0, 0.9, 1.15, 0.75, 0.95, 0.85],
        10.8,
    )
    add_text(
        slide,
        "At 0.40 / 0.35: 27 of 27 positives detected, but 75 false-positive alerts.",
        0.85,
        4.75,
        5.35,
        0.65,
        14,
        NAVY,
        True,
    )
    add_text(slide, "102 / 200 test records flagged • 51% alert rate", 0.85, 5.55, 5.35, 0.3, 12, MUTED)
    add_box(slide, 6.82, 1.34, 5.88, 4.95, WHITE, RGBColor(224, 231, 236))
    add_label(slide, "Ablation at threshold 0.35", 7.08, 1.62, 5.2)
    add_table(
        slide,
        ["RF variant", "ROC", "Recall", "Prec.", "F1", "Flagged"],
        [
            ["Raw / unweighted", "0.779", "0.074", "0.167", "0.103", "12"],
            ["Raw / weighted", "0.793", "1.000", "0.262", "0.415", "103"],
            ["Engineered / unweighted", "0.770", "0.111", "0.188", "0.140", "16"],
            ["Engineered / weighted", "0.769", "1.000", "0.265", "0.419", "102"],
        ],
        7.06,
        2.05,
        5.4,
        2.9,
        [2.0, 0.7, 0.85, 0.8, 0.65, 1.0],
        10.0,
    )
    add_text(
        slide,
        "Weighting drives sensitivity; engineered + weighted slightly improves precision/F1, not ROC-AUC.",
        7.09,
        5.15,
        5.25,
        0.8,
        12,
        NAVY,
        True,
    )
    add_box(slide, 0.58, 6.52, 12.12, 0.42, PALE_ORANGE, PALE_ORANGE, radius=False)
    add_text(
        slide,
        "Critical caveat: these 100% recall results belong to a separate cost-sensitive model—not the saved balanced RF pipeline.",
        0.77,
        6.61,
        11.7,
        0.2,
        10,
        RED,
        True,
    )

    # Slide 10: Interpretability and live demo.
    slide = new_slide(prs)
    add_title(slide, "Model Interpretability & Live Streamlit Demo", 10)
    add_box(slide, 0.58, 1.35, 7.45, 5.63, WHITE, RGBColor(224, 231, 236))
    add_picture_contain(slide, plot_importance, 0.77, 1.62, 7.06, 4.88)
    add_text(slide, "Notebook top-10 impurity importance • cost-sensitive RF (cell 18)", 0.82, 6.63, 6.9, 0.2, 9, MUTED)
    add_box(slide, 8.35, 1.35, 4.35, 3.05, WHITE, RGBColor(224, 231, 236))
    add_label(slide, "Streamlit demonstration", 8.63, 1.67, 3.8)
    add_bullets(
        slide,
        [
            "Organized demographic, laboratory, and symptom inputs.",
            "Cached trained pipeline and engineered features.",
            "Displays probability and threshold-based risk flag.",
            "Clinician assessment remains essential.",
        ],
        8.65,
        2.08,
        3.72,
        item_height=0.49,
        size=12,
    )
    add_box(slide, 8.35, 4.64, 4.35, 2.34, PALE_GOLD, PALE_GOLD)
    add_text(slide, "Interpretation limits", 8.63, 4.91, 3.8, 0.3, 15, NAVY, True)
    add_text(
        slide,
        "NS1 and Serology_Index overlap by construction. Importance is model-specific, not causal.",
        8.63,
        5.35,
        3.72,
        0.67,
        12,
        INK,
    )
    add_text(
        slide,
        "The saved app artifact is balanced; 100% recall was measured on a separate 10:1 cost-sensitive model.",
        8.63,
        6.12,
        3.72,
        0.63,
        11,
        RED,
        True,
    )

    # Slide 11: Ethics, limitations, conclusion.
    slide = new_slide(prs)
    add_title(slide, "Ethical Considerations, Limitations & Conclusion", 11)
    ethics = [
        (
            "FALSE NEGATIVES",
            "A missed high-risk patient may face delayed review. Sensitivity needs external, prospective validation.",
            PALE_ORANGE,
            RED,
        ),
        (
            "FALSE POSITIVES",
            "At the high-sensitivity setting, 75/173 non-severe test records were flagged; service capacity matters.",
            PALE_GOLD,
            RGBColor(171, 126, 28),
        ),
        (
            "PRIVACY & BIAS",
            "Source anonymization is undocumented. Dhaka-only data and locality fields limit generalization.",
            PALE_BLUE,
            NAVY_LIGHT,
        ),
    ]
    for index, (heading, detail, fill, accent_color) in enumerate(ethics):
        x = 0.62 + index * 4.08
        add_box(slide, x, 1.43, 3.88, 2.15, fill, fill)
        add_text(slide, heading, x + 0.24, 1.76, 3.35, 0.3, 12, accent_color, True)
        add_text(slide, detail, x + 0.24, 2.24, 3.35, 1.02, 15, NAVY, True)
    add_box(slide, 0.62, 4.0, 12.04, 2.45, NAVY, NAVY)
    add_text(slide, "CONCLUSION", 0.96, 4.34, 2.2, 0.25, 11, RGBColor(154, 223, 215), True)
    add_text(
        slide,
        "A leakage-aware, reproducible baseline was built and compared. The 10:1 RF reached 100% recall on 27 held-out positives only at the cost of a 51% alert rate.",
        0.96,
        4.8,
        10.9,
        0.72,
        19,
        WHITE,
        True,
    )
    add_text(
        slide,
        "Next: external cohorts • clinician-adjudicated labels • calibration and subgroup analysis • prospective, clinician-supervised evaluation",
        0.96,
        5.76,
        10.9,
        0.42,
        12,
        RGBColor(205, 220, 232),
    )
    add_text(
        slide,
        "Educational demonstration only — not a diagnosis or autonomous clinical decision.",
        0.75,
        6.71,
        11.9,
        0.23,
        11,
        RED,
        True,
        PP_ALIGN.CENTER,
    )

    if len(prs.slides) != 11:
        raise AssertionError(f"Expected 11 slides, created {len(prs.slides)}.")
    if any(
        name not in report
        for name in ("CSE 4357", "Md Mahmuduzzaman Sazid", "Md Shoaibul Islam")
    ):
        raise ValueError("The report metadata does not match the presentation.")
    return prs


def main() -> None:
    notebook, report = load_sources()
    presentation = build_deck(notebook, report)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    presentation.save(OUTPUT_PATH)
    print(f"Created {OUTPUT_PATH} ({len(presentation.slides)} slides).")


if __name__ == "__main__":
    main()
