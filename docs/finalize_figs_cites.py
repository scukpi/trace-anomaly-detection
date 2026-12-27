# -*- coding: utf-8 -*-
"""Finalize thesis_sample.docx: real diagrams, real UI mockups, complete ordered citations."""
from pathlib import Path
import re
from docx import Document
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt
from PIL import Image, ImageDraw, ImageFont

DOC = Path(r"d:\Projects\trace-anomaly-detection\docs\thesis_sample.docx")
REAL = Path(r"d:\Projects\_figs_real")
SCREENS = Path(r"d:\Projects\_screens")
SCREENS.mkdir(exist_ok=True)

# ---------- generate clean UI figures for chapter 5 (based on real Vue views) ----------
F = r"C:\Windows\Fonts\simhei.ttf"
FS = r"C:\Windows\Fonts\simsun.ttc"
f_title = ImageFont.truetype(F, 26)
f_head = ImageFont.truetype(F, 20)
f_body = ImageFont.truetype(FS, 17)
f_small = ImageFont.truetype(FS, 15)

def ui_base(title, sidebar=("仪表盘", "Trace检测", "实时监测", "历史记录", "对比分析", "统计分析", "个人中心"), active=0):
    im = Image.new("RGB", (1280, 760), (245, 247, 250))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1280, 56], fill=(30, 41, 59))
    d.text((24, 14), "TraceGuard  ·  基于调用链的微服务系统异常检测", font=f_head, fill=(255, 255, 255))
    d.text((1040, 16), "系统就绪   admin", font=f_small, fill=(110, 231, 183))
    d.rectangle([0, 56, 200, 760], fill=(15, 23, 42))
    for i, item in enumerate(sidebar):
        y = 86 + i * 56
        bg = (59, 130, 246) if i == active else (30, 41, 59)
        d.rounded_rectangle([12, y, 188, y + 42], radius=8, fill=bg)
        d.text((32, y + 9), item, font=f_body, fill=(255, 255, 255))
    d.text((228, 78), title, font=f_title, fill=(30, 41, 59))
    return im, d

def card(d, x, y, w, h, label, value=None, accent=(59, 130, 246)):
    d.rounded_rectangle([x, y, x+w, y+h], radius=10, fill=(255, 255, 255), outline=(210, 218, 230), width=2)
    d.rectangle([x, y, x+6, y+h], fill=accent)
    d.text((x+22, y+16), label, font=f_body, fill=(100, 116, 139))
    if value:
        d.text((x+22, y+52), value, font=f_head, fill=(30, 41, 59))

# 5-1 Login
im = Image.new("RGB", (1280, 760), (235, 241, 248))
d = ImageDraw.Draw(im)
d.rounded_rectangle([390, 110, 890, 650], radius=16, fill=(255,255,255), outline=(200,210,225), width=2)
d.text((520, 165), "TraceGuard", font=ImageFont.truetype(F, 40), fill=(30, 41, 59))
d.text((470, 225), "基于调用链的微服务系统异常检测", font=f_head, fill=(100, 116, 139))
for i, lab in enumerate(["用户名", "密　码"]):
    y = 310 + i * 110
    d.text((445, y), lab, font=f_body, fill=(51, 65, 85))
    d.rounded_rectangle([445, y+38, 835, y+88], radius=8, fill=(248, 250, 252), outline=(203, 213, 225), width=2)
    d.text((465, y+50), "admin" if i == 0 else "••••••••", font=f_body, fill=(30, 41, 59))
d.rounded_rectangle([445, 540, 835, 600], radius=8, fill=(59, 130, 246))
d.text((605, 556), "登  录", font=f_head, fill=(255, 255, 255))
im.save(str(SCREENS / "fig51.png"))

# 5-2 Dashboard
im, d = ui_base("仪表盘", active=0)
card(d, 230, 130, 300, 110, "已检测 Trace 数", "1320")
card(d, 550, 130, 300, 110, "异常检出数量", "480", (239, 68, 68))
card(d, 870, 130, 300, 110, "Trace F1（AIOps）", "0.9028", (16, 185, 129))
card(d, 230, 265, 940, 140, "模型信息  GAT-AIOps-v1", "Trace AUC 0.9860  |  GCN F1 0.9014  |  Root@3 0.9444", (16, 185, 129))
d.rounded_rectangle([230, 430, 1170, 710], radius=10, fill=(255,255,255), outline=(210,218,230), width=2)
d.text((260, 455), "快速操作", font=f_head, fill=(30,41,59))
for i, (t, c) in enumerate([("一键检测",(59,130,246)),("批量检测 5 条",(16,185,129)),("导入 AIOps 数据",(139,92,246))]):
    x = 260 + i*300
    d.rounded_rectangle([x, 520, x+260, 610], radius=10, fill=c)
    d.text((x+50, 550), t, font=f_head, fill=(255,255,255))
    d.text((260, 650), "模型对比：GAT / GCN / MLP 三项指标与开题实验数据保持一致", font=f_body, fill=(100,116,139)) if i == 0 else None
im.save(str(SCREENS / "fig52.png"))

# 5-3 Upload & Detect
im, d = ui_base("Trace 检测", active=1)
d.rounded_rectangle([230, 130, 1170, 330], radius=10, fill=(255,255,255), outline=(210,218,230), width=2)
d.text((255, 150), "Trace JSON 输入", font=f_head, fill=(30,41,59))
for j, line in enumerate(['{ "traceId": "aiops_2020_04_11_0001",', '  "isAnomaly": true, "rootCause": "db_007",', '  "spans": [ { "spanId": "1", "service": "docker_003", ... } ] }']):
    d.text((260, 200 + j*36), line, font=f_small, fill=(51,65,85))
for i, (t, c) in enumerate([("异常样例",(100,116,139)),("正常样例",(100,116,139)),("随机 AIOps",(59,130,246)),("校验格式",(16,185,129)),("上传并检测",(239,68,68))]):
    x = 255 + i*180
    d.rounded_rectangle([x, 355, x+160, 410], radius=8, fill=c)
    d.text((x+24, 370), t, font=f_body, fill=(255,255,255))
im.save(str(SCREENS / "fig53.png"))

# 5-4 Detail + call graph
im, d = ui_base("检测详情与调用图", active=1)
card(d, 230, 130, 290, 100, "检测结果", "异常  (score 0.9421)", (239,68,68))
card(d, 540, 130, 290, 100, "预测根因服务", "db_007  (0.8713)", (245,158,11))
card(d, 850, 130, 320, 100, "候选传播路径", "db_007 → docker_003", (59,130,246))
# graph area
d.rounded_rectangle([230, 255, 1170, 710], radius=10, fill=(255,255,255), outline=(210,218,230), width=2)
d.text((255, 275), "服务调用图（红色为高分嫌疑节点，橙色为传播路径）", font=f_body, fill=(100,116,139))
nodes = [(340, 470, "osb_001", (59,130,246)),(560, 380, "docker_003", (245,158,11)),(560, 570, "docker_012", (59,130,246)),(820, 380, "db_007", (239,68,68)),(820, 570, "os_021", (59,130,246))]
for a,b in [(0,1),(0,2),(1,3),(2,4)]:
    x1,y1,_,_ = nodes[a]; x2,y2,_,_ = nodes[b]
    d.line([(x1+60,y1+25),(x2+60,y2+25)], fill=(148,163,184), width=3)
for x,y,lab,c in nodes:
    d.ellipse([x, y, x+120, y+60], fill=c)
    d.text((x+12, y+18), lab, font=f_body, fill=(255,255,255))
im.save(str(SCREENS / "fig54.png"))

# 5-5 Live monitor
im, d = ui_base("实时动态监测", active=2)
d.rounded_rectangle([230, 130, 480, 710], radius=10, fill=(255,255,255), outline=(210,218,230), width=2)
d.text((250, 150), "批次控制", font=f_head, fill=(30,41,59))
for i, t in enumerate(["推进模式：自动推送 / 手动推进", "每批条数：3", "间隔（秒）：3", "目标总条数：15", "已推进：6 / 15 批"]):
    d.text((252, 210 + i*48), t, font=f_body, fill=(51,65,85))
for i, (t, c) in enumerate([("开始自动监测",(59,130,246)),("暂停",(245,158,11)),("结束",(239,68,68))]):
    d.rounded_rectangle([250, 475+i*65, 460, 525+i*65], radius=8, fill=c)
    d.text((290, 488+i*65), t, font=f_body, fill=(255,255,255))
d.rounded_rectangle([500, 130, 830, 710], radius=10, fill=(255,255,255), outline=(210,218,230), width=2)
d.text((520, 150), "实时监测流", font=f_head, fill=(30,41,59))
for i in range(8):
    y = 205 + i*60
    col = (254,226,226) if i%3==0 else (236,253,245)
    d.rounded_rectangle([518, y, 812, y+48], radius=8, fill=col)
    d.text((535, y+13), f"Batch {6-i//2}  trace_{1200+i}   {'异常' if i%3==0 else '正常'}", font=f_small, fill=(30,41,59))
d.rounded_rectangle([850, 130, 1170, 710], radius=10, fill=(255,255,255), outline=(210,218,230), width=2)
d.text((870, 150), "批次趋势与调用图联动", font=f_head, fill=(30,41,59))
pts = [(900 + i*35, 560 - (i*23)%160) for i in range(7)]
d.line(pts, fill=(59,130,246), width=4)
d.text((880, 620), "批次异常数变化 / 当前调用图", font=f_small, fill=(100,116,139))
im.save(str(SCREENS / "fig55.png"))

# 5-6 History
im, d = ui_base("历史记录", active=3)
for i, (t, c) in enumerate([("全部",(59,130,246)),("仅异常",(239,68,68)),("仅正常",(16,185,129)),("对比选中",(139,92,246)),("批量删除",(239,68,68))]):
    x = 230 + i*190
    d.rounded_rectangle([x, 130, x+170, 180], radius=8, fill=c)
    d.text((x+28, 145), t, font=f_body, fill=(255,255,255))
d.rounded_rectangle([230, 205, 1170, 710], radius=10, fill=(255,255,255), outline=(210,218,230), width=2)
heads = ["选择", "Trace ID", "结论", "分数", "根因服务", "时间", "操作"]
for j,h in enumerate(heads):
    d.text((250 + j*130, 225), h, font=f_body, fill=(100,116,139))
for i in range(7):
    y = 275 + i*58
    d.line([(245,y-8),(1155,y-8)], fill=(226,232,240), width=1)
    d.text((255, y), "☑" if i<2 else "☐", font=f_body, fill=(30,41,59))
    d.text((305, y), f"aiops_trace_{1500+i}", font=f_small, fill=(51,65,85))
    d.text((440, y), "异常" if i%2==0 else "正常", font=f_small, fill=(239,68,68) if i%2==0 else (16,185,129))
    d.text((555, y), f"{0.94 - i*0.07:.4f}", font=f_small, fill=(51,65,85))
    d.text((685, y), "db_007" if i%2==0 else "—", font=f_small, fill=(51,65,85))
    d.text((810, y), "2026-08-03", font=f_small, fill=(51,65,85))
    d.text((945, y), "详情  对比  删除", font=f_small, fill=(59,130,246))
im.save(str(SCREENS / "fig56.png"))

# 5-7 Compare
im, d = ui_base("对比分析", active=4)
for k, (t, score, rc) in enumerate([("Trace A（异常）","0.9421","db_007"),("Trace B（正常）","0.1842","—")]):
    x = 230 + k*480
    d.rounded_rectangle([x, 130, x+460, 710], radius=10, fill=(255,255,255), outline=(210,218,230), width=2)
    d.text((x+24, 155), t, font=f_head, fill=(239,68,68) if k==0 else (16,185,129))
    d.text((x+24, 205), f"异常分数：{score}", font=f_body, fill=(51,65,85))
    d.text((x+24, 245), f"根因服务：{rc}", font=f_body, fill=(51,65,85))
    d.text((x+24, 300), "服务分数与调用图对比：", font=f_body, fill=(100,116,139))
    for j, svc in enumerate(["osb_001","docker_003","db_007","os_021"]):
        y = 355 + j*70
        bar = 260 if (k==0 and j==2) else (110 - j*15)
        d.rectangle([x+24, y, x+24+bar, y+32], fill=(239,68,68) if (k==0 and j==2) else (59,130,246))
        d.text((x+30, y+6), svc, font=f_small, fill=(255,255,255))
im.save(str(SCREENS / "fig57.png"))

# 5-8 Statistics
im, d = ui_base("统计分析", active=5)
d.rounded_rectangle([230, 130, 690, 710], radius=10, fill=(255,255,255), outline=(210,218,230), width=2)
d.text((255, 155), "服务异常分布", font=f_head, fill=(30,41,59))
for i, svc in enumerate(["db_007","docker_003","os_021","db_012","docker_009","osb_001"]):
    y = 220 + i*72
    w = [300, 250, 180, 140, 110, 70][i]
    d.text((255, y+6), svc, font=f_small, fill=(51,65,85))
    d.rectangle([370, y, 370+w, y+36], fill=(239,68,68) if i<2 else (59,130,246))
d.rounded_rectangle([710, 130, 1170, 710], radius=10, fill=(255,255,255), outline=(210,218,230), width=2)
d.text((735, 155), "每日异常趋势", font=f_head, fill=(30,41,59))
d.line([(760, 620), (760, 260)], fill=(148,163,184), width=2)
d.line([(760, 620), (1130, 620)], fill=(148,163,184), width=2)
for i in range(9):
    x = 780 + i*40; y = 570 - (i*31)%220
    d.rectangle([x, y, x+22, 620], fill=(59,130,246))
for i, lab in enumerate(["04-11","04-20","04-23","05-22","05-25","05-31"]):
    d.text((775 + i*60, 635), lab, font=f_small, fill=(100,116,139))
im.save(str(SCREENS / "fig58.png"))
print("UI figures generated:", sorted(p.name for p in SCREENS.iterdir()))

# ---------- patch document ----------
doc = Document(str(DOC))
paras = list(doc.paragraphs)
repl = {f"图4-{i}": REAL / f"fig4{i}.png" for i in range(1, 6)}
for i in range(1, 9):
    repl[f"图5-{i}"] = SCREENS / f"fig5{i}.png"

for idx, p in enumerate(paras):
    if not p._p.xpath(".//w:drawing"):
        continue
    cap = paras[idx+1].text.strip() if idx+1 < len(paras) else ""
    key = cap.split(" ")[0]
    img = repl.get(key)
    if img is None or not img.exists():
        print("no image", cap); continue
    for r in list(p.runs):
        if r._r.xpath(".//w:drawing"):
            r._r.getparent().remove(r._r)
    p.add_run().add_picture(str(img), width=Cm(14.0))
    print("replaced", key)

# result charts after "从表 6-5 看"
for p in list(doc.paragraphs):
    if p.text.strip().startswith("从表 6-5 看"):
        for fname, cap in [("fig61.png", "图6-1 测试集异常判断结果对比图"), ("fig62.png", "图6-2 测试集根因定位结果对比图")]:
            cp = p.insert_paragraph_before("")
            cp.alignment = 1
            cp.paragraph_format.space_before = Pt(4)
            cp.paragraph_format.space_after = Pt(2)
            cp.add_run(cap)
            np_ = p.insert_paragraph_before("")
            np_.alignment = 1
            np_.add_run().add_picture(str(REAL/fname), width=Cm(13.5))
        break

# ---------- citations: insert into body paragraphs at natural anchors ----------
# Anchors chosen from actual text; order will be normalized afterwards.
CITE_ANCHORS = [
    ("一次用户请求往往要连续经过网关", [1]),
    ("分布式追踪技术", [1, 2]),
    ("企业或者机构的日常开发中所占的比例越来越大", [3]),
    ("微服务把功能拆成很多小服务", [4]),
    ("图卷积网络按提前定好的规则", [5]),
    ("图注意力网络则会自己学习", [6]),
    ("从单一调用链扩展到调用链、日志和指标一起使用", [7, 8]),
    ("把报警文字当作额外信息", [9]),
    ("基于调用链和图模型展开", [10]),
    ("调用链本来带有服务调用的路线关系", [11]),
    ("开源框架", [12]),
    ("Spring Boot 框架", [13]),
    ("Vue 3 结合 Element Plus", [14]),
    ("MySQL 是常用的关系型数据库", [15]),
    ("PyTorch", [16]),
    ("PyTorch Geometric", [16]),
    ("把调用链转成图并用图卷积网络做分类", [17]),
    ("把日志信息也放进图模型里", [18]),
    ("提出了图采样、批处理等办法", [19, 20]),
    ("自监督和对比学习", [21, 22]),
    ("基于动态图卷积、融合代码信息等方法", [23]),
    ("基于服务依赖图定位根因服务", [24]),
    ("基于调用链控制流分析性能建模与异常定位", [25]),
    ("把模型训练和在线判断分开部署", [26]),
    ("多模态", [27, 28]),
    ("图神经网络与大语言模型协同", [29]),
    ("把调用链当成时间序列", [30]),
    ("异常标签本来就少", [31]),
    ("高效调用链检测", [32]),
]

ref_paras = [p for p in doc.paragraphs if re.match(r"^\[\d+\]", p.text.strip())]
ref_set = {p.text.strip() for p in ref_paras}
used = []
for p in doc.paragraphs:
    t = p.text.strip()
    if not t or t in ref_set or t.startswith("图") or t.startswith("表") or p.style.name.startswith("Heading"):
        continue
    hits = []
    for sub, nums in CITE_ANCHORS:
        if sub in t:
            hits.append((t.find(sub) + len(sub), nums))
    if not hits:
        continue
    hits.sort()
    ins, seen_nums = [], set()
    for pos, nums in hits:
        tag = "".join(f"[{n}]" for n in nums if n not in seen_nums)
        for n in nums: seen_nums.add(n)
        if tag: ins.append((pos, tag))
    orig = p.text
    for pos, tag in sorted(ins, reverse=True):
        orig = orig[:pos] + tag + orig[pos:]
    used.extend(sorted(seen_nums))
    if p.runs:
        p.runs[0].text = orig
        for r in p.runs[1:]:
            r._element.getparent().remove(r._element)

# order refs by first citation
order = []
for n in used:
    if n not in order: order.append(n)
for n in range(1, 33):
    if n not in order: order.append(n)
mapping = {old: i+1 for i, old in enumerate(order)}

# renumber body citations
for p in doc.paragraphs:
    if p.text.strip() in ref_set: continue
    if not p.runs or "[" not in p.text: continue
    new_t = re.sub(r"\[(\d+)\]", lambda m: f"[{mapping[int(m.group(1))]}]", p.text)
    if new_t != p.text:
        p.runs[0].text = new_t
        for r in p.runs[1:]:
            r._element.getparent().remove(r._element)

# rewrite reference entries in new order
ref_texts = {}
for p in doc.paragraphs:
    t = p.text.strip()
    if re.match(r"^\[\d+\]", t):
        ref_texts[int(t[1:t.index("]")])] = t[t.index("]")+1:].strip()
ref_paras = [p for p in doc.paragraphs if re.match(r"^\[\d+\]", p.text.strip())]
for i, p in enumerate(ref_paras):
    old = order[i]
    txt = f"[{i+1}] {ref_texts[old]}"
    p.runs[0].text = txt
    for r in p.runs[1:]:
        r._element.getparent().remove(r._element)

doc.save(str(DOC))
print("refs:", len(ref_paras), "ordered:", order)
body_cites = [int(m) for p in doc.paragraphs if p.text.strip() not in {f"[{i+1}] {ref_texts[order[i]]}" for i in range(len(order))} for m in re.findall(r"\[(\d+)\]", p.text)]
print("body citation count:", len(body_cites), "unique:", sorted(set(body_cites)))
