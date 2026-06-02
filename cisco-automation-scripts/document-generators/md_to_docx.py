#!/usr/bin/env python3
"""
Convert DEMO_ORG_Dashboard_Demo_Script.md to a professional Word document.
"""

import re
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

FONT_SIZE_CODE = 10
CODE_BG_HEX   = "F2F2F2"   # RGB 242, 242, 242

INPUT_MD  = "/path/to/workspace/DEMO_ORG_Dashboard_Demo_Script.md"
OUTPUT_DOCX = "/path/to/workspace/DEMO_ORG_Dashboard_Demo_Script.docx"

FONT_BODY = "Calibri"
FONT_CODE = "Courier New"
FONT_SIZE_BODY = 11


# ── helpers ─────────────────────────────────────────────────────────────────

def set_cell_shading(cell, fill_hex):
    """Apply a background fill colour to a table cell."""
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  fill_hex)
    tcPr.append(shd)


def set_paragraph_shading(para, fill_hex):
    """Apply a background fill colour to a paragraph via pPr/shd."""
    pPr = para._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  fill_hex)
    pPr.append(shd)


def add_code_block(doc, code_lines):
    """
    Render a list of plain-text code lines as Courier New 10pt paragraphs
    with a light grey (F2F2F2) background.  Each line becomes one paragraph
    so that line breaks are preserved exactly.
    """
    for line in code_lines:
        # Preserve blank lines inside the block as empty paragraphs
        text = line if line.strip() != "" else " "
        para = doc.add_paragraph(style="Normal")
        para.paragraph_format.left_indent  = Inches(0.25)
        para.paragraph_format.right_indent = Inches(0.25)
        para.paragraph_format.space_before = Pt(0)
        para.paragraph_format.space_after  = Pt(0)
        set_paragraph_shading(para, CODE_BG_HEX)
        run = para.add_run(text)
        run.font.name = FONT_CODE
        run.font.size = Pt(FONT_SIZE_CODE)
    # Small breathing room after the block
    doc.add_paragraph()


def add_paragraph_with_inline(doc, text, style="Normal"):
    """
    Add a paragraph that supports inline **bold**, *italic*, and `code` spans,
    as well as plain text.  Returns the paragraph object.
    """
    para = doc.add_paragraph(style=style)
    _apply_inline(para, text)
    return para


def _apply_inline(para, text):
    """
    Parse inline markdown within *text* and append runs to *para*.
    Supports: **bold**, *italic* (single star), `code`.
    Multi-token bold/italic spans are handled correctly.
    """
    # Tokenise: split on **...**, *...*, `...`
    # Order matters: try ** before *, and code last.
    token_re = re.compile(
        r'(\*\*[^*]+?\*\*'    # **bold**
        r'|\*[^*]+?\*'         # *italic*
        r'|`[^`]+?`)',         # `code`
        re.DOTALL
    )

    pos = 0
    for m in token_re.finditer(text):
        # plain text before this token
        if m.start() > pos:
            _add_plain_run(para, text[pos:m.start()])
        token = m.group(0)
        if token.startswith("**"):
            inner = token[2:-2]
            run = para.add_run(inner)
            run.bold = True
            run.font.name = FONT_BODY
            run.font.size = Pt(FONT_SIZE_BODY)
        elif token.startswith("`"):
            inner = token[1:-1]
            run = para.add_run(inner)
            run.font.name = FONT_CODE
            run.font.size = Pt(FONT_SIZE_BODY)
        elif token.startswith("*"):
            inner = token[1:-1]
            run = para.add_run(inner)
            run.italic = True
            run.font.name = FONT_BODY
            run.font.size = Pt(FONT_SIZE_BODY)
        pos = m.end()

    # remaining plain text
    if pos < len(text):
        _add_plain_run(para, text[pos:])


def _add_plain_run(para, text):
    if not text:
        return
    run = para.add_run(text)
    run.font.name = FONT_BODY
    run.font.size = Pt(FONT_SIZE_BODY)


def set_paragraph_font(para, name=FONT_BODY, size=FONT_SIZE_BODY):
    for run in para.runs:
        run.font.name = name
        run.font.size = Pt(size)


# ── table parser ─────────────────────────────────────────────────────────────

def add_md_table(doc, lines):
    """
    Parse a GFM table (list of raw lines) and insert a styled Word table.
    lines[0]  = header row  |...|
    lines[1]  = separator   |---|
    lines[2:] = data rows
    """
    def parse_row(line):
        # strip leading/trailing pipes and whitespace, then split
        line = line.strip().strip("|")
        return [cell.strip() for cell in line.split("|")]

    header_cells = parse_row(lines[0])
    data_rows    = [parse_row(l) for l in lines[2:] if l.strip() and not re.match(r'^\s*\|?\s*[-:]+', l)]

    n_cols = len(header_cells)
    tbl = doc.add_table(rows=1 + len(data_rows), cols=n_cols)
    tbl.style = "Table Grid"

    # Header row — blue-grey shading, bold white text
    header_row = tbl.rows[0]
    for i, cell_text in enumerate(header_cells):
        cell = header_row.cells[i]
        set_cell_shading(cell, "2E4057")      # dark blue-grey
        para = cell.paragraphs[0]
        para.clear()
        _apply_inline(para, cell_text)
        for run in para.runs:
            run.bold = True
            run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            run.font.name = FONT_BODY
            run.font.size = Pt(FONT_SIZE_BODY)

    # Data rows — alternating shading
    for row_idx, row_data in enumerate(data_rows):
        row = tbl.rows[row_idx + 1]
        fill = "EEF2F7" if row_idx % 2 == 0 else "FFFFFF"
        for col_idx, cell_text in enumerate(row_data):
            if col_idx >= n_cols:
                break
            cell = row.cells[col_idx]
            set_cell_shading(cell, fill)
            para = cell.paragraphs[0]
            para.clear()
            _apply_inline(para, cell_text)
            for run in para.runs:
                run.font.name = FONT_BODY
                run.font.size = Pt(FONT_SIZE_BODY)

    # Ensure last row has correct number of cells (padding)
    doc.add_paragraph()   # breathing room after table


# ── document setup ────────────────────────────────────────────────────────────

def configure_styles(doc):
    """Tweak built-in Word styles to match our design spec."""
    styles = doc.styles

    # Normal
    normal = styles["Normal"]
    normal.font.name  = FONT_BODY
    normal.font.size  = Pt(FONT_SIZE_BODY)

    # Heading 1
    h1 = styles["Heading 1"]
    h1.font.name      = FONT_BODY
    h1.font.size      = Pt(18)
    h1.font.bold      = True
    h1.font.color.rgb = RGBColor(0x1F, 0x39, 0x64)   # dark navy

    # Heading 2
    h2 = styles["Heading 2"]
    h2.font.name      = FONT_BODY
    h2.font.size      = Pt(15)
    h2.font.bold      = True
    h2.font.color.rgb = RGBColor(0x2E, 0x40, 0x57)   # blue-grey

    # Heading 3
    h3 = styles["Heading 3"]
    h3.font.name      = FONT_BODY
    h3.font.size      = Pt(13)
    h3.font.bold      = True
    h3.font.color.rgb = RGBColor(0x4A, 0x6F, 0xA5)   # medium blue

    # List Bullet
    try:
        lb = styles["List Bullet"]
        lb.font.name = FONT_BODY
        lb.font.size = Pt(FONT_SIZE_BODY)
    except KeyError:
        pass


def set_margins(doc, inches=1.0):
    for section in doc.sections:
        section.top_margin    = Inches(inches)
        section.bottom_margin = Inches(inches)
        section.left_margin   = Inches(inches)
        section.right_margin  = Inches(inches)


# ── main converter ────────────────────────────────────────────────────────────

def convert(md_path, docx_path):
    with open(md_path, "r", encoding="utf-8") as f:
        raw_lines = f.readlines()

    doc = Document()
    configure_styles(doc)
    set_margins(doc, 1.0)

    # Add the big title paragraph
    title_para = doc.add_paragraph()
    title_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = title_para.add_run("DEMO_ORG Security Operations Dashboard — Demo Script")
    run.bold = True
    run.font.name = FONT_BODY
    run.font.size = Pt(24)
    run.font.color.rgb = RGBColor(0x1F, 0x39, 0x64)

    # Thin rule-like spacing after title
    doc.add_paragraph()

    lines = [l.rstrip("\n") for l in raw_lines]
    i = 0
    skip_first_h1 = True  # we already rendered the title

    while i < len(lines):
        line = lines[i]

        # ── H1 ──────────────────────────────────────────────────────────────
        if line.startswith("# ") and not line.startswith("## "):
            if skip_first_h1:
                skip_first_h1 = False
                i += 1
                continue
            text = line[2:].strip()
            para = doc.add_paragraph(style="Heading 1")
            _apply_inline(para, text)
            i += 1
            continue

        # ── H2 ──────────────────────────────────────────────────────────────
        if line.startswith("## ") and not line.startswith("### "):
            text = line[3:].strip()
            para = doc.add_paragraph(style="Heading 2")
            _apply_inline(para, text)
            i += 1
            continue

        # ── H3 ──────────────────────────────────────────────────────────────
        if line.startswith("### "):
            text = line[4:].strip()
            para = doc.add_paragraph(style="Heading 3")
            _apply_inline(para, text)
            i += 1
            continue

        # ── Horizontal rule ──────────────────────────────────────────────────
        if re.match(r'^\s*---+\s*$', line):
            doc.add_paragraph()   # spacing paragraph
            i += 1
            continue

        # ── Blockquote (may span multiple consecutive > lines) ──────────────
        if line.startswith("> "):
            # collect all consecutive blockquote lines
            bq_lines = []
            while i < len(lines) and lines[i].startswith("> "):
                bq_lines.append(lines[i][2:].strip())
                i += 1
            full_text = " ".join(bq_lines)

            para = doc.add_paragraph(style="Normal")
            para.paragraph_format.left_indent  = Inches(0.4)
            para.paragraph_format.right_indent = Inches(0.4)
            # light grey left border via XML
            pPr = para._p.get_or_add_pPr()
            pBdr = OxmlElement("w:pBdr")
            left_bdr = OxmlElement("w:left")
            left_bdr.set(qn("w:val"),   "single")
            left_bdr.set(qn("w:sz"),    "6")
            left_bdr.set(qn("w:space"), "12")
            left_bdr.set(qn("w:color"), "888888")
            pBdr.append(left_bdr)
            pPr.append(pBdr)

            _apply_inline(para, full_text)
            for run in para.runs:
                run.italic = True
                run.font.name = FONT_BODY
                run.font.size = Pt(FONT_SIZE_BODY)
                run.font.color.rgb = RGBColor(0x44, 0x44, 0x44)
            continue

        # ── GFM table ────────────────────────────────────────────────────────
        if line.startswith("|") and i + 1 < len(lines) and re.match(r'^\s*\|?\s*[-:]+', lines[i + 1]):
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            add_md_table(doc, tbl_lines)
            continue

        # ── Bullet list item ─────────────────────────────────────────────────
        if re.match(r'^(\s*[-*+])\s+', line):
            text = re.sub(r'^\s*[-*+]\s+', '', line)
            para = doc.add_paragraph(style="List Bullet")
            _apply_inline(para, text)
            i += 1
            continue

        # ── Empty line ───────────────────────────────────────────────────────
        if line.strip() == "":
            i += 1
            continue

        # ── Fenced code block (``` ... ```) ──────────────────────────────────
        if line.startswith("```"):
            # Consume lines until the closing fence (or EOF)
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].startswith("```"):
                code_lines.append(lines[i])
                i += 1
            # Skip the closing ``` line
            if i < len(lines):
                i += 1
            add_code_block(doc, code_lines)
            continue

        # ── Normal paragraph ─────────────────────────────────────────────────
        para = add_paragraph_with_inline(doc, line, style="Normal")
        i += 1

    doc.save(docx_path)
    print(f"Saved: {docx_path}")


if __name__ == "__main__":
    convert(INPUT_MD, OUTPUT_DOCX)
