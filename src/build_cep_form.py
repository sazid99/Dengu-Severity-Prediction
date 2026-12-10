"""Generate the CSE 4357 Complex Engineering Problem justification form."""

from __future__ import annotations

from pathlib import Path

import nbformat
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

PROJECT_ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK_PATH = PROJECT_ROOT / "notebooks" / "CSE_4357_Dengue_Severity_Pipeline.ipynb"
OUTPUT_PATH = PROJECT_ROOT / "report" / "CSE_4357_CEP_Justification.docx"

FONT_NAME = "Times New Roman"
NAVY = "17365D"
PALE_BLUE = "EAF1F8"
WHITE = "FFFFFF"
BLACK = "000000"
PAGE_WIDTH_INCHES = 11.69
PAGE_HEIGHT_INCHES = 8.27
MARGINS_INCHES = 0.5
TABLE_WIDTH_INCHES = PAGE_WIDTH_INCHES - 2 * MARGINS_INCHES
TABLE_COLUMN_WIDTHS = (1.75, 1.65, TABLE_WIDTH_INCHES - 3.4)

NOTEBOOK_CELL_CHECKS: dict[int, tuple[str, ...]] = {
    2: ("huang et al.", "ho et al."),
    4: ('df["severity"]', "value_counts"),
    6: ("iqr", "district"),
    8: ("countplot", "wbc_count"),
    9: ("heatmap", "corr"),
    10: ("leakage warning", "correlation"),
    12: ("train_test_split", "joint_pain_score", "platelet_count"),
    14: ("columntransformer", "pipeline", "gridsearchcv", "stratifiedkfold"),
    16: ("threshold", "pr-auc", "recall"),
    17: ("ablation_models", "randomforestclassifier"),
    18: ("confusionmatrixdisplay", "feature_importances_"),
    19: ("privacy", "false negatives", "false positives"),
}

MATRIX_ROWS = (
    (
        "P1: Depth of Knowledge\n(K1, K2)",
        "K1, K2\nDescriptive, statistical, and analytical knowledge",
        "Descriptive statistics and IQR fences characterize the dataset and its outliers. The target distribution quantifies the 86.3% non-severe / 13.7% severe imbalance. Bivariate plots compare clinical features across severity groups, and the correlation matrix is interpreted with target leakage in view.",
        "III (Dataset Description) and IV-B (Data Preprocessing and EDA)",
        "4, 6, 8–10",
    ),
    (
        "P1: Depth of Knowledge\n(K3)",
        "K3\nEngineering formulation and validation",
        "The workflow uses a modular ColumnTransformer and Pipeline, places the stratified 80/20 split before learned preprocessing, and evaluates raw versus engineered features with unweighted and cost-sensitive Random Forest ablations.",
        "III (Methodology), IV-C (Feature Engineering and Validation Protocol), and V (Result Analysis and Discussion)",
        "12, 14, 17",
    ),
    (
        "P1: Depth of Knowledge\n(K4)",
        "K4\nSpecialist knowledge and research literature",
        "The literature review critically compares dengue machine-learning studies. Dummy, Logistic Regression, Random Forest, and Gradient Boosting models are tuned using five-fold StratifiedKFold GridSearchCV; ROC-AUC, PR-AUC, and recall are reported, with Gini feature importance used for model interpretation.",
        "II (Literature Review), IV-C (Feature Engineering and Validation Protocol), and V (Result Analysis and Discussion)",
        "2, 14, 16, 18",
    ),
    (
        "P2: Range of Conflicting Requirements\n(K5, K6, K7)",
        "K5, K6, K7\nClinical, operational, and societal constraints",
        "Threshold optimization addresses two asymmetric harms: false negatives can delay escalation and carry potential mortality risk, whereas false positives increase hospital observation burden. At τ = 0.40, 100% recall was observed on 27 held-out proxy-positive records, while 102 of 200 records were flagged. Privacy safeguards are required, and Gini importance is model-specific rather than causal; the results do not establish clinical benefit.",
        "V (Result Analysis and Discussion) and VI (Conclusion)",
        "16, 18, 19",
    ),
    (
        "P3: Depth of Analysis\n(K8)",
        "K8\nResearch-informed analysis",
        "A WHO-inspired study proxy is constructed from Outcome, Platelet_Count, and Body_Temperature, and these target-defining variables are excluded from predictors. Domain features include Serology_Index, Symptom_Score, and Prolonged_Leukopenia; controlled ablation compares the resulting model variants.",
        "III (Methodology), IV-A (Dataset and Target Construction), IV-C (Feature Engineering and Validation Protocol), and V (Result Analysis and Discussion)",
        "3, 4, 12, 17",
    ),
    (
        "P7: Interdependence\n(K7)",
        "K7\nInterdependence of technical and contextual factors",
        "The preprocessing and modeling decisions depend on one another: removing constant District and excluding target leakage govern valid feature construction; the 13.7% minority share motivates cost-sensitive evaluation and recall/PR-AUC reporting; stratified splitting and cross-validation preserve class proportions during evaluation.",
        "III (Methodology), IV-A–IV-C (Experiment), and V (Result Analysis and Discussion)",
        "4, 6, 12, 14, 16, 17",
    ),
)


def set_run_font(
    run,
    *,
    size: float = 9,
    bold: bool = False,
    italic: bool = False,
    color: str = BLACK,
) -> None:
    run.font.name = FONT_NAME
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = RGBColor.from_string(color)
    properties = run._element.get_or_add_rPr()
    fonts = properties.rFonts
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        properties.insert(0, fonts)
    for attribute in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(qn(f"w:{attribute}"), FONT_NAME)


def set_cell_shading(cell, fill: str) -> None:
    properties = cell._tc.get_or_add_tcPr()
    shading = properties.find(qn("w:shd"))
    if shading is None:
        shading = OxmlElement("w:shd")
        properties.append(shading)
    shading.set(qn("w:fill"), fill)
    shading.set(qn("w:val"), "clear")


def set_cell_margins(
    cell,
    *,
    top: int = 55,
    start: int = 75,
    bottom: int = 55,
    end: int = 75,
) -> None:
    properties = cell._tc.get_or_add_tcPr()
    margins = properties.first_child_found_in("w:tcMar")
    if margins is None:
        margins = OxmlElement("w:tcMar")
        properties.append(margins)
    for edge, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = margins.find(qn(f"w:{edge}"))
        if node is None:
            node = OxmlElement(f"w:{edge}")
            margins.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, *, color: str = NAVY, size: int = 6) -> None:
    properties = table._tbl.tblPr
    borders = properties.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        properties.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border = borders.find(qn(f"w:{edge}"))
        if border is None:
            border = OxmlElement(f"w:{edge}")
            borders.append(border)
        border.set(qn("w:val"), "single")
        border.set(qn("w:sz"), str(size))
        border.set(qn("w:space"), "0")
        border.set(qn("w:color"), color)


def set_fixed_table_widths(table, widths: tuple[float, ...]) -> None:
    table.autofit = False
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    table._tbl.tblPr.append(layout)
    for column, width in zip(table.columns, widths):
        column.width = Inches(width)
    for row in table.rows:
        for cell, width in zip(row.cells, widths):
            cell.width = Inches(width)


def validate_notebook_cells(notebook) -> None:
    if len(notebook.cells) < max(NOTEBOOK_CELL_CHECKS):
        raise ValueError(
            f"Expected at least {max(NOTEBOOK_CELL_CHECKS)} notebook cells; "
            f"found {len(notebook.cells)}."
        )
    for cell_number, required_terms in NOTEBOOK_CELL_CHECKS.items():
        cell = notebook.cells[cell_number - 1]
        source = cell.source.casefold()
        missing = [term for term in required_terms if term.casefold() not in source]
        if missing:
            raise ValueError(
                f"Notebook cell {cell_number} no longer matches the cited evidence; "
                f"missing {missing}."
            )


def format_paragraph(
    paragraph,
    *,
    alignment=WD_ALIGN_PARAGRAPH.LEFT,
    space_before: float = 0,
    space_after: float = 2,
    line_spacing: float = 1.0,
) -> None:
    paragraph.alignment = alignment
    paragraph.paragraph_format.first_line_indent = Inches(0)
    paragraph.paragraph_format.space_before = Pt(space_before)
    paragraph.paragraph_format.space_after = Pt(space_after)
    paragraph.paragraph_format.line_spacing = line_spacing


def add_centered_text(
    document: Document,
    text: str,
    *,
    size: float,
    bold: bool = False,
    color: str = BLACK,
    space_before: float = 0,
    space_after: float = 2,
) -> None:
    paragraph = document.add_paragraph()
    format_paragraph(
        paragraph,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=space_before,
        space_after=space_after,
    )
    set_run_font(paragraph.add_run(text), size=size, bold=bold, color=color)


def add_header_block(document: Document) -> None:
    add_centered_text(
        document,
        "International University of Business Agriculture and Technology (IUBAT)",
        size=12,
        bold=True,
        color=NAVY,
        space_after=1,
    )
    add_centered_text(
        document,
        "Department of Computer Science and Engineering",
        size=10,
        bold=True,
        space_after=5,
    )
    add_centered_text(
        document,
        "COMPLEX ENGINEERING PROBLEM (CEP) JUSTIFICATION FORM",
        size=15,
        bold=True,
        color=NAVY,
        space_after=5,
    )

    details = (
        ("Course", "CSE 4357 — Principles and Techniques of Data Science (Fall 2026)"),
        ("Instructor", "Ferdaus Anam Jibon"),
        (
            "Project Title",
            "Machine Learning-Based Prediction of Dengue Disease Severity Using Clinical and Hematological Features",
        ),
    )
    for label, value in details:
        paragraph = document.add_paragraph()
        format_paragraph(paragraph, space_after=2)
        set_run_font(paragraph.add_run(f"{label}: "), size=9, bold=True)
        set_run_font(paragraph.add_run(value), size=9)

    members = document.add_table(rows=1, cols=2)
    members.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_fixed_table_widths(members, (TABLE_WIDTH_INCHES / 2, TABLE_WIDTH_INCHES / 2))
    for cell, name, student_id, email in (
        (
            members.cell(0, 0),
            "Md Mahmuduzzaman Sazid",
            "23303400",
            "mahmuduzzamansazid@gmail.com",
        ),
        (
            members.cell(0, 1),
            "Md Shoaibul Islam",
            "23303377",
            "sashoaib777@gmail.com",
        ),
    ):
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_margins(cell, top=35, bottom=35)
        paragraph = cell.paragraphs[0]
        format_paragraph(paragraph, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
        set_run_font(paragraph.add_run(name), size=9, bold=True, color=NAVY)
        set_run_font(
            paragraph.add_run(f"\nStudent ID: {student_id} | Email: {email}"),
            size=8,
        )
    set_table_borders(members, color="AAB7C4", size=4)


def add_matrix(document: Document) -> None:
    heading = document.add_paragraph()
    format_paragraph(
        heading,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=5,
        space_after=3,
    )
    set_run_font(
        heading.add_run("K1–K8 CEP JUSTIFICATION MATRIX"),
        size=11,
        bold=True,
        color=NAVY,
    )

    headers = (
        "CEP Attribute / Profile",
        "Knowledge Profile (K1–K8)",
        "Justification with Exact Report Section & Notebook Cell References",
    )
    table = document.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_fixed_table_widths(table, TABLE_COLUMN_WIDTHS)
    table.rows[0]._tr.get_or_add_trPr().append(OxmlElement("w:tblHeader"))

    for cell, text in zip(table.rows[0].cells, headers):
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        set_cell_shading(cell, NAVY)
        set_cell_margins(cell, top=65, bottom=65)
        paragraph = cell.paragraphs[0]
        format_paragraph(
            paragraph,
            alignment=WD_ALIGN_PARAGRAPH.CENTER,
            space_after=0,
        )
        set_run_font(paragraph.add_run(text), size=8.5, bold=True, color=WHITE)

    for row_index, (profile, knowledge, evidence, report_sections, cell_numbers) in enumerate(
        MATRIX_ROWS
    ):
        row = table.add_row()
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        for cell, width in zip(row.cells, TABLE_COLUMN_WIDTHS):
            cell.width = Inches(width)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.TOP
            set_cell_margins(cell)
        if row_index % 2:
            for cell in row.cells:
                set_cell_shading(cell, PALE_BLUE)

        for cell, text in zip(row.cells[:2], (profile, knowledge)):
            paragraph = cell.paragraphs[0]
            format_paragraph(paragraph, space_after=0)
            for line_index, line in enumerate(text.splitlines()):
                if line_index:
                    paragraph.add_run().add_break()
                set_run_font(
                    paragraph.add_run(line),
                    size=8.5,
                    bold=(line_index == 0),
                    color=NAVY if line_index == 0 else BLACK,
                )

        evidence_cell = row.cells[2]
        paragraph = evidence_cell.paragraphs[0]
        format_paragraph(paragraph, space_after=0)
        set_run_font(paragraph.add_run(evidence + " "), size=8.5)
        set_run_font(paragraph.add_run("Report: "), size=8.5, bold=True, color=NAVY)
        set_run_font(paragraph.add_run(f"§{report_sections}. "), size=8.5)
        set_run_font(paragraph.add_run("Notebook: "), size=8.5, bold=True, color=NAVY)
        set_run_font(
            paragraph.add_run(
                f"CSE_4357_Dengue_Severity_Pipeline.ipynb, 1-based cells "
                f"{cell_numbers}."
            ),
            size=8.5,
        )

    set_table_borders(table)


def add_signature_block(document: Document) -> None:
    heading = document.add_paragraph()
    format_paragraph(
        heading,
        alignment=WD_ALIGN_PARAGRAPH.CENTER,
        space_before=6,
        space_after=3,
    )
    set_run_font(heading.add_run("SIGNATURES"), size=10, bold=True, color=NAVY)

    table = document.add_table(rows=1, cols=3)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_fixed_table_widths(
        table,
        (
            TABLE_WIDTH_INCHES / 3,
            TABLE_WIDTH_INCHES / 3,
            TABLE_WIDTH_INCHES / 3,
        ),
    )
    signature_details = (
        ("Student Signature — Member 1", "Md Mahmuduzzaman Sazid"),
        ("Student Signature — Member 2", "Md Shoaibul Islam"),
        ("Course Instructor Signature", "Ferdaus Anam Jibon"),
    )
    for cell, (role, name) in zip(table.rows[0].cells, signature_details):
        set_cell_margins(cell, top=35, bottom=35)
        paragraph = cell.paragraphs[0]
        format_paragraph(paragraph, alignment=WD_ALIGN_PARAGRAPH.CENTER, space_after=0)
        set_run_font(paragraph.add_run(role), size=8, bold=True, color=NAVY)
        set_run_font(paragraph.add_run("\n\n____________________________"), size=8)
        set_run_font(paragraph.add_run(f"\n{name}"), size=8)
    set_table_borders(table, color="AAB7C4", size=4)


def configure_document(document: Document) -> None:
    section = document.sections[0]
    section.orientation = WD_ORIENT.LANDSCAPE
    section.page_width = Inches(PAGE_WIDTH_INCHES)
    section.page_height = Inches(PAGE_HEIGHT_INCHES)
    section.top_margin = Inches(MARGINS_INCHES)
    section.bottom_margin = Inches(MARGINS_INCHES)
    section.left_margin = Inches(MARGINS_INCHES)
    section.right_margin = Inches(MARGINS_INCHES)

    normal = document.styles["Normal"]
    normal.font.name = FONT_NAME
    normal.font.size = Pt(9)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT_NAME)
    normal.paragraph_format.line_spacing = 1.0
    normal.paragraph_format.space_after = Pt(2)


def main() -> None:
    if not NOTEBOOK_PATH.is_file():
        raise FileNotFoundError(f"Notebook not found: {NOTEBOOK_PATH}")
    notebook = nbformat.read(NOTEBOOK_PATH, as_version=4)
    validate_notebook_cells(notebook)

    document = Document()
    configure_document(document)
    add_header_block(document)
    add_matrix(document)
    add_signature_block(document)

    document.core_properties.title = "CSE 4357 Complex Engineering Problem Justification"
    document.core_properties.author = (
        "Md Mahmuduzzaman Sazid; Md Shoaibul Islam"
    )
    document.core_properties.subject = (
        "K1–K8 CEP mapping with report and notebook evidence references"
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    document.save(OUTPUT_PATH)
    print(
        f"Created {OUTPUT_PATH} with {len(MATRIX_ROWS)} matrix rows; "
        f"validated notebook cells {', '.join(map(str, NOTEBOOK_CELL_CHECKS))}."
    )


if __name__ == "__main__":
    main()
