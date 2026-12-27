# -*- coding: utf-8 -*-
"""Generate real diagrams & figures for thesis_sample.docx (Chinese labels, no placeholders)."""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from PIL import Image, ImageDraw, ImageFont

OUT = Path(r"d:\Projects\_figs_real")
OUT.mkdir(exist_ok=True)
FONT = r"C:\Windows\Fonts\simhei.ttf"
plt.rcParams["font.sans-serif"] = ["SimHei"]
plt.rcParams["axes.unicode_minus"] = False

def box(ax, x, y, w, h, text, fc="#E8F1FB", ec="#3B6EA5", fs=11, lw=1.6, shape="round"):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                       facecolor=fc, edgecolor=ec, linewidth=lw, zorder=2)
    ax.add_patch(p)
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fs, zorder=3)

def arrow(ax, x1, y1, x2, y2, label="", color="#444", fs=10):
    a = FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=14,
                        linewidth=1.5, color=color, zorder=4,
                        connectionstyle="arc3,rad=0")
    ax.add_patch(a)
    if label:
        ax.text((x1+x2)/2, (y1+y2)/2 + 0.12, label, ha="center", va="bottom", fontsize=fs, color=color, zorder=5)

def blank_ax(w=12, h=7):
    fig, ax = plt.subplots(figsize=(w, h), dpi=160)
    ax.set_xlim(0, 12); ax.set_ylim(0, 8); ax.axis("off")
    return fig, ax

def save(fig, name):
    p = OUT / name
    fig.savefig(str(p), bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return str(p)

# 图4-1 系统总体架构图
fig, ax = blank_ax()
ax.text(6, 7.6, "系统总体架构", ha="center", fontsize=15, fontweight="bold")
box(ax, 0.4, 5.6, 11.2, 1.3, "前端层（Vue 3 + Element Plus + G6 + ECharts，端口 5173）\n登录 | 仪表盘 | 上传检测 | 实时监测 | 历史管理 | 对比分析 | 统计", fc="#E9F7EF", ec="#1E8449")
box(ax, 0.4, 3.3, 11.2, 1.5, "业务后端层（Spring Boot 3 + Spring Security，端口 8080）\n认证鉴权 | Trace 入库 | 检测流程编排 | AIOps 分批导入 | 操作日志 | 统计查询", fc="#E8F1FB", ec="#2874A6")
box(ax, 0.4, 1.0, 5.4, 1.5, "模型推理层（FastAPI，端口 8000）\n调用图构建 → GAT/GCN 双任务推理", fc="#FDF2E9", ec="#CA6F1E")
box(ax, 6.2, 1.0, 5.4, 1.5, "数据层（MySQL + JSON 数据集）\ntrace_record | detection_result | users | operation_log", fc="#F4ECF7", ec="#7D3C98")
arrow(ax, 6, 5.6, 6, 4.8, "HTTP 请求 / 返回")
arrow(ax, 4, 3.3, 3.1, 2.5, "调用 /detect")
arrow(ax, 9, 3.3, 9, 2.5, "读写")
arrow(ax, 5.8, 1.75, 6.2, 1.75, "")
save(fig, "fig41.png")

# 图4-2 系统功能模块图
fig, ax = blank_ax()
ax.text(6, 7.5, "系统功能模块", ha="center", fontsize=15, fontweight="bold")
box(ax, 4.4, 6.0, 3.2, 0.9, "TraceGuard 系统", fc="#D6EAF8", ec="#1B4F72", fs=13)
mods = ["登录认证", "上传与检测", "AIOps 导入", "实时监测", "历史管理", "对比分析", "统计分析", "个人中心"]
pos = [(0.3,4.5),(3.2,4.5),(6.1,4.5),(9.0,4.5),(0.3,2.2),(3.2,2.2),(6.1,2.2),(9.0,2.2)]
for (x,y),m in zip(pos, mods):
    box(ax, x, y, 2.6, 1.1, m, fc="#EBF5FB", ec="#3498DB", fs=11)
    arrow(ax, 6, 6.0, x+1.3, y+1.1)
save(fig, "fig42.png")

# 图4-3 单条检测流程
fig, ax = blank_ax()
ax.text(6, 7.5, "单条检测流程", ha="center", fontsize=15, fontweight="bold")
steps = ["用户上传或抽取\n一条 Trace", "格式校验", "后台保存\ntrace_record", "调用 FastAPI\n构图并推理", "保存结果\n与操作日志", "详情页展示\n关系图与根因"]
xs = [0.3, 2.2, 4.1, 6.0, 7.9, 9.8]
for i, (x, s) in enumerate(zip(xs, steps)):
    box(ax, x, 3.2, 1.65, 1.7, s, fc="#FEF9E7" if i in (0,5) else "#E8F1FB", ec="#B7950B" if i in (0,5) else "#2874A6", fs=9.5)
    if i < len(xs)-1:
        arrow(ax, x+1.65, 4.05, xs[i+1], 4.05)
save(fig, "fig43.png")

# 图4-4 实时监测流程
fig, ax = blank_ax()
ax.text(6, 7.5, "实时动态监测流程", ha="center", fontsize=15, fontweight="bold")
box(ax, 4.5, 5.9, 3, 0.9, "进入实时监测页", fc="#D6EAF8", ec="#1B4F72")
box(ax, 1.2, 4.2, 4.2, 1.1, "自动模式：设定批大小/间隔/目标\n定时请求下一批", fc="#E9F7EF", ec="#1E8449", fs=10)
box(ax, 6.6, 4.2, 4.2, 1.1, "手动模式：先准备\n每点一次推进一批", fc="#FDF2E9", ec="#CA6F1E", fs=10)
arrow(ax, 5.5, 5.9, 3.3, 5.3); arrow(ax, 6.5, 5.9, 8.7, 5.3)
box(ax, 3.2, 2.3, 5.6, 1.1, "后台从缓存数据集中按顺序取一批\n逐条检测并返回批次摘要", fc="#E8F1FB", ec="#2874A6", fs=10)
arrow(ax, 3.3, 4.2, 5.0, 3.4); arrow(ax, 8.7, 4.2, 7.0, 3.4)
box(ax, 2.6, 0.6, 6.8, 1.0, "前端检测流追加记录 + 更新趋势图与调用图\n（可暂停 / 继续 / 结束 / 双击进详情）", fc="#F4ECF7", ec="#7D3C98", fs=10)
arrow(ax, 6, 2.3, 6, 1.6)
save(fig, "fig44.png")

# 图4-5 数据库 E-R 图
fig, ax = blank_ax()
ax.text(6, 7.5, "数据库 E-R 图", ha="center", fontsize=15, fontweight="bold")
# entities as rectangles, relations as diamonds
def diamond(ax, x, y, txt):
    d = mpatches.Polygon([[x,y+0.45],[x+0.6,y],[x,y-0.45],[x-0.6,y]], closed=True,
                         facecolor="#FCF3CF", edgecolor="#B7950B", linewidth=1.5, zorder=2)
    ax.add_patch(d); ax.text(x, y, txt, ha="center", va="center", fontsize=9.5, zorder=3)
box(ax, 4.3, 5.9, 3.4, 1.1, "用户 users\n(id, username, password, role)", fc="#E8F1FB", ec="#2874A6", fs=10)
box(ax, 0.4, 2.7, 4.0, 1.3, "请求记录 trace_record\n(id, trace_id, raw_json, upload_time, user_id)", fc="#E9F7EF", ec="#1E8449", fs=9.5)
box(ax, 7.6, 2.7, 4.0, 1.3, "检测结果 detection_result\n(id, trace_record_id, result, trace_score, root_cause, graph_json)", fc="#FDF2E9", ec="#CA6F1E", fs=9)
box(ax, 4.3, 0.5, 3.4, 1.0, "操作日志 operation_log\n(id, user_id, username, action, detail)", fc="#F4ECF7", ec="#7D3C98", fs=9.5)
diamond(ax, 3.0, 4.9, "上传")
diamond(ax, 9.0, 4.9, "对应")
diamond(ax, 6.0, 2.2, "记录")
arrow(ax, 5.2, 5.9, 3.2, 5.3); arrow(ax, 3.0, 4.45, 2.4, 4.0)
arrow(ax, 6.8, 5.9, 8.8, 5.3); arrow(ax, 9.0, 4.45, 9.6, 4.0)
arrow(ax, 4.4, 2.7, 5.4, 2.2); arrow(ax, 7.6, 2.7, 6.6, 2.2)
arrow(ax, 4.3, 1.0, 6.0, 1.5)
ax.text(6, 0.05, "一名用户可上传多条请求；一条请求对应一条检测结果；用户每次操作可记一条日志", ha="center", fontsize=9, color="#555")
save(fig, "fig45.png")

# 结果图：模型对比柱状图（放入第6章）
import numpy as np
metrics = ["判断对的比例", "报准比例", "找全比例", "平均分", "排名能力"]
gat = [0.9293, 0.9028, 0.9028, 0.9028, 0.9860]
gcn = [0.9293, 0.9143, 0.8889, 0.9014, 0.9802]
mlp = [0.9192, 0.8784, 0.9028, 0.8904, 0.9794]
x = np.arange(len(metrics)); w = 0.26
fig, ax = plt.subplots(figsize=(10, 4.5), dpi=160)
b1 = ax.bar(x-w, gat, w, label="图注意力网络(GAT)", color="#4A90D9")
b2 = ax.bar(x, gcn, w, label="图卷积网络(GCN)", color="#50B87A")
b3 = ax.bar(x+w, mlp, w, label="普通神经网络(MLP)", color="#E8A24A")
ax.set_ylim(0.82, 1.02); ax.set_ylabel("指标值"); ax.set_xticks(x); ax.set_xticklabels(metrics, fontsize=10)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.12), ncol=3, fontsize=9)
ax.grid(axis="y", alpha=0.3)
for bs in (b1,b2,b3):
    for b in bs: ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.003, f"{b.get_height():.3f}", ha="center", fontsize=7)
ax.set_title("测试集判断异常结果对比", fontsize=13)
fig.tight_layout()
p = OUT / "fig61.png"; fig.savefig(str(p), bbox_inches="tight"); plt.close(fig)

metrics2 = ["节点平均分", "第一名猜中", "前三名命中"]
g1 = [0.6286, 0.4583, 0.9444]; g2 = [0.7484, 0.7917, 0.9722]
x = np.arange(len(metrics2)); w = 0.3
fig, ax = plt.subplots(figsize=(8.5, 4), dpi=160)
b1 = ax.bar(x-w/2, g1, w, label="GAT", color="#4A90D9")
b2 = ax.bar(x+w/2, g2, w, label="GCN", color="#50B87A")
ax.set_ylim(0, 1.12); ax.set_ylabel("指标值"); ax.set_xticks(x); ax.set_xticklabels(metrics2, fontsize=10)
ax.legend(fontsize=10); ax.grid(axis="y", alpha=0.3)
for bs in (b1,b2):
    for b in bs: ax.text(b.get_x()+b.get_width()/2, b.get_height()+0.02, f"{b.get_height():.3f}", ha="center", fontsize=9)
ax.set_title("测试集找根因结果对比", fontsize=13)
fig.tight_layout()
p = OUT / "fig62.png"; fig.savefig(str(p), bbox_inches="tight"); plt.close(fig)

print("generated:", sorted(p.name for p in OUT.iterdir()))
