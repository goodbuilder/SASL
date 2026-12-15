#!/usr/bin/env python3
"""Build manuscript_en.docx from manuscript_en.md (English journal draft).

Handles the Markdown subset used in manuscript_en.md only: '#', '##' and '###'
headings, paragraphs, '-' bullet lists, numbered reference lines, pipe tables,
image lines, **bold**, *italic* and '---' rules. A figure caption that is
followed by an image line is written after that image.

Usage (run from any directory):
    python3 build_manuscript_en.py
"""
import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor

HERE = Path(__file__).resolve().parent
SRC = HERE / "manuscript_en.md"
OUT = HERE / "manuscript_en.docx"
FIG_WIDTH = Inches(6.0)
INLINE = re.compile(r"(\*\*.+?\*\*|\*[^*\n]+?\*)")
IMAGE = re.compile(r"!\[(.*?)\]\((.*?)\)")


def add_runs(par, text, size=None, bold_all=False):
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            run = par.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            run = par.add_run(part[1:-1])
            run.italic = True
        else:
            run = par.add_run(part)
        if bold_all:
            run.bold = True
        if size:
            run.font.size = Pt(size)
    return par


def add_page_number(section):
    para = section.footer.paragraphs[0]
    para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = para.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for element in (begin, instr, end):
        run._r.append(element)


def column_alignments(separator_cells):
    aligns = []
    for cell in separator_cells:
        if cell.endswith(":") and cell.startswith(":"):
            aligns.append("center")
        elif cell.endswith(":"):
            aligns.append("right")
        else:
            aligns.append("left")
    return aligns


def add_table(doc, rows, aligns):
    ncols = len(rows[0])
    table = doc.add_table(rows=0, cols=ncols)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for r_index, row in enumerate(rows):
        cells = table.add_row().cells
        for c_index in range(ncols):
            text = row[c_index] if c_index < len(row) else ""
            cell = cells[c_index]
            par = cell.paragraphs[0]
            par.paragraph_format.space_before = Pt(1)
            par.paragraph_format.space_after = Pt(1)
            if aligns[c_index] == "right":
                par.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            elif aligns[c_index] == "center":
                par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_runs(par, text, size=8.5, bold_all=(r_index == 0))
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)


def add_figure(doc, image_line):
    match = IMAGE.match(image_line)
    if not match:
        return False
    picture_path = HERE / match.group(2)
    doc.add_picture(str(picture_path), width=FIG_WIDTH)
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    return True


def is_block_start(text):
    return text.startswith(("#", "|", "![", "- ", "**Figure", "**Table", "---")) or bool(
        re.match(r"^\d+\. ", text)
    )


def build():
    lines = SRC.read_text(encoding="utf-8").splitlines()
    doc = Document()
    section = doc.sections[0]
    section.page_width, section.page_height = Cm(21.0), Cm(29.7)
    section.left_margin = section.right_margin = Cm(2.5)
    section.top_margin = section.bottom_margin = Cm(2.5)
    add_page_number(section)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10.5)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.15
    for style_name, size in (("Heading 1", 13), ("Heading 2", 11)):
        style = doc.styles[style_name]
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor(0, 0, 0)
        style.font.name = "Times New Roman"
        style.paragraph_format.space_before = Pt(12 if size == 13 else 8)
        style.paragraph_format.space_after = Pt(4)

    in_references = False
    n = len(lines)
    i = 0
    while i < n:
        stripped = lines[i].strip()
        if not stripped or stripped == "---":
            i += 1
            continue
        if stripped.startswith("# "):
            par = doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_runs(par, stripped[2:], size=15, bold_all=True)
            i += 1
            continue
        if stripped.startswith("## "):
            title = stripped[3:].strip()
            in_references = title.lower() == "references"
            heading = doc.add_paragraph(style="Heading 1")
            add_runs(heading, title)
            i += 1
            continue
        if stripped.startswith("### "):
            heading = doc.add_paragraph(style="Heading 2")
            add_runs(heading, stripped[4:].strip())
            i += 1
            continue
        if stripped.startswith("!["):
            add_figure(doc, stripped)
            i += 1
            continue
        if stripped.startswith("|"):
            block = []
            while i < n and lines[i].strip().startswith("|"):
                block.append(lines[i].strip())
                i += 1
            header = [c.strip() for c in block[0].strip("|").split("|")]
            separator = [c.strip() for c in block[1].strip("|").split("|")]
            aligns = column_alignments(separator)
            body = [[c.strip() for c in row.strip("|").split("|")] for row in block[2:]]
            add_table(doc, [header] + body, aligns)
            continue
        if stripped.startswith("**Figure"):
            # Caption is written after the image that follows it in the source.
            j = i + 1
            while j < n and not lines[j].strip():
                j += 1
            if j < n and lines[j].strip().startswith("!["):
                add_figure(doc, lines[j].strip())
                caption = doc.add_paragraph()
                add_runs(caption, stripped, size=9.5)
                i = j + 1
                continue
        if re.match(r"^\d+\. ", stripped):
            par = doc.add_paragraph()
            par.paragraph_format.left_indent = Cm(0.7)
            par.paragraph_format.first_line_indent = Cm(-0.7)
            add_runs(par, stripped, size=9.5)
            i += 1
            continue
        if stripped.startswith("- "):
            par = doc.add_paragraph(style="List Bullet")
            add_runs(par, stripped[2:])
            i += 1
            continue
        buffer = [stripped]
        i += 1
        while i < n and lines[i].strip() and not is_block_start(lines[i].strip()):
            buffer.append(lines[i].strip())
            i += 1
        par = doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        add_runs(par, " ".join(buffer))

    doc.core_properties.title = "GNSS-baseline common yaw in 8x zoom stereo measurement (draft)"
    doc.save(OUT)
    print(f"wrote {OUT}")


if __name__ == "__main__":
    build()
