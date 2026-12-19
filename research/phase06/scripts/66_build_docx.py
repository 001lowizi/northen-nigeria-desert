"""
Phase 06 - query 66: build the editable Word manuscript (local only).

Reads the Markdown manuscript and the main/supplementary table files, embeds the
main and supplementary figures with their captions, and writes
research/phase06/manuscript/manuscript.docx.

The Markdown manuscript remains the authoritative text; the DOCX is a
reproducible editable rendering for co-author review. No numbers are retyped
here.
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[3]
P6 = ROOT / "research" / "phase06"
MS = P6 / "manuscript" / "manuscript.md"
FIG_CAP = P6 / "manuscript" / "figure_captions.md"
OUT = P6 / "manuscript" / "manuscript.docx"

MAIN_FIGS = [
    ("figures/fig_main_lulc_2020_2025.png", 17.0),
    ("figures/fig02_independent_accuracy.png", 16.5),
    ("figures/fig03_product_comparison.png", 16.5),
    ("figures/fig04_disagreement_hotspots.png", 13.8),
    ("figures/fig05_areas_change.png", 16.5),
    ("figures/fig06_rainfall_vegetation.png", 16.5),
]
SUPP_FIGS = [
    ("supplementary/fig_S1_independent_confusion.png", 16.5),
    ("supplementary/fig_S2_product_agreement_maps.png", 16.5),
]
MAIN_TABLES = [
    "table1_design_and_reference.md",
    "table2_independent_accuracy.md",
    "table3_weighted_confusion.md",
    "table4_areas_and_change.md",
    "table5_product_accuracy_agreement.md",
    "table6_product_areas.md",
    "table7_disagreement_hotspots.md",
    "table8_rainfall_vegetation.md",
]
SUPP_TABLES = [
    "table_S1_sensitivity.md",
    "table_S2_sample_allocation.md",
    "table_S3_condition_change.md",
    "table_S4_drainage_water.md",
    "table_S5_harmattan.md",
    "table_S6_case_studies.md",
]


# ------------------------------------------------------------------ helpers
INLINE = re.compile(r"(\*\*.+?\*\*|\*[^*\n]+?\*|`[^`\n]+?`)")


def add_runs(par, text: str, size: float | None = None, bold: bool = False,
             italic: bool = False, color: RGBColor | None = None) -> None:
    """Add text with simple **bold**, *italic* and `code` Markdown inline."""
    for tok in INLINE.split(text):
        if not tok:
            continue
        b, i, mono = bold, italic, False
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            tok = tok[2:-2]
            b = True
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            tok = tok[1:-1]
            i = True
        elif tok.startswith("`") and tok.endswith("`") and len(tok) > 2:
            tok = tok[1:-1]
            mono = True
        r = par.add_run(tok)
        r.bold = b
        r.italic = i
        if mono:
            r.font.name = "Consolas"
        if size:
            r.font.size = Pt(size)
        if color is not None:
            r.font.color.rgb = color


def is_pipe_row(line: str) -> bool:
    return line.strip().startswith("|") and line.strip().endswith("|")


def split_pipe_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def is_sep_row(line: str) -> bool:
    cells = split_pipe_row(line)
    return bool(cells) and all(re.fullmatch(r":?-{2,}:?", c.strip()) for c in cells)


def set_cell_shading(cell, hex_fill: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_fill)
    tcPr.append(shd)


def set_repeat_table_header(row) -> None:
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)


def add_pipe_table(doc, lines: list[str], font_size: float = 8.0) -> None:
    rows = [split_pipe_row(l) for l in lines if not is_sep_row(l)]
    if not rows:
        return
    ncol = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=ncol)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = True
    # alignment hints from the separator row
    seps = [split_pipe_row(l) for l in lines if is_sep_row(l)]
    aligns = ["left"] * ncol
    if seps:
        for j, c in enumerate(seps[0][:ncol]):
            if c.rstrip().endswith(":") and not c.startswith(":"):
                aligns[j] = "right"
            elif c.startswith(":") and c.endswith(":"):
                aligns[j] = "center"
    for i, row in enumerate(rows):
        tr = table.rows[i]
        if i == 0:
            set_repeat_table_header(tr)
        for j in range(ncol):
            cell = tr.cells[j]
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            if i == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                set_cell_shading(cell, "EDEDED")
            elif aligns[j] == "right":
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            elif aligns[j] == "center":
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            txt = row[j] if j < len(row) else ""
            add_runs(p, txt, size=font_size, bold=(i == 0))


def add_page_number_footer(section, text: str) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text + "  |  page ")
    run.font.size = Pt(7.5)
    run.font.color.rgb = RGBColor(0x66, 0x66, 0x66)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r = p.add_run()
    r.font.size = Pt(7.5)
    r._r.append(fld_begin)
    r._r.append(instr)
    r._r.append(fld_end)


def add_markdown(doc, text: str, title_as_title: bool = False,
                 heading_scale: int = 0, table_font: float = 8.0,
                 body_size: float = 10.0) -> None:
    """Render a Markdown block (headings, paragraphs, lists, pipe tables)."""
    lines = text.splitlines()
    i = 0
    first_h1 = True
    while i < len(lines):
        raw = lines[i]
        line = raw.rstrip()
        s = line.strip()
        if not s:
            i += 1
            continue
        if s.startswith("<!--"):
            i += 1
            continue
        if s == "---":
            i += 1
            continue
        if s.startswith("|"):
            block = []
            while i < len(lines) and is_pipe_row(lines[i]):
                block.append(lines[i])
                i += 1
            if len(block) >= 2:
                add_pipe_table(doc, block, font_size=table_font)
                doc.add_paragraph().paragraph_format.space_after = Pt(2)
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", s)
        if m:
            md_level = len(m.group(1))
            title_text = m.group(2).strip()
            if title_as_title and first_h1 and md_level == 1:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                p.paragraph_format.space_after = Pt(8)
                add_runs(p, title_text, size=16, bold=True)
                first_h1 = False
                i += 1
                continue
            level = max(1, md_level - 1) if title_as_title else md_level + heading_scale
            if level == 1:
                p = doc.add_heading(level=1)
                add_runs(p, title_text, size=14, bold=True)
            elif level == 2:
                p = doc.add_heading(level=2)
                add_runs(p, title_text, size=12, bold=True)
            elif level == 3:
                p = doc.add_heading(level=3)
                add_runs(p, title_text, size=10.5, bold=True)
            else:
                p = doc.add_heading(level=4)
                add_runs(p, title_text, size=10, bold=True)
            i += 1
            continue
        if s.startswith("- "):
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(2)
            add_runs(p, s[2:], size=body_size)
            i += 1
            continue
        m = re.match(r"^(\d+)\.\s+(.*)$", s)
        if m:
            # Keep the original number as text so citations to item numbers and
            # list restarts survive Word's independent list handling.
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.6)
            p.paragraph_format.first_line_indent = Cm(-0.6)
            p.paragraph_format.space_after = Pt(2)
            add_runs(p, s, size=body_size)
            i += 1
            continue
        # ordinary paragraph: join wrapped lines until blank/heading/list/table
        buf = [s]
        i += 1
        while i < len(lines):
            nxt = lines[i].strip()
            if (not nxt or nxt.startswith("#") or nxt.startswith("|")
                    or nxt.startswith("- ") or nxt == "---"
                    or nxt.startswith("<!--")
                    or re.match(r"^\d+\.\s+", nxt)):
                break
            buf.append(nxt)
            i += 1
        para_text = " ".join(buf)
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.08
        if para_text.startswith("Author ") or para_text.startswith("Manuscript status:") or para_text.startswith("Keywords:"):
            add_runs(p, para_text, size=9.0)
        else:
            add_runs(p, para_text, size=body_size)


def parse_caption_sections(path: Path) -> list[tuple[str, str]]:
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"(?m)^##\s+(.+?)\s*$", text)
    entries = []
    for k in range(1, len(parts), 2):
        title = parts[k].strip()
        body_lines = [l.strip() for l in parts[k + 1].splitlines() if l.strip()]
        body = " ".join(body_lines)
        # strip the internal *File:* / *Files:* pointer(s)
        body = re.split(r"\*Files?:\*", body)[0].strip()
        entries.append((title, body))
    return entries


def add_figures(doc, entries: list[tuple[str, str]], specs: list[tuple[str, float]],
                body_size: float = 10.0) -> None:
    for (title, caption), (rel, width_cm) in zip(entries, specs):
        img = P6 / rel
        if not img.exists():
            raise FileNotFoundError(img)
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(2)
        p.add_run().add_picture(str(img), width=Cm(width_cm))
        # caption below the image, smaller than body text
        cap = doc.add_paragraph()
        cap.paragraph_format.space_after = Pt(10)
        cap.paragraph_format.line_spacing = 1.0
        add_runs(cap, caption, size=8.3)


# ------------------------------------------------------------------ build
def main() -> None:
    ms_text = MS.read_text(encoding="utf-8")
    if "<!-- REFERENCES_PLACEHOLDER -->" in ms_text:
        raise RuntimeError("manuscript.md still has the references placeholder; run 65_references.py first")

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.9)
    sec.bottom_margin = Cm(1.8)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(2.0)

    # base style
    st = doc.styles["Normal"]
    st.font.name = "Times New Roman"
    st.font.size = Pt(10)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    for hs in ("Heading 1", "Heading 2", "Heading 3", "Heading 4"):
        try:
            h = doc.styles[hs]
            h.font.name = "Arial"
            h.font.color.rgb = RGBColor(0x1A, 0x1A, 0x1A)
        except KeyError:
            pass

    add_page_number_footer(sec, "Phase 06 integrated manuscript draft - not for journal submission")

    add_markdown(doc, ms_text, title_as_title=True, heading_scale=0,
                 body_size=10.0)

    # ---------------------------------------------------------- figures
    cap_entries = parse_caption_sections(FIG_CAP)
    main_caps = [e for e in cap_entries if e[0].startswith("Figure ") and not e[0].startswith("Figure S")]
    supp_caps = [e for e in cap_entries if e[0].startswith("Supplementary Figure S")]
    if len(main_caps) != len(MAIN_FIGS):
        raise RuntimeError(f"expected {len(MAIN_FIGS)} main figure captions, found {len(main_caps)}")
    if len(supp_caps) != len(SUPP_FIGS):
        raise RuntimeError(f"expected {len(SUPP_FIGS)} supplementary figure captions, found {len(supp_caps)}")

    doc.add_page_break()
    h = doc.add_heading(level=1)
    add_runs(h, "Figures", size=14, bold=True)
    add_figures(doc, main_caps, MAIN_FIGS)

    # ---------------------------------------------------------- main tables
    doc.add_page_break()
    h = doc.add_heading(level=1)
    add_runs(h, "Main tables", size=14, bold=True)
    p = doc.add_paragraph()
    add_runs(p, "Table bodies, notes and sources are reproduced from the Markdown table files in `research/phase06/tables/`.", size=8.8, italic=True)
    for t in MAIN_TABLES:
        path = P6 / "tables" / t
        add_markdown(doc, path.read_text(encoding="utf-8"), heading_scale=1,
                     table_font=7.6, body_size=9.0)
        doc.add_paragraph()

    # ---------------------------------------------------------- supp figures/tables
    doc.add_page_break()
    h = doc.add_heading(level=1)
    add_runs(h, "Supplementary figures", size=14, bold=True)
    add_figures(doc, supp_caps, SUPP_FIGS)

    doc.add_page_break()
    h = doc.add_heading(level=1)
    add_runs(h, "Supplementary tables", size=14, bold=True)
    p = doc.add_paragraph()
    add_runs(p, "Supplementary table bodies, notes and sources are reproduced from the Markdown table files in `research/phase06/supplementary/`. The Phase 05 illustrative case-study figures embed restricted Esri/Maxar/Vantor imagery and are excluded from the public repository/Zenodo archive pending licensing confirmation; Table S6 and the textual case descriptions are retained. See `research/phase06/supplementary/README.md`.", size=8.8, italic=True)
    for t in SUPP_TABLES:
        path = P6 / "supplementary" / t
        add_markdown(doc, path.read_text(encoding="utf-8"), heading_scale=1,
                     table_font=7.6, body_size=9.0)
        doc.add_paragraph()

    doc.save(OUT)
    # verify
    check = Document(OUT)
    n_par = len(check.paragraphs)
    n_tab = len(check.tables)
    n_img = len(check.inline_shapes)
    print(f"wrote {OUT.relative_to(ROOT)}: paragraphs={n_par}, tables={n_tab}, images={n_img}")
    if n_img != len(MAIN_FIGS) + len(SUPP_FIGS):
        raise RuntimeError(f"expected {len(MAIN_FIGS) + len(SUPP_FIGS)} images, found {n_img}")
    if n_tab < len(MAIN_TABLES) + len(SUPP_TABLES):
        raise RuntimeError("fewer Word tables than expected")


if __name__ == "__main__":
    main()
