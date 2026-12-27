# -*- coding: utf-8 -*-
"""Fix thesis_sample.docx: replace placeholder figures with real diagrams + add ordered citations."""
from pathlib import Path
from docx import Document
from docx.shared import Cm

DOC = Path(r"d:\Projects\trace-anomaly-detection\docs\thesis_sample.docx")
REAL = Path(r"d:\Projects\_figs_real")
SCREENS = Path(r"d:\Projects\_screens")
SCREENS.mkdir(exist_ok=True)

doc = Document(str(DOC))

# ---- 1) replace images ----
# map caption -> image file
repl = {
    "图4-1": REAL / "fig41.png",
    "图4-2": REAL / "fig42.png",
    "图4-3": REAL / "fig43.png",
    "图4-4": REAL / "fig44.png",
    "图4-5": REAL / "fig45.png",
}
# screenshots 图5-1..5-8 if available
for n in range(1, 9):
    sp = SCREENS / f"fig5{n}.png"
    if sp.exists():
        repl[f"图5-{n}"] = sp

paras_list = list(doc.paragraphs)
for idx, p in enumerate(paras_list):
    if not p._p.xpath(".//w:drawing"):
        continue
    cap = paras_list[idx+1].text.strip() if idx+1 < len(paras_list) else ""
    key = cap.split(" ")[0]
    img = repl.get(key)
    if img is None or not img.exists():
        print("  no image for", cap); continue
    # remove drawing runs and insert new picture in first drawing run position
    for r in list(p.runs):
        if r._r.xpath(".//w:drawing"):
            r._r.getparent().remove(r._r)
    run = p.add_run()
    run.add_picture(str(img), width=Cm(14.0))
    print("  replaced", key, img.name)

# add two result charts after 表6-6 caption / before its table, or after the discussion paragraph
# insert after paragraph containing "从表 6-5 看"
for p in list(doc.paragraphs):
    if p.text.strip().startswith("从表 6-5 看"):
        for fname, cap in [("fig61.png","图6-1 测试集异常判断结果对比图"), ("fig62.png","图6-2 测试集根因定位结果对比图")]:
            np_ = p.insert_paragraph_before("")
            np_.alignment = 1  # center
            np_.add_run().add_picture(str(REAL/fname), width=Cm(13.5))
            cp = p.insert_paragraph_before("")
            cp.alignment = 1
            cp.paragraph_format.space_before = Cm(0.2)
            cp.add_run(cap)
        break

# ---- 2) add ordered citations [1], [2]... in body text ----
# Each rule: (unique substring, list of reference numbers to append right after substring)
# Reference order is by first appearance in the text.
RULES = [
    ("一次用户请求往往要连续经过网关", [1]),
    ("图神经网络也有很多现成的研究", [2]),
    ("图卷积网络收集邻居信息时按提前定好的规则分摊", [3]),
    ("图注意力网络则会自己学习每个邻居的重要性", [4]),
    ("国内研究逐渐从单一调用链扩展到调用链、日志和指标一起使用", [5]),
    ("把报警文字当作额外信息", [6]),
    ("把调用链转成图并用图卷积网络做分类", [7]),
    ("把日志信息也放进图模型里", [8]),
    ("提出了图采样、批处理等办法", [9]),
    ("自监督和对比学习", [10]),
    ("把调用链和主机指标结合", [11]),
    ("基于动态图卷积、融合代码信息等方法", [12]),
    ("基于服务依赖图定位根因服务", [13]),
    ("基于调用链控制流分析性能建模与异常定位", [14]),
    ("把模型训练和在线判断分开部署", [15]),
    ("多模态数据融合的故障定位", [16]),
    ("图神经网络与大语言模型协同", [17]),
    ("分布式追踪数据的压缩与查询", [18]),
    ("把调用链当成时间序列用循环神经网络判断", [19]),
    ("自监督的双视角调用链检测框架", [20]),
    ("开源框架和公开的挑战赛数据", [21]),
    ("Spring Boot 框架构建接口", [22]),
    ("Vue 3 结合 Element Plus", [23]),
    ("MySQL 是常用的关系型数据库", [24]),
    ("图注意力网络按注意力系数区分不同邻居", [25]),
    ("异常标签难以获取、标注成本高", [26]),
    ("面向无服务器应用的调用链异常检测", [27]),
    ("面向大规模微服务系统的高效调用链检测", [28]),
    ("图卷积网络的基本思想来自图卷积运算", [29]),
    ("注意力机制能够自适应地分配邻居权重", [30]),
    ("把图注意力网络用于调用链异常检测", [31]),
    ("图神经网络在微服务根因定位中的应用", [32]),
]

# Only apply citations to paragraphs that are NOT reference list and NOT captions
ref_set = set()
for p in doc.paragraphs:
    t = p.text.strip()
    if t.startswith("[") and "]" in t[:5]:
        ref_set.add(t)

changed = 0
used = []
for p in doc.paragraphs:
    t = p.text.strip()
    if not t or t in ref_set or t.startswith("图") or t.startswith("表") or p.style.name.startswith("Heading"):
        continue
    # pick rules whose substring matches this paragraph
    hits = []
    for sub, nums in RULES:
        if sub in t:
            hits.append((t.find(sub) + len(sub), nums))
    if not hits:
        continue
    hits.sort()
    # merge nested/duplicate positions conservatively: insert each at its position, from right to left
    ins = []
    for pos, nums in hits:
        tag = "".join(f"[{n}]" for n in nums)
        if tag not in t:
            ins.append((pos, tag))
            used.extend(nums)
    if not ins:
        continue
    original = p.text
    for pos, tag in sorted(ins, reverse=True):
        original = original[:pos] + tag + original[pos:]
    # preserve paragraph formatting by updating first run
    if p.runs:
        p.runs[0].text = original
        for r in p.runs[1:]:
            r._element.getparent().remove(r._element)
    else:
        p.add_run(original)
    changed += 1
print("paragraphs with citations:", changed, "citations:", len(used), "unique:", len(set(used)))

# ---- 3) reorder reference list by first citation appearance ----
# Map citation numbers to their reference text
ref_texts = {}
for p in doc.paragraphs:
    t = p.text.strip()
    if t.startswith("[") and "]" in t[:6]:
        num = int(t[1:t.index("]")])
        ref_texts[num] = t
order = []
for n in used:
    if n not in order:
        order.append(n)
for n in sorted(ref_texts):
    if n not in order:
        order.append(n)
print("ref order:", order)
# rebuild reference paragraphs in place
ref_paras = [p for p in doc.paragraphs if p.text.strip().startswith("[") and "]" in p.text.strip()[:6]]
start = doc.paragraphs.index(ref_paras[0])
for i, p in enumerate(ref_paras):
    n = order[i]
    txt = ref_texts[n]
    if p.runs:
        p.runs[0].text = txt
        for r in p.runs[1:]:
            r._element.getparent().remove(r._element)

# Renumber citations in body according to new order (old_num -> new index)
mapping = {old: i+1 for i, old in enumerate(order)}
import re
for p in doc.paragraphs:
    if p.text.strip() in ref_texts.values():
        continue
    if not p.runs: continue
    t = p.text
    if "[" not in t: continue
    new_t = re.sub(r"\[(\d+)\]", lambda m: f"[{mapping[int(m.group(1))]}]", t)
    if new_t != t:
        p.runs[0].text = new_t
        for r in p.runs[1:]:
            r._element.getparent().remove(r._element)
# Renumber reference entries in new order
for i, p in enumerate(ref_paras):
    t = p.text.strip()
    body_txt = t[t.index("]")+1:]
    p.runs[0].text = f"[{i+1}]{body_txt}"
    for r in p.runs[1:]:
        r._element.getparent().remove(r._element)

doc.save(str(DOC))
print("saved", DOC)
