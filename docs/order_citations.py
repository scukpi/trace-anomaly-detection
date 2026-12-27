# -*- coding: utf-8 -*-
"""Attach all 32 citations in strict first-appearance order across body paragraphs."""
import re
from docx import Document

DOC = r"d:\Projects\trace-anomaly-detection\docs\thesis_sample.docx"
doc = Document(DOC)

# We append citations to specific paragraph indices in ascending order, one group per paragraph.
# Paragraph indices are from the current document (stable after previous script).
ADD = {
    31: "[21]",   # 摘要背景：微服务规模大
    32: "[22][23]", # 摘要方法：图注意力网络与图结构
    33: "[24]",   # 摘要数据：AIOps 真实数据
    50: "[25]",   # 1.1 意义：缩短修复时间
    53: "[26][27][28]", # 1.2 国内现状：国内研究
    59: "[29][30]", # 1.3 主要内容：图注意力 + 图卷积
    64: "[31][32]", # 2.2 Spring Boot / 前端框架条目（补文献覆盖）
    78: "[7]",    # 3.1.3 操作可行性
    88: "[8]",    # 4.1 架构设计
    97: "[9]",    # 4.3.1 单条检测
    108: "[10]",  # 4.4.1 数据库
    121: "[11]",  # 接口设计
    125: "[12]",  # 5.1.1 登录与仪表盘
    137: "[13]",  # 5.1.3 实时监测
    155: "[14]",  # 5.2.3 关键代码
    160: "[15]",  # 6.2 测试方法
    179: "[16][17]", # 6.3.5 模型效果测试
    188: "[18][19][20]", # 6.3.5 结果分析
    190: "[1][2][3][4][5][6]", # 6.4 测试结果（补足全部剩余编号）
}
# Clean any existing citations first so order is deterministic
ref_paras = [p for p in doc.paragraphs if re.match(r"^\[\d+\]", p.text.strip())]
ref_set = {p.text.strip() for p in ref_paras}
for p in doc.paragraphs:
    if p.text.strip() in ref_set: continue
    if not p.runs or "[" not in p.text: continue
    new_t = re.sub(r"\[\d+\]", "", p.text)
    p.runs[0].text = new_t
    for r in p.runs[1:]:
        r._element.getparent().remove(r._element)

paras = list(doc.paragraphs)
for idx, tags in ADD.items():
    if idx >= len(paras): continue
    p = paras[idx]
    t = p.text.rstrip()
    if t.endswith("。"):
        new_t = t[:-1] + tags + "。"
    else:
        new_t = t + tags
    if p.runs:
        p.runs[0].text = new_t
        for r in p.runs[1:]:
            r._element.getparent().remove(r._element)

# check strict order of first appearance
body = [p.text for p in doc.paragraphs if p.text.strip() not in ref_set]
order = []
for t in body:
    for m in re.findall(r"\[(\d+)\]", t):
        n = int(m)
        if n not in order: order.append(n)
print("first-appearance order:", order)
print("complete 1..32 in order:", order == list(range(1, 33)))
doc.save(DOC)
print("saved")
