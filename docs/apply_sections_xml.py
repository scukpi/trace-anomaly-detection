# -*- coding: utf-8 -*-
"""Insert section breaks/headers/footers/TOC-field directly via OOXML (no Word COM)."""
from copy import deepcopy
from docx import Document
from docx.oxml.ns import qn, nsmap
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

PATH = r"d:\Projects\trace-anomaly-detection\docs\thesis_fmt.docx"
SCHOOL = "保山学院本科毕业论文 (设计)"
TITLE = "基于调用链的微服务系统异常检测方法研究"

doc = Document(PATH)

def p_text(p):
    return p.text.strip()

def find_para(text):
    for p in doc.paragraphs:
        if p_text(p) == text:
            return p
    return None

def remove_page_breaks(p):
    for br in p._p.iter():
        if br.tag.endswith("}br") and br.get(qn("w:type")) == "page":
            br.getparent().remove(br)

# --- remove manual page breaks immediately before 摘 要 and 1 绪论 (section break replaces them)
for target_text in ["摘  要", "1 绪论"]:
    tp = find_para(target_text)
    if tp is None:
        print("NOT FOUND", target_text); continue
    # walk backwards through paragraph siblings
    el = tp._p
    steps = 0
    while el is not None and steps < 4:
        prev = el.getprevious()
        if prev is None or not prev.tag.endswith("}p"):
            break
        xml = prev.xml if hasattr(prev, "xml") else ""
        # check for page break in previous paragraph element
        found = False
        for br in prev.iter():
            if br.tag.endswith("}br") and br.get(qn("w:type")) == "page":
                br.getparent().remove(br); found = True
        if found:
            print(f"removed manual page break before {target_text}")
            break
        el = prev; steps += 1

body = doc.element.body
final_sectPr = body.find(qn("w:sectPr"))

def make_sectPr():
    s = deepcopy(final_sectPr)
    # strip pgNumType/header/footer refs, will re-set
    for child in list(s):
        if child.tag.endswith("}pgNumType") or "headerReference" in child.tag or "footerReference" in child.tag:
            s.remove(child)
    # page size/margins
    pgSz = s.find(qn("w:pgSz"))
    if pgSz is None:
        pgSz = OxmlElement("w:pgSz"); s.insert(0, pgSz)
    pgSz.set(qn("w:w"), str(int(Cm(21.0).twips))); pgSz.set(qn("w:h"), str(int(Cm(29.7).twips)))
    pgMar = s.find(qn("w:pgMar"))
    if pgMar is None:
        pgMar = OxmlElement("w:pgMar"); s.append(pgMar)
    for attr, cm in [("top",2.54),("bottom",2.54),("left",3.17),("right",3.17),("header",1.5),("footer",1.5)]:
        pgMar.set(qn(f"w:{attr}"), str(int(Cm(cm).twips)))
    pgMar.set(qn("w:gutter"), "0")
    # type nextPage
    typ = s.find(qn("w:type"))
    if typ is None:
        typ = OxmlElement("w:type"); s.insert(0, typ)
    typ.set(qn("w:val"), "nextPage")
    return s

def attach_sectPr_before(target_text, sectPr):
    tp = find_para(target_text)
    if tp is None:
        print("NOT FOUND for sectPr", target_text); return
    # last paragraph before target that has visible text (or empty para): use immediate previous <w:p>
    el = tp._p
    prev_p = None
    cur = el.getprevious()
    while cur is not None:
        if cur.tag.endswith("}p"):
            prev_p = cur; break
        cur = cur.getprevious()
    if prev_p is None:
        print("no prev p for", target_text); return
    pPr = prev_p.find(qn("w:pPr"))
    if pPr is None:
        pPr = OxmlElement("w:pPr"); prev_p.insert(0, pPr)
    # remove existing sectPr
    for old in pPr.findall(qn("w:sectPr")):
        pPr.remove(old)
    pPr.append(sectPr)
    print(f"section break inserted before {target_text}")

# insert breaks (build sectPrs first; header refs added by python-docx access afterwards)
attach_sectPr_before("1 绪论", make_sectPr())
attach_sectPr_before("摘  要", make_sectPr())

doc.save(PATH)
print("sections after XML insert:", len(doc.sections))

# reload and configure headers/footers via high-level API
doc = Document(PATH)
print("sections:", len(doc.sections))
for i, s in enumerate(doc.sections):
    print(i, round(s.page_width.cm,1), round(s.page_height.cm,1), round(s.top_margin.cm,2), round(s.left_margin.cm,2))

def set_header(hdr, text):
    hdr.is_linked_to_previous = False
    # clear
    for p in list(hdr.paragraphs):
        p._element.getparent().remove(p._element)
    p = hdr.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text)
    r.font.name = "Times New Roman"; r.font.size = Pt(10.5)
    rPr = r._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:eastAsia"), "楷体")

def clear_header(hdr):
    hdr.is_linked_to_previous = False
    for p in list(hdr.paragraphs):
        p._element.getparent().remove(p._element)

def clear_footer(ftr):
    ftr.is_linked_to_previous = False
    for p in list(ftr.paragraphs):
        p._element.getparent().remove(p._element)

def set_page_footer(ftr):
    ftr.is_linked_to_previous = False
    for p in list(ftr.paragraphs):
        p._element.getparent().remove(p._element)
    p = ftr.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 1.5
    def add_run_el():
        r = p.add_run()
        r.font.name = "Times New Roman"; r.font.size = Pt(10.5)
        return r
    r1 = add_run_el()
    fc = OxmlElement("w:fldChar"); fc.set(qn("w:fldCharType"), "begin"); r1._r.append(fc)
    r2 = add_run_el()
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = " PAGE "; r2._r.append(it)
    r3 = add_run_el()
    fc3 = OxmlElement("w:fldChar"); fc3.set(qn("w:fldCharType"), "separate"); r3._r.append(fc3)
    r4 = add_run_el(); r4.text = "1"
    r5 = add_run_el()
    fc5 = OxmlElement("w:fldChar"); fc5.set(qn("w:fldCharType"), "end"); r5._r.append(fc5)

n = len(doc.sections)
assert n == 3, f"expected 3 sections got {n}"
# settings: even/odd headers + update fields on open
settings = doc.settings.element
for tag in ["w:evenAndOddHeaders", "w:updateFields"]:
    if settings.find(qn(tag)) is None:
        el = OxmlElement(tag); settings.append(el)
uf = settings.find(qn("w:updateFields")); uf.set(qn("w:val"), "true")

# S1 cover+declarations: nothing
clear_header(doc.sections[0].header); clear_header(doc.sections[0].even_page_header)
clear_footer(doc.sections[0].footer); clear_footer(doc.sections[0].even_page_footer)
# S2 abstract+toc: school header, no page numbers
set_header(doc.sections[1].header, SCHOOL)
set_header(doc.sections[1].even_page_header, SCHOOL)
clear_footer(doc.sections[1].footer); clear_footer(doc.sections[1].even_page_footer)
# S3 body: odd=school, even=title, PAGE restart 1
set_header(doc.sections[2].header, SCHOOL)
set_header(doc.sections[2].even_page_header, TITLE)
set_page_footer(doc.sections[2].footer)
set_page_footer(doc.sections[2].even_page_footer)

# pgNumType start=1 on last sectPr
last_sectPr = doc.element.body.find(qn("w:sectPr"))
pg = last_sectPr.find(qn("w:pgNumType"))
if pg is None:
    pg = OxmlElement("w:pgNumType"); last_sectPr.append(pg)
pg.set(qn("w:start"), "1"); pg.set(qn("w:fmt"), "decimal")

# ensure TOC field exists (fldSimple inserted by reformat script); check
has_toc = any("TOC" in p._p.xml for p in doc.paragraphs)
print("TOC field present:", has_toc)
if not has_toc:
    toc_p = find_para("目  录")
    if toc_p is not None:
        # insert new paragraph after toc heading
        new_p = OxmlElement("w:p")
        toc_p._p.addnext(new_p)
        from docx.text.paragraph import Paragraph
        np_ = Paragraph(new_p, doc)
        fld = OxmlElement("w:fldSimple"); fld.set(qn("w:instr"), ' TOC \\o "1-3" \\h \\z \\u ')
        r_el = OxmlElement("w:r")
        t_el = OxmlElement("w:t"); t_el.text = "（请在 Word 中更新域以生成目录）"
        r_el.append(t_el); fld.append(r_el)
        new_p.append(fld)
        print("TOC field inserted")

doc.save(PATH)
print("saved sections/headers/footers; sections =", len(doc.sections))
