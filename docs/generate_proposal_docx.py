# -*- coding: utf-8 -*-
"""生成开题报告 Word 文档。"""
from __future__ import annotations

import re
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

doc = Document()
for section in doc.sections:
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin = Cm(2.8)
    section.right_margin = Cm(2.5)


def set_run_font(run, name="宋体", size=12, bold=False, west="Times New Roman"):
    run.bold = bold
    run.font.size = Pt(size)
    run.font.name = west
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:eastAsia"), name)
    rFonts.set(qn("w:ascii"), west)
    rFonts.set(qn("w:hAnsi"), west)


def add_title(text, size=16, bold=True, center=True, space_after=12, space_before=6, font="黑体"):
    p = doc.add_paragraph()
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run(text)
    set_run_font(run, name=font, size=size, bold=bold)


def add_heading_cn(text, size=14, space_before=14, space_after=8):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run(text)
    set_run_font(run, name="黑体", size=size, bold=True)


def add_subheading(text, size=12, space_before=10, space_after=6):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run(text)
    set_run_font(run, name="黑体", size=size, bold=True)


def add_body(text, indent=True, size=12):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(4)
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.74)
    run = p.add_run(text)
    set_run_font(run, name="宋体", size=size, bold=False)


def add_outline_line(text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run(text)
    set_run_font(run, name="宋体", size=12, bold=False)


def add_ref(text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Cm(0.74)
    p.paragraph_format.first_line_indent = Cm(-0.74)
    run = p.add_run(text)
    set_run_font(run, name="宋体", size=10.5, bold=False)


# ========== 标题 ==========
add_title("本科毕业设计（论文）开题报告", size=18)
add_title("基于调用链的微服务系统异常检测与根因定位研究", size=15, space_before=18, space_after=18)

# ========== 一 ==========
add_heading_cn("一、选题的目的、意义（理论意义、现实意义）")
add_subheading("1.1 选题目的")

add_body(
    "随着云计算与云原生技术的快速发展，微服务架构已成为构建大规模分布式应用的主流范式。"
    "与单体系统相比，微服务将业务拆分为大量可独立部署、独立演进的服务单元，在带来弹性扩展与敏捷交付优势的同时，"
    "也显著增加了系统运行态的复杂性：服务数量多、调用关系动态变化、故障传播路径隐蔽，"
    "传统依赖人工排查日志或单一指标阈值告警的运维方式已难以满足实时性与准确性要求。"
)

add_body(
    "分布式追踪（Distributed Tracing）技术通过记录一次请求在多个服务之间传递形成的调用链（Trace）及其子调用（Span），"
    "为运维人员提供了跨服务的可观测性基础。然而，海量 Trace 数据具有拓扑结构复杂、时序特征与状态特征交织、"
    "异常样本相对稀疏等特点，如何从调用链数据中自动识别异常请求，并进一步定位根因服务，"
    "成为智能运维（AIOps）领域亟待解决的关键问题。"
)

add_body(
    "图神经网络（Graph Neural Network, GNN）能够对非欧几里得结构数据进行端到端表示学习，"
    "天然契合微服务调用拓扑的建模需求。本课题拟以调用链为核心数据源，将 Trace 转换为 Service 级有向调用图，"
    "融合服务标识、响应耗时、状态码及拓扑结构等多维节点特征，采用图注意力网络（Graph Attention Network, GAT）"
    "实现 Trace 级异常判别与节点级根因定位的双任务学习；同时设计并实现集数据采集适配、模型推理、结果存储与可视化监测于一体的原型系统，"
    "并在 AIOps 挑战赛真实 Trace 数据上开展实验验证。"
)

add_body(
    "具体而言，本课题的选题目的可概括为："
    "（1）构建面向微服务调用链的图结构表示方法，使异常检测模型能够充分利用服务依赖关系；"
    "（2）设计基于 GAT 的双任务学习框架，同时完成异常检测与根因定位；"
    "（3）实现可演示的可视化分析平台，支持 Trace 上传/导入、批量检测、实时动态监测与调用图展示；"
    "（4）在真实 AIOps 数据上完成训练评估，形成可支撑毕业设计答辩与论文撰写的完整成果。"
)

add_subheading("1.2 选题的意义")
add_subheading("1.2.1 理论意义", size=12)

add_body("从理论层面看，本课题具有以下意义：")

add_body(
    "第一，丰富微服务异常检测的建模理论。既有研究多将调用链视为序列、树或扁平特征向量，对服务间依赖拓扑利用不足。"
    "本文将 Trace 抽象为 Service 级有向图，并定义节点特征与聚合规则，形成可复用的调用图表示范式，"
    "有助于推动“追踪数据—图结构—图学习”这一研究路径的系统化。"
)

add_body(
    "第二，探索图注意力机制在运维场景中的适用性。GAT 通过注意力权重自适应聚合邻居信息，"
    "能够刻画不同上游/下游服务对当前节点异常状态的差异化影响。将其用于 Trace 级与节点级联合优化，"
    "有助于验证双任务学习在根因定位中的有效性，并为后续引入动态图、多模态融合等方法提供基线与对照。"
)

add_body(
    "第三，促进 AIOps 与图机器学习交叉研究。异常检测与根因定位长期依赖规则引擎或浅层统计模型；"
    "将深度图学习引入真实运维数据集评估，可积累可复现的实验结论，丰富国内在“调用链 + GNN”方向的案例与方法讨论。"
)

add_subheading("1.2.2 现实意义", size=12)

add_body("从现实应用层面看，本课题具有明确的工程价值：")

add_body(
    "第一，提升故障发现与定位效率。微服务故障常表现为局部服务超时、错误码激增，并沿调用路径向上游传播。"
    "自动检测异常 Trace 并给出根因服务与传播路径，可缩短平均修复时间（MTTR），降低运维人力成本。"
)

add_body(
    "第二，契合真实运维数据场景。本课题基于 AIOps 挑战赛公开 Trace 与故障标注开展适配、训练与评测，"
    "避免仅依赖过于理想的模拟数据，使方法结论更接近真实生产环境的可迁移性需求。"
)

add_body(
    "第三，形成可落地的原型系统。通过 FastAPI 推理服务、Spring Boot 业务平台与 Vue3 可视化前端的分层实现，"
    "支持一键导入、实时监测、调用图绘制与统计分析，便于答辩演示与后续扩展（如告警接入、多租户管理等）。"
)

add_body(
    "第四，服务人才培养与课程实践。课题覆盖数据处理、深度学习、后端工程与前端可视化完整链路，"
    "有助于综合检验软件工程、人工智能与分布式系统相关能力。"
)

# ========== 二 ==========
add_heading_cn("二、选题的研究现状（理论渊源及演化、国外相关研究综述、国内相关研究综述）")
add_subheading("2.1 理论渊源及演化")

add_body("（1）分布式追踪与调用链可观测性")
add_body(
    "分布式追踪起源于对大规模分布式系统请求路径的观测需求。典型技术体系经历了从早期定制化埋点，"
    "到 OpenTracing/OpenTelemetry 等标准化协议，再到与日志、指标共同构成可观测性“三大支柱”的演化过程。"
    "杨勇等对分布式追踪技术进行了系统综述，指出追踪数据在性能分析、故障诊断中的基础地位[21]。"
    "调用链记录了 Span 之间的父子关系、服务名、耗时与状态等信息，为异常检测提供了结构化输入。"
)

add_body("（2）微服务异常检测与根因定位")
add_body(
    "早期微服务异常检测多依赖阈值规则、统计过程控制或传统机器学习，对复杂拓扑与级联故障刻画能力有限。"
    "随着深度学习发展，研究重点逐步转向：基于调用链控制流与性能建模的异常定位[25]、"
    "服务依赖图上的根因定位[26]、以及结合日志、指标的多源融合方法[14][15]。"
    "根因定位从“找到异常”进一步要求“解释异常”，成为 AIOps 的核心难点之一。"
)

add_body("（3）图神经网络在运维中的应用")
add_body(
    "图卷积网络（GCN）、图注意力网络（GAT）等模型能够在图结构上传播与聚合特征。"
    "将微服务调用关系建模为图后，节点可对应服务实例或服务类型，边可对应调用依赖。"
    "近年来，TraceGra[28]、DeepTraLog[29] 等工作表明，图深度学习在调用链异常检测上具有竞争力；"
    "国内亦出现结合图卷积的微服务异常检测模型研究[1]以及动态图卷积相关探索[6]。"
    "本课题正是在上述理论脉络上，聚焦“Service 级调用图 + GAT 双任务 + 真实 AIOps 数据 + 工程系统”的一体化研究。"
)

add_subheading("2.2 国外相关研究综述")

add_body("国外在 Trace 驱动的微服务异常检测方面起步较早，方法呈现多样化：")

add_body(
    "在图深度学习路线上，Chen 等提出 TraceGra，利用图深度学习对基于 Trace 的异常进行检测[28]；"
    "Zhang 等提出 DeepTraLog，将 Trace 与日志结合并通过图结构深度学习进行异常检测[29]。"
    "此类工作强调拓扑结构与深度表示的结合，为本课题采用 GAT/GCN 提供了直接参照。"
)

add_body(
    "在实时与大规模场景方面，Raeiszadeh 等研究了微服务云应用中基于分布式追踪的实时异常检测[30]；"
    "Zhang 等关注大规模微服务系统中高效鲁棒的 Trace 异常检测[33]。"
    "这些工作提示：工程系统不仅要有模型精度，还需考虑吞吐、时延与稳定性。"
)

add_body(
    "在特征与视角扩展方面，Kohyarnejadfard 等结合分布式追踪数据分析与 NLP 进行异常检测[31]；"
    "Han 等提出 TraceHG 无监督双视角框架[32]。总体来看，国外研究更强调方法创新与公开评测，"
    "但对“检测 + 根因 + 可视化平台”一体化实现的完整毕设型系统论述相对分散，这为本课题的系统实现留下空间。"
)

add_subheading("2.3 国内相关研究综述")

add_body("国内近年来围绕微服务异常检测与根因定位产出了大量学位论文与期刊成果，呈现以下特点：")

add_body(
    "其一，图模型成为重要技术路径。杨晨等研究结合图卷积网络的微服务异常检测模型[1]；"
    "顾加伟等探索动态图与代码执行上下文感知的异常检测[2]；王妮研究基于动态图卷积网络的方法[6]；"
    "王子斌将图神经网络与故障谱分析结合[15]。说明“图结构 + 深度学习”已成为国内主流方向之一。"
)

add_body(
    "其二，根因定位与多源数据融合受到持续关注。申莹莹、张豫良、杨永生、李博等分别从多源数据、多模态运维数据角度研究故障根因定位[4][5][13][14]；"
    "张齐勋等提出基于服务依赖图的根因定位方法[26]。这表明仅做 Trace 二分类已不足，根因可解释性同样关键。"
)

add_body(
    "其三，系统实现与工程落地并重。王浩辰完成基于图神经网络的微服务异常诊断系统设计与实现[3]；"
    "张雪、蒋秋、张泰宁等从检测、诊断到应用落地开展研究[7][8][10]；"
    "亦有工作探索大模型辅助故障检测与自愈[9]、GNN 与大语言模型协同根因分析[12]。"
)

add_body(
    "其四，追踪与链路故障定位的工程实践不断丰富。赵锴等基于 OpenTelemetry 协议研究链路故障根因定位[18]；"
    "鲁逸丁提出基于分布式追踪的智能监测框架[19]；徐飞宇研究无服务器场景下基于调用链追踪的异常检测[20]；"
    "于庆洋等从调用链控制流角度进行性能建模与异常定位[25]。"
)

add_body(
    "综合国内外现状可知：调用链图学习具有明确研究价值，但在真实公开 Trace 数据集上完成"
    "“双任务模型—对比实验—可视化监测系统”闭环的本科毕设成果仍具挑战。本课题据此确定研究切入点。"
)

# ========== 三 ==========
add_heading_cn("三、论文（设计）主要内容（提纲）")

for line in [
    "摘要",
    "1 绪论",
    "1.1 研究背景及意义",
    "1.1.1 研究背景",
    "1.1.2 研究意义",
    "1.1.3 国内外研究现状",
    "1.2 主要研究内容及创新点",
    "1.2.1 主要内容",
    "1.2.2 创新点",
    "1.3 论文组织结构",
    "2 相关理论基础与关键技术",
    "2.1 微服务架构与可观测性",
    "2.2 分布式追踪与 Trace/Span 数据模型",
    "2.3 图神经网络基础（GCN/GAT）",
    "2.4 异常检测与根因定位评价指标",
    "2.5 相关开发技术（PyTorch Geometric、FastAPI、Spring Boot、Vue3）",
    "3 基于调用图的 Trace 表示方法",
    "3.1 Trace 数据清洗与标准化",
    "3.2 Service 级有向调用图构建",
    "3.3 多维节点特征设计与归一化",
    "3.4 AIOps 真实数据集适配与划分",
    "4 基于 GAT 的异常检测与根因定位模型",
    "4.1 整体模型结构",
    "4.2 服务嵌入与图注意力编码",
    "4.3 Trace 级与节点级双任务学习",
    "4.4 损失函数与训练策略",
    "4.5 根因服务与异常传播路径推断",
    "4.6 与 GCN 基线的对比设计",
    "5 系统需求分析与总体设计",
    "5.1 可行性分析与需求概述",
    "5.2 系统总体架构",
    "5.3 功能模块设计（检测、导入、实时监测、统计、权限）",
    "5.4 数据库设计",
    "5.5 接口设计",
    "6 系统实现与关键功能",
    "6.1 模型训练与推理服务实现",
    "6.2 后端业务与检测流程实现",
    "6.3 前端可视化与调用图展示",
    "6.4 AIOps 数据导入与实时动态监测",
    "6.5 历史管理、批量删除与对比分析",
    "7 实验设计与结果分析",
    "7.1 实验环境与数据集",
    "7.2 评价指标",
    "7.3 GAT 与 GCN 对比实验",
    "7.4 消融实验与结果讨论",
    "7.5 系统功能测试",
    "8 总结与展望",
    "8.1 工作总结",
    "8.2 不足与展望",
    "参考文献",
    "附录",
    "致谢",
]:
    add_outline_line(line)

# ========== 四 ==========
add_heading_cn("四、拟研究的主要问题、重点和难点")
add_subheading("4.1 主要问题")

add_body("（1）如何将原始调用链稳定地转换为可学习的图结构？")
add_body(
    "真实 Trace 往往包含大量 Span、重复服务节点与复杂父子关系。"
    "需要研究 Service 级聚合规则（如耗时取最大、状态存在 ERROR 则标记异常）、边的构建方式以及异常标签与根因标签的对齐方法，"
    "保证图构建过程可复现、可批处理。"
)

add_body("（2）如何同时完成异常检测与根因定位？")
add_body(
    "仅输出 Trace 是否异常不足以支撑运维决策。"
    "需要在统一编码器上设计 Trace 分类头与节点分类头，并通过加权损失进行联合训练，"
    "使模型在提升检测精度的同时尽可能指出根因服务。"
)

add_body("（3）如何在真实 AIOps 数据上验证有效性并完成系统落地？")
add_body(
    "需要解决原始竞赛数据格式异构、时区与故障窗口对齐、样本不平衡等问题，"
    "并实现从训练评估到在线推理、可视化监测的完整链路。"
)

add_subheading("4.2 研究重点")

add_body(
    "（1）调用图表示与特征工程。重点设计能够刻画服务角色与局部拓扑的节点特征"
    "（服务编码、归一化耗时、状态、入度/出度、深度等），为后续图学习提供高质量输入。"
)

add_body(
    "（2）GAT 双任务模型。重点实现两层多头图注意力编码、全局池化图分类与节点级根因预测，并与 GCN 进行公平对比。"
)

add_body(
    "（3）可视化监测系统设计。重点实现检测结果的调用图绘制、异常传播路径展示、"
    "实时分批监测（自动/手动）以及历史管理能力，保证答辩演示完整流畅。"
)

add_subheading("4.3 研究难点")

add_body(
    "（1）真实数据噪声与标注对齐。故障标注与 Trace 在时间、服务命名上可能不完全一致，"
    "异常样本构建与根因标签映射存在不确定性，需要设计稳健的适配策略。"
)

add_body(
    "（2）双任务优化平衡。检测任务与定位任务目标不完全一致，损失权重、类别不平衡与过拟合控制会影响最终 Root-Cause@K 指标，"
    "需要反复调参与消融验证。"
)

add_body(
    "（3）图规模与推理时延。单条 Trace 转换后的图节点/边规模差异大，实时监测场景下需保证推理服务稳定与前端交互流畅，"
    "涉及批处理、超时与异常处理等工程问题。"
)

# ========== 五 ==========
add_heading_cn("五、研究目标及任务")
add_subheading("5.1 研究目标")

add_body(
    "（1）方法目标：提出并实现一种基于 Service 级调用图与 GAT 的微服务 Trace 异常检测与根因定位方法，"
    "在 AIOps 真实数据测试集上达到可用的检测性能（以 F1、AUC、Root-Cause@1/@3 等指标衡量），并优于或至少可比于 GCN 基线。"
)

add_body(
    "（2）系统目标：设计实现 Trace 异常检测原型系统，具备用户认证、AIOps 数据导入、单条/批量检测、"
    "实时动态监测、调用图可视化、统计分析、历史管理与批量删除等功能。"
)

add_body(
    "（3）论文目标：完成符合学校规范的毕业设计论文，内容覆盖问题分析、方法设计、系统实现与实验评估，"
    "并通过开题、中期与答辩环节。"
)

add_subheading("5.2 研究任务")

add_body("（1）文献调研与方案论证：系统梳理分布式追踪、微服务异常检测、GNN 根因定位相关工作，明确本课题创新点与技术路线。")
add_body("（2）数据适配：完成 AIOps 挑战赛 Trace 与故障 CSV 的解析、采样、标签生成、训练/验证/测试划分及服务词表构建。")
add_body("（3）模型研发：实现图构建、GAT/GCN 训练、评估脚本，保存模型权重与对比实验结果。")
add_body("（4）系统设计与实现：完成后端、前端与推理服务开发联调，打通“导入—检测—展示—管理”闭环。")
add_body("（5）实验与论文：完成对比/消融实验、系统测试，撰写论文并整理附录与演示材料。")

# ========== 六 ==========
add_heading_cn("六、研究方法、技术路线、实验方案、可行性分析")
add_subheading("6.1 研究方法")

add_body(
    "（1）文献研究法。通过中国知网、IEEE Xplore 等检索微服务异常检测、调用链分析、图神经网络相关文献，"
    "总结研究现状与不足，为本课题提供理论依据。"
)
add_body(
    "（2）实验研究法。在统一数据划分与评价指标下训练 GAT 与 GCN，比较 Trace 级与节点级指标；"
    "必要时开展特征消融、层数与损失权重消融。"
)
add_body("（3）原型系统法。采用前后端分离与推理服务独立部署，将算法封装为 API，通过可视化界面验证可用性。")
add_body("（4）对比分析法。横向对比不同图模型，纵向对比系统功能与检测流程，形成客观结论。")

add_subheading("6.2 技术路线")

add_body("本课题技术路线分为以下阶段：")
add_body("（1）需求分析与总体设计：明确功能需求、非功能需求与模块边界。")
add_body("（2）数据层：原始 Trace/故障标注 → 适配转换 → 调用图与特征 → 数据集划分。")
add_body("（3）模型层：GAT/GCN 双任务训练 → 评估与模型导出 → FastAPI 在线推理。")
add_body("（4）平台层：Spring Boot 负责业务、权限与持久化；Vue3 负责仪表盘、实时监测、调用图（G6）与统计图表（ECharts）。")
add_body("（5）验证层：离线指标评估 + 在线功能测试 + 答辩演示脚本。")
add_body("整体数据流为：AIOps Trace → 图构建与特征 → GNN 推理 → 检测结果入库 → 前端可视化（列表/调用图/趋势/实时流）。")

add_subheading("6.3 实验方案")

add_body("实验一：主对比实验（GAT vs GCN）")
add_body(
    "目标：比较两种图模型在相同数据与特征下的检测与定位性能。"
    "数据集采用 AIOps 适配后的训练集/验证集/测试集；"
    "指标包括 Accuracy、Precision、Recall、F1、AUC、Node-F1、Root-Cause@1、Root-Cause@3。"
    "记录训练曲线与最佳模型。"
)

add_body("实验二：消融实验")
add_body(
    "目标：验证关键设计的有效性。可选设置包括：去除状态特征、仅 Trace 任务（无节点损失）、GAT 层数变化、损失权重 α 调整等。"
    "分析各因素对 F1 与 Root-Cause@K 的影响。"
)

add_body("实验三：系统功能与实时监测验证")
add_body(
    "目标：验证导入 AIOps 数据、自动/手动分批监测、调用图展示、批量删除、对比等功能是否符合需求；"
    "记录典型异常案例的根因与传播路径是否可解释。"
)

add_subheading("6.4 可行性分析")

add_body(
    "（1）技术可行性。课题采用的 PyTorch Geometric、FastAPI、Spring Boot、Vue3、MySQL 均为成熟技术栈；"
    "GAT/GCN 有公开实现与文献支撑；项目已完成数据适配、模型训练与系统主体功能，具备继续完善论文与实验的技术基础。"
)
add_body("（2）数据可行性。已具备 AIOps 挑战赛调用链数据与故障整理标注，并完成约千余条样本的转换与划分，可支撑训练评估。")
add_body("（3）条件可行性。个人电脑可完成训练与本地部署；学院实验环境可支持演示；开发工具链完整。")
add_body("（4）时间可行性。按开题—实现完善—实验论文—答辩的阶段安排，时间上可完成既定目标。")
add_body("（5）经济可行性。使用开源框架与公开数据集，无需额外高额成本。")

# ========== 七 ==========
add_heading_cn("七、研究的特色与创新之处")
add_subheading("7.1 研究特色")

add_body(
    "（1）问题闭环完整。从真实数据适配、图表示、模型训练，到推理服务与可视化平台，"
    "形成“算法—系统—实验”一体化特色，而非单一模型验证。"
)
add_body(
    "（2）面向运维可用的交互设计。支持实时动态监测（自动推送/手动推进）、批次趋势与置信度曲线、"
    "调用图与传播路径联动展示，贴近实际排障场景。"
)
add_body("（3）强调可复现。固定数据划分、保存指标与对比结果，便于论文图表与答辩材料复现。")

add_subheading("7.2 创新之处")

add_body(
    "（1）提出面向微服务 Trace 的 Service 级调用图表示方法，将序列化调用链转化为可学习的有向图，"
    "并融合耗时、状态与拓扑等多维特征。"
)
add_body(
    "（2）设计基于 GAT 的双任务学习框架，在统一编码基础上同时优化 Trace 异常分类与节点级根因定位，"
    "并给出传播路径推断流程。"
)
add_body(
    "（3）在 AIOps 真实挑战赛数据上完成系统化实验，并实现可演示的检测分析平台，增强研究成果的工程说服力。"
)

# ========== 八 ==========
add_heading_cn("八、进度安排及预期结果")
add_subheading("8.1 进度安排")

add_body("第1阶段（选题与开题，约2—3周）：确定题目，完成文献综述与开题报告，通过开题答辩。")
add_body("第2阶段（数据与模型，约4—6周）：完成 AIOps 数据适配、GAT/GCN 训练评估、指标整理与消融实验。")
add_body("第3阶段（系统完善，约4—6周）：完善导入、实时监测、调用图、历史批量管理、权限与稳定性；完成功能测试。")
add_body("第4阶段（论文撰写，约4—5周）：撰写论文初稿，绘制架构图/实验表，修改完善。")
add_body("第5阶段（答辩准备，约2—3周）：制作答辩 PPT 与演示脚本，查重修改，参加答辩。")
add_body("说明：具体起止日期以学院最新通知与导师安排为准，可在保证里程碑的前提下微调。")

add_subheading("8.2 预期结果（成果）")

add_body("（1）完成一套基于调用链图神经网络的微服务异常检测与根因定位方法，并形成可复现实验结论（含 GAT/GCN 对比）。")
add_body("（2）完成可运行的原型系统（推理服务 + 后端平台 + 前端可视化），支持 AIOps 数据检测与实时监测演示。")
add_body("（3）完成符合规范的毕业设计论文一份，并通过答辩。")
add_body("（4）整理开题报告、实验记录、关键代码与演示视频等过程材料。")

# ========== 九 ==========
add_heading_cn("九、参考文献")

refs = [
    "[1]杨晨,由志远,赵纯熙,等. 一种结合图卷积网络的微服务异常检测模型研究[J].邮电设计技术,2026,(5):79-85.",
    "[2]顾加伟,姜瑛,杨天晴. 一种基于动态图与代码执行上下文感知的微服务异常检测方法[J/OL].大数据,1-20[2026-08-01].https://link.cnki.net/urlid/10.1321.g2.20260424.1650.029.",
    "[3]王浩辰.基于图神经网络的微服务异常诊断系统设计与实现[D].北京邮电大学,2025.DOI:10.26969/d.cnki.gbydu.2025.002170.",
    "[4]申莹莹.基于多源数据的微服务系统故障根因定位技术研究与实现[D].东南大学,2025.DOI:10.27014/d.cnki.gdnau.2025.004416.",
    "[5]张豫良.基于多模态数据的微服务故障根因定位技术研究[D].东南大学,2025.DOI:10.27014/d.cnki.gdnau.2025.003812.",
    "[6]王妮.基于动态图卷积网络的微服务系统异常检测方法研究[D].内蒙古大学,2025.DOI:10.27224/d.cnki.gnmdu.2025.000259.",
    "[7]张泰宁.基于深度学习的微服务故障诊断技术研究[D].中国电子科技集团公司电子科学研究院,2025.DOI:10.27728/d.cnki.gdzkx.2025.000191.",
    "[8]张雪.基于面向微服务系统的异常检测与根因分析研究应用[D].临沂大学,2025.DOI:10.44252/d.cnki.glydx.2025.000150.",
    "[9]王智刚.基于大模型的微服务故障检测与自愈系统的研究与实现[D].北京邮电大学,2025.DOI:10.26969/d.cnki.gbydu.2025.001615.",
    "[10]蒋秋.基于多源数据的微服务异常检测技术研究与实现[D].广州大学,2025.DOI:10.27040/d.cnki.ggzdu.2025.002328.",
    "[11]陈耕.基于深度图聚类的微服务识别方法研究[D].西南大学,2025.DOI:10.27684/d.cnki.gxndx.2025.002648.",
    "[12]奈申奥.图神经网络与大语言模型协同的微服务架构异常根因分析[D].东华大学,2025.DOI:10.27012/d.cnki.gdhuu.2025.002074.",
    "[13]杨永生.基于多模态运维数据的微服务系统性能异常根因定位与故障修复[D].东华大学,2025.DOI:10.27012/d.cnki.gdhuu.2025.001252.",
    "[14]李博.融合调用链、日志与指标的多源数据驱动微服务异常检测与根因定位研究[D].海南大学,2025.DOI:10.27073/d.cnki.ghadu.2025.000618.",
    "[15]王子斌.基于图神经网络和故障谱分析的微服务异常检测与根因定位研究[D].东南大学,2024.DOI:10.27014/d.cnki.gdnau.2024.005256.",
    "[16]杨晶晶.云服务性能异常的根因定位研究[D].北京交通大学,2024.DOI:10.26944/d.cnki.gbfju.2024.000033.",
    "[17]徐军扬.基于事件驱动的微服务故障定位系统的设计与实现[D].华中科技大学,2024.DOI:10.27157/d.cnki.ghzku.2024.001129.",
    "[18]赵锴,岳向阳,肖伟,等. 基于Opentelemetry协议的分布式系统链路故障根因定位研究[J].中国宽带,2024,20(4):172-174.DOI:10.20167/j.cnki.ISSN1673-7911.2024.04.58.",
    "[19]鲁逸丁. 基于分布式追踪的微服务智能监测框架[J].电子技术与软件工程,2022,(18):151-155.DOI:10.20109/j.cnki.etse.2022.18.036.",
    "[20]徐飞宇. 基于调用链追踪的无服务器应用异常检测方法[J].信息技术与信息化,2022,(5):20-24.",
    "[21]杨勇,李影,吴中海. 分布式追踪技术综述[J].软件学报,2020,31(7):2019-2039.DOI:10.13328/j.cnki.jos.006047.",
    "[22]彭天舒.微服务架构下基于特征规则的异常检测研究[D].华中科技大学,2017.",
    "[23]庄卫金,张鸿. 基于深度学习的微服务故障检测研究[J].计算机工程与应用,2022,58(16).",
    "[24]王尚,张晨曦,彭鑫. 基于神经网络的分布式追踪数据压缩和查询方法[J].软件学报,2025,36(9):4287-4312.",
    "[25]于庆洋,白晓颖,李明杰,等. 基于调用链控制流分析的大型微服务系统性能建模与异常定位[J].软件学报,2022,33(5):1849-1864.",
    "[26]张齐勋,贾统,杨勇,等. 基于服务依赖图的微服务系统故障根因定位方法[J].数据与计算发展前沿,2024,6(4):87-95.",
    "[27]杨云皓,姜瑛. 基于自适应遗传算法与集成学习的微服务异常检测方法[J].微电子学与计算机,2025,42(3):49-58.",
    "[28]Chen J, Liu F, Jiang J, et al. TraceGra: A trace-based anomaly detection for microservice using graph deep learning[J]. Computer Communications, 2023, 204: 109-117.",
    "[29]Zhang C, Peng X, Sha C, et al. Deeptralog: Trace-log combined microservice anomaly detection through graph-based deep learning[C]//Proceedings of the 44th International Conference on Software Engineering. 2022: 623-634.",
    "[30]Raeiszadeh M, Ebrahimzadeh A, Saleem A, et al. Real-time anomaly detection using distributed tracing in microservice cloud applications[C]//2023 IEEE 12th International Conference on Cloud Networking (CloudNet). IEEE, 2023: 36-44.",
    "[31]Kohyarnejadfard I, Aloise D, Azhari S V, et al. Anomaly detection in microservice environments using distributed tracing data analysis and NLP[J]. Journal of Cloud Computing, 2022, 11(1): 25.",
    "[32]Han N, Lu S, Lin Z, et al. TraceHG: An unsupervised dual-view framework for microservice anomaly detection[J]. IEEE Transactions on Services Computing, 2026.",
    "[33]Zhang S, Pan Z, Liu H, et al. Efficient and robust trace anomaly detection for large-scale microservice systems[C]//2023 IEEE 34th International Symposium on Software Reliability Engineering (ISSRE). IEEE, 2023: 69-79.",
]

for r in refs:
    add_ref(r)

out = r"d:\Projects\trace-anomaly-detection\docs\proposal_kaiti_report.docx"
doc.save(out)
text = "\n".join(p.text for p in doc.paragraphs)
cn = len(re.findall(r"[\u4e00-\u9fff]", text))
print("saved:", out)
print("chinese_chars:", cn)
print("paragraphs:", len(doc.paragraphs))
