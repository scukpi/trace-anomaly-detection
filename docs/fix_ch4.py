# -*- coding: utf-8 -*-
"""Fix ch4 paragraph 187 body style and match exact sample body counts/zh."""
import re
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

DOC = r"d:\Projects\trace-anomaly-detection\docs\thesis_mirror.docx"
doc = Document(DOC)
TZ = {"1  前言":4328,"2  相关技术":2005,"3  需求分析":2231,"4  系统设计":2507,"5  系统实现":5828,"6  系统测试":1215,"7  结论":696}
TB = {"1  前言":23,"2  相关技术":5,"3  需求分析":10,"4  系统设计":24,"5  系统实现":30,"6  系统测试":8,"7  结论":3}
def zh(s): return sum(1 for c in s if "\u4e00" <= c <= "\u9fff")
def is_body(p):
    t=p.text.strip(); n=zh(t)
    return p.style.name=="Normal" and n>40 and not t.startswith(("图","表")) and not re.match(r"^\[\d+\]", t)
def setp(p,t):
    p.runs[0].text=t
    for r in p.runs[1:]: r._element.getparent().remove(r._element)
def sty(p):
    p.paragraph_format.first_line_indent=Pt(24)
    p.paragraph_format.line_spacing=1.5
    p.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    for r in p.runs:
        r.font.size=Pt(12)
        r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"),"宋体")
def rng(ch):
    ps=list(doc.paragraphs)
    s=next(i for i,p in enumerate(ps) if p.style.name=="Heading 1" and p.text.strip()==ch)
    e=next((i for i in range(s+1,len(ps)) if ps[i].style.name=="Heading 1"),len(ps))
    return s,e
def bodies(ch):
    s,e=rng(ch); return [p for p in list(doc.paragraphs)[s:e] if is_body(p)]
def czh(ch):
    s,e=rng(ch); return sum(zh(p.text) for p in list(doc.paragraphs)[s:e])
def split(p):
    parts=[x for x in re.split(r"(?<=。)",p.text.strip()) if x]
    if len(parts)<2: return False
    tot=len(p.text.strip()); target=tot*0.5; acc=0; best=1e9; k=0
    for i,part in enumerate(parts[:-1]):
        acc+=len(part)
        if abs(acc-target)<best: best=abs(acc-target); k=i
    a="".join(parts[:k+1]); b="".join(parts[k+1:])
    if zh(a)<40 or zh(b)<40: return False
    np_=p.insert_paragraph_before(b); sty(np_); setp(p,a); return True

# convert mis-styled '表间关系上' caption-style paragraph back to body style
s,e=rng("4  系统设计")
for p in list(doc.paragraphs)[s:e]:
    if p.text.strip().startswith("表间关系上") and p.paragraph_format.alignment == 1:
        sty(p)

# chapter 4 only: need +10 body paragraphs while zh stays ~2507
ch="4  系统设计"
# split long paragraphs aggressively
for _ in range(30):
    bs=bodies(ch)
    if len(bs)>=TB[ch]: break
    cand=max(bs,key=lambda p:len(p.text),default=None)
    if cand is None or len(cand.text)<120 or not split(cand): break
# report
cur="front"; st={}
for p in list(doc.paragraphs):
    t=p.text.strip()
    if p.style.name=="Heading 1": cur=t
    st.setdefault(cur,{"zh":0,"body":0})
    n=zh(t); st[cur]["zh"]+=n
    if is_body(p): st[cur]["body"]+=1
for k,v in st.items(): print(k,v,"target",TZ.get(k),TB.get(k))
print("TOTAL zh:",sum(v["zh"] for v in st.values()),"target 18775")
print("TOTAL body:",sum(v["body"] for v in st.values()),"target 115")
doc.save(DOC)
