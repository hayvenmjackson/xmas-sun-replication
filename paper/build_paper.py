"""Build the English and French arXiv-style drafts from Markdown sources.

Usage: python build_paper.py EN|FR
Reads paper_en_full.md or paper_fr.md plus paper_meta.json, writes the DOCX
next to this script. Formatting: US Letter, Times New Roman, 1 inch margins,
a DRAFT header, page numbers, numbered section headings as written, tables,
one figure, display equations in Cambria Math, and hanging-indent references.
"""
import json
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

HERE = Path(__file__).resolve().parent
META = json.loads((HERE / "paper_meta.json").read_text(encoding="utf-8"))

BODY_FONT = "Times New Roman"
MATH_FONT = "Cambria Math"
INK = RGBColor(0x1B, 0x1F, 0x24)
GRAY = RGBColor(0x55, 0x5F, 0x69)


def set_cell_shading(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_margins(cell, top=40, bottom=40, left=70, right=70):
    tc = cell._tc
    tc_pr = tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for tag, value in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        node = tc_mar.find(qn("w:" + tag))
        if node is None:
            node = OxmlElement("w:" + tag)
            tc_mar.append(node)
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")


def set_repeat_table_header(row):
    tr = row._tr
    tr_pr = tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)


def set_table_borders(table, color="B7C0C8", size="4"):
    tbl = table._tbl
    tbl_pr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement("w:" + edge)
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), size)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tbl_pr.append(borders)


def set_run_font(run, name=BODY_FONT, size=11, bold=None, italic=None, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run._element.rPr.rFonts.set(qn("w:cs"), name)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    if color is not None:
        run.font.color.rgb = color


def add_page_number(paragraph):
    run = paragraph.add_run()
    fld_char1 = OxmlElement("w:fldChar")
    fld_char1.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_char2 = OxmlElement("w:fldChar")
    fld_char2.set(qn("w:fldCharType"), "end")
    run._r.append(fld_char1)
    run._r.append(instr)
    run._r.append(fld_char2)


def add_inline(paragraph, text, size=11, color=INK, base_bold=False):
    """Add text with **bold** and *italic* spans."""
    # split on bold first, then italic inside each part
    parts = re.split(r"(\*\*.*?\*\*)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            inner = part[2:-2]
            for sub in re.split(r"(\*.*?\*)", inner):
                if not sub:
                    continue
                if sub.startswith("*") and sub.endswith("*") and len(sub) > 2:
                    r = paragraph.add_run(sub[1:-1]); set_run_font(r, size=size, bold=True, italic=True, color=color)
                else:
                    r = paragraph.add_run(sub); set_run_font(r, size=size, bold=True, color=color)
        else:
            for sub in re.split(r"(\*.*?\*)", part):
                if not sub:
                    continue
                if sub.startswith("*") and sub.endswith("*") and len(sub) > 2:
                    r = paragraph.add_run(sub[1:-1]); set_run_font(r, size=size, bold=base_bold, italic=True, color=color)
                else:
                    r = paragraph.add_run(sub); set_run_font(r, size=size, bold=base_bold, color=color)


def style_body(paragraph, size=11, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=6, line=1.12):
    pf = paragraph.paragraph_format
    pf.alignment = align
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.widow_control = True


def add_header_footer(doc, meta):
    section = doc.sections[0]
    header = section.header
    p = header.paragraphs[0]
    p.text = ""
    # left: DRAFT; right: short title; use a tab stop
    p.paragraph_format.tab_stops.add_tab_stop(Inches(6.5), 2)  # right
    r = p.add_run(meta["header_left"])
    set_run_font(r, size=8, bold=True, color=GRAY)
    r = p.add_run("\t" + meta["header_right"])
    set_run_font(r, size=8, color=GRAY)
    p.paragraph_format.space_after = Pt(2)
    # bottom border on header
    p_pr = p._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single"); bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "2"); bottom.set(qn("w:color"), "B7C0C8")
    p_bdr.append(bottom); p_pr.append(p_bdr)

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.text = ""
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = fp.add_run(meta["footer_left"] + "  |  ")
    set_run_font(r, size=8, color=GRAY)
    add_page_number(fp)
    for run in fp.runs:
        set_run_font(run, size=8, color=GRAY)


def add_title_block(doc, meta):
    # kicker
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(meta["kicker"])
    set_run_font(r, size=8.5, bold=True, color=RGBColor(0x2F, 0x6F, 0x8F))

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(meta["title"].upper())
    set_run_font(r, size=17, bold=True, color=INK)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run(meta["author"])
    set_run_font(r, size=13, bold=True, color=INK)

    for line, size, italic in (
        (meta["affiliation"], 11, False),
        (meta["address"], 9.5, True),
        (meta["contact"], 9.5, False),
    ):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(1)
        r = p.add_run(line)
        set_run_font(r, size=size, italic=italic, color=INK if not italic else GRAY)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(10)
    r = p.add_run(meta["date_line"])
    set_run_font(r, size=9.5, italic=True, color=GRAY)


def add_heading(doc, text, level):
    p = doc.add_paragraph()
    p.paragraph_format.keep_with_next = True
    if level == 1:
        p.paragraph_format.space_before = Pt(15)
        p.paragraph_format.space_after = Pt(6)
        r = p.add_run(text)
        set_run_font(r, size=12.5, bold=True, color=INK)
    elif level == 2:
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(text)
        set_run_font(r, size=11.5, bold=True, italic=True, color=INK)
    else:
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(text)
        set_run_font(r, size=11, bold=True, color=INK)
    p.paragraph_format.left_indent = Inches(0)
    return p


def add_display_equation(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_together = True
    r = p.add_run(text)
    set_run_font(r, name=MATH_FONT, size=10.5, color=INK)


def add_figure(doc, path, caption):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(HERE / path), width=Inches(6.35))
    cap = doc.add_paragraph()
    style_body(cap, size=9.5, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=9, line=1.05)
    add_inline(cap, caption, size=9.5, color=GRAY)


def add_table(doc, caption, rows):
    # caption above
    cap = doc.add_paragraph()
    cap.paragraph_format.space_before = Pt(8)
    cap.paragraph_format.space_after = Pt(3)
    cap.paragraph_format.keep_with_next = True
    add_inline(cap, caption, size=9.5, color=GRAY)
    if not rows:
        return
    header = [c.strip() for c in rows[0]]
    body = [[c.strip() for c in row] for row in rows[1:]]
    table = doc.add_table(rows=1 + len(body), cols=len(header))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    set_table_borders(table)
    # widths: first column wider for multi-column tables
    ncol = len(header)
    widths = None
    if ncol == 3:
        widths = [1.55, 0.75, 4.2]
    elif ncol == 4:
        widths = [1.55, 1.35, 1.35, 1.35]
    elif ncol == 5:
        widths = [1.6, 1.1, 1.1, 1.1, 1.1]
    elif ncol == 6:
        widths = [1.0, 1.0, 1.0, 1.0, 1.15, 1.15]
    elif ncol == 7:
        widths = [1.7, 0.8, 0.8, 0.8, 0.95, 0.75, 0.7]
    elif ncol == 8:
        widths = [1.7, 0.58, 0.52, 0.42, 0.6, 0.68, 0.62, 0.68]
    if widths:
        for row in table.rows:
            for i, w in enumerate(widths):
                if i < len(row.cells):
                    row.cells[i].width = Inches(w)
    for j, cell_text in enumerate(header):
        cell = table.rows[0].cells[j]
        set_cell_shading(cell, "E8EDF1")
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j > 0 else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(0)
        r = p.add_run(cell_text)
        set_run_font(r, size=8.4, bold=True, color=INK)
    set_repeat_table_header(table.rows[0])
    for i, row in enumerate(body, start=1):
        for j, cell_text in enumerate(row):
            cell = table.rows[i].cells[j]
            set_cell_margins(cell)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j > 0 else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(0)
            r = p.add_run(cell_text)
            set_run_font(r, size=8.4, color=INK)
    # spacing after table
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    sp.paragraph_format.line_spacing = 0.6


def add_reference(doc, text):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Inches(0.28)
    pf.first_line_indent = Inches(-0.28)
    pf.space_before = Pt(0)
    pf.space_after = Pt(4)
    pf.line_spacing = 1.05
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    add_inline(p, text, size=9.5, color=INK)


def build(lang):
    meta = META[lang]
    source = HERE / (meta["source"])
    text = source.read_text(encoding="utf-8")
    lines = text.splitlines()

    doc = Document()
    section = doc.sections[0]
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Inches(1.0)
    section.bottom_margin = Inches(1.0)
    section.left_margin = Inches(1.0)
    section.right_margin = Inches(1.0)
    section.header_distance = Inches(0.5)
    section.footer_distance = Inches(0.5)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = BODY_FONT
    normal.font.size = Pt(11)
    normal.font.color.rgb = INK
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
    normal.paragraph_format.space_after = Pt(6)

    add_header_footer(doc, meta)
    add_title_block(doc, meta)

    i = 0
    in_refs = False
    first_block = True

    def flush_para(buf, style="body"):
        nonlocal first_block
        if not buf:
            return
        text = " ".join(buf).strip()
        buf.clear()
        if not text:
            return
        if style == "abstract_label":
            p = doc.add_paragraph()
            style_body(p, size=10.5, after=5, line=1.1)
            r = p.add_run(meta["abstract_label"] + ". ")
            set_run_font(r, size=10.5, bold=True, color=INK)
            add_inline(p, text, size=10.5, color=INK)
            return
        if style == "abstract":
            p = doc.add_paragraph()
            style_body(p, size=10.5, after=8, line=1.1)
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.right_indent = Inches(0.25)
            add_inline(p, text, size=10.5, color=INK)
            return
        if style == "keywords":
            p = doc.add_paragraph()
            style_body(p, size=10, after=12, line=1.08)
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.right_indent = Inches(0.25)
            r = p.add_run(meta["keywords_label"] + ": ")
            set_run_font(r, size=10, bold=True, color=INK)
            add_inline(p, text, size=10, color=INK)
            return
        if style == "list":
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.1
            add_inline(p, text, size=11, color=INK)
            return
        if style == "numlist":
            p = doc.add_paragraph(style="List Number")
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.1
            add_inline(p, text, size=11, color=INK)
            return
        if style == "ref":
            add_reference(doc, text)
            return
        p = doc.add_paragraph()
        style_body(p, size=11, after=6, line=1.12)
        add_inline(p, text, size=11, color=INK)

    buf = []
    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()
        if not stripped:
            flush_para(buf)
            i += 1
            continue
        if stripped == "[[ABSTRACT]]":
            flush_para(buf)
            # next non-empty paragraph is the abstract
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            abs_lines = []
            while j < len(lines) and lines[j].strip():
                abs_lines.append(lines[j].strip())
                j += 1
            p = doc.add_paragraph()
            style_body(p, size=10.5, after=8, line=1.1)
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.right_indent = Inches(0.25)
            r = p.add_run(meta["abstract_label"] + ". ")
            set_run_font(r, size=10.5, bold=True, color=INK)
            add_inline(p, " ".join(abs_lines), size=10.5, color=INK)
            i = j
            continue
        if stripped == "[[KEYWORDS]]":
            flush_para(buf)
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            kw_lines = []
            while j < len(lines) and lines[j].strip():
                kw_lines.append(lines[j].strip())
                j += 1
            p = doc.add_paragraph()
            style_body(p, size=10, after=12, line=1.08)
            p.paragraph_format.left_indent = Inches(0.25)
            p.paragraph_format.right_indent = Inches(0.25)
            r = p.add_run(meta["keywords_label"] + ": ")
            set_run_font(r, size=10, bold=True, color=INK)
            add_inline(p, " ".join(kw_lines), size=10, color=INK)
            i = j
            continue
        if stripped.startswith("[[TABLE:"):
            flush_para(buf)
            caption = stripped[len("[[TABLE:"):-2].strip()
            j = i + 1
            rows = []
            while j < len(lines):
                row = lines[j].strip()
                if not row.startswith("|"):
                    break
                cells = [c.strip() for c in row.strip("|").split("|")]
                if all(set(c) <= set("-: ") for c in cells):
                    j += 1
                    continue
                rows.append(cells)
                j += 1
            add_table(doc, caption, rows)
            i = j
            continue
        if stripped.startswith("[[FIGURE:"):
            flush_para(buf)
            inner = stripped[len("[[FIGURE:"):-2]
            path, caption = inner.split("|", 1)
            add_figure(doc, path.strip(), caption.strip())
            i += 1
            continue
        if stripped == "[[PAGEBREAK]]":
            flush_para(buf)
            doc.add_page_break()
            i += 1
            continue
        if stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4:
            flush_para(buf)
            add_display_equation(doc, stripped[2:-2].strip())
            i += 1
            continue
        if stripped.startswith("$$"):
            flush_para(buf)
            eq = [stripped[2:]]
            j = i + 1
            while j < len(lines) and not lines[j].strip().endswith("$$"):
                eq.append(lines[j].strip())
                j += 1
            if j < len(lines):
                eq.append(lines[j].strip()[:-2])
            add_display_equation(doc, " ".join(eq).strip())
            i = j + 1
            continue
        if stripped.startswith("### "):
            flush_para(buf)
            add_heading(doc, stripped[4:], 2)
            in_refs = False
            i += 1
            continue
        if stripped.startswith("## "):
            flush_para(buf)
            heading = stripped[3:]
            add_heading(doc, heading, 1)
            in_refs = heading.strip().lower() in {"references", "références"}
            i += 1
            continue
        if stripped.startswith("# "):
            flush_para(buf)
            add_heading(doc, stripped[2:], 0 if False else 1)
            i += 1
            continue
        if stripped.startswith("- "):
            flush_para(buf)
            flush_para([stripped[2:]], "list")
            i += 1
            continue
        m = re.match(r"^(\d+)\.\s+(.*)$", stripped)
        if m:
            flush_para(buf)
            flush_para([m.group(2)], "numlist")
            i += 1
            continue
        if in_refs:
            flush_para(buf)
            add_reference(doc, stripped)
            i += 1
            continue
        buf.append(stripped)
        i += 1
    flush_para(buf)

    out = HERE / meta["output"]
    doc.save(out)
    print("wrote", out)


if __name__ == "__main__":
    lang = sys.argv[1] if len(sys.argv) > 1 else "EN"
    build(lang)
