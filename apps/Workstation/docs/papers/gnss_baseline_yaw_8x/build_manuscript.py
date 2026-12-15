"""Build the paper DOCX from Markdown; requires python-docx.

Usage: python build_manuscript.py manuscript.md manuscript.docx
Input and output paths are explicit so the build is checkout-independent.
"""

import re, sys
from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

source = Path(sys.argv[1])
output = Path(sys.argv[2])
lines = source.read_text(encoding="utf-8").splitlines()
doc = Document()
section = doc.sections[0]
section.page_width = Inches(8.5)
section.page_height = Inches(11)
section.top_margin = Inches(0.85)
section.bottom_margin = Inches(0.80)
section.left_margin = Inches(0.85)
section.right_margin = Inches(0.85)

def set_font(style, size=11, bold=False, color="000000"):
    style.font.name = "Noto Sans CJK KR"
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = RGBColor.from_string(color)
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for key in ("ascii", "hAnsi", "eastAsia", "cs"):
        rfonts.set(qn("w:" + key), "Noto Sans CJK KR")

set_font(doc.styles["Normal"], size=10.5)
doc.styles["Normal"].paragraph_format.space_after = Pt(6)
doc.styles["Normal"].paragraph_format.line_spacing = 1.12
set_font(doc.styles["Title"], size=16, bold=True)
title_ppr = doc.styles["Title"].element.get_or_add_pPr()
title_border = title_ppr.find(qn("w:pBdr"))
if title_border is not None:
    title_ppr.remove(title_border)
doc.styles["Title"].paragraph_format.space_after = Pt(8)
doc.styles["Title"].paragraph_format.keep_with_next = True
set_font(doc.styles["Heading 1"], size=12, bold=True)
doc.styles["Heading 1"].paragraph_format.space_before = Pt(14)
doc.styles["Heading 1"].paragraph_format.space_after = Pt(6)
doc.styles["Heading 1"].paragraph_format.keep_with_next = True
set_font(doc.styles["Heading 2"], size=10.5, bold=True)
doc.styles["Heading 2"].paragraph_format.space_before = Pt(10)
doc.styles["Heading 2"].paragraph_format.space_after = Pt(4)
doc.styles["Heading 2"].paragraph_format.keep_with_next = True

def add_inline(paragraph, text, font_size=None):
    pattern = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*)")
    cursor = 0
    for match in pattern.finditer(text):
        if match.start() > cursor:
            run = paragraph.add_run(text[cursor:match.start()])
            if font_size:
                run.font.size = Pt(font_size)
        token = match.group(0)
        if token.startswith("**"):
            run = paragraph.add_run(token[2:-2])
            run.bold = True
        else:
            run = paragraph.add_run(token[1:-1])
            run.italic = True
        if font_size:
            run.font.size = Pt(font_size)
        cursor = match.end()
    if cursor < len(text):
        run = paragraph.add_run(text[cursor:])
        if font_size:
            run.font.size = Pt(font_size)

def add_page_field(paragraph):
    run = paragraph.add_run()
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instruction = OxmlElement("w:instrText")
    instruction.set(qn("xml:space"), "preserve")
    instruction.text = " PAGE "
    separate = OxmlElement("w:fldChar")
    separate.set(qn("w:fldCharType"), "separate")
    result = OxmlElement("w:t")
    result.text = "1"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    for node in (begin, instruction, separate, result, end):
        run._r.append(node)
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor.from_string("555555")

footer = section.footer.paragraphs[0]
footer.alignment = WD_ALIGN_PARAGRAPH.RIGHT
add_page_field(footer)

def parse_cells(line):
    return [cell.strip() for cell in line.strip().strip("|").split("|")]

def add_table(table_lines):
    if doc.paragraphs:
        doc.paragraphs[-1].paragraph_format.keep_with_next = True
    parsed = [parse_cells(line) for line in table_lines]
    if len(parsed) < 2:
        return
    headers = parsed[0]
    body = [
        row for row in parsed[1:]
        if not all(re.fullmatch(r":?-{2,}:?", cell.replace(" ", "")) for cell in row)
    ]
    columns = len(headers)
    table = doc.add_table(rows=1, cols=columns)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.style = "Light Shading Accent 1"
    widths = [0.85, 1.10, 1.15, 1.15, 1.00, 1.20]
    if columns != len(widths):
        widths = [6.45 / columns] * columns
    if columns == 3 and headers[0] == "ID":
        widths = [0.55, 4.55, 1.35]
    elif columns == 3 and headers[0] == "구분":
        widths = [3.2, 0.55, 2.70]
    for col_idx, column in enumerate(table.columns):
        column.width = Inches(widths[col_idx])
    for row_idx, values in enumerate([headers] + body):
        cells = table.rows[0].cells if row_idx == 0 else table.add_row().cells
        trpr = table.rows[row_idx]._tr.get_or_add_trPr()
        trpr.append(OxmlElement("w:cantSplit"))
        if row_idx == 0:
            header_mark = OxmlElement("w:tblHeader")
            header_mark.set(qn("w:val"), "true")
            trpr.append(header_mark)
        for col_idx, cell in enumerate(cells):
            cell.width = Inches(widths[col_idx])
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            cell.text = ""
            paragraph = cell.paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(0)
            paragraph.paragraph_format.space_before = Pt(0)
            paragraph.paragraph_format.line_spacing = 1.0
            paragraph.paragraph_format.keep_with_next = row_idx < len(body)
            add_inline(paragraph, values[col_idx] if col_idx < len(values) else "", 8.5)
            for run in paragraph.runs:
                run.font.name = "Noto Sans CJK KR"
                run._element.get_or_add_rPr().rFonts.set(qn("w:ascii"), "Noto Sans CJK KR")
                run._element.get_or_add_rPr().rFonts.set(qn("w:hAnsi"), "Noto Sans CJK KR")
                if row_idx == 0:
                    run.bold = True
            if row_idx == 0:
                shading = OxmlElement("w:shd")
                shading.set(qn("w:fill"), "DCE6F1")
                cell._tc.get_or_add_tcPr().append(shading)
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(2)
    spacer.paragraph_format.space_before = Pt(0)

i = 0
while i < len(lines):
    line = lines[i].rstrip()
    if not line.strip():
        i += 1
        continue
    picture = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", line)
    if picture:
        path = source.parent / picture.group(2)
        paragraph = doc.add_paragraph()
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        paragraph.paragraph_format.keep_with_next = True
        paragraph.add_run().add_picture(str(path), width=Inches(6.45))
        i += 1
        continue
    if line.startswith("|"):
        table_lines = []
        while i < len(lines) and lines[i].strip().startswith("|"):
            table_lines.append(lines[i].strip())
            i += 1
        add_table(table_lines)
        continue
    if line.startswith("# "):
        paragraph = doc.add_paragraph(style="Title")
        add_inline(paragraph, line[2:].strip().replace("이용한 8배줌", "이용한 \n8배줌"))
        paragraph.paragraph_format.keep_with_next = True
        i += 1
        continue
    if line.startswith("## "):
        paragraph = doc.add_paragraph(style="Heading 1")
        add_inline(paragraph, line[3:].strip())
        i += 1
        continue
    if line.startswith("### "):
        paragraph = doc.add_paragraph(style="Heading 2")
        add_inline(paragraph, line[4:].strip())
        i += 1
        continue
    if line.startswith("~~~"):
        code_lines = []
        i += 1
        while i < len(lines) and not lines[i].startswith("~~~"):
            code_lines.append(lines[i])
            i += 1
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.left_indent = Inches(0.25)
        paragraph.paragraph_format.right_indent = Inches(0.15)
        paragraph.paragraph_format.space_before = Pt(2)
        paragraph.paragraph_format.space_after = Pt(8)
        run = paragraph.add_run("\n".join(code_lines))
        run.font.name = "Consolas"
        run.font.size = Pt(9)
        if i < len(lines):
            i += 1
        continue
    if line.startswith("- "):
        paragraph = doc.add_paragraph(style="List Bullet")
        paragraph.paragraph_format.space_after = Pt(3)
        add_inline(paragraph, line[2:].strip().replace("이용한 8배줌", "이용한 \n8배줌"))
        i += 1
        continue
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.widow_control = True
    if line.startswith(("**Table ", "**표 ")):
        paragraph.paragraph_format.keep_with_next = True
    if re.match(r"^\d+\. ", line):
        paragraph.paragraph_format.keep_together = True
    if line.startswith("**그림 "):
        paragraph.paragraph_format.keep_together = True
        add_inline(paragraph, line, 9)
    else:
        add_inline(paragraph, line)
    i += 1

doc.core_properties.title = lines[0].removeprefix("# ")
doc.core_properties.subject = "8배줌 현장 기하 출력 분석; 독립 GT 정확도 검증 전 한국어 원고"
doc.core_properties.author = ""
doc.save(output)
print("updated", output, "bytes", output.stat().st_size)

