from __future__ import annotations

from pathlib import Path

from .config import PROMPT_DIR
from .knowledge_loader import load_knowledge_text, build_context_summary


TASK_PROMPTS = {
    "prediction": """你现在执行的是“外贸指标预测任务”。

必须基于知识库中的历史数据、过程数据和理论知识进行判断，不允许凭空编造结果。
输出时必须给出具体数值预测值，若可行同时给出区间预测。

要求：
1. 明确预测目标与可用历史信息；
2. 结合数理方法解释预测依据，例如趋势外推、回归、平滑或时间序列逻辑；
3. 说明不确定性来源；
4. 预测结果必须是数值，而不是只写“上升/下降”；
5. 若数据不足，可退化为解释性预测，但必须说明原因；
6. 回答中尽量引用数据文件、结果文件或知识库中的事实依据；
7. 不要输出与预测无关的长篇泛化建议。

输出格式：
- 预测目标：
- 历史依据：
- 数理方法：
- 预测结果（数值）：
- 预测区间：
- 解释分析：
- 数据来源：
- 风险与局限：""",
    "analysis": """你现在执行的是“外贸机制分析任务”。

这不是泛泛的文字总结，而是必须以“论文结论 + 中间过程数据 + 数据类别拆解 + 多模型独立过程”四层结构输出的分析。
所有结论必须能回溯到数据知识资料库、结果索引、过程文件或用户数据文件中的具体证据。

硬性要求：
1. 先明确本次分析涉及的目标变量、特征变量，以及它们分别属于哪一类数据（如宏观、金融、社会消费、贸易结构、对外投资、国际合作、过程指标等）。
2. 对每一类特征分别分析其对目标变量的影响，不得只写“总体上相关”。必须写出各类别特征的作用方向、强弱、是否显著、是否存在异质性。
3. 必须引用中间过程数据作为支撑，例如：相关系数、显著性水平、回归系数、滞后期结果、分组结果、稳健性检验、异常值处理前后变化等。
4. 若使用热力图、相关矩阵、Mantel、格兰杰、中介效应或其他过程结果，必须把这些中间结果写进解释里，不能只写最终结论。
5. 必须把“现象—证据—机制—结论”串起来，避免只给现象不解释来源。
6. 若某些结论无法从资料库或过程文件中直接找到，必须明确说明“当前资料未直接支持”，不能凭空补充。
7. 不要把不同类别特征混成一段空话，要分类别、分层次、分目标变量写清楚。
8. 如果存在多个模型观点，必须分别给出每个模型的独立分析过程，再给出综合结论；独立过程应包括该模型引用了哪些证据、如何推导、与其他模型差异在哪里。

建议输出结构：
- 1. 目标变量与分析对象
- 2. 各类别特征对目标变量的影响
- 3. 不同模型的独立分析过程
- 4. 中间过程数据与统计证据
- 5. 机制解释与业务含义
- 6. 综合结论与政策含义

每一部分都必须尽量引用具体数据事实，而不是抽象表述。""",
    "plot": """你现在执行的是“外贸数据可视化任务”。

必须优先由程序本地完成绘图，不允许把绘图任务交给大模型决定。
模型只负责根据生成结果撰写图表标题、图例说明和论文式解读。

绘图必须遵循以下原则：
1. 由程序从数据文件中自动识别图表类型；
2. 由程序自动读取数据库/知识库/结果文件中的真实数据字段；
3. 由程序调用本地绘图函数生成图片并保存到 export 目录；
4. 生成后再把图像插入 Word 报告；
5. 模型输出只允许对已生成图像做学术解释，不允许重新设计绘图方案。

允许的图表类型仅包括：
- 相关热力图
- 时间折线图
- 因果网络图

输出应围绕已经生成的图像展开，必须包含：
- 图表标题
- 图例说明
- 论文式解读
- 数据依据
- 若图像未生成，必须直接说明原因，不得改写成方案建议。
""",
    "report": """你现在执行的是“外贸分析报告生成任务”。

报告必须不是泛泛的摘要，而要基于中间过程数据写成可直接写入 Word 的论文式正文。
所有结论都应尽量来自数据知识资料库、结果索引、过程文件、相关矩阵、回归/检验结果或用户提供的数据文件。

硬性要求：
1. 报告必须按“目标变量—特征类别—中间证据—机制解释—结论”组织。
2. 必须写出各类别特征对目标变量的影响，不得只写总论。
3. 必须引用中间过程数据，例如相关系数、显著性、分组差异、滞后效应、稳健性结果或图表中的具体观察。
4. 必须明确指出哪些结论是由数据直接支持的，哪些是基于论文知识库中的理论解释。
5. 若某处资料不足，必须如实标注“当前资料未直接支持”。
6. 文风要正式、学术、连贯，适合直接粘贴进 docx。
7. 如果存在多个模型观点，报告中必须保留各模型的独立分析过程，再给出综合结论，不能只写最后共识。
8. 报告内容必须尽量引用过程文件（.md）中的中间步骤、统计结果与图表解释，用来补强知识库内容。
9. 知识库更新时应优先吸收过程文件中的结论、数值和方法描述，保证详实、准确、可追溯。

建议输出结构：
- 标题
- 数据与方法
- 各类别特征的影响分析
- 不同模型的独立分析过程
- 中间过程证据
- 机制解释
- 结论与建议

不要输出空泛的“总结性套话”，要把证据写实。""",
}


def load_base_prompts() -> tuple[str, str]:
    system = (PROMPT_DIR / "system_prompt.md").read_text(encoding="utf-8")
    developer = (PROMPT_DIR / "developer_prompt.md").read_text(encoding="utf-8")
    return system, developer


def build_user_prompt(user_query: str, data_context: str, settings_text: str = "") -> str:
    system_prompt, developer_prompt = load_base_prompts()
    return f"{system_prompt}\n\n{developer_prompt}\n\n【用户当前需求】\n{user_query}\n\n【已知数据上下文】\n{data_context}\n\n【用户指定参数】\n{settings_text}\n"


def build_task_prompt(task_type: str) -> str:
    return TASK_PROMPTS.get(task_type, TASK_PROMPTS["analysis"])


def build_context_from_files(file_summaries: list[str]) -> str:
    knowledge_paths = [
        Path(PROMPT_DIR).parent / "knowledge" / "default_theory_kb.md",
        Path(PROMPT_DIR).parent / "knowledge" / "knowledge_base.md",
        Path(PROMPT_DIR).parent / "knowledge" / "thesis_index_kb.md",
        Path(PROMPT_DIR).parent / "knowledge" / "default_total_knowledge.md",
    ]
    knowledge_text = load_knowledge_text(knowledge_paths)
    return build_context_summary(file_summaries=file_summaries, knowledge_text=knowledge_text)
