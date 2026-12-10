"""Build the IEEE two-column dengue-severity research paper."""

from __future__ import annotations

import base64
import re
from io import BytesIO
from pathlib import Path

import nbformat
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

PROJECT_ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_PATH = PROJECT_ROOT / "report" / "CSE_4357_Technical_Report.md"
NOTEBOOK_PATH = PROJECT_ROOT / "notebooks" / "CSE_4357_Dengue_Severity_Pipeline.ipynb"
FIGURE_DIR = PROJECT_ROOT / "report" / "figures"
OUTPUT_PATH = PROJECT_ROOT / "report" / "CSE_4357_IEEE_Report.docx"

FONT_NAME = "Times New Roman"
PAGE_WIDTH_INCHES = 8.27
PAGE_HEIGHT_INCHES = 11.69
MARGIN_INCHES = 0.75
COLUMN_GAP_INCHES = 0.25
TEXT_WIDTH_INCHES = PAGE_WIDTH_INCHES - 2 * MARGIN_INCHES
COLUMN_WIDTH_INCHES = (TEXT_WIDTH_INCHES - COLUMN_GAP_INCHES) / 2
FIGURE_WIDTH_INCHES = 3.1
BLACK = "000000"

INLINE_MARKUP = re.compile(r"(\*\*.+?\*\*|`[^`]+`|\*[^*]+\*)")
LIST_MARKER = re.compile(r"^\s*([-*+]|\d+\.)\s+(.*)$")
EXPECTED_HEADINGS = (
    "Abstract",
    "I. INTRODUCTION",
    "II. LITERATURE REVIEW",
    "III. METHODOLOGY",
    "IV. EXPERIMENT",
    "V. RESULT ANALYSIS & DISCUSSION",
    "VI. CONCLUSION",
    "REFERENCES",
)

ARCHITECTURE_FIGURES = (
    (
        "fig1_system_architecture.png",
        "End-to-end data acquisition, leakage control, feature engineering, validation, and threshold analysis.",
    ),
    (
        "fig2_model_architecture.png",
        "Preprocessing, balanced cross-validated model selection, and separate threshold-sensitivity estimator.",
    ),
    (
        "fig3_input_output_flow.png",
        "Raw record fields, derived features, predicted severity score, and threshold-based risk grouping.",
    ),
)
RESULT_FIGURES = (
    (18, 0, "Held-out ROC curves for the evaluated classifier families."),
    (
        18,
        1,
        "Confusion matrix for the 10:1 cost-sensitive Random Forest at τ = 0.35; the same test labels are flagged at 0.40.",
    ),
    (
        18,
        2,
        "Top 10 Gini feature importances for the 10:1 cost-sensitive Random Forest.",
    ),
)


def set_run_font(
    run,
    *,
    size: float = 10,
    bold: bool = False,
    italic: bool = False,
    small_caps: bool = False,
) -> None:
    run.font.name = FONT_NAME
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.small_caps = small_caps
    run.font.color.rgb = RGBColor.from_string(BLACK)
    properties = run._element.get_or_add_rPr()
    fonts = properties.rFonts
    if fonts is None:
        fonts = OxmlElement("w:rFonts")
        properties.insert(0, fonts)
    for attribute in ("ascii", "hAnsi", "eastAsia", "cs"):
        fonts.set(qn(f"w:{attribute}"), FONT_NAME)


def add_inline_text(
    paragraph,
    text: str,
    *,
    size: float = 10,
    bold: bool = False,
    italic: bool = False,
) -> None:
    position = 0
    for match in INLINE_MARKUP.finditer(text):
        if match.start() > position:
            run = paragraph.add_run(text[position : match.start()])
            set_run_font(run, size=size, bold=bold, italic=italic)

        token = match.group(0)
        if token.startswith("**"):
            run = paragraph.add_run(token[2:-2])
            set_run_font(run, size=size, bold=True, italic=italic)
        elif token.startswith("`"):
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, size=size, bold=bold, italic=italic)
        else:
            run = paragraph.add_run(token[1:-1])
            set_run_font(run, size=size, bold=bold, italic=True)
        position = match.end()

    if position < len(text):
        run = paragraph.add_run(text[position:])
        set_run_font(run, size=size, bold=bold, italic=italic)


def configure_document(document: Document) -> None:
    normal = document.styles["Normal"]
    normal.font.name = FONT_NAME
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT_NAME)
    normal.font.size = Pt(10)
    normal.font.color.rgb = RGBColor.from_string(BLACK)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.line_spacing = 1.0
    normal.paragraph_format.space_after = Pt(4)
    normal.paragraph_format.first_line_indent = Inches(0.15)

    for style_name in ("Heading 1", "Heading 2", "Heading 3"):
        style = document.styles[style_name]
        style.font.name = FONT_NAME
        style._element.rPr.rFonts.set(qn("w:eastAsia"), FONT_NAME)
        style.font.size = Pt(10)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(BLACK)
        style.paragraph_format.line_spacing = 1.0
        style.paragraph_format.space_before = Pt(6)
        style.paragraph_format.space_after = Pt(3)
        style.paragraph_format.keep_with_next = True


def configure_section(section, *, columns: int, column_spacing: float = 0) -> None:
    section.page_width = Inches(PAGE_WIDTH_INCHES)
    section.page_height = Inches(PAGE_HEIGHT_INCHES)
    section.top_margin = Inches(MARGIN_INCHES)
    section.bottom_margin = Inches(MARGIN_INCHES)
    section.left_margin = Inches(MARGIN_INCHES)
    section.right_margin = Inches(MARGIN_INCHES)
    column_elements = section._sectPr.xpath("./w:cols")
    if column_elements:
        column_properties = column_elements[0]
    else:
        column_properties = OxmlElement("w:cols")
        section._sectPr.append(column_properties)
    column_properties.set(qn("w:num"), str(columns))
    column_properties.set(qn("w:space"), str(round(column_spacing * 1440)))


def set_table_borders(table, *, borderless: bool = False) -> None:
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
        if borderless or edge in {"left", "right", "insideV"}:
            border.set(qn("w:val"), "nil")
        else:
            border.set(qn("w:val"), "single")
            border.set(qn("w:sz"), "6" if edge in {"top", "bottom"} else "4")
            border.set(qn("w:space"), "0")
            border.set(qn("w:color"), BLACK)


def set_cell_margins(cell, top=45, start=50, bottom=45, end=50) -> None:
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


def add_author_block(document: Document) -> None:
    first_section = document.sections[0]
    configure_section(first_section, columns=1)

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    title.paragraph_format.first_line_indent = Inches(0)
    title.paragraph_format.space_after = Pt(8)
    title.paragraph_format.line_spacing = 1.0
    title.paragraph_format.keep_with_next = True
    run = title.add_run(
        "Machine Learning-Based Prediction of Dengue Disease Severity "
        "Using Clinical and Hematological Features"
    )
    set_run_font(run, size=24, bold=True)

    author_table = document.add_table(rows=1, cols=2)
    author_table.alignment = WD_TABLE_ALIGNMENT.CENTER
    author_table.autofit = False
    author_data = (
        ("Md Mahmuduzzaman Sazid", "23303400", "mahmuduzzamansazid@gmail.com"),
        ("Md Shoaibul Islam", "23303377", "sashoaib777@gmail.com"),
    )
    for column in author_table.columns:
        column.width = Inches(TEXT_WIDTH_INCHES / 2)

    for cell, (name, student_id, email) in zip(author_table.rows[0].cells, author_data):
        cell.width = Inches(TEXT_WIDTH_INCHES / 2)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.first_line_indent = Inches(0)
        paragraph.paragraph_format.line_spacing = 1.0
        paragraph.paragraph_format.space_after = Pt(0)
        name_run = paragraph.add_run(name)
        set_run_font(name_run, size=10, bold=True)
        metadata = paragraph.add_run(
            f"\nID: {student_id}\nDept. of CSE, IUBAT,\nDhaka, Bangladesh"
        )
        set_run_font(metadata, size=10)
        email_run = paragraph.add_run("\n" + email)
        set_run_font(email_run, size=9, italic=True)
    set_table_borders(author_table, borderless=True)

    body_section = document.add_section(WD_SECTION.CONTINUOUS)
    configure_section(body_section, columns=2, column_spacing=COLUMN_GAP_INCHES)


def parse_table_row(line: str) -> list[str]:
    return [cell.strip() for cell in line.strip().strip("|").split("|")]


def is_table_separator(line: str) -> bool:
    values = parse_table_row(line)
    return bool(values) and all(re.fullmatch(r":?-{3,}:?", value) for value in values)


def roman_numeral(value: int) -> str:
    values = (
        (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"),
        (90, "XC"), (50, "L"), (40, "XL"), (10, "X"), (9, "IX"),
        (5, "V"), (4, "IV"), (1, "I"),
    )
    result = ""
    for amount, symbol in values:
        while value >= amount:
            result += symbol
            value -= amount
    return result


def table_caption(headers: list[str]) -> str:
    first = headers[0].strip().lower() if headers else ""
    captions = {
        "class": "Study-defined severity-label distribution",
        "model": "Held-out and cross-validation model comparison",
        "threshold": "Sensitivity analysis across score thresholds",
        "ablation": "Controlled Random Forest ablation study",
    }
    return captions.get(first, "Experimental results")


def table_width_fractions(column_count: int, full_width: bool) -> list[float]:
    if column_count == 2:
        return [0.48, 0.52]
    if column_count >= 6:
        first = 0.24 if full_width else 0.20
        remaining = (1 - first) / (column_count - 1)
        return [first, *([remaining] * (column_count - 1))]
    return [1 / column_count] * column_count


def add_markdown_table(
    document: Document,
    rows: list[list[str]],
    *,
    table_number: int,
    full_width: bool,
) -> None:
    headers = rows[0]
    body_rows = rows[1:]
    width = TEXT_WIDTH_INCHES if full_width else COLUMN_WIDTH_INCHES
    fractions = table_width_fractions(len(headers), full_width)

    caption = document.add_paragraph()
    caption.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.paragraph_format.first_line_indent = Inches(0)
    caption.paragraph_format.line_spacing = 1.0
    caption.paragraph_format.space_before = Pt(4)
    caption.paragraph_format.space_after = Pt(2)
    caption.paragraph_format.keep_with_next = True
    caption_run = caption.add_run(
        f"TABLE {roman_numeral(table_number)}. {table_caption(headers).upper()}"
    )
    set_run_font(caption_run, size=8, bold=True)

    table = document.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for column, fraction in zip(table.columns, fractions):
        column.width = Inches(width * fraction)

    for row_index, values in enumerate([headers, *body_rows]):
        row = table.rows[0] if row_index == 0 else table.add_row()
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        if row_index == 0:
            repeat = OxmlElement("w:tblHeader")
            repeat.set(qn("w:val"), "true")
            row._tr.get_or_add_trPr().append(repeat)
        for column_index, fraction in enumerate(fractions):
            cell = row.cells[column_index]
            cell.width = Inches(width * fraction)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_margins(cell)
            paragraph = cell.paragraphs[0]
            paragraph.alignment = (
                WD_ALIGN_PARAGRAPH.CENTER
                if row_index == 0 or column_index > 0
                else WD_ALIGN_PARAGRAPH.LEFT
            )
            paragraph.paragraph_format.first_line_indent = Inches(0)
            paragraph.paragraph_format.line_spacing = 1.0
            paragraph.paragraph_format.space_after = Pt(0)
            value = values[column_index] if column_index < len(values) else ""
            add_inline_text(paragraph, value, size=8, bold=(row_index == 0))
    set_table_borders(table)


def source_image(notebook, cell_number: int, image_index: int) -> bytes:
    cell = notebook.cells[cell_number - 1]
    images = [
        output.data["image/png"]
        for output in cell.get("outputs", [])
        if "image/png" in output.get("data", {})
    ]
    if image_index >= len(images):
        raise ValueError(f"Missing empirical image {image_index + 1} in source output.")
    image = images[image_index]
    if isinstance(image, list):
        image = "".join(image)
    return base64.b64decode(image)


def add_figure(document, image_bytes: bytes, figure_number: int, caption: str) -> None:
    image_paragraph = document.add_paragraph()
    image_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    image_paragraph.paragraph_format.first_line_indent = Inches(0)
    image_paragraph.paragraph_format.line_spacing = 1.0
    image_paragraph.paragraph_format.space_before = Pt(3)
    image_paragraph.paragraph_format.space_after = Pt(1)
    image_paragraph.paragraph_format.keep_with_next = True
    image_paragraph.add_run().add_picture(
        BytesIO(image_bytes),
        width=Inches(FIGURE_WIDTH_INCHES),
    )

    caption_paragraph = document.add_paragraph()
    caption_paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption_paragraph.paragraph_format.first_line_indent = Inches(0)
    caption_paragraph.paragraph_format.line_spacing = 1.0
    caption_paragraph.paragraph_format.space_after = Pt(4)
    caption_paragraph.paragraph_format.keep_together = True
    run = caption_paragraph.add_run(f"Fig. {figure_number}. {caption}")
    set_run_font(run, size=8)


def add_architecture_figures(document, first_figure_number: int) -> int:
    for offset, (filename, caption) in enumerate(ARCHITECTURE_FIGURES):
        path = FIGURE_DIR / filename
        if not path.is_file():
            raise FileNotFoundError(
                f"Architecture figure not found: {path}. "
                "Run src/generate_arch_diagrams.py first."
            )
        add_figure(document, path.read_bytes(), first_figure_number + offset, caption)
    return len(ARCHITECTURE_FIGURES)


def add_result_figures(document, notebook, first_figure_number: int) -> int:
    for offset, (cell_number, image_index, caption) in enumerate(RESULT_FIGURES):
        add_figure(
            document,
            source_image(notebook, cell_number, image_index),
            first_figure_number + offset,
            caption,
        )
    return len(RESULT_FIGURES)


def clean_latex(text: str) -> str:
    value = text.replace(r"\mathbb{1}", "1")
    value = re.sub(r"\\text\{([^{}]*)\}", r"\1", value)
    replacements = {
        r"\land": " AND ",
        r"\geq": " ≥ ",
        r"\leq": " ≤ ",
        r"\circ": "°",
        r"\times": " × ",
        r"\quad": "    ",
        r"\left": "",
        r"\right": "",
        r"\begin{cases}": "",
        r"\end{cases}": "",
        r"\(": "",
        r"\)": "",
        r"\[": "",
        r"\]": "",
        r"\_": "_",
    }
    for source, target in replacements.items():
        value = value.replace(source, target)
    value = value.replace("^°", "°")
    value = value.replace(r"\\", "\n").replace("&", "  ")
    return value.replace("{", "").replace("}", "").strip()


def add_equation(document, lines: list[str]) -> None:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.first_line_indent = Inches(0)
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(4)
    run = paragraph.add_run(clean_latex("\n".join(lines)))
    set_run_font(run, size=9)


def add_paper_heading(document, heading: str) -> None:
    if heading == "Abstract":
        return

    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.first_line_indent = Inches(0)
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.space_before = Pt(7)
    paragraph.paragraph_format.space_after = Pt(4)
    paragraph.paragraph_format.keep_with_next = True
    if heading == "REFERENCES":
        run = paragraph.add_run("REFERENCES")
        set_run_font(run, size=10, bold=True, small_caps=True)
    else:
        run = paragraph.add_run(heading)
        set_run_font(run, size=10, bold=True, small_caps=True)


def add_subheading(document, heading: str) -> None:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.LEFT
    paragraph.paragraph_format.first_line_indent = Inches(0)
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.space_before = Pt(5)
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.paragraph_format.keep_with_next = True
    run = paragraph.add_run(heading)
    set_run_font(run, size=9, bold=True, italic=True)


def add_reference(document, number: str, text: str) -> None:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    paragraph.paragraph_format.left_indent = Inches(0.18)
    paragraph.paragraph_format.first_line_indent = Inches(-0.18)
    paragraph.paragraph_format.line_spacing = 1.0
    paragraph.paragraph_format.space_after = Pt(2)
    run = paragraph.add_run(f"[{number}] ")
    set_run_font(run, size=8)
    add_inline_text(paragraph, text, size=8)


def switch_columns(document, *, count: int) -> None:
    section = document.add_section(WD_SECTION.CONTINUOUS)
    configure_section(
        section,
        columns=count,
        column_spacing=COLUMN_GAP_INCHES if count == 2 else 0,
    )


def render_markdown(document: Document, markdown: str, notebook) -> tuple[int, int]:
    lines = markdown.splitlines()
    headings_found: list[str] = []
    start = next(
        (index for index, line in enumerate(lines) if line.strip() == "## Abstract"),
        None,
    )
    if start is None:
        raise ValueError("The paper Markdown must begin its body with '## Abstract'.")

    current_heading = ""
    in_references = False
    full_width_tables = False
    table_number = 0
    figure_number = 1
    abstract_body_added = False
    index_terms_added = False
    index = start

    while index < len(lines):
        raw_line = lines[index]
        stripped = raw_line.strip()

        if stripped.startswith("## "):
            heading = stripped[3:].strip()
            if heading not in EXPECTED_HEADINGS:
                raise ValueError(f"Unexpected top-level paper heading: {heading}")
            headings_found.append(heading)
            current_heading = heading
            in_references = heading == "REFERENCES"
            add_paper_heading(document, heading)
            index += 1
            continue

        if not stripped:
            index += 1
            continue

        if stripped == "[[ARCHITECTURE_FIGURES]]":
            figure_number += add_architecture_figures(document, figure_number)
            index += 1
            continue

        if stripped == "[[RESULT_FIGURES]]":
            figure_number += add_result_figures(document, notebook, figure_number)
            index += 1
            continue

        if stripped == "[[WIDE_RESULTS_TABLES_START]]":
            if full_width_tables:
                raise ValueError("Wide-table section is already active.")
            switch_columns(document, count=1)
            full_width_tables = True
            index += 1
            continue

        if stripped == "[[WIDE_RESULTS_TABLES_END]]":
            if not full_width_tables:
                raise ValueError("Wide-table section was not opened.")
            switch_columns(document, count=2)
            full_width_tables = False
            index += 1
            continue

        if stripped.startswith("### "):
            add_subheading(document, stripped[4:].strip())
            index += 1
            continue

        if stripped.startswith("|"):
            table_lines = []
            while index < len(lines) and lines[index].strip().startswith("|"):
                table_lines.append(lines[index])
                index += 1
            rows = [
                parse_table_row(line)
                for line in table_lines
                if not is_table_separator(line)
            ]
            if rows:
                table_number += 1
                add_markdown_table(
                    document,
                    rows,
                    table_number=table_number,
                    full_width=full_width_tables,
                )
            continue

        if stripped == r"\[":
            equation_lines = []
            index += 1
            while index < len(lines) and lines[index].strip() != r"\]":
                equation_lines.append(lines[index])
                index += 1
            if index < len(lines):
                index += 1
            add_equation(document, equation_lines)
            continue

        list_match = LIST_MARKER.match(raw_line)
        if list_match:
            marker, content = list_match.groups()
            if in_references and marker.endswith("."):
                add_reference(document, marker[:-1], content)
            elif marker in {"-", "*", "+"}:
                paragraph = document.add_paragraph(style="List Bullet")
                paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                paragraph.paragraph_format.left_indent = Inches(0.18)
                paragraph.paragraph_format.first_line_indent = Inches(-0.12)
                paragraph.paragraph_format.line_spacing = 1.0
                paragraph.paragraph_format.space_after = Pt(2)
                add_inline_text(paragraph, content)
            else:
                paragraph = document.add_paragraph()
                paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                paragraph.paragraph_format.line_spacing = 1.0
                paragraph.paragraph_format.first_line_indent = Inches(0)
                add_inline_text(paragraph, f"{marker} {content}")
            index += 1
            continue

        paragraph_lines = [stripped]
        index += 1
        while index < len(lines):
            candidate = lines[index].strip()
            if (
                not candidate
                or candidate.startswith(("## ", "### ", "|", r"\[", "[["))
                or LIST_MARKER.match(candidate)
            ):
                break
            paragraph_lines.append(candidate)
            index += 1

        paragraph = document.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        paragraph.paragraph_format.line_spacing = 1.0
        paragraph.paragraph_format.first_line_indent = Inches(
            0 if current_heading == "Abstract" else 0.15
        )
        paragraph.paragraph_format.space_after = Pt(3 if current_heading == "Abstract" else 4)
        text = " ".join(paragraph_lines)
        if current_heading == "Abstract":
            if text.startswith("**Index Terms—**"):
                add_inline_text(paragraph, text, size=9, bold=True, italic=True)
                index_terms_added = True
            else:
                if abstract_body_added:
                    raise ValueError("The abstract must be one continuous paragraph.")
                prefix = paragraph.add_run("Abstract— ")
                set_run_font(prefix, size=9, bold=True, italic=True)
                add_inline_text(paragraph, text, size=9, bold=True)
                abstract_body_added = True
        else:
            add_inline_text(paragraph, text, size=8 if in_references else 10)

    if not abstract_body_added or not index_terms_added:
        raise ValueError("The paper must contain one abstract paragraph and Index Terms.")
    if full_width_tables:
        raise ValueError("Wide-table section was not closed.")
    if tuple(headings_found) != EXPECTED_HEADINGS:
        raise ValueError(
            f"Expected headings {EXPECTED_HEADINGS}; found {tuple(headings_found)}."
        )
    if figure_number != 7:
        raise ValueError(f"Expected six figures numbered 1–6; added {figure_number - 1}.")
    return len(headings_found), table_number


def main() -> None:
    if not MARKDOWN_PATH.is_file():
        raise FileNotFoundError(f"Paper Markdown not found: {MARKDOWN_PATH}")
    if not NOTEBOOK_PATH.is_file():
        raise FileNotFoundError(f"Source analysis file not found: {NOTEBOOK_PATH}")

    markdown = MARKDOWN_PATH.read_text(encoding="utf-8")
    notebook = nbformat.read(NOTEBOOK_PATH, as_version=4)
    document = Document()
    configure_document(document)
    add_author_block(document)
    section_count, table_count = render_markdown(document, markdown, notebook)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    document.core_properties.title = (
        "Machine Learning-Based Prediction of Dengue Disease Severity "
        "Using Clinical and Hematological Features"
    )
    document.core_properties.author = (
        "Md Mahmuduzzaman Sazid; Md Shoaibul Islam"
    )
    document.core_properties.subject = "Dengue severity prediction research article"
    document.save(OUTPUT_PATH)
    print(
        f"Created {OUTPUT_PATH} with {section_count} sections, "
        f"6 figures, and {table_count} tables."
    )


if __name__ == "__main__":
    main()
