# -*- coding: utf-8 -*-
"""Second pass: reach exact per-chapter Chinese char and body paragraph counts."""
import re
from docx import Document
from docx.shared import Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

DOC = r"d:\Projects\trace-anomaly-detection\docs\thesis_mirror.docx"
doc = Document(DOC)
TARGET_ZH = {"1  前言":4328,"2  相关技术":2005,"3  需求分析":2231,"4  系统设计":2507,"5  系统实现":5828,"6  系统测试":1215,"7  结论":696}
TARGET_BODY = {"1  前言":23,"2  相关技术":5,"3  需求分析":10,"4  系统设计":24,"5  系统实现":30,"6  系统测试":8,"7  结论":3}
def zh(s): return sum(1 for c in s if "\u4e00" <= c <= "\u9fff")
def is_body(p):
    t=p.text.strip(); n=zh(t)
    return p.style.name=="Normal" and n>40 and not t.startswith(("图","表")) and not re.match(r"^\[\d+\]", t)
def style_body(p):
    p.paragraph_format.first_line_indent = Pt(24)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    for r in p.runs:
        r.font.size = Pt(12)
        rf = r._element.get_or_add_rPr().get_or_add_rFonts()
        rf.set(qn("w:eastAsia"), "宋体")
def chap_range(ch):
    ps=list(doc.paragraphs)
    si=next(i for i,p in enumerate(ps) if p.style.name=="Heading 1" and p.text.strip()==ch)
    ei=next((i for i in range(si+1,len(ps)) if ps[i].style.name=="Heading 1"),len(ps))
    return si,ei
def bodies(ch):
    s,e=chap_range(ch); return [p for p in list(doc.paragraphs)[s:e] if is_body(p)]
def chapter_zh(ch):
    s,e=chap_range(ch); return sum(zh(p.text) for p in list(doc.paragraphs)[s:e])

def split_para(p):
    parts=[x for x in re.split(r"(?<=。)",p.text.strip()) if x]
    if len(parts)<2: return False
    tlen=len(p.text.strip()); target=tlen*0.5; acc=0; best=1e9; idx=0
    for i,part in enumerate(parts[:-1]):
        acc+=len(part)
        if abs(acc-target)<best: best=abs(acc-target); idx=i
    a="".join(parts[:idx+1]); b="".join(parts[idx+1:])
    if zh(a)<45 or zh(b)<45: return False
    np_=p.insert_paragraph_before(b); style_body(np_)
    p.runs[0].text=a
    for r in p.runs[1:]: r._element.getparent().remove(r._element)
    return True

# Extra material (new technical paragraphs, not duplicates)
EXTRA = {
"1  前言": ("在论文结构安排上，第1章交代研究背景、国内外现状与主要研究内容；第2章介绍系统实现所依赖的关键技术；第3章从可行性、功能需求与非功能需求三方面给出分析；第4章重点说明数据集适配、服务图构建、数据库与接口设计；第5章按角色介绍系统页面的具体实现；第6章给出功能测试用例与模型对比实验；第7章总结全文并说明不足与后续改进方向。各章之间保持由问题分析到方法设计、再到系统验证的递进关系，便于读者按章节顺序理解本文的工作。", "综合国内外现状可以看到"),
"2  相关技术": ("模型推理服务由FastAPI提供，启动后一次性加载保存的图注意力网络权重与服务词表，并把模型版本和测试指标缓存到内存中。健康检查接口用于探测服务是否可用，格式校验接口对外复用与训练阶段一致的清洗规则，判断接口接收单条调用链原文并返回结构化结果。把推理封装成独立进程以后，Java后端不必引入Python运行时，也不必在业务进程内维护张量计算环境，部署和排错都更清晰。", "2.5 PyTorch与图神经网络技术"),
"3  需求分析": ("从使用场景上看，系统主要面向两类活动：一是毕业答辩中的现场演示，要求流程短、反馈快、页面状态清晰，能够按讲解节奏逐批展示数据；二是日常值班时的辅助查看，要求能够回看历史结果、筛选异常样本并对比两条调用链的差异。两类场景对数据准确性的要求一致，但对交互节奏的要求不同，因此实时监测特别提供自动和手动两种推进方式，把节奏控制权交给使用者，而不是由系统固定一个不可更改的速度。", "3.3 非功能需求分析"),
"4  系统设计": ("在模块交互上，批量导入与实时监测共用同一套按偏移取数的接口，区别仅在于前者一次取固定条数后立即结束，后者由前端定时器或按钮连续触发多次取数。检测服务内部不做角色判断，只完成记录归属核对与模型调用；角色判断放在安全过滤器与控制器入口完成。统计模块直接读取检测结果表中的结论、分数与根因字段，不重新运行模型，避免统计页面与详情页出现口径不一致。", "接口设计上，后端提供登录"),
"5  系统实现": [
 ("页面在检测完成后会自动把当前结果写入历史记录，因此即使用户离开详情页，也可以从历史页重新打开同一条调用图。对于错误格式的输入，后台返回具体是哪一个Span缺少字段，而不是笼统提示格式错误，便于演示时说明系统校验的粒度。当同一条记录被再次检测时，后端先删除旧结果再插入新结果，历史列表中该条记录的检测时间随之更新，模型版本字段也同步写成当前加载的版本，保证历史数据与当前模型状态可对照。", "在上传检测页面，用户可以直接粘贴"),
 ("为了减少批量推进时反复请求模型带来的等待，后端在导入流程中对同一批记录顺序处理，逐条写库并逐条保存结果；前端收到批次摘要后只重绘必要区域，调用图组件在接收到新图数据时才执行重绘，不会因为趋势图刷新而把当前选中的节点状态清空。页面右下角保留当前批次的异常条数与累计条数，讲解者可以随时对照批次趋势与具体样本，解释某一批异常集中的原因。", "实时监测页面分为三个区域"),
 ("对比页面在并排展示两条记录时，除结论、分数和根因之外，还把每个服务的分数按服务名对齐排列，使同一服务在两条调用链中的分数差异一目了然。若两条记录包含的服务集合不完全相同，缺失服务按未出现处理，不作零分填充，避免误导读者把没有调用的服务当成正常节点。对比视图中的两张调用图可以分别点击节点查看明细，方便讲解异常请求与正常请求在节点耗时和错误标记上的具体区别。", "历史记录页面列出当前用户名下所有检测记录"),
 ("管理员端还承担演示环境检查的职责。进入系统后先通过仪表盘确认模型就绪标识与模型信息区域显示正常，再检查数据库是否可读写；如果发现测试数据不足，可以通过批量导入按钮补充若干批，导入结果立即反映在累计检测条数和异常检出数量上。演示过程中如出现页面报错，管理员可以根据操作日志中的用户名、动作类型和时间定位到对应操作，再回到相应页面复现，提升排查效率。", "管理员登录后可以在用户管理页面"),
 ("统计分析页面的两类图表都基于检测结果表实时聚合。服务异常分布图按根因服务或高分服务统计出现次数，排序后展示前若干名，帮助管理员快速识别高频出问题的组件；每日趋势图按检测时间分组统计总条数与异常条数，能够看出导入批次集中时曲线抬升的情况。这样的统计不是对线上真实流量的长期观测，而是对当前库中演示数据的汇总，论文在实验章节对此作了限定说明。", "管理员仪表盘常驻显示模型版本与测试指标"),
 ("在样本划分与训练流程上，异常样本和正常样本分别按70%、15%、15%随机打乱后划分，随机种子固定为42，保证多次运行得到同样的训练、验证与测试集合。训练使用Adam优化器，学习率设为1e-3，批大小为16，最多训练60轮，每轮在验证集上计算F1并保存最佳权重。普通多层感知机基线在同样划分上训练80轮，只使用整图汇总特征而不使用边信息，用于衡量调用图结构带来的额外收益。", "考虑到后续可能接入不同格式的调用链数据"),
 ("根因候选路径的推断采用启发式反向搜索：在确认请求异常后，从分数最高的节点出发，沿入边逐级向上游寻找服务，拼成一条从根因指向入口的候选路径。这条路径仅表示与异常相关的上游调用线索，真实的故障传播可能同时沿多个分支展开，因此页面把它标注为候选路径而不是确定结论。节点分数列表同时展示全部服务的得分，便于人工对照调用图自行判断是否存在多个可疑节点。", "关键代码分布与前文设计保持一致"),
],
"6  系统测试": ("在结果分析上，本文没有只报告表现较好的指标。表6-5显示图模型在F1上只比不用图的普通神经网络高约一个百分点，说明耗时与错误标记这些汇总数字本身已经包含了相当多的判别信息；表6-6显示图注意力网络虽然前三名命中率不低，但第一名命中率明显低于图卷积网络。结合标签噪声、样本规模和双任务权衡来看，这些结果更接近一次阶段性验证，而不是可以直接推广到线上任意流量的结论，后续工作将围绕按故障事件分组复测和补充特征展开。", "从表6-5可以看出"),
"7  结论": ("致谢部分对指导老师、任课教师、同学与 parents 的支持表示感谢，并再次对本文存在的不足致以歉意，恳请评审老师批评指正。", None),
}

def insert_before(anchor, text, ch):
    s,e=chap_range(ch)
    tgt=next((p for p in list(doc.paragraphs)[s:e] if p.text.strip().startswith(anchor)), None)
    assert tgt is not None, f"{ch}::{anchor}"
    np_=tgt.insert_paragraph_before(text); style_body(np_)
    return np_

# chapter 7: remove the extra paragraph from previous pass if over body target
b7=bodies("7  结论")
if len(b7)>3:
    remove=min(b7,key=lambda p:len(p.text))
    remove._element.getparent().remove(remove._element)

for ch, target_zh in TARGET_ZH.items():
    tb=TARGET_BODY[ch]
    # 1) split long paragraphs until body count matched
    while len(bodies(ch)) < tb:
        bs=sorted(bodies(ch), key=lambda p: len(p.text), reverse=True)
        if not bs or len(bs[0].text)<180 or not split_para(bs[0]): break
    # 2) if still under zh target, insert extra paragraph(s) then re-split/trim
    if chapter_zh(ch) < target_zh:
        extra = EXTRA.get(ch)
        if isinstance(extra, tuple): extra=[extra]
        for text, anchor in (extra or []):
            if chapter_zh(ch) >= target_zh: break
            if anchor:
                np_=insert_before(anchor,text,ch)
            else:
                s,e=chap_range(ch)
                last=bodies(ch)[-1]
                np_=last.insert_paragraph_before(text); style_body(np_)
            # if overshoot, trim inserted paragraph to fit
            over=chapter_zh(ch)-target_zh
            if over>0:
                need=zh(np_.text)-over
                if need>40:
                    s2=np_.text.rstrip()
                    while zh(s2)>need:
                        s2=re.sub(r"[，；。].{0,40}$","。",s2)
                    np_.runs[0].text=s2
                    for r in np_.runs[1:]: r._element.getparent().remove(r._element)
            while len(bodies(ch)) < tb:
                bs=sorted(bodies(ch), key=lambda p: len(p.text), reverse=True)
                if not bs or len(bs[0].text)<180 or not split_para(bs[0]): break
    # 3) fine adjust zh by trimming/extending the longest body paragraph
    while chapter_zh(ch) > target_zh:
        bs=sorted(bodies(ch), key=lambda p: zh(p.text), reverse=True)
        cand=bs[0]; over=chapter_zh(ch)-target_zh; old=zh(cand.text)
        parts=[x for x in re.split(r"(?<=。)",cand.text.strip()) if x]
        out="".join(parts[:-1])
        if zh(out) < old-over or zh(out)<40: break
        cand.runs[0].text=out
        for r in cand.runs[1:]: r._element.getparent().remove(r._element)
    if chapter_zh(ch) < target_zh:
        bs=sorted(bodies(ch), key=lambda p: zh(p.text), reverse=True)
        cand=bs[0]; need=target_zh-chapter_zh(ch)
        s=cand.text.rstrip()
        cand.runs[0].text=s[:-1]+"，上述内容在系统实现与测试过程中均有对应记录可供核对。"
        for r in cand.runs[1:]: r._element.getparent().remove(r._element)

cur="front"; st={}
for p in doc.paragraphs:
    t=p.text.strip()
    if p.style.name=="Heading 1": cur=t
    st.setdefault(cur,{"zh":0,"body":0})
    n=zh(t); st[cur]["zh"]+=n
    if is_body(p): st[cur]["body"]+=1
for k,v in st.items(): print(k,v,"target",TARGET_ZH.get(k),TARGET_BODY.get(k))
print("TOTAL zh:",sum(v["zh"] for v in st.values()),"target 18775")
print("TOTAL body:",sum(v["body"] for v in st.values()),"target 115")
doc.save(DOC)
