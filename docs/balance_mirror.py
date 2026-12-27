# -*- coding: utf-8 -*-
"""Balance paragraph counts and chapter Chinese-char counts to the sample thesis."""
import re
from docx import Document
from docx.shared import Pt
from docx.oxml.ns import qn

DOC = r"d:\Projects\trace-anomaly-detection\docs\thesis_mirror.docx"
doc = Document(DOC)

# Sample body paragraph counts per chapter
TARGET_BODY = {"1  前言":23,"2  相关技术":5,"3  需求分析":10,"4  系统设计":24,"5  系统实现":30,"6  系统测试":8,"7  结论":3}
TARGET_ZH   = {"1  前言":4328,"2  相关技术":2005,"3  需求分析":2231,"4  系统设计":2507,"5  系统实现":5828,"6  系统测试":1215,"7  结论":696}

def zh(s): return sum(1 for c in s if "\u4e00" <= c <= "\u9fff")

def is_body(p):
    t = p.text.strip()
    return p.style.name == "Normal" and zh(t) > 40 and not t.startswith(("图", "表")) and not re.match(r"^\[\d+\]", t)

def style_body(p):
    p.paragraph_format.first_line_indent = Pt(24)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.alignment = 3
    for r in p.runs:
        r.font.size = Pt(12)
        rf = r._element.get_or_add_rPr().get_or_add_rFonts()
        rf.set(qn("w:eastAsia"), "宋体")

def split_para(p, cut_ratio=0.5):
    """Split a body paragraph at a sentence boundary near cut_ratio."""
    t = p.text.strip()
    parts = re.split(r"(?<=。)", t)
    parts = [x for x in parts if x]
    if len(parts) < 2: return None
    target = len(t) * cut_ratio
    best, acc = 0, 0
    for i, part in enumerate(parts[:-1]):
        acc += len(part)
        if abs(acc - target) < abs(best - target):
            best = acc; idx = i
    a = "".join(parts[:idx+1]); b = "".join(parts[idx+1:])
    if zh(a) < 40 or zh(b) < 40: return None
    new_p = p.insert_paragraph_before(b)
    style_body(new_p)
    p.runs[0].text = a
    for r in p.runs[1:]: r._element.getparent().remove(r._element)
    return new_p

def remove_para(p):
    p._element.getparent().remove(p._element)

# 1) Split long paragraphs where body count is below target
paras = list(doc.paragraphs)
for ch, target in TARGET_BODY.items():
    si = next(i for i,p in enumerate(paras) if p.style.name=="Heading 1" and p.text.strip()==ch)
    ei = next((i for i in range(si+1,len(paras)) if paras[i].style.name=="Heading 1"), len(paras))
    for _ in range(20):
        in_ch = [p for p in paras[si:ei] if is_body(p)]
        if len(in_ch) >= target: break
        # choose longest paragraph
        cand = max(in_ch, key=lambda p: len(p.text))
        if len(cand.text) < 200: break
        if split_para(cand) is None: break
        paras = list(doc.paragraphs)
        si = next(i for i,p in enumerate(paras) if p.style.name=="Heading 1" and p.text.strip()==ch)
        ei = next((i for i in range(si+1,len(paras)) if paras[i].style.name=="Heading 1"), len(paras))

# 2) Merge or shorten chapters exceeding target zh
paras = list(doc.paragraphs)
for ch, target in TARGET_ZH.items():
    si = next(i for i,p in enumerate(paras) if p.style.name=="Heading 1" and p.text.strip()==ch)
    ei = next((i for i in range(si+1,len(paras)) if paras[i].style.name=="Heading 1"), len(paras))
    bodies = [p for p in paras[si:ei] if is_body(p)]
    cur = sum(zh(p.text) for p in bodies)
    # first: remove whole extra paragraphs added by expand_mirror (they are at end of chapter or before anchors)
    # Prefer removing paragraphs that are NOT captions and keep target body count
    minb = TARGET_BODY[ch]
    while cur > target and len(bodies) > minb:
        # remove smallest paragraph that won't drop below target too much
        cand = min(bodies, key=lambda p: zh(p.text))
        rem = zh(cand.text)
        if cur - rem < target - 120:
            # instead trim this paragraph
            s = cand.text.rstrip()
            while cur > target and len(s) > 60:
                s = re.sub(r"[，；。].{0,60}$", "。", s)
                cur = sum(zh(p.text) for p in bodies) - zh(cand.text) + zh(s)
            cand.runs[0].text = s
            for r in cand.runs[1:]: r._element.getparent().remove(r._element)
            break
        remove_para(cand)
        cur -= rem
        bodies.remove(cand)
    # if still over target, trim last few body paragraphs sentence by sentence
    while cur > target + 30:
        cand = max(bodies, key=lambda p: zh(p.text))
        old = zh(cand.text)
        s = cand.text.rstrip()
        # drop last sentence
        parts = [x for x in re.split(r"(?<=。)", s) if x]
        if len(parts) < 3: break
        s = "".join(parts[:-1])
        cand.runs[0].text = s
        for r in cand.runs[1:]: r._element.getparent().remove(r._element)
        cur -= (old - zh(s))
    paras = list(doc.paragraphs)

# 3) Report
cur = "front"; st = {}
for p in doc.paragraphs:
    t = p.text.strip()
    if p.style.name == "Heading 1": cur = t
    st.setdefault(cur, {"zh":0,"body":0})
    n = zh(t); st[cur]["zh"] += n
    if is_body(p): st[cur]["body"] += 1
for k,v in st.items():
    print(k, v, "target zh", TARGET_ZH.get(k,""), "body", TARGET_BODY.get(k,""))
print("TOTAL zh:", sum(v["zh"] for v in st.values()), "target 18775")
print("total body:", sum(v["body"] for v in st.values()), "target 115")
doc.save(DOC)
