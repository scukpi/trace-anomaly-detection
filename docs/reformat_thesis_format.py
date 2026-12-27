# -*- coding: utf-8 -*-
"""Reformat thesis_full.docx to Baoshan University undergraduate thesis spec.

References:
- 保山学院本科毕业论文撰写规范（spec1）
- 保山学院本科毕业论文（设计）模板（理工）（spec2: Heading styles/margins/cover/declarations）
- 范文《融合 OCR 与流程溯源的采购档案全生命周期管理》（spec3: sample layout）
Output: thesis_fmt.docx (section breaks / headers / TOC done afterwards in Word COM step)
"""
from __future__ import annotations
import re
from copy import deepcopy
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_TAB_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt

SRC = r"d:\Projects\trace-anomaly-detection\docs\thesis_full.docx"
DST = r"d:\Projects\trace-anomaly-detection\docs\thesis_fmt.docx"

doc = Document(SRC)

def set_run(run, east="宋体", west="Times New Roman", size=12, bold=None):
    run.font.name = west
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:eastAsia"), east)
    rFonts.set(qn("w:hAnsi"), west)
    rFonts.set(qn("w:cs"), west)

def clear_para(p):
    for r in list(p.runs):
        r._element.getparent().remove(r._element)

def set_text(p, text, east="宋体", west="Times New Roman", size=12, bold=False):
    clear_para(p)
    r = p.add_run(text)
    set_run(r, east=east, west=west, size=size, bold=bold)
    return r

def fmt_para(p, align=None, first_indent_cm=None, left_indent_cm=None, line=1.5,
             space_before=0, space_after=0):
    pf = p.paragraph_format
    if align is not None:
        pf.alignment = align
    pf.first_line_indent = Cm(first_indent_cm) if first_indent_cm is not None else None
    if left_indent_cm is not None:
        pf.left_indent = Cm(left_indent_cm)
    pf.line_spacing = line
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)

# ---- document base styles (so TOC / new paras inherit) ----
try:
    ns = doc.styles["Normal"]
    ns.font.name = "Times New Roman"
    ns.font.size = Pt(12)
    ns.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
    ns.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    ns.paragraph_format.line_spacing = 1.5
except Exception as e:
    print("Normal style:", e)
for name, size, indent in [("Heading 1", 16, None), ("Heading 2", 14, 0.18), ("Heading 3", 12, 0.35)]:
    try:
        st = doc.styles[name]
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.bold = False
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "黑体")
        st.paragraph_format.line_spacing = 1.5
        st.paragraph_format.space_before = Pt(0)
        st.paragraph_format.space_after = Pt(0)
        st.paragraph_format.first_line_indent = Cm(indent) if indent else None
    except Exception as e:
        print(name, e)
for tname in ["TOC 1", "TOC 2", "TOC 3", "目录 1", "目录 2", "目录 3"]:
    try:
        st = doc.styles[tname]
        st.font.name = "Times New Roman"
        st.font.size = Pt(12)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")
        st.paragraph_format.line_spacing = 1.5
    except Exception:
        pass

THESIS_TITLE = "基于调用链的微服务系统异常检测方法研究"
EN_TITLE = "Research on Anomaly Detection Methods for Microservice Systems Based on Call Chains"

paras = doc.paragraphs

# ---------- cover handling (before any page break) ----------
# 1) remove standalone "本科毕业论文（设计）" first line (sample cover starts with thesis title)
for p in paras[:6]:
    if p.text.strip() == "本科毕业论文（设计）":
        clear_para(p)
        break
# 2) Chinese title -> 小一号(24pt) 黑体居中; next empty para -> English title; info -> 三号仿宋(16pt); date
cover_done_title = False
for idx, p in enumerate(paras[:40]):
    t = p.text.strip()
    if t == THESIS_TITLE and not cover_done_title:
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent_cm=0, line=1.5)
        for r in p.runs:
            set_run(r, east="黑体", west="Times New Roman", size=24, bold=False)
        cover_done_title = True
        # next non-empty? next para is empty -> use it for English title
        if idx + 1 < len(paras) and not paras[idx + 1].text.strip():
            ep = paras[idx + 1]
            fmt_para(ep, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent_cm=0, line=1.5)
            r = ep.add_run(EN_TITLE)
            set_run(r, east="仿宋_GB2312", west="Times New Roman", size=16, bold=False)
        continue
    if any(t.startswith(k) for k in ("学　　院", "学 院", "专", "年　　级", "学生姓名", "学　　号", "导师及职称")) and "：" in t:
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent_cm=0, line=2.0)
        for r in p.runs:
            set_run(r, east="仿宋_GB2312", west="Times New Roman", size=16, bold=False)
        continue
    if t.startswith("二〇二六"):
        set_text(p, "2026年12月", east="仿宋_GB2312", west="Times New Roman", size=16)
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent_cm=0, line=2.0)
        continue

# ---------- locate special paragraphs ----------
def find_para(pred, start=0):
    for i in range(start, len(doc.paragraphs)):
        if pred(doc.paragraphs[i].text.strip()):
            return i, doc.paragraphs[i]
    return None, None

idx_abs, p_abs = find_para(lambda t: t.replace("　", " ").replace("  ", " ").strip() == "摘 要")
idx_toc, p_toc = find_para(lambda t: t.replace("　", " ").replace("  ", " ").strip() == "目 录")
print("abstract idx", idx_abs, "toc idx", idx_toc)

# ---------- insert declarations before abstract ----------
decl = [
    ("毕业论文（设计）原创性声明", "head"),
    ("本人所呈交的毕业论文（设计）是我在导师的指导下进行的研究工作及取得的研究成果。据我所知，除文中已经注明引用的内容外，本论文（设计）不包含其他个人已经发表或撰写过的研究成果。对本论文（设计）的研究做出重要贡献的个人和集体，均已在文中作了明确说明并表示谢意。", "body"),
    ("作者签名：　　　　　　　　　日期：　　　　　", "sign"),
    ("毕业论文（设计）授权使用说明", "head"),
    ("本论文（设计）作者完全了解保山学院有关保留、使用毕业论文（设计）的规定，学校有权保留论文（设计）并向相关部门送交论文（设计）的电子版和纸质版。有权将论文（设计）用于非赢利目的的少量复制并允许论文（设计）进入学校图书馆被查阅。学校可以公布论文（设计）的全部或部分内容。保密的论文（设计）在解密后适用本规定。", "body"),
    ("作者签名：　　　　　　　　　指导教师签名：", "sign"),
    ("日期：　　　　　　　　　　　日期：", "sign"),
]
if p_abs is not None:
    for text, kind in decl:
        np_ = p_abs.insert_paragraph_before("")
        if kind == "head":
            fmt_para(np_, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent_cm=0, line=1.5, space_before=6, space_after=6)
            r = np_.add_run(text); set_run(r, east="黑体", size=16)
        elif kind == "body":
            fmt_para(np_, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_indent_cm=0.85, line=1.5)
            r = np_.add_run(text); set_run(r, east="宋体", size=12)
        else:
            fmt_para(np_, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent_cm=0, line=1.5, space_before=12)
            r = np_.add_run(text); set_run(r, east="宋体", size=12)
    # blank + page break before abstract
    bp = p_abs.insert_paragraph_before("")
    bp.add_run().add_break(WD_BREAK.PAGE)

# ---------- replace manual TOC with TOC field ----------
_, p_toc2 = find_para(lambda t: t.replace("　", " ").replace("  ", " ").strip() == "目 录")
if p_toc2 is not None:
    # collect following paras until page-break para or chapter 1 heading
    to_remove = []
    anchor = None
    seen = False
    for p in doc.paragraphs:
        if p._p is p_toc2._p:
            seen = True
            continue
        if not seen:
            continue
        xml = p._p.xml
        is_break = ('w:br' in xml and 'w:type="page"' in xml)
        if is_break:
            anchor = p
            break
        to_remove.append(p)
    if anchor is None:
        anchor = p_abs
    # remove the placeholder note para if present among them (it is)
    toc_para = anchor.insert_paragraph_before("")
    # build fldSimple TOC
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), ' TOC \\o "1-3" \\h \\z \\u ')
    r_el = OxmlElement("w:r")
    t_el = OxmlElement("w:t")
    t_el.text = "（请在 Word 中更新域以生成目录）"
    r_el.append(t_el)
    fld.append(r_el)
    toc_para._p.append(fld)
    fmt_para(toc_para, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent_cm=0, line=1.5)
    for p in to_remove:
        p._element.getparent().remove(p._element)
    print(f"TOC: removed {len(to_remove)} manual lines, field inserted")

# ---------- main formatting pass ----------
section_ctx = "front"
cur_chapter = 1
formula_counters = {}
special_heads = {"参考文献", "致 谢", "致　谢"}

def is_ref_entry(t):
    return bool(re.match(r"^\[\d+\]", t))

for p in doc.paragraphs:
    t = p.text.strip()
    if not t:
        continue
    xml = p._p.xml
    if 'type="page"' in xml and len(t) < 3:
        continue
    norm = t.replace("　", " ").replace("  ", " ").strip()

    # special front/back headings: 三号黑体居中
    if norm == "摘 要":
        set_text(p, "摘  要", east="黑体", size=16)
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent_cm=0, line=1.5, space_before=6, space_after=6)
        section_ctx = "abs_cn"; continue
    if t == "Abstract":
        set_text(p, "ABSTRACT", east="Times New Roman", west="Times New Roman", size=16)
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent_cm=0, line=1.5, space_before=6, space_after=6)
        section_ctx = "abs_en"; continue
    if norm == "目 录":
        set_text(p, "目  录", east="黑体", size=16)
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent_cm=0, line=1.5, space_before=6, space_after=6)
        section_ctx = "toc"; continue
    if norm == "参考文献":
        set_text(p, "参考文献", east="黑体", size=16)
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent_cm=0, line=1.5, space_before=6, space_after=6)
        section_ctx = "refs"; continue
    if t.startswith("附录"):
        set_text(p, t, east="黑体", size=16)
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent_cm=0, line=1.5, space_before=6, space_after=6)
        section_ctx = "appendix"; continue
    if norm == "致 谢":
        set_text(p, "致  谢", east="黑体", size=16)
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent_cm=0, line=1.5, space_before=6, space_after=6)
        section_ctx = "thanks"; continue

    # declarations already formatted; skip by text
    if t.startswith("毕业论文（设计）原创性声明") or t.startswith("毕业论文（设计）授权使用说明"):
        continue
    if t.startswith("本人所呈交") or t.startswith("本论文（设计）作者完全了解"):
        continue

    # cover zone (before abstract heading in doc order handled by ctx=front + early paras)
    if section_ctx == "front":
        continue  # cover already done above; avoids reformatting cover info

    # TOC field para: leave
    if "请在 Word 中更新域" in t:
        continue

    # captions: 表x-y 题名
    m_cap = re.match(r"^表\s*(\d+-\d+|A-\d+)\s*(.+)$", t)
    if m_cap:
        cap = f"表{m_cap.group(1)} {m_cap.group(2).strip().rstrip('。')}"
        set_text(p, cap, east="宋体", size=10.5)
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.CENTER, first_indent_cm=0, line=1.5, space_before=6, space_after=3)
        continue

    # headings
    m_h3 = re.match(r"^(\d+)\.(\d+)\.(\d+)\s*(.+)$", t)
    m_h2 = re.match(r"^(\d+)\.(\d+)\s+(.+)$", t)
    m_h1 = re.match(r"^(\d+)\s+(.+)$", t)
    if m_h3:
        cur_chapter = int(m_h3.group(1))
        p.style = doc.styles["Heading 3"]
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent_cm=0.35, line=1.5)
        for r in p.runs: set_run(r, east="黑体", size=12)
        section_ctx = "body"; continue
    if m_h2 and not m_h3:
        cur_chapter = int(m_h2.group(1))
        p.style = doc.styles["Heading 2"]
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent_cm=0.18, line=1.5)
        for r in p.runs: set_run(r, east="黑体", size=14)
        section_ctx = "body"; continue
    if m_h1 and not m_h2 and not m_h3:
        cur_chapter = int(m_h1.group(1))
        p.style = doc.styles["Heading 1"]
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent_cm=0, line=1.5)
        for r in p.runs: set_run(r, east="黑体", size=16)
        section_ctx = "body"; continue

    # formulas (centered short paras with symbols, already size ~11)
    if len(t) < 80 and re.match(r"^(H⁽|α|L\s*=)", t):
        formula_counters[cur_chapter] = formula_counters.get(cur_chapter, 0) + 1
        num = f"（{cur_chapter}-{formula_counters[cur_chapter]}）"
        orig = t
        clear_para(p)
        pf = p.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.first_line_indent = None
        pf.line_spacing = 1.5
        pf.space_before = Pt(3); pf.space_after = Pt(3)
        pf.tab_stops.add_tab_stop(Cm(7.33), WD_TAB_ALIGNMENT.CENTER)
        pf.tab_stops.add_tab_stop(Cm(14.66), WD_TAB_ALIGNMENT.RIGHT)
        r1 = p.add_run("\t" + orig + "\t" + num)
        set_run(r1, east="宋体", west="Times New Roman", size=12)
        continue

    # references entries: 小四宋体, hanging indent
    if section_ctx == "refs" and is_ref_entry(t):
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent_cm=-0.85, left_indent_cm=0.85, line=1.5)
        for r in p.runs: set_run(r, east="宋体", size=12)
        continue

    # keywords lines
    if t.startswith("关键词"):
        rest = t[3:].lstrip("：: ")
        clear_para(p)
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent_cm=0, line=1.5, space_before=6)
        r = p.add_run("关键词"); set_run(r, east="宋体", size=12, bold=True)
        r = p.add_run("：" + rest.rstrip("。；;")); set_run(r, east="宋体", size=12)
        continue
    if t.startswith("Keywords"):
        rest = t[len("Keywords"):].lstrip(": ")
        clear_para(p)
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent_cm=0, line=1.5, space_before=6)
        r = p.add_run("Keywords"); set_run(r, east="宋体", west="Times New Roman", size=12, bold=True)
        r = p.add_run(": " + rest.rstrip(".")); set_run(r, east="宋体", west="Times New Roman", size=12)
        continue

    # body / abstract / appendix / thanks paragraphs
    if section_ctx == "abs_en":
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_indent_cm=0.85, line=1.5)
        for r in p.runs: set_run(r, east="Times New Roman", west="Times New Roman", size=12)
    elif section_ctx == "toc":
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.LEFT, first_indent_cm=0, line=1.5)
        for r in p.runs: set_run(r, east="宋体", size=12)
    else:
        fmt_para(p, align=WD_ALIGN_PARAGRAPH.JUSTIFY, first_indent_cm=0.85, line=1.5)
        for r in p.runs: set_run(r, east="宋体", size=12)

# ---- tables: 五号宋体, header bold ----
for tb in doc.tables:
    for ri, row in enumerate(tb.rows):
        for cell in row.cells:
            for p in cell.paragraphs:
                pf = p.paragraph_format
                pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
                pf.first_line_indent = None
                pf.line_spacing = 1.5
                pf.space_before = Pt(0); pf.space_after = Pt(0)
                for r in p.runs:
                    set_run(r, east="宋体", size=10.5, bold=(ri == 0))

# ---- page setup (Word COM will also set; set here as fallback) ----
for sec in doc.sections:
    sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.54); sec.bottom_margin = Cm(2.54)
    sec.left_margin = Cm(3.17); sec.right_margin = Cm(3.17)
    sec.header_distance = Cm(1.5); sec.footer_distance = Cm(1.5)

doc.save(DST)
print("saved", DST)
print("formula counters:", formula_counters)
