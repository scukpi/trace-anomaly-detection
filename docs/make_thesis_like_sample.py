# -*- coding: utf-8 -*-
"""Rewrite thesis body to mirror the sample thesis structure exactly -> thesis_sample.docx"""
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

SRC = r"d:\Projects\trace-anomaly-detection\docs\thesis_fmt.docx"
DST = r"d:\Projects\trace-anomaly-detection\docs\thesis_sample.docx"
FIGDIR = Path(r"d:\Projects\_figs")
FIGDIR.mkdir(exist_ok=True)

doc = Document(SRC)
body = doc.element.body

# capture old references before deletion
refs = []
for p in doc.paragraphs:
    t = p.text.strip()
    if t.startswith("[") and "]" in t[:6]:
        refs.append(t)

# find chapter-1 paragraph element and remove it and everything after (except final sectPr)
target = None
for child in body:
    if child.tag.endswith("}p"):
        txt = "".join(n.text or "" for n in child.iter() if n.tag.endswith("}t")).strip()
        if txt == "1 绪论":
            target = child
            break
assert target is not None, "chapter 1 not found"
children = list(body)
idx = children.index(target)
final_sect = children[-1]
for child in children[idx:]:
    if child is final_sect:
        continue
    body.remove(child)

# ---------- helpers ----------
def set_run(r, east="宋体", west="Times New Roman", size=12, bold=False):
    r.font.name = west
    r.font.size = Pt(size)
    r.bold = bold
    rPr = r._element.get_or_add_rPr()
    rFonts = rPr.get_or_add_rFonts()
    rFonts.set(qn("w:eastAsia"), east)
    rFonts.set(qn("w:hAnsi"), west)
    rFonts.set(qn("w:cs"), west)

def add_para(text, style=None, size=12, east="宋体", west="Times New Roman", bold=False,
             align=WD_ALIGN_PARAGRAPH.JUSTIFY, first=0.85, before=0, after=3, line=1.5):
    p = doc.add_paragraph(style=style) if style else doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = align
    pf.first_line_indent = Cm(first) if first else None
    pf.line_spacing = line
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    r = p.add_run(text)
    set_run(r, east=east, west=west, size=size, bold=bold)
    return p

def h1(text):
    p = add_para(text, style="Heading 1", size=16, east="黑体", align=WD_ALIGN_PARAGRAPH.LEFT, first=0, before=12, after=6)
    return p

def h2(text):
    p = doc.paragraphs[-1]
    return add_para(text, style="Heading 2", size=14, east="黑体", align=WD_ALIGN_PARAGRAPH.LEFT, first=0.18, before=10, after=4)

def h3(text):
    return add_para(text, style="Heading 3", size=12, east="黑体", align=WD_ALIGN_PARAGRAPH.LEFT, first=0.35, before=8, after=3)

def body_p(text):
    return add_para(text)

_font = None
def make_fig(caption, sub, fname):
    global _font
    if _font is None:
        _font = ImageFont.truetype(r"C:\Windows\Fonts\simhei.ttf", 34)
    small = ImageFont.truetype(r"C:\Windows\Fonts\simsun.ttc", 26)
    img = Image.new("RGB", (1200, 700), (242, 242, 242))
    d = ImageDraw.Draw(img)
    d.rectangle([10, 10, 1190, 690], outline=(120, 120, 120), width=3)
    d.text((600, 320), caption, font=_font, fill=(60, 60, 60), anchor="mm")
    d.text((600, 380), sub, font=small, fill=(120, 120, 120), anchor="mm")
    path = FIGDIR / fname
    img.save(str(path))
    return str(path)

def add_fig(caption, sub, fname):
    path = make_fig(caption, sub, fname)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.5
    p.add_run().add_picture(path, width=Cm(13.5))
    cap = doc.add_paragraph()
    cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cap.paragraph_format.space_before = Pt(2)
    cap.paragraph_format.space_after = Pt(6)
    cap.paragraph_format.line_spacing = 1.5
    r = cap.add_run(caption)
    set_run(r, east="宋体", size=10.5)

def add_caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.line_spacing = 1.5
    r = p.add_run(text)
    set_run(r, east="宋体", size=10.5)
    return p

def add_table(headers, rows):
    t = doc.add_table(rows=1, cols=len(headers))
    t.style = "Table Grid"
    # repeat header row
    tr = t.rows[0]._tr
    trPr = tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader"); th.set(qn("w:val"), "true"); trPr.append(th)
    for i, htxt in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(0)
        r = p.add_run(htxt); set_run(r, east="宋体", size=10.5, bold=True)
    for row in rows:
        cells = t.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.line_spacing = 1.5
            p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(val)); set_run(r, east="宋体", size=10.5)
    doc.add_paragraph()
    return t

def db_table(caption, fields):
    rows = [[str(n + 1), f[0], f[1], f[2], f[3], f[4]] for n, f in enumerate(fields)]
    add_caption(caption)
    add_table(["序号", "字段名", "数据类型", "是否为空", "是否主键", "描述"], rows)

# ---------- replace abstracts in front matter ----------
def replace_startswith(prefix, new_text, east="宋体", west="Times New Roman"):
    for p in doc.paragraphs:
        if p.text.strip().startswith(prefix):
            if p.runs:
                p.runs[0].text = new_text
                for r in p.runs[1:]:
                    r._element.getparent().remove(r._element)
                set_run(p.runs[0], east=east, west=west, size=12, bold=p.runs[0].bold)
            else:
                r = p.add_run(new_text); set_run(r, east=east, west=west, size=12)
            return True
    return False

# Chinese abstract: 3 paragraphs (by distinctive starts)
replace_startswith("现在很多网站",
    "随着互联网业务不断发展，软件系统大多采用微服务架构，一次用户请求要依次经过网关、订单、支付等多个服务，任何一个服务变慢或出错，都会沿调用链向上下游扩散，最后表现为整个请求超时或失败。传统靠人逐条查看调用链、靠固定时间上限报警的办法，不仅效率低，而且很难判断问题最先出在哪一个服务。针对这一情况，开发一套基于调用链的异常检测系统，并给出根因服务，有较高的实用价值。")
replace_startswith("本文要做的事",
    "本系统后端采用 Java 语言，基于 Spring Boot 框架构建接口，使用 Spring Security 做登录认证，操作 MySQL 数据库保存请求和检测结果；模型推理使用 Python 的 FastAPI 服务，图神经网络用 PyTorch 实现；前端使用 Vue 3 结合 Element Plus、G6 和 ECharts 做页面和图表开发。本系统设置普通用户和管理员两种角色。普通用户可以上传请求、单条和批量检测、查看实时监测、查询历史记录、对比两条结果；管理员在此基础上可以管理用户、查看模型信息和操作日志。本系统把每条调用链整理成服务关系图，再用图注意力网络同时判断是否异常，并给每个服务打分，找出最可疑的根因服务。")
replace_startswith("实验用的不是假数据",
    "经过测试可知，系统各个功能模块均能正常运行。模型在 AIOps 挑战赛真实数据上测试，判断异常的平均分约为 0.903，大致能把异常和正常分开；找根因猜进前三名的比例约为 0.944，排查范围可以缩小到三个服务以内。系统投入运行以后，可以帮助运维人员更快找到出问题的服务，减少排查时间。")
replace_startswith("除了模型，本文还",
    "系统支持单条检测、批量导入真实数据、自动和手动两种实时监测方式、多结果对比和异常统计。导入时数据一批一批进入系统，边检测边显示关系图和趋势图，方便答辩演示和日常观察。")
# English abstract: short plain ones (match by start)
replace_startswith("Modern apps", "Modern applications are built from many small services. One request passes through several services, so a slow service can affect the whole request chain.")
replace_startswith("This thesis builds", "This thesis converts each request into a service call graph and uses a graph attention network to judge whether the request is abnormal and to rank the services by suspicion.")
replace_startswith("Real data from", "Real data from the AIOps Challenge is used. Requests in recorded fault periods are labelled abnormal. In total there are 1320 requests, 480 abnormal and 840 normal. The model reaches about 0.903 F1 for anomaly detection, and the true root cause is in the top three in about 94 percent of abnormal cases.")
replace_startswith("A web system is also", "A web system is built with Spring Boot, FastAPI and Vue 3. It supports single and batch detection, real-time monitoring in batches, result comparison and statistics.")

# ================= Chapter 1 =================
h1("1  前言")
h2("1.1 研究背景与意义")
body_p("微服务架构在企业或者机构的日常开发中所占的比例越来越大，传统的单体程序把所有功能装在一个包里，改一处容易牵动全身，而微服务把功能拆成很多小服务，每个服务只管一小块业务，可以单独开发、单独部署、单独扩展。服务之间通过网络互相调用，一次请求往往要连续经过网关、用户、订单、库存、支付等多个服务。拆分以后系统灵活了，但一次请求的路线也变长了，某个服务变慢或出错时，问题会沿调用链向上下游扩散，最后看起来像是多个服务同时坏了，真正最先出问题的地方反而很难判断。比如支付服务响应变慢，订单服务就要一直等着，请求堆积以后订单也会超时，网关还会跟着重试，表面现象和真正原因并不在同一个地方。")
body_p("针对以上情况，开发出一个能自动检查调用链是否异常、并指出最可疑根因服务的系统有较高的实用性。一方面，系统可以从大量请求记录中自动筛选出异常请求，不用运维人员逐条查看，能及时发现问题。另一方面，系统给出根因服务排序和关系图以后，运维人员可以直接先查嫌疑最大的服务，缩小排查范围，缩短修复时间。这正是本文开发本系统的出发点。")
h2("1.2 国内外研究现状")
h3("1.2.1 国内研究现状")
body_p("国内对微服务异常检测的研究主要围绕调用链和图模型展开。把服务之间的调用关系画成图，再用图神经网络学习，判断效果比只看单个耗时要好。模型选择上用得最多的是图卷积网络和图注意力网络两种。图卷积网络收集邻居信息时按提前定好的规则分摊，图注意力网络会自己学习每个邻居的重要性。已有研究在根因定位上尝试过动态图卷积、融合代码信息等方法，为本文的模型选择提供了参考。")
body_p("在数据融合方面，国内研究逐渐从单一调用链扩展到调用链、日志和指标一起使用，有的还把报警文字当作额外信息。研究内容也从最初的只判断是否异常，深入到解释异常原因，并和自动修复结合。系统实现方面，一些学位论文已经完成了从数据预处理、模型训练到前端展示的完整流程，一般把模型训练和在线判断分开部署，后端负责流程编排和保存结果，前端负责画图展示。本文的系统架构参考了这种分层方式。")
h3("1.2.2 国外研究现状")
body_p("国外在调用链异常检测方面起步较早，研究从模型设计、系统实现到评估方法都比较全面。最早有工作把调用链转成图并用图卷积网络做分类，验证了图结构比普通统计数字更有用。后续工作把日志信息也放进图模型里，形成多源信息融合的检测方法。在大规模实时检测方面，国外更关注模型在生产环境中的可用性，提出了图采样、批处理等办法，在尽量不影响准确率的同时降低判断时间。")
body_p("由于真实的异常标签本来就少、标起来又贵，国外还有不少工作研究不用标签或少用标签的方法，比如自监督和对比学习，尽量在标签不多的情况下也能学到异常模式。这些工作说明，调用链检测仍有提升空间。本文作为本科毕业设计，先把调用图、图神经网络、可验证实验和可演示系统这一套完整做通，不追求一步到位的多源融合和大规模实时优化。")
h2("1.3 研究的主要内容")
body_p("本文主要完成四方面工作。第一，数据整理。把故障整理表与 AIOps 挑战赛的调用链文件按时间对齐，落在故障时间段内的请求标为异常，并以故障表里的部件名为根因答案，时间段外的成功请求标为正常，整理出可重复使用的训练、验证和测试数据。第二，画服务关系图。把每条请求里同一服务的多个步骤合成一个点，调用关系画成线，并为每个服务准备最慢耗时、是否出错、层级和相连线数等数字信息。第三，模型判断。用图注意力网络同时做两个任务：一是判断整条请求是否异常，二是给每个服务打分找出最可疑的根因，并和图卷积网络以及不用图的普通神经网络在同一套数据上对比。第四，系统实现。开发网页系统，支持导入真实数据、单条和批量检测、自动和手动实时监测、关系图展示、历史管理和统计分析。本文不把模型给出的路线当成已经证明的因果关系，只把它当作排查线索，这一点在正文中多次说明。")

# ================= Chapter 2 =================
h1("2  相关技术")
h2("2.1 Java语言")
body_p("Java 是一种使用范围很广的编程语言，特点是跨平台、对象导向、资料也多。本系统的后端用 Java 开发，主要用它写登录认证、数据保存、调用模型服务、统计查询这些管理性质的功能。业务代码稳定以后，交给 Spring Boot 框架统一管理，启动和部署都比较方便。")
h2("2.2 Spring Boot框架")
body_p("Spring Boot 是基于 Spring 的快速开发框架，它把常用的配置都预先准备好，开发者只需要写业务代码，不用花很多时间配环境。本系统后端基于 Spring Boot 3 搭建接口，登录认证使用 Spring Security，判断结果落库时开短事务，访问模型服务时设置较长的等待时间，避免大请求还没查完就被误判为超时。前后端之间的数据用统一格式返回，方便网页直接显示，报错时也能给出明确的提示文字。")
h2("2.3 Vue 3框架")
body_p("Vue 3 是前端常用的渐进式框架，主要负责网页的显示和交互。本系统前端使用 Vue 3 结合 Element Plus 组件库开发页面，调用关系图使用 G6 画出来，统计图表使用 ECharts 画出来。用户在页面上的操作，比如点检测按钮、选历史记录、切换实时监测模式，都由 Vue 负责接收并发起请求，后端返回结果后再更新页面。这样的前后端分离方式，让界面和业务可以分开修改，演示时也更稳定。")
h2("2.4 MySQL数据库")
body_p("MySQL 是常用的关系型数据库，适合保存结构清楚的数据。本系统用它保存用户信息、每条请求的原始内容、每次检测的结果和操作日志。其中请求原文和关系图内容比较大，整段以文本形式保存；用户名、异常结论、分数、根因服务等字段单独存成普通列，方便筛选和统计。同一条请求重复检测时，旧结果会被新结果覆盖，不会越积越多。")
h2("2.5 PyTorch与图神经网络技术")
body_p("PyTorch 是常用的深度学习框架，本系统用它训练和运行图神经网络，图数据部分使用 PyTorch Geometric 提供的基本工具。图神经网络的基本想法是：一个服务点的情况不只看自己，还要听和它相连的邻居提供的信息。图卷积网络按提前定好的规则把邻居的信息平均分摊，图注意力网络则会自己学习每个邻居重要不重要，重要的邻居多听一点。本系统主要用图注意力网络，同时完成异常判断和根因打分两个任务，并用图卷积网络和不用图结构的普通神经网络作对比，说明关系图本身的作用。训练好的模型由 FastAPI 对外提供判断接口，后端调用它，等它返回结论后再保存。")

# ================= Chapter 3 =================
h1("3  需求分析")
h2("3.1 可行性分析")
h3("3.1.1 技术可行性")
body_p("调用链本来就带有服务调用的路线关系，适合画成图来处理，图神经网络也有很多现成的研究和工具可以参考。技术方面，PyTorch、PyTorch Geometric、FastAPI、Spring Boot、Vue 3 和 MySQL 都是成熟的开源工具，社区资料充足，开发过程可以参考大量现成写法。本机普通笔记本即可完成训练和本地部署，判断时没有显卡也能用处理器顶上。所以从技术上看，本课题可以完成。")
h3("3.1.2 经济可行性")
body_p("本课题主要使用开源框架和公开的挑战赛数据，不需要购买商业软件和昂贵设备，开发成本很低。运行阶段只需要一台普通电脑同时打开模型、后台和网页三个服务即可演示，不需要额外租用云服务器。所以从经济上看，本课题适合本科生独立完成。")
h3("3.1.3 操作可行性")
body_p("系统做成网页形式以后，使用人员不需要懂代码，打开浏览器登录，就能上传请求、点一次检测、看关系图，还能按批导入数据慢慢看。实时监测提供自动和手动两种方式，手动方式每点一次进一批，答辩讲解时节奏可以自己控制。界面有明确提示，模型没启动时按钮自动禁用并说明原因。这些设计都考虑了实际操作和答辩演示的需要，操作上可行。")
h2("3.2 功能需求分析")
h3("3.2.1 普通用户功能需求")
body_p("普通用户注册登录以后，可以自己上传一条请求并立刻请模型判断，也可以让系统随机抽一条真实数据来检查。系统支持单条检测和一次批量检测多条，检测完自动进入详情页看结论。普通用户还能使用分批导入真实数据和实时监测功能，两种模式都可以：自动模式按设定节奏逐批进来，手动模式自己点一批进一批。历史记录可以按是否异常筛选、按关键词搜索，勾选两条可以对比，勾选多条可以一次删除。统计页面能看到每个服务出问题的次数和每天的异常变化。")
h3("3.2.2 管理员功能需求")
body_p("管理员在普通用户全部功能的基础上，额外可以管理用户列表、查看全部用户的记录、查看模型信息和测试成绩、查看操作日志。管理员主要负责系统维护和答辩演示时的数据准备，比如确认模型已经加载、确认仪表盘上的对比数字正常显示、检查最近的操作有没有出错记录。普通用户看不到管理员页面，后端也会逐条检查记录归属，防止越权查看别人的数据。")
h2("3.3 非功能需求分析")
body_p("非功能方面主要有四点。第一是安全。没登录不能访问业务功能，密码要加密保存，普通用户只能看自己的记录。第二是可用性。模型服务或后台没启动时，页面要明确提示并禁止误触发检测；请求比较大时等待时间要放宽，避免还没查完就报错。第三是可追溯。登录、检测、导入、删除等重要操作都要记日志，出问题能回头查。第四是演示稳定。实时监测刷新不能太快导致页面卡死，关系图点选切换要跟手，深色模式下图表也要看得清。")

# ================= Chapter 4 =================
h1("4  系统设计")
h2("4.1 系统架构设计")
body_p("系统分为三大部分，分别运行在三个端口。模型推理部分运行在 8000 端口，只负责接收一条请求、画成图并返回判断结果，不直接写数据库。后台部分运行在 8080 端口，负责登录认证、保存请求、调用模型、保存结果和统计查询。前端部分运行在 5173 端口，负责页面操作和图表显示。前端不直接找模型，全部请求先经过后台，这样权限和数据一致性由后台统一控制。三部分通过网络接口互相调用，任意一部分修改都不会影响另外两部分，演示时按顺序先开模型、再开后台、最后开网页即可。")
add_fig("图4-1 系统总体架构图", "（此处插入系统总体架构图）", "fig41.png")
h2("4.2 系统功能模块设计")
body_p("按使用流程，系统功能划分为登录认证、请求检测、数据导入、实时监测、历史管理、对比分析、统计分析和个人中心八个模块。登录认证模块负责注册、登录和改密码。请求检测模块负责上传一条请求、做格式检查、调用模型并展示关系图。数据导入模块负责把挑战赛真实数据按批取出一部分存入系统并逐条检测。实时监测模块负责自动或手动逐批推进导入，边进来边显示记录和趋势图。历史管理模块负责筛选、搜索、批量删除检测记录。对比分析模块负责把两条结果并排展示。统计分析模块负责按服务和按天统计异常数量。个人中心负责查看和修改个人信息。八个模块共用同一套结果数据，点任意一条记录都能跳到同一个详情页看图，操作路径保持一致。")
add_fig("图4-2 系统功能模块图", "（此处插入系统功能模块图）", "fig42.png")
h2("4.3 主要流程设计")
h3("4.3.1 单条检测流程")
body_p("单条检测流程是系统的基本流程。用户先在上传页准备一条请求，可以粘贴文本、导入文件，或者直接抽一条真实数据。点击校验以后，后台先检查格式对不对，格式没问题再保存。之后用户点检测，后台把请求发给模型服务，模型画图并返回是否异常、整条分数、每个服务的嫌疑分数、最可疑服务和关系图。后台把结果保存后写一条操作日志，前端随即跳到详情页展示。重复检测同一条记录时，只保留最新结果。")
add_fig("图4-3 单条检测流程图", "（此处插入单条检测流程图）", "fig43.png")
h3("4.3.2 批量导入流程")
body_p("批量导入流程用于一次放入多条真实数据。后台从测试数据集中按固定随机顺序取出一批，逐条清洗、保存并请模型判断，最后返回这一批一共成功多少条、异常多少条。前端拿到结果以后更新计数。数据集在后台内存里缓存，连续取多批时不用反复打开大文件，速度相对稳定。批量导入和单条检测共用同一套保存和判断逻辑，只是条数更多，适合答辩前一次性准备演示数据。")
h3("4.3.3 实时监测流程")
body_p("实时监测流程是为演示动态观察设计的。进入实时页以后先选择自动还是手动。自动模式设定每批条数、每批间隔秒数和目标总条数，点开始以后前端定时向后台请求下一批，后台返回本批摘要，前端把记录加到检测流里并刷新趋势图和当前关系图，可以随时暂停或结束。手动模式先点准备，系统算好总批数和剩余批数，之后每点一次推进下一批就请求一批，适合一边操作一边讲解。点击检测流里的任意一条就切换关系图，双击直接进详情页。这里的实时是分批拉取再显示，并非真正的流式推送，答辩时如实说明。")
add_fig("图4-4 实时监测流程图", "（此处插入实时监测流程图）", "fig44.png")
h2("4.4 数据库设计")
h3("4.4.1 概念结构设计")
body_p("数据库概念上包含四类信息：用户、请求记录、检测结果和操作日志。一名用户可以上传多条请求，一条请求对应一条检测结果，用户每次重要操作记一条日志。关系图和每个服务的分数以文本形式跟检测结果一起保存，方便详情页直接画图，不需要再重新计算。四类信息之间的关系如图 4-5 所示。整理真实数据时另外产生四份 JSON 数据文件，分别是训练、验证、测试和全部数据，不存在数据库里。")
add_fig("图4-5 数据库E-R图", "（此处插入数据库E-R图）", "fig45.png")
h3("4.4.2 数据库表设计")
body_p("主要数据表共四张，字段设计如下。用户表保存登录信息，请求记录表保存原始内容，检测结果表保存模型的判断结论，操作日志表保存操作痕迹。表结构分别见表 4-1 至表 4-4。")
db_table("表4-1 系统用户表", [
    ("id", "bigint(19)", "否", "是", "主键ID"),
    ("username", "varchar(50)", "否", "否", "用户名，唯一"),
    ("password", "varchar(255)", "否", "否", "密码，加密保存"),
    ("role", "varchar(20)", "否", "否", "角色，ADMIN或USER"),
    ("created_at", "datetime", "否", "否", "创建时间"),
])
db_table("表4-2 请求记录表", [
    ("id", "bigint(19)", "否", "是", "主键ID"),
    ("trace_id", "varchar(64)", "否", "否", "调用链编号"),
    ("raw_json", "text", "否", "否", "请求原文"),
    ("upload_time", "datetime", "否", "否", "存入时间"),
    ("user_id", "bigint(19)", "否", "否", "所属用户ID"),
])
db_table("表4-3 检测结果表", [
    ("id", "bigint(19)", "否", "是", "主键ID"),
    ("trace_record_id", "bigint(19)", "否", "否", "请求记录ID"),
    ("result", "varchar(20)", "否", "否", "结论，异常或正常"),
    ("trace_score", "double", "否", "否", "整条异常分数"),
    ("root_cause", "varchar(100)", "是", "否", "最可疑服务名"),
    ("root_cause_score", "double", "是", "否", "根因分数"),
    ("node_scores_json", "text", "是", "否", "每个服务分数"),
    ("propagation_path_json", "text", "是", "否", "候选传播路线"),
    ("graph_json", "text", "是", "否", "关系图数据"),
    ("model_version", "varchar(50)", "是", "否", "模型版本"),
    ("detect_time", "datetime", "否", "否", "检测时间"),
])
db_table("表4-4 操作日志表", [
    ("id", "bigint(19)", "否", "是", "主键ID"),
    ("user_id", "bigint(19)", "是", "否", "操作用户ID"),
    ("username", "varchar(50)", "是", "否", "操作用户名"),
    ("action", "varchar(50)", "是", "否", "操作类型"),
    ("detail", "varchar(200)", "是", "否", "操作内容"),
    ("created_at", "datetime", "否", "否", "操作时间"),
])
body_p("接口方面，后台共提供登录、上传、批量导入、单条检测、历史查询、对比、统计和健康检查等接口，模型服务提供健康检查、模型信息、格式校验和单条判断四个接口，详细清单见原附录。所有业务接口都要带登录通行证，普通用户只能访问自己的记录，管理员可以看全部。")

# ================= Chapter 5 =================
h1("5  系统实现")
h2("5.1 普通用户端功能实现")
h3("5.1.1 登录与仪表盘")
body_p("用户打开网页先到登录页。输入用户名和密码，正确则进入仪表盘，错误则在页面上提示原因。注册新用户后自动获得普通用户身份。仪表盘顶部一直显示系统是否就绪，由后台定时问模型服务得来；就绪时显示绿色提示，未就绪时检测按钮禁用。仪表盘同时显示模型信息，包括模型版本、测试平均分、猜第一名准不准、三名准不准，并列出图注意力网络和图卷积网络两组对比数字。用户从仪表盘可以直接点一键检测、批量检测或导入真实数据，不用来回切换页面。")
add_fig("图5-1 登录界面", "（此处插入登录界面截图）", "fig51.png")
add_fig("图5-2 仪表盘界面", "（此处插入仪表盘界面截图）", "fig52.png")
h3("5.1.2 上传与单条检测")
body_p("在上传页，用户可以直接粘贴一条请求文本，也可以从文件导入，还可以点按钮抽一条真实数据进来修改。先点校验格式，页面会告诉格式对不对；通过以后点上传并检测，后台保存并请模型判断，随即进入详情页。详情页先显示结论、整条分数和最可疑服务，再画关系图：颜色越红的服务嫌疑越大，线表示调用方向，旁边列出每个服务的分数和候选传播路线。用户在详情页还能对同一条记录重新检测覆盖旧结果。")
add_fig("图5-3 上传并检测界面", "（此处插入上传检测界面截图）", "fig53.png")
add_fig("图5-4 调用图详情界面", "（此处插入调用图详情界面截图）", "fig54.png")
h3("5.1.3 实时动态监测")
body_p("实时监测页左边是批次控制，中间是不断往上增加的检测流，右边是趋势图和当前关系图。自动模式填写每批条数、间隔秒数和目标条数以后点开始，每批进来以后检测流多出几条记录，趋势图随之更新，关系图自动切换到最新一条，也可以点任意一条切换查看。手动模式先点准备，页面显示总批数和剩余批数，每点一次推进下一批才进来一批，讲解时可以停在任意一批细说。双击记录直接进详情页。模型未就绪时三个操作按钮都禁用，防止误操作。")
add_fig("图5-5 实时监测界面", "（此处插入实时监测界面截图）", "fig55.png")
h3("5.1.4 历史记录查询")
body_p("历史页把当前用户所有检测记录列出来，支持按异常、正常筛选，也能按根因服务名搜索。勾选两条以后点对比，两条结论、分数、根因和关系图并排展示，方便看出差别。勾选多条可以一次删除，后台逐条核对归属以后再删。单行操作有查看详情、参与对比和删除三种。所有筛选和删除都即时刷新列表，不需要重新登录。")
add_fig("图5-6 历史记录界面", "（此处插入历史记录界面截图）", "fig56.png")
h2("5.2 管理员端功能实现")
h3("5.2.1 用户管理")
body_p("管理员登录后在个人中心可以看到用户列表，包括用户名、角色和注册时间。只有管理员能打开这个页面，普通用户访问会被拒绝。管理员演示时一般用默认账号登录，普通账号只需要注册一个即可，不需要复杂的用户分组。系统没有单独的权限角色页，角色多少用完即止，保持简单，方便答辩时说明谁能看什么数据。")
add_fig("图5-7 对比分析界面", "（此处插入对比分析界面截图）", "fig57.png")
h3("5.2.2 模型信息与数据管理")
body_p("模型信息在仪表盘常驻显示，管理员随时可以刷新确认模型已加载和最新成绩。数据管理方面，真实数据通过批量导入和实时监测两个入口进入系统，导入时可以选择测试、训练、验证或全部四个数据文件，默认用测试数据演示。训练脚本不在网页里运行，更新模型时在开发环境重新训练并生成新权重文件，再重启模型服务即可，网页端不需要改动。这种把训练和在线判断分开的做法，演示时更稳定。")
h3("5.2.3 操作日志与统计分析")
body_p("统计页画两类图：一类是每个服务被判为异常的次数，一类是每天的记录总量和异常量变化。管理员通过统计页可以快速看出哪类服务最容易出问题。操作日志记录每次登录、检测、导入和删除的时间、用户和内容，管理员排查演示中遇到的问题时可以回看。统计和日志都直接读数据库现有记录生成，不需要额外计算，数据量小的时候刷新很快。深色模式下图表颜色同步切换，晚上演示也能看清。")
add_fig("图5-8 统计分析界面", "（此处插入统计分析界面截图）", "fig58.png")
body_p("关键代码方面，模型训练在 ml 目录下完成，推理接口在同一个 Python 工程里，后台检测流程在 DetectService 中实现，导入流程在 AiopsImportService 中实现，前端页面按功能分别放在 views 目录下。代码划分和前文设计一一对应，答辩时可以按图索骥打开对应文件说明。")

# ================= Chapter 6 =================
h1("6  系统测试")
h2("6.1 测试目的")
body_p("系统测试的目的，是在开发完成后逐个模块检查功能是否正常，包括登录权限、单条和批量检测、真实数据导入、自动和手动实时监测、关系图显示、历史筛选、批量删除、两条对比和统计图。测试还要覆盖异常情况，比如模型没启动、密码输入错误、请求格式不对、越权查看别人记录，确认系统在这些情况下给出提示而不是崩溃。模型效果另外单独测试，用固定的一份考试数据比较三个模型在判断异常和找根因上的成绩。")
h2("6.2 测试方法")
body_p("本次测试主要用手动功能测试，也就是像真实用户一样操作系统，只看输入以后页面和结果对不对，不深入看代码内部。每个模块先定好测试步骤和预期结果，再记录实际结果，正常和异常两种情况都测。权限测试用普通用户和管理员两个账号分别登录，检查各自能看和不能看的页面。模型测试用同一份考试数据和同一套评分规则固定下来，三个模型依次跑完，成绩直接对比，训练过程的随机种子固定，保证重跑结果一致。测试环境为本地开发环境，三端同时启动，数据库连接和模型文件与演示时一致。")
h2("6.3 测试内容")
h3("6.3.1 登录与权限模块测试")
body_p("登录模块测试用例见表 6-1。覆盖正确登录、密码错误、未注册账号登录、注册后自动登录、未登录访问业务页面、普通用户访问管理员页面等情况。")
add_caption("表6-1 登录与权限模块功能测试用例表")
add_table(["编号", "测试功能", "测试步骤", "预期结果", "实际结果", "是否通过"], [
    ["1", "正确登录", "输入admin和正确密码登录", "进入仪表盘，显示系统就绪", "进入仪表盘，显示系统就绪", "通过"],
    ["2", "密码错误", "输入错误密码登录", "提示密码错误，停留在登录页", "提示密码错误，停留在登录页", "通过"],
    ["3", "未登录访问", "不登录直接打开历史页地址", "跳转回登录页", "跳转回登录页", "通过"],
    ["4", "越权访问", "普通用户打开用户列表", "提示无权限", "提示无权限", "通过"],
])
h3("6.3.2 单条与批量检测模块测试")
body_p("单条与批量检测模块测试用例见表 6-2。覆盖粘贴文本上传、导入文件上传、格式错误拦截、一键检测、批量检测五条和导入真实数据等情况，重点检查详情页的关系图、分数和根因显示是否完整。")
add_caption("表6-2 单条与批量检测模块功能测试用例表")
add_table(["编号", "测试功能", "测试步骤", "预期结果", "实际结果", "是否通过"], [
    ["1", "一键检测", "仪表盘点一键检测", "生成一条记录并进入详情页看图", "生成一条记录并进入详情页看图", "通过"],
    ["2", "批量检测", "仪表盘点批量检测五条", "生成五条并显示异常数量", "生成五条并写入日志", "通过"],
    ["3", "格式校验", "粘贴缺字段的请求点校验", "提示格式不对并指出问题", "提示格式不对并指出问题", "通过"],
    ["4", "重复检测", "同一记录再次点检测", "覆盖旧结果，只保留一条", "覆盖旧结果，只保留一条", "通过"],
])
h3("6.3.3 实时监测模块测试")
body_p("实时监测模块测试用例见表 6-3。覆盖自动开始、暂停、继续、结束，手动准备后逐批推进，点检测流切换关系图，双击进详情，模型未就绪时按钮禁用等情况。")
add_caption("表6-3 实时监测模块功能测试用例表")
add_table(["编号", "测试功能", "测试步骤", "预期结果", "实际结果", "是否通过"], [
    ["1", "自动监测", "设定每批3条间隔3秒点开始", "每批按时进来，趋势图更新", "每批按时进来，趋势图更新", "通过"],
    ["2", "手动推进", "点准备后再点推进下一批", "只进来一批，剩余批数减少", "只进来一批，剩余批数减少", "通过"],
    ["3", "切换查看", "点检测流任意一条", "关系图切换到该条", "关系图切换到该条", "通过"],
    ["4", "未就绪禁用", "停掉模型服务再开实时页", "按钮禁用并提示未就绪", "按钮禁用并提示未就绪", "通过"],
])
h3("6.3.4 历史管理模块测试")
body_p("历史管理模块测试用例见表 6-4。覆盖按异常筛选、关键词搜索、勾选两条对比、勾选多条批量删除、删除后列表刷新等情况。")
add_caption("表6-4 历史管理模块功能测试用例表")
add_table(["编号", "测试功能", "测试步骤", "预期结果", "实际结果", "是否通过"], [
    ["1", "筛选搜索", "选仅异常并输入服务名搜索", "只剩命中的异常记录", "只剩命中的异常记录", "通过"],
    ["2", "两条对比", "勾选两条点对比", "并排显示两条结论和图", "并排显示两条结论和图", "通过"],
    ["3", "批量删除", "勾选三条点批量删除", "三条消失并记录日志", "三条消失并记录日志", "通过"],
    ["4", "统计查看", "打开统计页切换深色模式", "图表有数据且颜色正常", "图表有数据且颜色正常", "通过"],
])
h3("6.3.5 模型检测效果测试")
body_p("模型效果测试使用同一份考试数据，三个模型用完全相同的数据划分和评分规则。图注意力网络和图卷积网络都学 60 轮，不看图的普通神经网络学 80 轮，每组都保存检查集上平均分最高的模型再上考试集公布。判断异常的分数线统一取 0.5。判断结果见表 6-5，找根因结果见表 6-6。需要说明的是，这里的考试数据是随机划分的，同一故障的相似请求可能两边都有，成绩可能会比真实随机流量好看一些；找根因的答案来自故障时间对齐和反推补节点，本身带一些噪声，成绩要结合这一点看。")
add_caption("表6-5 测试集判断异常结果表")
add_table(["模型", "判断对的比例", "报准比例", "找全比例", "平均分", "排名能力"], [
    ["图注意力网络", "0.9293", "0.9028", "0.9028", "0.9028", "0.9860"],
    ["图卷积网络", "0.9293", "0.9143", "0.8889", "0.9014", "0.9802"],
    ["普通神经网络（不用图）", "0.9192", "0.8784", "0.9028", "0.8904", "0.9794"],
])
add_caption("表6-6 测试集找根因结果表")
add_table(["模型", "节点平均分", "第一名猜中", "前三名命中"], [
    ["图注意力网络", "0.6286", "0.4583", "0.9444"],
    ["图卷积网络", "0.7484", "0.7917", "0.9722"],
    ["普通神经网络（不用图）", "—", "—", "—"],
])
body_p("从表 6-5 看，判断是否异常三个模型差距不大，图注意力网络平均分最高，不用图的模型低约一个百分点，说明关系图有帮助但不是决定性的，耗时和出错情况这些汇总数字本身已经很有用。从表 6-6 看，找根因第一名猜中率图卷积网络更高，图注意力网络只有约 0.458，但猜进前三名的比例都高。可能原因是数据量还不够大，图注意力网络要学的参数多更容易学偏，加上标签噪声和同时兼顾两个任务的影响。结论是判断异常两者都强，找根因这次图卷积网络更准，论文如实报告。")
h2("6.4 测试结果")
body_p("经过对上述各模块的功能测试，系统的主要功能均能正常运行，测试用例的实际结果与预期结果基本一致，所列用例全部通过。登录和权限控制有效，未登录和越权访问都被拒绝。单条和批量检测都能正确保存结果并画出关系图，格式不对时能拦下来并提示。实时监测自动和手动两种方式都能逐批进来，切换和双击进详情正常。历史筛选、对比、批量删除和统计图都正常。模型没启动时页面给出明确提示，不会误触发检测。总体来看，系统功能与需求基本吻合，页面交互流畅，满足答辩演示和日常查看的需要。测试中发现仪表盘对比数字读错、长请求等待超时、重复检测留旧记录三个问题，已经修好并回归通过。模型效果方面，判断异常平均分约 0.90，前三名命中约 0.94 以上，第一名猜中率仍有提升空间，这是后续改进的重点。")

# ================= Chapter 7 =================
h1("7  结论")
body_p("本系统以微服务请求出问题后人工逐条查看效率低、只知道异常却不知道先查哪个服务为两个主要问题入手进行设计，创建出一个基于调用链的异常检测与根因定位系统。系统后端用 Java 语言基于 Spring Boot 框架搭建，使用 Spring Security 做登录认证，操作 MySQL 数据库保存请求和结果；模型推理使用 Python FastAPI 服务，图神经网络用 PyTorch 实现；前端使用 Vue 3 结合 G6 和 ECharts 做页面和图表。模型把每条请求整理成服务关系图，同时判断是否异常并给每个服务打嫌疑分。系统投入运行以后，可以自动筛出异常请求并缩小排查范围到少数几个服务，对运维排障有直接帮助。")
body_p("本系统设置普通用户和管理员两种角色。普通用户可以上传请求、单条和批量检测、自动和手动实时监测、查询历史、对比结果、看统计图；管理员额外可以管理用户、查看模型信息和操作日志。数据方面从挑战赛真实记录中整理了 1320 条请求，异常 480 条、正常 840 条。模型测试中判断异常平均分约为 0.903，图卷积网络约为 0.901，不用图的普通神经网络约为 0.890；找根因猜进前三名的比例图注意力网络约为 0.944，图卷积网络约为 0.972，但第一名猜中率图卷积网络更高。几个模块分别测试下来，功能都正常，演示路径完整。需要说明的是，模型给出的传播路线只是排查线索，不能当成已经证明的因果关系。")
body_p("但是系统还存在一些不足。数据划分是随机打乱的，同一故障的相似请求可能同时出现在训练和考试里，考试成绩可能会偏高一些，后续应按故障事件整组分开再测一遍。根因答案来自时间对齐和反推补节点，带一些噪声，而且出错的服务也算问题节点，找根因的定义不够纯粹。画图时把调用次数、每条线的耗时和时间顺序简化掉了，信息有损失。还有 6 个故障日期的数据没有解压，样本还不够全。之后可以解压剩下的数据扩大样本，把两个任务的权重和特征逐项做对比实验，给每条线补上次数和耗时，并尝试把日志和机器指标一起用上。实时监测目前是分批拉取显示，以后可以改成真正的流式处理并优化同时处理很多请求的速度。")

# ================= References =================
h1("参考文献")
if not refs:
    refs = ["[1] 杨勇, 李影, 吴中海. 分布式追踪技术综述[J]. 软件学报, 2020, 31(7): 2019-2039."]
for rtext in refs:
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.first_line_indent = Cm(-0.85)
    pf.left_indent = Cm(0.85)
    pf.line_spacing = 1.5
    pf.space_before = Pt(0); pf.space_after = Pt(0)
    r = p.add_run(rtext)
    set_run(r, east="宋体", size=12)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(6)
p.paragraph_format.line_spacing = 1.5
r = p.add_run("致  谢"); set_run(r, east="黑体", size=16)
for txt in [
    "本文的完成，离不开许多人在不同阶段给予的帮助与支持。",
    "在论文撰写过程中，指导老师对选题方向、系统设计思路以及论文结构提出了许多具体的意见；每次提交初稿后，都能收到有针对性的修改建议，这让论文的内容和表达逐步得到改善。在此表示由衷的感谢。",
    "课程学习阶段，各位任课老师在专业知识方面打下的基础，对系统开发有直接的帮助；无论是数据库设计、后端框架的使用，还是前端页面的开发，都能从课堂所学中找到支撑。尤其是图神经网络这部分内容，课上打下的基础让后面的模型实现少走了不少弯路。",
    "同学们在系统测试和功能验证阶段提供了帮助，协助完成了部分测试用例的验证工作，并就操作体验提出了反馈意见；日常学习中的交流和讨论，也在一定程度上拓宽了思路，在此一并致谢。",
    "父母在整个大学学习期间给予了持续的支持，无论是生活上的保障还是心理上的鼓励，都是完成学业的重要依托；他们的付出是这篇论文背后最坚实的支撑，对此深怀感激。",
]:
    body_p(txt)

doc.save(DST)
print("saved", DST)
print("paras:", len(doc.paragraphs), "tables:", len(doc.tables), "sections:", len(doc.sections))
print("chars:", sum(len(x.text) for x in doc.paragraphs))
heads = [x.text.strip() for x in doc.paragraphs if x.style.name.startswith("Heading")]
print("headings:", len(heads))
for htxt in heads:
    print(" ", htxt)
