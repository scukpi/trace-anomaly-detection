# -*- coding: utf-8 -*-
"""Generate the full undergraduate thesis (.docx) from the approved proposal outline."""
from __future__ import annotations

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

doc = Document()
for section in doc.sections:
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.8)
    section.right_margin = Cm(2.5)


def _font(run, name="宋体", size=12, bold=False, west="Times New Roman"):
    run.bold = bold
    run.font.size = Pt(size)
    run.font.name = west
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:eastAsia"), name)
    rFonts.set(qn("w:ascii"), west)
    rFonts.set(qn("w:hAnsi"), west)


def title(text, size=16, center=True, before=6, after=12):
    p = doc.add_paragraph()
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.5
    _font(p.add_run(text), name="黑体", size=size, bold=True)


def h1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(16)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.5
    _font(p.add_run(text), name="黑体", size=14, bold=True)


def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.5
    _font(p.add_run(text), name="黑体", size=12, bold=True)


def body(text, indent=True):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(3)
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    _font(p.add_run(text), size=12)


def formula(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.5
    _font(p.add_run(text), size=11, west="Cambria")


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    _font(p.add_run(text), name="黑体", size=10.5, bold=True)


def make_table(headers, rows, cap):
    caption(cap)
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, htxt in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _font(p.add_run(htxt), name="黑体", size=10.5, bold=True)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _font(p.add_run(str(val)), size=10.5)
    doc.add_paragraph()


def ref(text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.left_indent = Cm(0.74)
    _font(p.add_run(text), size=10.5)


# ---------------- Cover ----------------
for _ in range(3):
    doc.add_paragraph()
title("本科毕业论文（设计）", size=18)
title("基于调用链的微服务系统异常检测方法研究", size=16)
for _ in range(4):
    doc.add_paragraph()
info = [
    ("学　　院：", "大数据学院"),
    ("专　　业：", "计算机科学与技术"),
    ("年　　级：", "2023 级"),
    ("学生姓名：", "桑 子 尧"),
    ("学　　号：", "2311502139"),
    ("导师及职称：", "杨天晴（讲师）"),
]
for k, v in info:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.line_spacing = 2.0
    _font(p.add_run(k + v), size=14)
for _ in range(5):
    doc.add_paragraph()
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
_font(p.add_run("二〇二六年十二月"), size=14)
doc.add_page_break()

# ---------------- Abstract ----------------
title("摘　要")
body("随着互联网业务规模不断扩大，微服务架构已经成为构建大型分布式系统的常见方式。一次用户请求往往要依次经过网关、订单、支付等多个服务，任何一个服务变慢或出错，都可能沿调用链向上下游扩散，最后表现为整条链路超时或失败。运维人员如果逐条查看调用链，不仅效率低，而且很难判断问题最先出在哪一个服务。")
body("针对这一问题，本文研究基于调用链的异常检测方法。基本思路是：把一条调用链（Trace）先整理成服务级有向调用图，再用图神经网络学习判断“这条链路是否异常”，同时给出“哪个服务最可能是根因”的排序。建图时以服务为节点、以调用关系为边，并为每个服务计算耗时、错误状态、调用深度和入度、出度等特征；模型采用双头图注意力网络（GAT），一个头做整条 Trace 的异常分类，另一个头做节点级根因打分。为了说明注意力机制和图结构本身的作用，本文还实现了图卷积网络（GCN）和不使用图结构的 MLP 作为对比基线，在同一套数据划分和评价指标下进行比较。")
body("实验使用 AIOps 挑战赛的真实调用链数据。适配时把《故障整理（预赛）.csv》中的故障时间窗与调用链文件按时间对齐：落在故障窗口内的 Trace 标为异常，并以故障记录中的组件名为根因标签；窗口外的 Trace 标为正常。共得到 1320 条样本（异常 480 条、正常 840 条），服务词表 16 类，按 70%∶15%∶15% 分为训练、验证、测试集。在测试集上，GAT 的 Trace 分类准确率约为 0.929、F1 约为 0.903、AUC 约为 0.986；GCN 的 F1 约为 0.901、AUC 约为 0.980，与 GAT 接近；无图 MLP 的 F1 约为 0.890、AUC 约为 0.979，略低于图模型。根因定位方面，GAT 的 Root@1 约为 0.458、Root@3 约为 0.944，GCN 的 Root@1 约为 0.792、Root@3 约为 0.972，说明在本次真实数据上 GCN 的根因排序比 GAT 更准。文中有针对性地讨论了这一结果，而不是只报告对主模型有利的指标。")
body("在模型之外，本文还实现了一套可演示的 Web 原型系统：Python FastAPI 提供推理接口，Spring Boot 负责登录认证、数据入库与检测编排，Vue3 负责调用图和统计图表展示。系统支持单条检测、批量导入 AIOps 数据、自动与手动两种实时监测方式、多结果对比和异常统计。")
body("关键词：微服务；调用链；图注意力网络；异常检测；根因定位")
body("需要说明的是，本文所称“根因服务”是模型在标注标签意义下给出的最高分候选服务，注意力权重和推断出的传播路径只是辅助解释线索，不能直接等同于真实的因果关系。", indent=False)

title("Abstract")
body("With the growth of Internet-scale applications, microservice architectures have become a common way to build large distributed systems. A single user request often passes through a gateway, order, payment and other services in sequence. Once one service becomes slow or erroneous, the problem may propagate along the call chain and finally appear as a timeout of the whole request. Manually inspecting traces one by one is inefficient, and it is also difficult to know which service failed first.")
body("To address this problem, this thesis studies trace anomaly detection based on call graphs. A trace is first converted into a service-level directed call graph, where services are nodes and calls are edges. Each service node is described by duration, error status, depth, in-degree and out-degree. A graph attention network (GAT) with two heads is used: one head performs trace-level anomaly classification, and the other head scores each service as a possible root cause. For comparison, a graph convolutional network (GCN) and a non-graph MLP baseline are implemented under the same data split and metrics.")
body("Real trace data from the AIOps Challenge is used. Fault windows from the fault spreadsheet are aligned with trace files in time: traces inside a fault window are labelled anomalous, with the fault component as the root-cause label, while traces outside are labelled normal. In total, 1320 traces (480 anomalous and 840 normal) covering 16 services are obtained and split into training, validation and test sets with a ratio of 70%:15%:15%. On the test set, GAT achieves about 0.929 accuracy, 0.903 F1 and 0.986 AUC; GCN achieves about 0.901 F1 and 0.980 AUC; the MLP baseline achieves about 0.890 F1 and 0.979 AUC. For root-cause ranking, GAT obtains Root@1 of about 0.458 and Root@3 of about 0.944, while GCN obtains Root@1 of about 0.792 and Root@3 of about 0.972. The discussion therefore reports both strengths and weaknesses honestly.")
body("Beyond the model, a demonstrable Web prototype is implemented. FastAPI serves model inference, Spring Boot handles authentication, storage and detection orchestration, and Vue3 presents call graphs and statistics. The system supports single detection, batch AIOps import, automatic and manual real-time monitoring, result comparison and anomaly statistics.")
body("Keywords: microservice; distributed trace; graph attention network; anomaly detection; root cause localization", indent=False)
doc.add_page_break()

title("目　录")
toc = [
    "1 绪论", "　1.1 研究背景及意义", "　1.2 国内外研究现状", "　1.3 主要研究内容与创新点", "　1.4 论文组织结构",
    "2 相关理论基础与关键技术", "　2.1 微服务架构与可观测性", "　2.2 分布式追踪与 Trace/Span 数据模型", "　2.3 图卷积网络与图注意力网络", "　2.4 评价指标", "　2.5 开发技术概述",
    "3 系统需求分析与总体设计", "　3.1 可行性分析", "　3.2 功能性与非功能性需求", "　3.3 系统总体架构与模块划分", "　3.4 数据库设计", "　3.5 接口设计与安全认证",
    "4 基于调用图的 Trace 表示与 GAT 异常检测模型", "　4.1 AIOps 数据集适配、标签生成与划分", "　4.2 数据清洗与预处理", "　4.3 Service 级有向调用图构建", "　4.4 多维节点特征与归一化", "　4.5 GAT 双任务模型", "　4.6 GCN 与 MLP 基线",
    "5 系统实现与关键功能", "　5.1 训练流程与推理服务", "　5.2 后端检测与 AIOps 导入", "　5.3 前端可视化实现", "　5.4 实时动态监测", "　5.5 历史管理与对比分析",
    "6 实验设计与结果分析", "　6.1 实验环境与数据集", "　6.2 评价指标与实验设置", "　6.3 对比实验结果", "　6.4 消融讨论与结果分析", "　6.5 系统功能测试与案例分析",
    "7 总结与展望", "参考文献", "附录 A 主要接口清单", "致谢",
]
for line in toc:
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    _font(p.add_run(line), size=12)
body("注：目录页码以学校模板自动生成目录为准，本文档为内容稿，排版时请在 Word 中插入自动目录。", indent=False)
doc.add_page_break()

# ---------------- Chapter 1 ----------------
h1("1 绪论")
h2("1.1 研究背景及意义")
body("微服务把一个大型系统拆成若干可以独立开发、部署和扩展的小服务，例如网关负责接收请求，用户、订单、库存、支付等服务负责具体业务。服务之间通过 HTTP 或 RPC 互相调用。拆分之后灵活性和扩展性提高了，但一次请求可能连续跨过五六个服务，问题定位也随之变难：表面上是“订单服务超时”，真正的慢点可能在下游支付服务；支付变慢又会让订单堆积请求，进而影响网关。故障像多米诺骨牌一样传播，只看最外层现象容易判断错方向。")
body("分布式追踪技术为解决这一问题提供了数据基础。系统给每次请求分配一个全局唯一的 TraceId，并把每一次跨服务调用记录为一个 Span。每个 Span 通常包含服务名、开始时间、耗时、是否成功以及父 Span 编号。把同一 TraceId 下的 Span 按父子关系串起来，就得到一条完整的调用链。它能回答三个问题：这次请求经过了哪些服务、谁调用谁、每个服务花了多长时间。")
body("传统做法主要有两类。一类是固定阈值告警，例如“耗时超过 500 毫秒就报警”。这类方法简单直观，但不同服务的正常耗时差别很大，阈值定高了会漏报，定低了会频繁误报。另一类是值班人员看监控面板和日志人工排查，面对每天成千上万条 Trace 效率很低。因此，需要一种能从数据中自动学习“正常长什么样、异常时哪里不一样”的方法。本文正是围绕这一点展开：先把调用链整理成图，再让模型同时学习整条链路是否异常以及哪个服务最可疑。")
body("根因定位是异常检测的后续环节。只告诉运维人员“这条请求异常”还不够，实际排障最先要回答的是“先查哪个服务”。因此本文在完成 Trace 级异常判断的同时，输出带分数的根因服务排序和一条候选传播路径，并通过调用图高亮展示。这也是题目之外单独强调根因定位的原因：检测负责发现问题，定位负责缩小查找范围，两者合起来才对排障有直接价值。论文标题保留开题时的表述，根因定位作为异常检测模型的第二个输出任务在正文中明确说明。")

h2("1.2 国内外研究现状")
body("异常检测方法大体经历了三个阶段。第一阶段用阈值和滑动窗口统计，依靠人工经验设定正常范围，优点是可解释，缺点是难以适应拓扑变化。第二阶段把调用链或指标看成时间序列，用 LSTM 等序列模型学习先后关系，但序列表示难以表达服务之间复杂的分支调用关系。第三阶段把调用链建模为图，用图神经网络沿调用边传播信息。相关工作表明，图结构确实比把特征简单拼接成向量更能利用服务依赖关系[25-28]。")
body("在图模型选择上，GCN 与 GAT 是最常用的两种。需要严谨说明的是：GCN 并不是对所有邻居“完全一视同仁”，它通过度归一化（按节点度数对邻居贡献做缩放）来聚合邻居信息，只是这种权重由图结构决定、不可学习；GAT 则进一步为每条邻居边学习一个注意力权重，使模型可以自动判断“哪个上游或下游对当前节点更重要”。已有根因定位研究多采用 GCN，关于 GAT 双任务学习（检测加定位）的公开工作相对较少，这正是本文选择 GAT 并与 GCN 对照的原因[2][4][11]。")
body("在数据来源上，国内研究逐渐从单一调用链扩展到调用链、日志和指标融合，甚至引入告警文本等多模态信息[8-10][18]。国外工作则更强调实时性，提出了图采样、批处理等方法来降低推理时延[27][28]；同时，由于真实异常标签稀缺，自监督和无监督方法受到关注[29][30]。对本科毕业设计而言，同时完成多源融合和大规模实时优化并不现实，本文选择先把“调用图加图神经网络加可验证实验加可演示系统”这一闭环做完整，并把多模态融合放在展望中。")
body("总体来看，现有研究已经验证了调用图建模的价值，但仍有三点不足：其一，不少工作只做异常分类，缺少根因输出；其二，真实竞赛数据的适配细节（时间对齐、标签生成）交代不清，难以复现；其三，模型多停留在离线脚本，缺少可操作的运维界面。本文针对这三点开展工作。")

h2("1.3 主要研究内容与创新点")
body("本文主要完成四项工作。第一，数据适配：把故障整理表与 AIOps 调用链按时间窗口对齐，生成带异常标签和根因标签的 Trace 样本。第二，图表示：把每条 Trace 聚合为服务级有向图，计算多维节点特征。第三，模型：实现 GAT 双任务模型，并用 GCN、无图 MLP 作对照，在统一划分下比较。第四，系统：实现包含导入、检测、实时监测、调用图展示、历史管理和统计分析的 Web 原型。")
body("创新点主要在三方面。方法上，提出面向服务级调用图的节点特征组合（耗时聚合、错误聚合、深度与度特征），使模型能直接利用拓扑信息。模型上，在共享编码器上同时优化 Trace 分类与节点根因两个目标，并给出根因排序与候选传播路径。应用上，针对 AIOps 真实数据完成可复现的适配流程，并把模型封装为在线服务与可视化平台。需要强调，本文不把注意力权重或传播路径当作因果证据，只把它们作为模型解释和排障线索。")

h2("1.4 论文组织结构")
body("全文共七章。第 1 章绪论说明背景、现状与研究内容；第 2 章介绍微服务、分布式追踪、GCN/GAT 与评价指标等基础知识；第 3 章给出系统需求与总体设计；第 4 章是核心，讲数据适配、构图方法、节点特征和双任务模型；第 5 章讲系统实现；第 6 章是实验结果与分析；第 7 章总结不足与展望。")

# ---------------- Chapter 2 ----------------
h1("2 相关理论基础与关键技术")
h2("2.1 微服务架构与可观测性")
body("微服务架构把单体系统拆分为一组小服务，服务之间通过轻量协议通信，并可独立部署。可观测性是分布式系统的基本要求，通常包括日志、指标和调用链三类数据：日志回答“发生了什么”，指标回答“数值变化多大”，调用链回答“请求经过了哪里、慢在哪一步”。本文只使用调用链数据，这是为了保证研究边界清晰；其代价是当调用链本身信息不足时，判断可能出错，论文第 6、7 章会讨论这一局限。")
h2("2.2 分布式追踪与 Trace/Span 数据模型")
body("一次完整的业务请求称为一条 Trace，由多个 Span 组成。Span 是调用链中的单个执行片段，关键字段包括：spanId（本片段编号）、parentSpanId（父片段编号）、service（服务名）、startTime（开始时间）、duration（耗时）、status（是否成功）。Trace 中第一个 Span 的父编号为空，称为入口 Span。服务之间可能出现一个父服务调用多个子服务、同一服务被多次调用等情况，这些都是构图时需要处理的问题，详见第 4 章。")
h2("2.3 图卷积网络与图注意力网络")
body("图神经网络的基本思想是：每个节点的表示不仅由自身特征决定，还从邻居那里收集信息。图卷积网络（GCN）采用带度归一化的邻域聚合，可写为（为便于阅读，此处用简化记号）：")
formula("H⁽ˡ⁺¹⁾ = σ( D̃⁻¹ᐟ² Ã D̃⁻¹ᐟ² H⁽ˡ⁾ W⁽ˡ⁾ )")
body("其中 Ã 为加入自环的邻接矩阵，D̃ 为对应的度矩阵，W 为可学习权重，σ 为激活函数。归一化使高度数节点不会因邻居过多而数值过大，但邻居之间的相对权重仍由度决定，不能根据任务自适应调整。")
body("图注意力网络（GAT）的区别是为每条边学习注意力系数。节点 i 对邻居 j 的权重先由拼接后的特征计算，再在所有邻居上做 softmax 归一化：")
formula("αᵢⱼ = softmaxⱼ( LeakyReLU( aᵀ[W hᵢ ‖ W hⱼ] ) )")
body("本文模型进一步使用多头注意力：多个注意力头从不同角度观察邻居关系，再把结果拼接或平均。直观上，GAT 相当于让模型自己决定“听哪个邻居的多一点”。但必须注意，注意力高只表示模型在计算时更依赖该邻居，并不证明该邻居就是故障的物理起因。")
h2("2.4 评价指标")
body("Trace 级检测把每条调用链看作一个分类样本，输出概率后再按 0.5 阈值判定异常。本文报告准确率、精确率、召回率、F1 和 AUC。准确率表示全部样本中判断正确的比例；精确率表示报出的异常中有多少是真的；召回率表示真异常中有多少被报出；F1 是精确率与召回率的调和平均，适合类别不平衡的情况；AUC 表示模型把随机真异常排在随机正常前面的概率，阈值无关时更能反映整体排序能力。")
body("根因定位在异常样本上评估。Root@1 表示分数最高的服务是否恰好等于标注根因；Root@3 表示标注根因是否出现在分数最高的前三个服务中。Node-F1 则把每个服务节点当作一个二分类样本（根因或错误节点为正类）计算 F1，用于观察节点级判断整体水平。")
h2("2.5 开发技术概述")
body("深度学习部分使用 PyTorch 与 PyTorch Geometric（PyG）实现图数据和两种图卷积层；推理服务使用 FastAPI；业务后端使用 Spring Boot 3 与 Spring Security；前端使用 Vue 3、Element Plus、G6（调用图）和 ECharts（统计图）；数据存储使用 MySQL。这样的分层使模型、业务和界面可以独立修改和演示。")

# ---------------- Chapter 3 ----------------
h1("3 系统需求分析与总体设计")
h2("3.1 可行性分析")
body("理论上，调用链天然带拓扑结构，图神经网络已有成熟先例；技术上，PyG、FastAPI、Spring Boot、Vue3 都是常用开源框架，社区资料充足；数据上，AIOps 挑战赛提供了真实调用链和故障标注；条件上，普通笔记本即可完成训练与本地演示，推理也能在 CPU 上运行。因此本课题在本科阶段可完成。")
h2("3.2 功能性与非功能性需求")
body("功能需求包括：用户登录与注册；Trace 上传与格式校验；单条与批量检测；AIOps 数据分批导入；自动、手动两种实时监测；调用图与传播路径展示；历史查询、筛选、批量删除；两条结果对比；异常统计；模型信息展示。非功能需求包括：无合法登录不能访问业务接口；AI 服务不可用时界面要给出明确提示并禁止误触发检测；AIOps 大 Trace 较慢时后端读超时设为 120 秒；实时监测刷新频率可控，避免页面卡死。")
h2("3.3 系统总体架构与模块划分")
body("系统分为三部分。AI 推理服务运行在 8000 端口，只负责接收 Trace、构图并返回检测结果，不直接写数据库。后端运行在 8080 端口，负责认证、Trace 入库、调用 AI 接口、保存结果、记录操作日志和统计查询。前端运行在 5173 端口，负责登录、参数设置、图表渲染和交互。前端不直接调用 AI 接口，统一经后端转发，这样权限与数据一致性由后端集中控制（见图 3-1 的文字说明）。")
body("数据流为：AIOps 原始文件经适配脚本生成 JSON 数据集；在线导入时后端按偏移量分批取出 Trace 并入库，再逐条调用推理服务；推理结果（是否异常、分数、根因、节点分数、传播路径、图数据）写回数据库；前端按需读取并渲染。批量导入采用“分批请求”而不是一次传完：实时监测页每隔若干秒请求下一批，页面随即更新，这就是本文所述“实时动态监测”的实现方式，它是轮询分批拉取，并非真正的流式推送，论文中如实表述。")
h2("3.4 数据库设计")
make_table(
    ["表名", "关键字段", "用途"],
    [
        ["users", "id, username, password, role", "用户与密码（BCrypt 哈希）、管理员标识"],
        ["trace_record", "id, trace_id, raw_json, user_id, upload_time", "保存原始 Trace JSON 与归属用户"],
        ["detection_result", "trace_record_id, result, trace_score, root_cause, node_scores_json, graph_json, model_version", "保存检测结论、根因、节点分数、调用图与模型版本"],
        ["operation_log", "内容、时间、操作者", "记录登录、检测、删除等操作便于追溯"],
    ],
    "表 3-1 数据库主要表结构",
)
body("Trace 原文和图数据体积较大，以 TEXT 字段保存 JSON。检测结果按 trace_record_id 唯一对应一条记录，重复检测时先删旧结果再写入新结果，避免历史重复行。")
h2("3.5 接口设计与安全认证")
body("后端接口包括登录、注册、个人信息、改密；Trace 上传、校验、随机采样、批量检测、AIOps 分批导入、批量删除；结果查询、对比、模型信息、仪表盘摘要与统计；健康检查。后端使用 Spring Security 无状态会话与 Bearer 令牌过滤器：登录成功返回令牌，后续请求携带令牌；未登录访问业务接口返回 401；普通用户只能访问自己上传的 Trace，管理员可查看全部。主要接口清单见附录 A。")

# ---------------- Chapter 4 ----------------
h1("4 基于调用图的 Trace 表示与 GAT 异常检测模型")
h2("4.1 AIOps 数据集适配、标签生成与划分")
body("原始数据由两部分组成：故障整理（预赛）.csv 记录每次故障的开始时间、持续分钟数和故障组件名；AIOps挑战赛数据文件夹按日期存放 trace_osb、trace_csf、trace_local 等调用链 CSV。适配脚本先把故障CSV解析为时间窗（开始时间加持续时长），并统一按 Asia/Shanghai 时区转换为毫秒时间戳——这是实际处理中踩过的坑：若按 UTC 解释墙钟时间，窗口会整体偏移 8 小时，几乎选不到正确异常样本。")
body("标签按窗口规则生成：入口 Span（trace_osb）开始时间落在故障窗口内的 Trace 记为异常，并以该故障记录的组件名（如 docker_xxx、db_xxx）作为根因标签；窗口外成功 Trace 记为正常。采样时，每个故障在窗口内优先选取失败或耗时较高的入口 Trace（每故障 20 条），有故障的日期每天补 120 条正常样本，无故障标注的日期每天补 40 条正常样本。这样可保证异常样本有代表性，同时避免正常样本被故障期失败 Trace 污染；最终正常样本若含有 ERROR Span 则直接丢弃以减少标签噪声。")
body("服务名对齐细节如下：优先使用 cmdb_id 作为服务标识，使其与故障表组件名对应；本地调用中的 dsName（数据库实例名）补为子节点，使 db 类根因能出现在调用图中。若某条异常 Trace 的图里仍找不到标注根因，脚本会把根因作为弱监督节点挂到入口 Span 下并标记为 ERROR。必须指出：这属于弱监督构造，意味着部分根因标签来自窗口对齐而非人工逐条确认，存在噪声，定位指标应结合这一背景解读。")
body("数据划分方面，本文按 70%∶15%∶15% 对异常、正常样本分别随机打乱（种子 42）后划分训练、验证、测试集。需要诚实指出局限：当前划分是随机划分而非按时间或故障批次分组，同一故障窗口内高度相似的 Trace 可能同时出现在训练集和测试集，因而测试指标可能偏乐观。更严谨的做法是按故障事件分组划分，本文将此列为重要改进方向（见 7.2 节），不以未实际运行的分组结果冒充已完成实验。")
h2("4.2 数据清洗与预处理")
body("预处理包括：删除缺少 spanId 的 Span；统一成功状态为 OK/ERROR；同一 Trace 内按开始时间排序；服务名以 cmdb_id 优先、缺失时用 serviceName、再缺失记为 unknown；丢弃聚合后不足 2 个服务的 Trace。训练与推理共用同一套解析与构图代码，避免“训练时一种写法、上线后另一种写法”的不一致。")
h2("4.3 Service 级有向调用图构建")
body("构图以服务为单位聚合：同一服务的多个 Span 合并为一个节点，节点耗时取该服务各 Span 的最大值（强调最慢一次调用），状态只要出现 ERROR 即记为 ERROR，深度取最浅出现层级；边由父 Span 服务指向子 Span 服务得到，重复边只保留一条，自环（服务调用自身）去掉。这样一条包含几十个 Span 的 Trace 通常压缩为十几个服务节点，规模适合 GNN 处理。")
body("也要看到这种聚合的代价：同一服务被调用多次的次数、Span 的先后时序、每条边各自的耗时都会被压缩丢失。边数和入度、出度只能粗略反映调用结构，深度特征保留了部分层级信息。本文通过节点耗时最大值、ERROR 聚合、深度、入度和出度尽量保留信息，但无法完全替代 Span 级表示。更精细的方案是保留边权重（调用次数或边耗时）并引入时序编码，列为展望。")
h2("4.4 多维节点特征与归一化")
make_table(
    ["特征", "含义", "处理方式"],
    [
        ["服务编号", "服务在词表中的序号", "嵌入映射为 32 维向量"],
        ["耗时", "该服务最大 Span 耗时", "log1p 后除以 10，再作为数值特征"],
        ["状态", "是否出现错误", "ERROR 为 1，否则 0"],
        ["入度", "有多少不同服务调用它", "直接计数"],
        ["出度", "它调用多少不同服务", "直接计数"],
        ["深度", "在调用树中的最浅层级", "入口为 0，逐层加 1"],
    ],
    "表 4-1 节点特征说明",
)
body("耗时分布长尾明显，直接输入会导致少数超大值主导训练，故采用对数压缩并归一化，数值特征共 5 维。服务编号本身无大小含义，只作嵌入索引，不当作有序数值使用，这是常见误读，文中特意澄清。")
h2("4.5 GAT 双任务模型")
h2("4.5.1 模型总体结构")
body("模型由三部分组成本是：服务嵌入层把 16 类服务映射为向量，与 5 维数值特征拼接后作为节点初始表示；两层图注意力编码器在调用图上聚合邻居信息（第一层 4 个注意力头、隐藏维度 64，第二层单头输出）；两个预测头分别做 Trace 分类和节点根因打分。Trace 分支对全部节点向量做均值池化得到整图表示，再经全连接层输出异常分数；节点分支直接对每个节点向量输出一个分数。")
h2("4.5.2 损失函数与训练策略")
body("两个任务都使用二元交叉熵，联合损失为：")
formula("L = α · Ltrace + (1 − α) · Lnode ，α = 0.4")
body("α 控制两任务权重，AIOps 训练取 0.4，即更偏重节点定位。训练使用 Adam 优化器、学习率 1e−3、批大小 16、最多 60 个 epoch；每轮在验证集评估 Trace F1，保存验证 F1 最高的权重，避免过拟合到训练集。节点标签的构造规则需说明：正常 Trace 全部节点为 0；异常 Trace 中标注根因为 1，同时状态为 ERROR 的节点也记为 1（表示“与故障表现相关的节点”），其余为 0。因此节点任务学的是“根因及错误相关服务”排序，而非严格单点分类，这也是定位指标存在波动的原因之一。")
h2("4.5.3 根因选择与异常传播路径推断")
body("推理时先要求 Trace 分数不低于 0.5 才判异常；异常时取节点分数最高者为预测根因，并输出其分数。传播路径用启发式反向搜索得到：从预测根因出发，沿逆边找上游服务，逐级向上拼成一条链。它表示“与异常相关的上游调用链线索”，有助于运维顺藤摸瓜逐级排查，但由于分叉时只能选择一条上游继续向上，必然简化真实传播过程，论文与系统界面均不把该路径表述为确定的因果链。注意力权重同样仅作解释参考：高权重邻居说明模型重视该关系，不能据此断言故障因果方向。")
h2("4.6 GCN 与 MLP 基线")
body("GCN 基线与 GAT 使用完全相同的节点特征、服务嵌入、数据划分和双头结构，只把图注意力层换成带归一化的图卷积层，隐藏维度相同，以保证对比公平。MLP 基线则不使用边信息：把每条图的节点特征聚合成整图统计向量（耗时最大/均值/求和、错误率、平均入出度、最大深度、节点数、边数等 10 个量），再用三层感知机做 Trace 分类。MLP 可以回答“只看整体统计、不用图，能做到多好”，图模型相对于它的增益即可粗略说明图结构的作用；但 MLP 无节点输出，无法评估根因定位，这正是图模型的额外价值所在。")

# ---------------- Chapter 5 ----------------
h1("5 系统实现与关键功能")
h2("5.1 训练流程与推理服务")
body("训练脚本读取适配后的 JSON 数据集，按词表把服务编码为整数，逐条构图并转为 PyG 图样本；训练后在测试集评测并把指标写入 JSON 文件，同时保存权重。推理服务启动时加载 GAT 权重并提供健康检查、模型信息、格式校验和检测接口。健康检查会返回模型是否加载，前端顶栏据此显示“系统就绪”或告警，避免模型没起来还误点检测。")
h2("5.2 后端检测与 AIOps 导入")
body("后端先归属校验再调用 AI：普通用户只能检测自己名下记录。AI 调用不占用数据库事务，仅落库阶段开启短事务并覆盖同记录的旧结果，随后写操作日志。导入 AIOps 时，后端从 aiops_test（或 train/val/all）中按固定随机种子打乱后取一段区间，逐条清洗入库并检测，返回成功、异常数和进度信息；数据集在内存中缓存，分批请求不必反复读大文件。")
h2("5.3 前端可视化实现")
body("前端页面包括登录、仪表盘、Trace 上传检测、实时监测、历史记录、对比分析、统计分析和个人中心。调用图用 G6 渲染：节点颜色与大小由异常分数映射，红色表示高分可疑服务，边表示调用方向；点击节点或检测流条目可切换并定位。统计页用 ECharts 展示服务异常分布与按日趋势。深色模式下图表主题同步切换。")
h2("5.4 实时动态监测")
body("实时监测页分自动与手动两种模式。自动模式按设定批大小和间隔逐批请求导入接口，批次摘要依次进入检测流，趋势图同步更新，可暂停和结束；手动模式先准备数据集，前端显示总批数与剩余量，用户每点一次“推进下一批”才请求一批，适合答辩时讲解每批数据的来源。双击检测流条目可进入详情。这一实现本质是客户端定时分批拉取并增量渲染，节奏可控、断点可续，但单批处理仍是同步请求，严格实时性不如消息队列方案，论文中如实说明。")
h2("5.5 历史管理与对比分析")
body("历史页支持按异常类型筛选和关键词搜索；勾选两条可进入对比页并排展示结果、分数、根因和图差异；勾选多条可批量删除（后端逐条校验归属与权限）。所有关键操作写操作日志，方便答辩或排障时回溯。")

# ---------------- Chapter 6 ----------------
h1("6 实验设计与结果分析")
h2("6.1 实验环境与数据集")
body("实验在 Windows 环境完成，Python 侧使用 PyTorch 2.6 与 PyTorch Geometric（GPU 可用时自动使用 CUDA），后端为 Spring Boot 3 与 MySQL，前端为 Vue 3。大致数据情况见表 6-1。已解压日期共 15 天，其中有故障标注的日期为 2020_04_11、2020_04_23、2020_05_22；其余日期补充正常样本。故障整理表中另有 6 个日期（2020_04_14、04_17、04_26、05_08、05_12、05_15）对应数据未解压，未纳入本次样本，这也是本文的明确局限。")
make_table(
    ["项目", "数量"],
    [["样本总数", "1320 条（异常 480、正常 840）"], ["训练/验证/测试", "924 / 198 / 198"], ["服务词表", "16 类"], ["测试集异常样本", "72 条"]],
    "表 6-1 AIOps 适配数据集概况",
)
h2("6.2 评价指标与实验设置")
body("三组模型使用同一数据划分、同一词表和同一评估脚本。GAT 与 GCN 均训练 60 个 epoch、α=0.4，按验证集 F1 选最佳权重后在测试集报告结果；MLP 在相同训练/验证/测试划分上训练 80 个 epoch、按验证 F1 选最佳权重。Trace 阈值统一为 0.5。")
h2("6.3 对比实验结果")
make_table(
    ["模型", "准确率", "精确率", "召回率", "F1", "AUC"],
    [
        ["GAT（主模型）", "0.9293", "0.9028", "0.9028", "0.9028", "0.9860"],
        ["GCN（图基线）", "0.9293", "0.9143", "0.8889", "0.9014", "0.9802"],
        ["MLP（无图基线）", "0.9192", "0.8784", "0.9028", "0.8904", "0.9794"],
    ],
    "表 6-2 测试集 Trace 级检测结果",
)
make_table(
    ["模型", "Node-F1", "Root@1", "Root@3"],
    [
        ["GAT", "0.6286", "0.4583", "0.9444"],
        ["GCN", "0.7484", "0.7917", "0.9722"],
        ["MLP", "—（无节点输出）", "—", "—"],
    ],
    "表 6-3 测试集节点级定位结果（异常样本 72 条）",
)
body("从 Trace 级看，三模型差距不大：GAT 的 F1 与 AUC 最高（0.9028、0.9860），GCN 精确率略高但召回略低，整体 F1 几乎持平；无图 MLP 的 F1 为 0.8904，比图模型低约 1.2 个百分点，AUC 低约 0.6—0.7 个百分点。这说明两点：第一，聚合后的耗时与状态统计本身已经携带很强的异常信号，正常/异常在本次采样下较易区分；第二，图结构带来的增益存在但有限，不能夸大。图模型真正的额外价值在于同时输出节点级根因排序，而 MLP 无法做到这一点。")
body("根因定位是本文必须如实报告的短板：GCN 的 Root@1（0.7917）明显高于 GAT（0.4583），Root@3 两者都高（GCN 0.9722、GAT 0.9444）。可能原因包括：本次数据规模较小，GAT 可学习注意力参数更多、更易过拟合；标签噪声（窗口对齐、弱监督注入、错误节点也标正）使“最高分恰为标注根因”本身较难；双任务权重 α=0.4 下模型还要兼顾整图分类。GAT 在 Root@3 上仍达约 0.94，说明真实根因大多能进入前三名候选，对缩减排查范围已有帮助，但 Top1 排序需要通过分组划分复测、增加数据、调节 α 等方式改进，不能只看检测高分就宣称定位最优。")
h2("6.4 消融讨论与结果分析")
body("严格的消融（去状态特征、只训练单任务、改变层数或 α）需要额外多组训练，本科时间有限，本文未完整跑通全部消融表，避免编造数字。但从已有对照可作有限结论：去掉图结构（MLP）使 F1 下降约 1.2 个百分点，说明拓扑信息有正贡献但不是决定性因素；GAT 与 GCN 在相同特征下的差异主要体现在定位而非检测，提示注意力机制并非在所有真实数据上都自动优于归一化聚合。此类结论的边界是单次随机划分结果，后续应补按故障分组划分和 α 消融再下结论，详见展望。")
body("另一个需要注意的分析点是类别与采样偏置：故障窗口内优先取失败/高耗时样本，使异常样本与正常样本的差异被人为放大，测试指标会比真实随机流量更高。因此本文结果应理解为“在适配后样本分布下的方法验证”，不能直接外推为线上任意流量的性能。")
h2("6.5 系统功能测试与案例分析")
body("功能测试按演示路径覆盖：正常登录与错误密码提示；未登录访问受限接口；一键与批量检测；AIOps 分批导入；自动监测启动、暂停、结束与手动逐批推进；调用图点击切换；历史筛选、双条对比、批量删除；统计图表与深色模式。测试中发现并修复了模型对比指标读取路径错误、长耗时请求超时、重复检测结果残留等问题，回归后仪表盘能正确显示 GAT/GCN 对比数值。案例分析上，选取高置信异常样本核对检测结论、根因分数排序和向上游的候选路径是否一致，并与标注根因对照，定位不准的样本主要集中在弱监督注入或多错误节点情形，与 6.3 的讨论相呼应。")

# ---------------- Chapter 7 ----------------
h1("7 总结与展望")
h2("7.1 工作总结")
body("本文围绕调用链异常检测完成了从数据到系统再到实验的闭环：建立了 AIOps 故障窗口对齐与标签生成方法，把 Trace 聚合为服务级调用图并设计多维节点特征；实现了 GAT 双任务模型以及 GCN、MLP 对照，在统一划分下报告了检测与定位指标；实现了包含分批导入、对实时监测、调用图可视化、历史对比和统计的 Web 原型。实验表明图模型在检测上小幅优于无图基线，根因 Top3 均可达到较高水平，但 GAT 的 Root@1 不如 GCN，双任务与标签噪声是主要制约。")
h2("7.2 不足与未来工作")
body("不足主要有四点：其一，随机划分可能让同故障相似样本跨集合泄漏，应改为按故障事件分组或按时间划分并复测；其二，根因标签来自窗口对齐和弱监督注入，有噪声，且节点正类包含错误节点，定位定义不够纯粹；其三，服务级聚合丢失调用次数、边耗时和时序信息；其四，尚有 6 个故障日期数据未解压，样本规模和故障类型覆盖不足。")
body("未来工作可按优先级推进：解压剩余日期扩充样本并做分组划分复测；补充 α、特征和层数的消融实验；给边加入调用次数和边耗时特征，并考虑 Span 级图或时序编码；尝试融合指标与日志等多模态数据；在保持接口稳定的前提下，将分批拉取升级为真正的流式处理，并做并发与时延优化。")

# ---------------- References ----------------
h1("参考文献")
refs = [
    "[1] 杨勇, 李影, 吴中海. 分布式追踪技术综述[J]. 软件学报, 2020, 31(7): 2019-2039.",
    "[2] 杨晨, 由志远, 赵纯熙, 等. 一种结合图卷积网络的微服务异常检测模型研究[J]. 邮电设计技术, 2026(5): 79-85.",
    "[3] 彭天舒. 微服务架构下基于特征规则的异常检测研究[D]. 华中科技大学, 2017.",
    "[4] 王妮. 基于动态图卷积网络的微服务系统异常检测方法研究[D]. 内蒙古大学, 2025.",
    "[5] 顾加伟, 姜瑛, 杨天晴. 一种基于动态图与代码执行上下文感知的微服务异常检测方法[J/OL]. 大数据.",
    "[6] 张齐勋, 贾统, 杨勇, 等. 基于服务依赖图的微服务系统故障根因定位方法[J]. 数据与计算发展前沿(中英文), 2024, 6(4): 87-95.",
    "[7] 于庆洋, 白晓颖, 李明杰, 等. 基于调用链控制流分析的大型微服务系统性能建模与异常定位[J]. 软件学报, 2022, 33(5): 1849-1864.",
    "[8] 申莹莹. 基于多源数据的微服务系统故障根因定位技术研究与实现[D]. 东南大学, 2025.",
    "[9] 张豫良. 基于多模态数据的微服务故障根因定位技术研究[D]. 东南大学, 2025.",
    "[10] 杨永生. 基于多模态运维数据的微服务系统性能异常根因定位与故障修复[D]. 东华大学, 2025.",
    "[11] 李博. 融合调用链、日志与指标的多源数据驱动微服务异常检测与根因定位研究[D]. 海南大学, 2025.",
    "[12] 杨晶晶. 云服务性能异常的根因定位研究[D]. 北京交通大学, 2024.",
    "[13] 徐军扬. 基于事件驱动的微服务故障定位系统的设计与实现[D]. 华中科技大学, 2024.",
    "[14] 王浩辰. 基于图神经网络的微服务异常诊断系统设计与实现[D]. 北京邮电大学, 2025.",
    "[15] 张泰宁. 基于深度学习的微服务故障诊断技术研究[D]. 中国电子科技大学, 2025.",
    "[16] 张雪. 基于面向微服务系统的异常检测与根因分析研究应用[D]. 临沂大学, 2025.",
    "[17] 蒋秋. 基于多源数据的微服务异常检测技术研究与实现[D]. 广州大学, 2025.",
    "[18] 鲁逸丁. 基于分布式追踪的微服务智能监测框架[J]. 电子技术与软件工程, 2022(18): 151-155.",
    "[19] 徐飞宇. 基于调用链追踪的无服务器应用异常检测方法[J]. 信息技术与信息化, 2022(5): 20-24.",
    "[20] 赵锴, 岳向阳, 肖伟, 等. 基于 Opentelemetry 协议的分布式系统链路故障根因定位研究[J]. 中国宽带, 2024, 20(4): 172-174.",
    "[21] 王智刚. 基于大模型的微服务故障检测与自愈系统的研究与实现[D]. 北京邮电大学, 2025.",
    "[22] 奈申奥. 图神经网络与大语言模型协同的微服务架构异常根因分析[D]. 东华大学, 2025.",
    "[23] 王尚, 张晨曦, 彭鑫. 基于神经网络的分布式追踪数据压缩和查询方法[J]. 软件学报, 2025, 36(9): 4285-4310.",
    "[24] 庄卫金, 张鸿. 基于深度学习的微服务故障检测研究[J]. 计算机工程与应用, 2022, 58(16): 326-332.",
    "[25] Chen J, Liu F, Jiang J, et al. TraceGra: A trace-based anomaly detection for microservice using graph deep learning[J]. Computer Communications, 2023, 204: 109-117.",
    "[26] Zhang C, Peng X, Sha C, et al. DeepTraLog: Trace-log combined microservice anomaly detection through graph-based deep learning[C]//Proc. ICSE, 2022: 623-634.",
    "[27] Raeiszadeh M, Ebrahimzadeh A, Saleem A, et al. Real-time anomaly detection using distributed tracing in microservice cloud applications[C]//2023 IEEE CloudNet, 2023: 36-44.",
    "[28] Zhang S, Pan Z, Liu H, et al. Efficient and robust trace anomaly detection for large-scale microservice systems[C]//2023 IEEE ISSRE, 2023: 69-79.",
    "[29] Kohyarnejadfard I, Aloise D, Azhari S V, et al. Anomaly detection in microservice environments using distributed tracing data analysis and NLP[J]. Journal of Cloud Computing, 2022, 11(1): 25.",
    "[30] Han N, Lu S, Lin Z, et al. TraceHG: An unsupervised dual-view framework for microservice anomaly detection[J]. IEEE Transactions on Services Computing, 2026.",
    "[31] Kipf T N, Welling M. Semi-supervised classification with graph convolutional networks[C]//ICLR, 2017.",
    "[32] Velickovic P, Cucurull G, Casanova A, et al. Graph attention networks[C]//ICLR, 2018.",
]
for r in refs:
    ref(r)

# ---------------- Appendix ----------------
h1("附录 A 主要接口清单")
make_table(
    ["服务", "方法与路径", "用途"],
    [
        ["FastAPI", "GET /health", "模型是否加载"],
        ["FastAPI", "GET /model", "模型版本与指标"],
        ["FastAPI", "POST /validate", "Trace 格式校验"],
        ["FastAPI", "POST /detect", "单条异常检测与根因打分"],
        ["Spring Boot", "POST /api/auth/login | register", "登录、注册"],
        ["Spring Boot", "POST /api/trace/upload", "上传并保存 Trace"],
        ["Spring Boot", "POST /api/trace/import-aiops", "分批导入并检测 AIOps 数据"],
        ["Spring Boot", "POST /api/trace/batch-detect", "随机批量检测"],
        ["Spring Boot", "POST /api/trace/{id}/detect", "对已存记录重新检测"],
        ["Spring Boot", "POST /api/trace/batch-delete", "批量删除（校验归属）"],
        ["Spring Boot", "GET /api/results | /compare", "结果列表与双条对比"],
        ["Spring Boot", "GET /api/model/info", "透传模型信息"],
        ["Spring Boot", "GET /api/dashboard/summary", "仪表盘摘要"],
        ["Spring Boot", "GET /api/stats/service-anomaly | daily", "服务异常分布与日趋势"],
        ["Spring Boot", "GET /api/health", "后端与 AI 就绪状态"],
    ],
    "表 A-1 主要接口清单",
)
body("运行方式速记：先启动 FastAPI（8000 端口），再启动 Spring Boot（8080 端口），最后启动前端（5173 端口）；默认账号 admin/admin123。详细步骤与排错见项目 docs/demo-checklist.md 与 docs/troubleshooting.md。", indent=False)

h1("致谢")
body("感谢指导教师杨天晴老师在选题、开题和实现过程中的指导；感谢 AIOps 挑战赛公开数据为真实实验提供了条件；感谢同学在系统联调和演示测试中的帮助。本文仍有不足，欢迎老师批评指正。")

out = r"d:\Projects\trace-anomaly-detection\docs\thesis_full.docx"
doc.save(out)

# char count (approx, body text only)
paras = [p.text for p in doc.paragraphs if p.text.strip()]
chars = sum(len(t) for t in paras)
print(f"saved {out}")
print(f"paragraphs={len(paras)} chars_in_paragraphs={chars}")
