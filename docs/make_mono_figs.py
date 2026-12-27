# -*- coding: utf-8 -*-
"""Generate black-and-white line-art figures matching the sample thesis style."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse, Circle, Polygon
from PIL import Image, ImageDraw, ImageFont

OUT = Path(r"d:\Projects\_figs_mono")
OUT.mkdir(exist_ok=True)
plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False
plt.rcParams["text.color"] = "black"
plt.rcParams["axes.edgecolor"] = "black"

BK = "black"
WH = "white"
GR = "#666666"

def canvas(w=8.5, h=6):
    fig, ax = plt.subplots(figsize=(w, h), dpi=130)
    ax.set_xlim(0, 12); ax.set_ylim(0, 9); ax.axis("off")
    fig.patch.set_facecolor("white")
    return fig, ax

def save(fig, name):
    p = OUT / name
    fig.savefig(str(p), facecolor="white", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    return p

def rect(ax, x, y, w, h, txt, fs=10, lw=1.4, dash=False, bold=False):
    p = FancyBboxPatch((x, y), w, h, boxstyle="square,pad=0",
                       facecolor="white", edgecolor=BK,
                       linewidth=lw, linestyle="--" if dash else "-", zorder=2)
    ax.add_patch(p)
    ax.text(x+w/2, y+h/2, txt, ha="center", va="center", fontsize=fs,
            fontweight="bold" if bold else "normal", color=BK, zorder=3)

def arr(ax, x1, y1, x2, y2, txt="", fs=9, rad=0, dashed=False):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12,
                        linewidth=1.3, color=BK, linestyle="--" if dashed else "-",
                        connectionstyle=f"arc3,rad={rad}", zorder=4)
    ax.add_patch(a)
    if txt:
        ax.text((x1+x2)/2, (y1+y2)/2+0.16, txt, ha="center", va="bottom", fontsize=fs, color=BK, zorder=5)

def diamond(ax, x, y, w, h, txt, fs=9.5):
    d = Polygon([[x, y+h/2], [x+w/2, y], [x, y-h/2], [x-w/2, y]],
                closed=True, facecolor="white", edgecolor=BK, linewidth=1.4, zorder=2)
    ax.add_patch(d)
    ax.text(x, y, txt, ha="center", va="center", fontsize=fs, color=BK, zorder=3)

def ellipse(ax, x, y, w, h, txt, fs=10, lw=1.4):
    e = Ellipse((x, y), w, h, facecolor="white", edgecolor=BK, linewidth=lw, zorder=2)
    ax.add_patch(e)
    ax.text(x, y, txt, ha="center", va="center", fontsize=fs, color=BK, zorder=3)

# ---------- 图3-1..3-4 用例图 ----------
def use_case(fname, title, actors, cases):
    fig, ax = canvas(9, 5.5)
    ax.set_title(title, fontsize=12, pad=8)
    actor_x = 1.3
    # stick actor
    ax.add_patch(Circle((actor_x, 6.6), 0.34, fill=False, ec=BK, lw=1.5))
    ax.plot([actor_x, actor_x], [6.26, 4.9], color=BK, lw=1.5)
    ax.plot([actor_x-0.6, actor_x+0.6], [5.9, 5.9], color=BK, lw=1.5)
    ax.plot([actor_x, actor_x-0.55], [4.9, 3.9], color=BK, lw=1.5)
    ax.plot([actor_x, actor_x+0.55], [4.9, 3.9], color=BK, lw=1.5)
    ax.text(actor_x, 3.4, actors, ha="center", fontsize=10)
    # system boundary
    rect(ax, 3.2, 0.7, 8.3, 7.7, "", lw=1.2)
    ax.text(3.35, 8.05, "TraceGuard 系统", fontsize=10, ha="left")
    n = len(cases)
    ys = [7.2 - i*(6.2/max(n-1,1)) for i in range(n)]
    for y, c in zip(ys, cases):
        ellipse(ax, 7.3, y, 3.5, 0.85, c, fs=9.5)
        arr(ax, actor_x+0.4, 5.6, 5.55, y, dashed=True, rad=0)
    save(fig, fname)

use_case("fig31.png", "普通用户用例图", "普通用户", ["登录注册", "上传与校验Trace", "单条与批量检测", "分批导入数据", "实时监测", "历史与对比", "统计分析"])
use_case("fig32.png", "管理员用例图", "管理员", ["用户管理", "模型信息查看", "操作日志查看", "全部记录查看", "分批导入数据", "实时监测"])

# ---------- 图4-1 系统总体架构图 ----------
fig, ax = canvas(9, 5.5)
ax.set_title("系统总体架构图", fontsize=12, pad=8)
rect(ax, 0.5, 6.7, 11, 1.5, "前端层（Vue 3 + Element Plus + G6 + ECharts，端口 5173）\n登录 | 仪表盘 | 上传检测 | 实时监测 | 历史管理 | 对比分析 | 统计", fs=10)
rect(ax, 0.5, 4.5, 11, 1.5, "业务后端层（Spring Boot 3 + Spring Security，端口 8080）\n认证鉴权 | Trace入库 | 检测编排 | AIOps分批导入 | 操作日志 | 统计查询", fs=10)
rect(ax, 0.5, 2.2, 5.1, 1.5, "模型推理层（FastAPI，端口 8000）\n调用图构建 → GAT / GCN 双任务推理", fs=10)
rect(ax, 6.4, 2.2, 5.1, 1.5, "数据层（MySQL + JSON数据集）\n请求记录 | 检测结果 | 用户 | 操作日志", fs=10)
arr(ax, 6, 6.7, 6, 6.0, "HTTP请求/响应")
arr(ax, 3.2, 4.5, 3.1, 3.7, "推理调用")
arr(ax, 9, 4.5, 9, 3.7, "读写")
save(fig, "fig41.png")

# ---------- 图4-2 系统功能模块图 ----------
fig, ax = canvas(9, 5.5)
ax.set_title("系统功能模块图", fontsize=12, pad=8)
rect(ax, 4.4, 7.3, 3.2, 0.9, "TraceGuard 系统", fs=11, bold=True)
mods = ["登录认证模块", "上传检测模块", "数据导入模块", "实时监测模块", "历史管理模块", "对比分析模块", "统计分析模块", "个人中心模块"]
pos = [(0.4,4.8),(3.2,4.8),(6.0,4.8),(8.8,4.8),(0.4,2.0),(3.2,2.0),(6.0,2.0),(8.8,2.0)]
for (x,y),m in zip(pos, mods):
    rect(ax, x, y, 2.5, 1.1, m, fs=9.5)
    arr(ax, 6, 7.3, x+1.25, y+1.1)
save(fig, "fig42.png")

# ---------- 图4-3..4-5 流程图 ----------
def flow(fname, title, steps):
    fig, ax = canvas(10, 4.5)
    ax.set_title(title, fontsize=12, pad=8)
    n = len(steps)
    w = 10.6 / n
    for i, s in enumerate(steps):
        x = 0.7 + i*w
        if i == 0 or i == n-1:
            ellipse(ax, x+w/2, 4.2, w*0.85, 1.2, s, fs=9)
        else:
            rect(ax, x, 3.6, w*0.85, 1.2, s, fs=9)
        if i < n-1:
            arr(ax, x+w*0.85, 4.2, x+w, 4.2)
    save(fig, fname)

flow("fig43.png", "单条检测流程图", ["开始", "上传/抽取Trace", "格式校验", "保存记录", "调用模型推理", "保存结果与日志", "展示关系图", "结束"])
flow("fig44.png", "批量导入流程图", ["开始", "选择数据集", "按偏移取一批", "逐条清洗保存", "调用模型判断", "返回批次统计", "结束"])
flow("fig45.png", "实时监测流程图", ["开始", "选择自动/手动", "请求下一批", "后台取批并检测", "更新检测流与趋势图", "是否继续", "结束"])
# add decision diamond branch for 4-5
fig, ax = canvas(10, 4.5)
ax.set_title("实时监测流程图", fontsize=12, pad=8)
rect(ax, 0.4, 3.7, 1.8, 1.0, "开始", fs=9.5)
diamond(ax, 3.0, 4.2, 1.8, 1.2, "自动/手动", fs=9)
rect(ax, 4.5, 3.7, 2.1, 1.0, "请求下一批", fs=9.5)
rect(ax, 7.4, 3.7, 2.1, 1.0, "检测并更新页面", fs=9.5)
diamond(ax, 10.3, 4.2, 1.6, 1.2, "继续？", fs=9)
rect(ax, 10.3, 1.4, 1.6, 0.9, "结束", fs=9.5)
arr(ax, 2.2, 4.2, 2.1, 4.2); arr(ax, 3.9, 4.2, 4.5, 4.2)
arr(ax, 6.6, 4.2, 7.4, 4.2); arr(ax, 9.5, 4.2, 9.5, 4.2)
arr(ax, 10.3, 3.6, 10.3, 2.3, "否")
arr(ax, 11.1, 4.2, 11.5, 4.2, "是", rad=-1.0)
arr(ax, 11.5, 4.2, 11.5, 6.2); arr(ax, 11.5, 6.2, 5.5, 6.2); arr(ax, 5.5, 6.2, 5.5, 4.7)
save(fig, "fig45.png")

# ---------- 图4-6..4-14 实体属性图 ----------
def attr_fig(fname, title, entity, attrs):
    fig, ax = canvas(7.5, 5)
    ax.set_title(title, fontsize=11, pad=8)
    rect(ax, 4.0, 3.6, 4.0, 0.9, entity, fs=11, bold=True)
    n = len(attrs)
    for i, a in enumerate(attrs):
        y = 2.9 - i*0.62
        rect(ax, 4.0, y, 4.0, 0.5, a, fs=9, lw=1.0)
        arr(ax, 4.0, y+0.25, 2.3, 4.0, dashed=True, rad=0)
    save(fig, fname)

attr_fig("fig46.png", "Trace记录实体属性图", "Trace记录", ["id：主键", "trace_id：调用链编号", "raw_json：原始内容", "upload_time：存入时间", "user_id：所属用户"])
attr_fig("fig47.png", "检测结果实体属性图", "检测结果", ["id：主键", "trace_record_id：记录ID", "result：异常或正常", "trace_score：异常分数", "root_cause：根因服务", "graph_json：调用图数据"])
attr_fig("fig48.png", "系统用户实体属性图", "系统用户", ["id：主键", "username：用户名", "password：加密密码", "role：角色", "created_at：创建时间"])
attr_fig("fig49.png", "操作日志实体属性图", "操作日志", ["id：主键", "user_id：用户ID", "username：用户名", "action：操作类型", "detail：操作内容", "created_at：操作时间"])
attr_fig("fig410.png", "服务节点实体属性图", "服务节点", ["node_id：节点编号", "service_name：服务名", "max_duration：最大耗时", "error_flag：是否出错", "depth：调用层级"])
attr_fig("fig411.png", "数据集实体属性图", "数据集", ["dataset_id：编号", "date：日期", "sample_count：样本数", "anomaly_count：异常数", "file_path：文件路径"])
attr_fig("fig412.png", "模型信息实体属性图", "模型信息", ["model_id：编号", "name：模型名", "version：版本", "f1_score：测试F1", "auc：AUC", "root_at3：前三命中"])
attr_fig("fig413.png", "批次任务实体属性图", "批次任务", ["batch_id：编号", "source：数据来源", "offset：偏移量", "size：批大小", "anomaly_num：异常数", "create_time：创建时间"])
attr_fig("fig414.png", "用户角色关系实体属性图", "用户-角色关系", ["id：主键", "user_id：用户ID", "role：角色名"])

# ---------- 图4-15 数据库E-R图 ----------
fig, ax = canvas(9, 5.5)
ax.set_title("数据库E-R图", fontsize=12, pad=8)
rect(ax, 4.4, 7.0, 3.2, 1.0, "系统用户", fs=10)
rect(ax, 0.4, 4.2, 3.2, 1.0, "Trace记录", fs=10)
rect(ax, 8.4, 4.2, 3.2, 1.0, "检测结果", fs=10)
rect(ax, 4.4, 1.2, 3.2, 1.0, "操作日志", fs=10)
diamond(ax, 3.0, 5.6, 1.4, 1.0, "上传", fs=9)
diamond(ax, 9.0, 5.6, 1.4, 1.0, "对应", fs=9)
diamond(ax, 6.0, 2.9, 1.4, 1.0, "记录", fs=9)
arr(ax, 5.0, 7.0, 3.2, 6.1); arr(ax, 2.8, 5.1, 2.0, 5.2)
arr(ax, 7.0, 7.0, 8.8, 6.1); arr(ax, 9.2, 5.1, 10.0, 5.2)
arr(ax, 3.6, 4.2, 5.3, 2.9); arr(ax, 8.4, 4.2, 6.7, 2.9)
arr(ax, 4.4, 1.7, 6.0, 2.4)
save(fig, "fig415.png")

# ---------- 图5-1..5-16 黑白界面示意（仿真实系统布局） ----------
F = r"C:\Windows\Fonts\simhei.ttf"
FS = r"C:\Windows\Fonts\simsun.ttc"
ft = ImageFont.truetype(F, 20)
fh = ImageFont.truetype(F, 16)
fb = ImageFont.truetype(FS, 14)

def ui(fname, title, nav, content_fn):
    im = Image.new("RGB", (1100, 660), "white")
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1100, 44], outline="black", width=2)
    d.text((18, 11), "TraceGuard  ·  微服务调用链异常检测系统", font=fh, fill="black")
    d.rectangle([0, 44, 170, 660], outline="black", width=2)
    for i, item in enumerate(nav):
        y = 62 + i*42
        if item == title:
            d.rectangle([8, y, 162, y+34], fill="#DDDDDD", outline="black", width=1)
        d.text((22, y+7), item, font=fb, fill="black")
    d.text((195, 60), title, font=ft, fill="black")
    d.line([(180, 96), (1090, 96)], fill="#888888", width=1)
    content_fn(d)
    im.save(str(OUT / fname))

NAV = ["仪表盘", "上传检测", "实时监测", "历史记录", "对比分析", "统计分析", "个人中心", "用户管理"]

def dash(d, kind=""):
    for i, lab in enumerate(["已检测条数", "异常检出数", "模型F1", "Root@3"]):
        x = 200 + i*220
        d.rectangle([x, 120, x+195, 205], outline="black", width=1)
        d.text((x+12, 132), lab, font=fb, fill="black")
        d.text((x+12, 162), ["1320", "480", "0.9028", "0.9444"][i], font=fh, fill="black")
    d.rectangle([200, 225, 1070, 620], outline="black", width=1)
    d.text((220, 240), "模型信息与快速操作" + kind, font=fh, fill="black")
    for i, t in enumerate(["一键检测", "批量检测5条", "导入AIOps数据"]):
        x = 230 + i*275
        d.rectangle([x, 300, x+240, 370], outline="black", width=1)
        d.text((x+60, 324), t, font=fh, fill="black")
    d.text((220, 420), "GAT  F1=0.9028  AUC=0.9860  Root@1=0.4583  Root@3=0.9444", font=fb, fill="black")
    d.text((220, 455), "GCN  F1=0.9014  AUC=0.9802  Root@1=0.7917  Root@3=0.9722", font=fb, fill="black")
    d.text((220, 490), "MLP  F1=0.8904  AUC=0.9794", font=fb, fill="black")

def upload(d, kind=""):
    d.rectangle([200, 120, 1070, 360], outline="black", width=1)
    d.text((220, 135), "Trace JSON 输入框" + kind, font=fh, fill="black")
    for j, ln in enumerate(['{"traceId": "aiops_2020_04_11_0001", "isAnomaly": true,', ' "rootCause": "db_007", "spans": [{"spanId":"1","service":"docker_003"}] }']):
        d.text((225, 180 + j*34), ln, font=fb, fill="black")
    for i, t in enumerate(["异常样例", "正常样例", "随机AIOps", "校验格式", "上传并检测"]):
        x = 215 + i*170
        d.rectangle([x, 390, x+150, 440], outline="black", width=1)
        d.text((x+25, 404), t, font=fb, fill="black")
    d.rectangle([200, 470, 1070, 620], outline="black", width=1)
    d.text((220, 490), "检测结果：异常   异常分数：0.9421   预测根因：db_007", font=fh, fill="black")

def graph(d, kind=""):
    d.rectangle([200, 120, 1070, 620], outline="black", width=1)
    d.text((220, 135), "服务调用图与节点分数" + kind, font=fh, fill="black")
    nodes = [(300, 330, "osb_001"), (520, 220, "docker_003"), (520, 450, "docker_012"), (780, 220, "db_007"), (780, 450, "os_021")]
    for a,b in [(0,1),(0,2),(1,3),(2,4)]:
        d.line([(nodes[a][0]+55,nodes[a][1]+25),(nodes[b][0]+55,nodes[b][1]+25)], fill="black", width=2)
    for x,y,lab in nodes:
        d.ellipse([x,y,x+110,y+55], outline="black", width=2)
        d.text((x+14,y+16), lab, font=fb, fill="black")
    d.text((220, 560), "红色嫌疑最高：db_007（0.8713）；候选路径：db_007 → docker_003 → osb_001", font=fb, fill="black")

def live(d, kind=""):
    d.rectangle([200, 120, 430, 620], outline="black", width=1)
    d.text((220, 135), "批次控制" + kind, font=fh, fill="black")
    for i, t in enumerate(["自动/手动", "每批条数：3", "间隔：3秒", "已推进：6/15", "开始 / 暂停 / 结束"]):
        d.text((220, 185 + i*55), t, font=fb, fill="black")
    d.rectangle([450, 120, 760, 620], outline="black", width=1)
    d.text((470, 135), "实时检测流", font=fh, fill="black")
    for i in range(7):
        y = 185 + i*58
        d.rectangle([465, y, 745, y+46], outline="black", width=1)
        d.text((480, y+13), f"Batch {i+1}  trace_{1200+i}  {'异常' if i%3==0 else '正常'}", font=fb, fill="black")
    d.rectangle([780, 120, 1070, 620], outline="black", width=1)
    d.text((800, 135), "趋势图与调用图", font=fh, fill="black")
    d.line([(810, 570),(810, 250)], fill="black", width=2)
    d.line([(810, 570),(1050, 570)], fill="black", width=2)
    for i in range(6):
        d.rectangle([830+i*36, 520-(i*41)%210, 852+i*36, 570], outline="black", width=1)

def history(d, kind=""):
    for i, t in enumerate(["全部", "仅异常", "仅正常", "对比选中", "批量删除"]):
        x = 205 + i*175
        d.rectangle([x, 118, x+155, 165], outline="black", width=1)
        d.text((x+32, 132), t, font=fb, fill="black")
    d.rectangle([200, 185, 1070, 620], outline="black", width=1)
    for j,h in enumerate(["选择","Trace ID","结论","分数","根因","日期","操作"]):
        d.text((215+j*120, 200), h, font=fb, fill="black")
    d.line([(210,235),(1060,235)], fill="black", width=1)
    for i in range(7):
        y = 250 + i*50
        d.text((220, y), "☑" if i<2 else "☐", font=fb, fill="black")
        d.text((270, y), f"aiops_trace_{1500+i}", font=fb, fill="black")
        d.text((440, y), "异常" if i%2==0 else "正常", font=fb, fill="black")
        d.text((540, y), f"{0.94-i*0.07:.4f}", font=fb, fill="black")
        d.text((650, y), "db_007" if i%2==0 else "—", font=fb, fill="black")
        d.text((790, y), "2026-08-03", font=fb, fill="black")
        d.text((930, y), "详情/对比/删除", font=fb, fill="black")

def compare(d, kind=""):
    for k, (t, s, r) in enumerate([("Trace A（异常）", "0.9421", "db_007"), ("Trace B（正常）", "0.1842", "—")]):
        x = 205 + k*440
        d.rectangle([x, 120, x+420, 620], outline="black", width=1)
        d.text((x+20, 138), t + kind, font=fh, fill="black")
        d.text((x+20, 180), "异常分数：" + s, font=fb, fill="black")
        d.text((x+20, 210), "根因服务：" + r, font=fb, fill="black")
        for j, svc in enumerate(["osb_001","docker_003","db_007","os_021"]):
            y = 270 + j*75
            w = 250 if (k==0 and j==2) else 120-j*18
            d.rectangle([x+20, y, x+20+w, y+34], outline="black", width=1)
            d.text((x+28, y+8), svc, font=fb, fill="black")

def stats(d, kind=""):
    d.rectangle([200, 120, 630, 620], outline="black", width=1)
    d.text((220, 138), "服务异常分布" + kind, font=fh, fill="black")
    for i, svc in enumerate(["db_007","docker_003","os_021","db_012","docker_009","osb_001"]):
        y = 195 + i*65
        w = [260,220,170,130,95,65][i]
        d.text((220, y+6), svc, font=fb, fill="black")
        d.rectangle([340, y, 340+w, y+32], outline="black", width=1)
    d.rectangle([650, 120, 1070, 620], outline="black", width=1)
    d.text((670, 138), "每日异常趋势", font=fh, fill="black")
    d.line([(690, 570),(690, 240)], fill="black", width=2)
    d.line([(690, 570),(1040, 570)], fill="black", width=2)
    for i in range(8):
        x = 710 + i*40; y = 530 - (i*37)%200
        d.rectangle([x, y, x+24, 570], outline="black", width=1)

def login(d, kind=""):
    d.rectangle([300, 80, 800, 590], outline="black", width=2)
    d.text((440, 130), "TraceGuard", font=ImageFont.truetype(F, 30), fill="black")
    d.text((370, 185), "基于调用链的微服务系统异常检测", font=fh, fill="black")
    for i, lab in enumerate(["用户名", "密　码"]):
        y = 260 + i*100
        d.text((350, y), lab, font=fh, fill="black")
        d.rectangle([350, y+36, 750, y+82], outline="black", width=1)
        d.text((370, y+48), "admin" if i==0 else "••••••••", font=fb, fill="black")
    d.rectangle([350, 480, 750, 535], outline="black", width=2)
    d.text((520, 495), "登  录", font=fh, fill="black")

ui("fig51.png", "登录", NAV, login)
ui("fig52.png", "仪表盘", NAV, dash)
ui("fig53.png", "上传检测", NAV, upload)
ui("fig54.png", "调用图详情", NAV, graph)
ui("fig55.png", "实时监测", NAV, live)
ui("fig56.png", "历史记录", NAV, history)
ui("fig57.png", "对比分析", NAV, compare)
ui("fig58.png", "统计分析", NAV, stats)
ui("fig59.png", "仪表盘", NAV, lambda d: dash(d, "（管理员端）"))
ui("fig510.png", "用户管理", NAV, history)
ui("fig511.png", "实时监测", NAV, lambda d: live(d, "（管理员端）"))
ui("fig512.png", "对比分析", NAV, lambda d: compare(d, "（管理员端）"))
ui("fig513.png", "上传检测", NAV, lambda d: upload(d, "（管理员端）"))
ui("fig514.png", "统计分析", NAV, lambda d: stats(d, "（管理员端）"))
ui("fig515.png", "历史记录", NAV, lambda d: history(d, "（管理员端）"))
ui("fig516.png", "仪表盘", NAV, lambda d: dash(d, "（模型信息）"))

# ---------- 第6章 黑白柱状图 ----------
import numpy as np
m = ["准确率", "精确率", "召回率", "F1", "AUC"]
gat, gcn, mlp = [0.9293,0.9028,0.9028,0.9028,0.9860], [0.9293,0.9143,0.8889,0.9014,0.9802], [0.9192,0.8784,0.9028,0.8904,0.9794]
x = np.arange(len(m)); w=0.26
fig, ax = plt.subplots(figsize=(8, 4), dpi=130)
b1=ax.bar(x-w,gat,w,label="GAT",facecolor="white",edgecolor=BK,hatch="//")
b2=ax.bar(x,gcn,w,label="GCN",facecolor="white",edgecolor=BK,hatch="\\\\")
b3=ax.bar(x+w,mlp,w,label="MLP",facecolor="white",edgecolor=BK,hatch="..")
ax.set_ylim(0.82,1.02); ax.set_ylabel("指标值"); ax.set_xticks(x); ax.set_xticklabels(m)
ax.legend(ncol=3, loc="upper center", bbox_to_anchor=(0.5,1.13)); ax.grid(axis="y", linestyle=":", color="#AAAAAA")
for bs in (b1,b2,b3):
    for b in bs: ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.004, f"{b.get_height():.3f}", ha="center", fontsize=7)
save(fig,"fig61.png")

m2=["节点F1","Root@1","Root@3"]; g1=[0.6286,0.4583,0.9444]; g2=[0.7484,0.7917,0.9722]
x=np.arange(len(m2)); w=0.3
fig, ax=plt.subplots(figsize=(7,3.8),dpi=130)
b1=ax.bar(x-w/2,g1,w,label="GAT",facecolor="white",edgecolor=BK,hatch="//")
b2=ax.bar(x+w/2,g2,w,label="GCN",facecolor="white",edgecolor=BK,hatch="\\\\")
ax.set_ylim(0,1.12); ax.set_ylabel("指标值"); ax.set_xticks(x); ax.set_xticklabels(m2)
ax.legend(); ax.grid(axis="y", linestyle=":", color="#AAAAAA")
for bs in (b1,b2):
    for b in bs: ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.02, f"{b.get_height():.3f}", ha="center", fontsize=8)
save(fig,"fig62.png")

print("mono figs:", len(list(OUT.glob("*.png"))))
