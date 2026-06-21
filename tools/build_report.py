from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION_START
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SOURCE_MD = PROJECT_ROOT / "docs" / "technical_report.md"
OUTPUT_DOCX = PROJECT_ROOT / "outputs" / "local_pdf_chatbot_technical_report.docx"

ACCENT_BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
MUTED = RGBColor(89, 89, 89)
BLACK = RGBColor(0, 0, 0)
LIGHT_GRAY = "F2F4F7"
BORDER_GRAY = "D9E1F2"


def set_run_font(run, name: str = "Calibri", size: int | None = None, color=None, bold=None, italic=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:ascii"), name)
    run._element.rPr.rFonts.set(qn("w:hAnsi"), name)
    if size is not None:
        run.font.size = Pt(size)
    if color is not None:
        run.font.color.rgb = color
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def add_page_number(paragraph) -> None:
    run = paragraph.add_run()
    fld_char_begin = OxmlElement("w:fldChar")
    fld_char_begin.set(qn("w:fldCharType"), "begin")

    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = "PAGE"

    fld_char_end = OxmlElement("w:fldChar")
    fld_char_end.set(qn("w:fldCharType"), "end")

    run._r.append(fld_char_begin)
    run._r.append(instr_text)
    run._r.append(fld_char_end)


def configure_page(section) -> None:
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    section.header_distance = Inches(0.49)
    section.footer_distance = Inches(0.49)


def configure_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.1

    for style_name, size, color, before, after in [
        ("Heading 1", 16, ACCENT_BLUE, 16, 8),
        ("Heading 2", 13, ACCENT_BLUE, 12, 6),
        ("Heading 3", 12, DARK_BLUE, 8, 4),
    ]:
        style = doc.styles[style_name]
        style.font.name = "Calibri"
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = color
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)


def add_header_footer(doc: Document) -> None:
    section = doc.sections[0]
    header = section.header
    header_p = header.paragraphs[0]
    header_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    header_run = header_p.add_run("Technical Report")
    set_run_font(header_run, size=9, color=MUTED, bold=True)
    header_run2 = header_p.add_run(" | Local PDF Chatbot Using LLM and Vector Database")
    set_run_font(header_run2, size=9, color=MUTED)

    footer = section.footer
    footer_p = footer.paragraphs[0]
    footer_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    footer_p.add_run("Page ")
    add_page_number(footer_p)


def add_title_block(doc: Document) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(30)
    p.paragraph_format.space_after = Pt(4)
    title_run = p.add_run("Local PDF Chatbot Using a Local LLM and Vector Database")
    set_run_font(title_run, size=24, color=BLACK, bold=True)

    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(20)
    sub_run = p2.add_run("Technical Report")
    set_run_font(sub_run, size=13, color=MUTED, italic=True)

    table = doc.add_table(rows=3, cols=2)
    table.style = "Table Grid"
    table.autofit = False
    widths = [Inches(1.7), Inches(4.8)]
    metadata = [
        ("Project Type", "End-to-end Retrieval-Augmented Generation application"),
        ("Deployment", "Python 3.11, Streamlit, local embeddings, ChromaDB, Ollama"),
        ("Submission Focus", "Offline document question answering from uploaded PDFs"),
    ]
    for row, (label, value) in zip(table.rows, metadata):
        for idx, width in enumerate(widths):
            row.cells[idx].width = width
        label_p = row.cells[0].paragraphs[0]
        label_p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        label_run = label_p.add_run(label)
        set_run_font(label_run, size=10, color=BLACK, bold=True)
        set_cell_shading(row.cells[0], LIGHT_GRAY)

        value_p = row.cells[1].paragraphs[0]
        value_run = value_p.add_run(value)
        set_run_font(value_run, size=10, color=BLACK)

    doc.add_paragraph("")


def add_summary_table(doc: Document) -> None:
    doc.add_paragraph("Project Summary", style="Heading 1")
    table = doc.add_table(rows=1, cols=3)
    table.style = "Table Grid"
    table.autofit = False
    headers = ["Layer", "Tools Used", "Purpose"]
    widths = [Inches(1.5), Inches(2.4), Inches(2.6)]
    rows = [
        ("Interface", "Streamlit", "PDF upload, settings, and chat interaction"),
        ("Processing", "PyMuPDF + LangChain", "Text extraction and chunk preparation"),
        ("Retrieval", "SentenceTransformers + ChromaDB", "Embeddings and semantic search"),
        ("Generation", "Ollama + Llama 3.2", "Grounded answer generation from retrieved context"),
    ]
    for idx, width in enumerate(widths):
        table.rows[0].cells[idx].width = width
        set_cell_shading(table.rows[0].cells[idx], BORDER_GRAY)
        run = table.rows[0].cells[idx].paragraphs[0].add_run(headers[idx])
        set_run_font(run, size=10, color=BLACK, bold=True)
    for values in rows:
        row = table.add_row()
        for idx, value in enumerate(values):
            row.cells[idx].width = widths[idx]
            p = row.cells[idx].paragraphs[0]
            run = p.add_run(value)
            set_run_font(run, size=10, color=BLACK)
    doc.add_paragraph("")


def parse_markdown_blocks(text: str) -> list[tuple[str, str]]:
    blocks: list[tuple[str, str]] = []
    lines = text.splitlines()
    paragraph_buffer: list[str] = []

    def flush_paragraph() -> None:
        if paragraph_buffer:
            blocks.append(("paragraph", " ".join(part.strip() for part in paragraph_buffer if part.strip())))
            paragraph_buffer.clear()

    for raw_line in lines:
        line = raw_line.rstrip()
        stripped = line.strip()
        if not stripped:
            flush_paragraph()
            continue
        if stripped.startswith("# "):
            flush_paragraph()
            blocks.append(("skip_title", stripped[2:].strip()))
            continue
        if stripped.startswith("## "):
            flush_paragraph()
            blocks.append(("h1", stripped[3:].strip()))
            continue
        if stripped.startswith("### "):
            flush_paragraph()
            blocks.append(("h2", stripped[4:].strip()))
            continue
        if stripped.startswith("- "):
            flush_paragraph()
            blocks.append(("bullet", stripped[2:].strip()))
            continue
        if stripped[:2].isdigit() and ". " in stripped:
            prefix, remainder = stripped.split(". ", 1)
            if prefix.isdigit():
                flush_paragraph()
                blocks.append(("number", remainder.strip()))
                continue
        paragraph_buffer.append(stripped)

    flush_paragraph()
    return blocks


def add_markdown_content(doc: Document, blocks: list[tuple[str, str]]) -> None:
    inserted_summary = False
    skip_paragraphs = {
        "Local PDF Chatbot Using a Local LLM and Vector Database",
    }
    for kind, value in blocks:
        if kind == "skip_title":
            continue
        if kind == "h1":
            if value == "Title":
                continue
            if value == "1. Introduction" and not inserted_summary:
                add_summary_table(doc)
                inserted_summary = True
            doc.add_paragraph(value, style="Heading 1")
            continue
        if kind == "h2":
            doc.add_paragraph(value, style="Heading 2")
            continue
        if kind == "bullet":
            p = doc.add_paragraph(style="List Bullet")
            run = p.add_run(value)
            set_run_font(run, size=11, color=BLACK)
            p.paragraph_format.space_after = Pt(4)
            continue
        if kind == "number":
            p = doc.add_paragraph(style="List Number")
            run = p.add_run(value)
            set_run_font(run, size=11, color=BLACK)
            p.paragraph_format.space_after = Pt(4)
            continue
        if kind == "paragraph":
            if value in skip_paragraphs:
                continue
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            run = p.add_run(value)
            set_run_font(run, size=11, color=BLACK)


def main() -> None:
    OUTPUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    text = SOURCE_MD.read_text(encoding="utf-8")

    doc = Document()
    configure_page(doc.sections[0])
    configure_styles(doc)
    add_header_footer(doc)
    add_title_block(doc)
    add_markdown_content(doc, parse_markdown_blocks(text))

    doc.save(OUTPUT_DOCX)
    print(OUTPUT_DOCX)


if __name__ == "__main__":
    main()
