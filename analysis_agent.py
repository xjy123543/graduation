from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import json

from .config import AppSettings, KNOWLEDGE_DIR
from .data_context import discover_data_files, summarize_data_file
from .knowledge_loader import load_knowledge_text, build_context_summary
from .knowledge_indexer import build_results_index_md, collect_default_knowledge
from .prompt_builder import build_task_prompt, build_user_prompt
from .llm_clients import make_client, make_default_clients, get_default_model_name


@dataclass
class AgentResult:
    task_type: str
    final_answer: str
    model_opinions: list[str]
    data_context: str
    used_knowledge_files: list[str]
    workflow_trace: list[str]
    artifacts: list[str]
    thought_summary: str
    prediction_value: str | None = None
    prediction_interval: str | None = None
    plot_paths: list[str] | None = None
    plot_caption: str | None = None
    debug_log: str | None = None


class AnalysisAgent:
    def __init__(self, settings: AppSettings):
        self.settings = settings

    def infer_task_type(self, user_query: str) -> str:
        q = user_query.lower()
        if any(k in q for k in ["预测", "forecast", "predict", "forecasting"]):
            return "prediction"
        if any(k in q for k in ["画", "绘图", "图", "plot", "可视化", "热力图", "折线图", "网络图"]):
            return "plot"
        if any(k in q for k in ["报告", "docx", "word", "导出"]):
            return "report"
        if any(k in q for k in ["因果", "机制", "中介", "granger", "granger"]):
            return "analysis"
        return "analysis"

    def infer_plot_subtype(self, user_query: str) -> str:
        return "line"

    def _knowledge_paths(self) -> list[Path]:
        result_index = build_results_index_md()
        total_kb = collect_default_knowledge()
        return [
            KNOWLEDGE_DIR / "default_theory_kb.md",
            KNOWLEDGE_DIR / "knowledge_base.md",
            KNOWLEDGE_DIR / "thesis_index_kb.md",
            KNOWLEDGE_DIR / "project_data_index.md",
            KNOWLEDGE_DIR / "p1_corr_kb.md",
            KNOWLEDGE_DIR / "p2_granger_kb.md",
            KNOWLEDGE_DIR / "p3_mediation_kb.md",
            total_kb,
            result_index,
        ]

    def _build_data_context(self) -> str:
        files = discover_data_files()
        summaries = [summarize_data_file(p) for p in files[:20]]
        kb_paths = self._knowledge_paths()
        knowledge_text = load_knowledge_text(kb_paths)
        return build_context_summary(file_summaries=summaries, knowledge_text=knowledge_text)

    def _build_prompt(self, user_query: str, task_type: str, settings_text: str, data_context: str | None = None) -> str:
        data_context = data_context or self._build_data_context()
        return build_task_prompt(task_type) + "\n\n" + build_user_prompt(user_query, data_context, settings_text)

    def _compress_context(self, data_context: str, max_chars: int = 7000) -> str:
        if len(data_context) <= max_chars:
            return data_context
        parts = data_context.split("\n")
        keep = []
        total = 0
        for line in parts:
            if total + len(line) + 1 > max_chars:
                break
            keep.append(line)
            total += len(line) + 1
        return "\n".join(keep)

    def _provider_plan(self) -> list[str]:
        providers = ["deepseek", "siliconflow", "claude"]
        extra = self.settings.multi_model_list or []
        for p in extra:
            p = p.strip().lower()
            if p and p not in providers:
                providers.append(p)
        return providers

    def _invoke_one(self, provider: str, prompt: str) -> str:
        cfg = self.settings.get_provider_config(provider)
        if not cfg.api_key:
            default_cfg = self.settings.provider_configs.get(provider)
            if default_cfg and default_cfg.api_key:
                cfg = default_cfg
        client = make_client(provider, cfg.api_key, cfg.api_base)
        model = cfg.model_name or get_default_model_name(provider) or self.settings.model_name
        resp = client.chat(
            [{"role": "user", "content": prompt}],
            model=model,
            temperature=self.settings.temperature,
            max_tokens=self.settings.max_tokens,
            timeout=self.settings.timeout,
        )
        return resp.text

    def _workflow_plan(self, task_type: str, plot_subtype: str | None = None) -> list[str]:
        if task_type == "prediction":
            return ["识别任务", "提取数据上下文", "数值预测生成", "区间估计", "多模型讨论", "汇总最终结果"]
        if task_type == "report":
            return ["识别任务", "提取论文与结果索引", "组织章节结构", "多模型润色", "输出 Word 可用正文"]
        return ["识别任务", "提取知识库", "分析变量关系", "多模型讨论", "输出最终解释"]

    def _artifacts_for(self, task_type: str, plot_subtype: str | None = None) -> list[str]:
        mapping = {
            "prediction": ["预测结果", "风险提示", "图表建议"],
            "report": ["Word正文", "章节结构", "附录建议"],
            "analysis": ["机制解释", "证据链", "政策建议"],
        }
        return mapping.get(task_type, ["分析结论"])

    def _thought_summary(self, task_type: str, workflow_trace: list[str], artifacts: list[str], used_knowledge_files: list[str]) -> str:
        return (
            f"任务分流：{task_type}\n"
            f"工作流阶段：{' -> '.join(workflow_trace)}\n"
            f"产物类型：{', '.join(artifacts)}\n"
            f"引用知识文件：{', '.join(used_knowledge_files)}"
        )

    def _simple_prediction_from_history(self, user_query: str) -> tuple[str | None, str | None, str, str | None]:
        files = discover_data_files()
        target_file = None
        for p in files:
            if p.suffix.lower() in {".csv", ".xlsx", ".xls"}:
                target_file = p
                break
        if target_file is None:
            return None, None, "未找到可用于数值预测的数据文件，已退化为解释性预测。", None

        try:
            df = load_tabular_for_analysis(target_file)
        except Exception:
            return None, None, "数据文件无法解析，已退化为解释性预测。", None

        num = df.select_dtypes(include=[np.number]).copy()
        if num.shape[0] < 3 or num.shape[1] < 1:
            return None, None, "数值列过少，已退化为解释性预测。", str(target_file.name)

        ycol = num.columns[0]
        series = pd.to_numeric(num[ycol], errors="coerce").dropna().astype(float)
        if len(series) < 3:
            return None, None, "有效历史值过少，已退化为解释性预测。", str(target_file.name)

        x = np.arange(len(series), dtype=float)
        coef = np.polyfit(x, series.values, deg=1)
        next_x = float(len(series))
        pred = float(np.polyval(coef, next_x))
        residuals = series.values - np.polyval(coef, x)
        sigma = float(np.std(residuals, ddof=1)) if len(residuals) > 1 else float(np.std(residuals))
        lo = pred - 1.96 * sigma
        hi = pred + 1.96 * sigma
        return f"{pred:.4f}", f"[{lo:.4f}, {hi:.4f}]", f"基于 `{target_file.name}` 中首个数值列 `{ycol}` 的历史线性趋势外推。", str(target_file.name)

    def _build_prediction_payload(self, user_query: str) -> tuple[str, str, str, str | None]:
        pred, interval, note, source = self._simple_prediction_from_history(user_query)
        if pred is None:
            return "", "", note, source
        return pred, interval or "", note, source

    def run(self, user_query: str) -> AgentResult:
        task_type = self.infer_task_type(user_query)
        workflow_trace = self._workflow_plan(task_type)
        artifacts = self._artifacts_for(task_type)
        settings_text = json.dumps(
            {
                "provider": self.settings.provider,
                "model_name": self.settings.model_name,
                "temperature": self.settings.temperature,
                "max_tokens": self.settings.max_tokens,
                "multi_model_enabled": self.settings.multi_model_enabled,
                "multi_model_list": self.settings.multi_model_list,
                "workflow": workflow_trace,
            },
            ensure_ascii=False,
        )
        data_context = self._build_data_context()
        prompt = self._build_prompt(user_query, task_type, settings_text, data_context=data_context)
        compressed_context = self._compress_context(data_context)

        opinions: list[str] = []
        prediction_value = None
        prediction_interval = None
        plot_paths: list[str] | None = None
        plot_caption: str | None = None
        debug_log = None
        clients = make_default_clients()
        if task_type == "prediction":
            prediction_value, prediction_interval, pred_note, pred_source = self._build_prediction_payload(user_query)
            debug_log = f"prediction_source={pred_source or 'none'}"
            if prediction_value:
                prompt = prompt + f"\n\n【预测器补充】\n预测结果点估计：{prediction_value}\n预测区间：{prediction_interval}\n说明：{pred_note}\n"

        providers = self._provider_plan()
        for provider in providers[:3]:
            try:
                cfg = self.settings.get_provider_config(provider)
                if not cfg.api_key and provider in self.settings.provider_configs:
                    cfg = self.settings.provider_configs[provider]
                client = clients.get(provider) or make_client(provider, cfg.api_key, cfg.api_base)
                model = cfg.model_name or get_default_model_name(provider) or self.settings.model_name
                request_prompt = prompt
                if provider == "siliconflow":
                    request_prompt = prompt + (
                        "\n\n【SiliconFlow 精简上下文】\n"
                        + compressed_context[:7000]
                    )
                text = client.chat(
                    [{"role": "user", "content": request_prompt}],
                    model=model,
                    temperature=self.settings.temperature,
                    max_tokens=self.settings.max_tokens,
                    timeout=self.settings.timeout,
                ).text
                opinions.append(f"[{provider}]\n{text}")
            except Exception as e:
                opinions.append(f"[{provider}] 调用失败: {e}")

        if len(opinions) > 1:
            summary_prompt = (
                "请综合以下多个模型的观点，给出统一最终结论。\n"
                "要求：1. 先给共识；2. 再指出分歧；3. 最后给出可执行建议；4. 不要重复啰嗦。\n"
                "如果涉及预测，请结合 2023 年中国出口额 3.38 万亿美元进行锚定校验，并明确说明偏离原因。\n"
                f"【工作流】{workflow_trace}\n\n"
                + "\n\n".join(opinions)
            )
            try:
                summary_provider = self.settings.provider if self.settings.provider in providers else providers[0]
                final_answer = self._invoke_one(summary_provider, summary_prompt)
            except Exception:
                final_answer = "\n\n".join(opinions)
        else:
            final_answer = opinions[0] if opinions else "未能获得模型输出。"

        if task_type == "prediction" and prediction_value:
            final_answer = (
                f"预测结果点估计：{prediction_value}\n"
                f"预测区间：{prediction_interval}\n\n"
                + final_answer
            )

        if task_type == "prediction" and prediction_value:
            final_answer += "\n\n【锚定校验】2023 年中国出口额 3.38 万亿美元，若预测值偏离过大，请优先检查特征外推与模型稳定性。"

        if task_type == "plot" and plot_caption:
            final_answer = f"{plot_caption}\n\n{final_answer}"

        used_knowledge_files = [p.name for p in self._knowledge_paths()]
        thought_summary = self._thought_summary(task_type, workflow_trace, artifacts, used_knowledge_files)

        return AgentResult(
            task_type=task_type,
            final_answer=final_answer,
            model_opinions=opinions,
            data_context=data_context,
            used_knowledge_files=used_knowledge_files,
            workflow_trace=workflow_trace,
            artifacts=artifacts,
            thought_summary=thought_summary,
            prediction_value=prediction_value,
            prediction_interval=prediction_interval,
            plot_paths=plot_paths,
            plot_caption=plot_caption,
            debug_log=debug_log,
        )
