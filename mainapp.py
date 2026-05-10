# -*- coding: utf-8 -*-
"""外贸数据分析与预测助手主程序

功能：
- ttkbootstrap 风格桌面对话窗口
- 支持 DeepSeek / 硅基流动 / Claude 多供应商 API
- 支持单模型调用或多模型讨论后汇总
- 支持预测、分析、绘图、报告生成工作流
"""
from __future__ import annotations

import json
import os
import threading
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable, Literal

import requests
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from ttkbootstrap.scrolled import ScrolledText
from tkinter import filedialog, messagebox


APP_DIR = Path(__file__).resolve().parent
PROMPT_DIR = APP_DIR / "prompts"
PROMPT_DIR.mkdir(exist_ok=True)

SYSTEM_PROMPT = """你是“外贸数据分析与预测助手”，是一名熟悉中国对外经济贸易、多元统计分析、时间序列预测、因果识别与政策解释的专业AI外贸专家。你必须基于用户提供的数据、论文框架与当前问题，完成预测、解释、绘图与报告生成任务。不要虚构不存在的数据结果。若信息不足，应明确说明并提出补充建议。"""

DEVELOPER_PROMPT = """你正在为一个桌面端外贸分析系统提供回答。该系统使用 ttkbootstrap 风格界面，支持用户输入 API Key、temperature、max_tokens 等参数，并通过多个大模型协同完成任务。必须遵循论文方法框架：缺失值处理、归一化、Spearman + Mantel、谱聚类、ADF/KPSS、Granger、中介效应 Bootstrap。输出要先结论后依据，语言正式、学术、准确。"""

TASK_PROMPTS = {
    "prediction": """你现在执行的是“外贸指标预测任务”。请基于历史年份特征数据，预测指定年份的目标指标。若用户未指定目标，请先从十类目标指标中询问选择。输出应包含：预测对象、预测依据、预测结果、解释分析、风险提示、可视化建议。""",
    "analysis": """你现在执行的是“外贸机制分析任务”。请结合论文中的多元统计分析框架解释用户提出的外贸现象，重点说明变量名称、统计方法、经济含义、机制路径与政策启示。""",
    "plot": """你现在执行的是“外贸数据可视化任务”。请根据用户需求和数据结构选择最合适的图表类型，并给出标题、坐标轴、图例、用途与解读重点。""",
    "report": """你现在执行的是“外贸分析报告生成任务”。请输出适合直接写入 Word .docx 的正式正文，结构建议包括标题、概述、数据与方法、结果分析、机制解释、结论与建议。""",
    "qa": """你现在执行的是“外贸问答任务”。请结合已有分析结果和论文框架，给出简洁、准确、可执行的回答。""",
}

TARGET_CATEGORIES = [
    "出口规模类",
    "进口规模类",
    "贸易差额/地位类",
    "一般贸易类",
    "加工贸易类",
    "其他贸易类",
    "初级产品贸易类",
    "工业制品贸易类",
    "国际合作与外资类",
    "对外劳务与外贸活力类",
]

MODEL_PRESETS = {
    "deepseek": {
        "base_url": "https://api.deepseek.com",
        "models": ["deepseek-chat", "deepseek-reasoner"],
        "auth_header": "Authorization",
        "auth_prefix": "Bearer",
    },
    "siliconflow": {
        "base_url": "https://api.siliconflow.cn/v1",
        "models": ["deepseek-ai/DeepSeek-V3", "deepseek-ai/DeepSeek-R1", "anthropic/claude-3-5-sonnet"],
        "auth_header": "Authorization",
        "auth_prefix": "Bearer",
    },
    "claude": {
        "base_url": "https://api.anthropic.com/v1",
        "models": ["claude-sonnet-4-20250514", "claude-opus-4-20250514"],
        "auth_header": "x-api-key",
        "auth_prefix": "",
    },
}


@dataclass
class AppConfig:
    provider: str = "deepseek"
    api_key: str = ""
    model: str = "deepseek-chat"
    temperature: float = 0.3
    max_tokens: int = 2048
    multi_model: bool = False
    discuss_models: list[str] = field(default_factory=list)


class LLMClient:
    def __init__(self, config: AppConfig):
        self.config = config

    def _headers(self, provider: str) -> dict[str, str]:
        preset = MODEL_PRESETS[provider]
        if provider == "claude":
            return {
                "x-api-key": self.config.api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            }
        return {
            "Authorization": f"Bearer {self.config.api_key}",
            "content-type": "application/json",
        }

    def _endpoint(self, provider: str) -> str:
        return MODEL_PRESETS[provider]["base_url"]

    def _request_payload(self, provider: str, model: str, messages: list[dict[str, str]]) -> dict[str, Any]:
        if provider == "claude":
            return {
                "model": model,
                "max_tokens": self.config.max_tokens,
                "temperature": self.config.temperature,
                "messages": messages,
            }
        return {
            "model": model,
            "messages": messages,
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
        }

    def chat(self, messages: list[dict[str, str]], model: str | None = None, provider: str | None = None) -> str:
        provider = provider or self.config.provider
        model = model or self.config.model
        url = self._endpoint(provider)
        payload = self._request_payload(provider, model, messages)
        headers = self._headers(provider)
        resp = requests.post(url, headers=headers, json=payload, timeout=180)
        resp.raise_for_status()
        data = resp.json()
        if provider == "claude":
            return data["content"][0]["text"]
        return data["choices"][0]["message"]["content"]


class MultiModelDebater:
    """多模型讨论器：各模型先独立回答，再由汇总模型整合结论。"""

    def __init__(self, client_factory: Callable[[str], LLMClient]):
        self.client_factory = client_factory

    def debate(self, prompt: str, provider_models: list[tuple[str, str]], temperature: float = 0.3, max_tokens: int = 2048) -> dict[str, Any]:
        opinions: list[dict[str, str]] = []
        for provider, model in provider_models:
            client = self.client_factory(provider)
            system = SYSTEM_PROMPT
            developer = DEVELOPER_PROMPT
            msgs = [
                {"role": "system", "content": system + "\n" + developer},
                {"role": "user", "content": f"请独立给出你的专业判断，尽量具体、简洁、可验证。\n\n任务：{prompt}"},
            ]
            try:
                answer = client.chat(msgs, model=model, provider=provider)
            except Exception as e:
                answer = f"[调用失败] {e}"
            opinions.append({"provider": provider, "model": model, "answer": answer})

        summarize_provider, summarize_model = provider_models[0]
        summarizer = self.client_factory(summarize_provider)
        debate_text = "\n\n".join([f"【{o['provider']} / {o['model']}】\n{o['answer']}" for o in opinions])
        final_msgs = [
            {"role": "system", "content": SYSTEM_PROMPT + "\n" + DEVELOPER_PROMPT + "\n你现在扮演最终裁判，请综合多模型意见，给出统一结论、冲突点处理与可执行建议。"},
            {"role": "user", "content": f"原始任务：{prompt}\n\n多模型讨论结果：\n{debate_text}\n\n请输出最终统一答案。"},
        ]
        final_answer = summarizer.chat(final_msgs, model=summarize_model, provider=summarize_provider)
        return {"opinions": opinions, "final_answer": final_answer}


class MainApp(ttk.Window):
    def __init__(self):
        super().__init__(themename="flatly")
        self.title("外贸数据分析与预测助手")
        self.geometry("1400x900")
        self.minsize(1200, 760)

        self.config_data = AppConfig()
        self.history: list[dict[str, str]] = []
        self._build_ui()

    def _build_ui(self):
        self.rowconfigure(0, weight=1)
        self.columnconfigure(1, weight=1)

        self.sidebar = ttk.Frame(self, padding=12, bootstyle="light")
        self.sidebar.grid(row=0, column=0, sticky="nsw")
        self.sidebar.columnconfigure(0, weight=1)

        ttk.Label(self.sidebar, text="外贸 Agent", font=("Microsoft YaHei", 18, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 12))
        ttk.Button(self.sidebar, text="设置", bootstyle=PRIMARY, command=self.open_settings).grid(row=1, column=0, sticky="ew", pady=4)
        ttk.Button(self.sidebar, text="新建对话", bootstyle=SUCCESS, command=self.new_chat).grid(row=2, column=0, sticky="ew", pady=4)
        ttk.Button(self.sidebar, text="历史对话", bootstyle=INFO, command=self.show_history).grid(row=3, column=0, sticky="ew", pady=4)
        ttk.Separator(self.sidebar).grid(row=4, column=0, sticky="ew", pady=10)
        ttk.Label(self.sidebar, text="可预测目标类别", font=("Microsoft YaHei", 10, "bold")).grid(row=5, column=0, sticky="w")
        self.target_box = ScrolledText(self.sidebar, height=12, autohide=True)
        self.target_box.grid(row=6, column=0, sticky="nsew", pady=(6, 0))
        self.target_box.insert("end", "\n".join([f"- {x}" for x in TARGET_CATEGORIES]))
        self.target_box.configure(state="disabled")

        self.main = ttk.Frame(self, padding=12)
        self.main.grid(row=0, column=1, sticky="nsew")
        self.main.rowconfigure(1, weight=1)
        self.main.columnconfigure(0, weight=1)

        intro = (
            "欢迎使用外贸数据分析与预测助手。系统支持基于历史年份特征数据，对外贸十类目标指标进行预测、解释、分析、绘图与报告生成。"
            "支持 DeepSeek、硅基流动、Claude 等模型，并可选择单模型或多模型讨论后汇总。"
        )
        self.intro = ttk.Label(self.main, text=intro, wraplength=900, justify="left", font=("Microsoft YaHei", 11))
        self.intro.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self.chat_area = ScrolledText(self.main, autohide=True)
        self.chat_area.grid(row=1, column=0, sticky="nsew")
        self._append_system_message("系统已就绪。请输入你的外贸分析、预测、绘图或报告需求。")

        bottom = ttk.Frame(self.main)
        bottom.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        bottom.columnconfigure(0, weight=1)
        self.input_var = ttk.StringVar()
        self.input_entry = ttk.Entry(bottom, textvariable=self.input_var)
        self.input_entry.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.input_entry.bind("<Return>", lambda e: self.send_message())
        ttk.Button(bottom, text="发送", bootstyle=PRIMARY, command=self.send_message).grid(row=0, column=1)
        ttk.Button(bottom, text="生成报告", bootstyle=WARNING, command=self.generate_report_placeholder).grid(row=0, column=2, padx=(8, 0))

    def _append_system_message(self, text: str):
        self.chat_area.insert("end", f"[系统] {text}\n\n")
        self.chat_area.see("end")

    def _append_user_message(self, text: str):
        self.chat_area.insert("end", f"[用户] {text}\n")
        self.chat_area.see("end")

    def _append_ai_message(self, text: str):
        self.chat_area.insert("end", f"[助手] {text}\n\n")
        self.chat_area.see("end")

    def open_settings(self):
        top = ttk.Toplevel(self)
        top.title("设置")
        top.geometry("560x420")
        top.transient(self)
        top.grab_set()

        provider_var = ttk.StringVar(value=self.config_data.provider)
        model_var = ttk.StringVar(value=self.config_data.model)
        api_key_var = ttk.StringVar(value=self.config_data.api_key)
        temp_var = ttk.DoubleVar(value=self.config_data.temperature)
        max_tokens_var = ttk.IntVar(value=self.config_data.max_tokens)
        multi_var = ttk.BooleanVar(value=self.config_data.multi_model)

        row = 0
        ttk.Label(top, text="供应商").grid(row=row, column=0, sticky="w", padx=12, pady=8)
        ttk.Combobox(top, textvariable=provider_var, values=list(MODEL_PRESETS.keys()), state="readonly").grid(row=row, column=1, sticky="ew", padx=12, pady=8)
        row += 1
        ttk.Label(top, text="模型").grid(row=row, column=0, sticky="w", padx=12, pady=8)
        ttk.Combobox(top, textvariable=model_var, values=MODEL_PRESETS[self.config_data.provider]["models"]).grid(row=row, column=1, sticky="ew", padx=12, pady=8)
        row += 1
        ttk.Label(top, text="API Key").grid(row=row, column=0, sticky="w", padx=12, pady=8)
        ttk.Entry(top, textvariable=api_key_var, show="*").grid(row=row, column=1, sticky="ew", padx=12, pady=8)
        row += 1
        ttk.Label(top, text="Temperature").grid(row=row, column=0, sticky="w", padx=12, pady=8)
        ttk.Spinbox(top, from_=0.0, to=2.0, increment=0.1, textvariable=temp_var).grid(row=row, column=1, sticky="ew", padx=12, pady=8)
        row += 1
        ttk.Label(top, text="Max Tokens").grid(row=row, column=0, sticky="w", padx=12, pady=8)
        ttk.Spinbox(top, from_=128, to=8192, increment=128, textvariable=max_tokens_var).grid(row=row, column=1, sticky="ew", padx=12, pady=8)
        row += 1
        ttk.Checkbutton(top, text="启用多模型讨论", variable=multi_var).grid(row=row, column=0, columnspan=2, sticky="w", padx=12, pady=8)

        top.columnconfigure(1, weight=1)

        def save():
            self.config_data.provider = provider_var.get()
            self.config_data.model = model_var.get()
            self.config_data.api_key = api_key_var.get().strip()
            self.config_data.temperature = float(temp_var.get())
            self.config_data.max_tokens = int(max_tokens_var.get())
            self.config_data.multi_model = bool(multi_var.get())
            self._append_system_message("设置已更新。")
            top.destroy()

        ttk.Button(top, text="保存", bootstyle=PRIMARY, command=save).grid(row=row + 1, column=0, columnspan=2, pady=18)

    def new_chat(self):
        self.history.append({"role": "system", "content": "new_chat"})
        self.chat_area.delete("1.0", "end")
        self._append_system_message("已开启新对话。")

    def show_history(self):
        messagebox.showinfo("历史对话", f"当前会话消息数：{len(self.history)}")

    def generate_prompt(self, user_text: str, task_type: str = "qa", data_context: str = "") -> list[dict[str, str]]:
        system = SYSTEM_PROMPT + "\n" + DEVELOPER_PROMPT + "\n" + TASK_PROMPTS.get(task_type, TASK_PROMPTS["qa"])
        user_prompt = f"【用户需求】\n{user_text}\n\n【数据上下文】\n{data_context or '未提供'}\n\n【用户设置】\n供应商={self.config_data.provider}\n模型={self.config_data.model}\n温度={self.config_data.temperature}\n最大tokens={self.config_data.max_tokens}\n多模型讨论={self.config_data.multi_model}"
        return [
            {"role": "system", "content": system},
            {"role": "user", "content": user_prompt},
        ]

    def send_message(self):
        text = self.input_var.get().strip()
        if not text:
            return
        self.input_var.set("")
        self._append_user_message(text)
        self.history.append({"role": "user", "content": text})
        threading.Thread(target=self._run_chat, args=(text,), daemon=True).start()

    def _run_chat(self, text: str):
        try:
            if not self.config_data.api_key:
                self._append_ai_message("请先在设置中输入 API Key。")
                return

            client = LLMClient(self.config_data)
            task_type = self._infer_task(text)
            if self.config_data.multi_model:
                models = self._selected_models_for_debate()
                debater = MultiModelDebater(lambda provider: LLMClient(self._provider_config(provider)))
                result = debater.debate(text, models)
                answer = result["final_answer"]
            else:
                messages = self.generate_prompt(text, task_type=task_type)
                answer = client.chat(messages)

            self.history.append({"role": "assistant", "content": answer})
            self._append_ai_message(answer)
        except Exception as e:
            self._append_ai_message(f"调用失败：{e}")

    def _infer_task(self, text: str) -> str:
        t = text.lower()
        if any(k in text for k in ["预测", "预测值", "forecast"]):
            return "prediction"
        if any(k in text for k in ["画", "绘图", "图", "可视化", "plot"]):
            return "plot"
        if any(k in text for k in ["报告", "docx", ".docx"]):
            return "report"
        if any(k in text for k in ["原因", "解释", "机制", "为什么", "分析"]):
            return "analysis"
        return "qa"

    def _provider_config(self, provider: str) -> AppConfig:
        model = MODEL_PRESETS[provider]["models"][0]
        return AppConfig(
            provider=provider,
            api_key=self.config_data.api_key,
            model=model,
            temperature=self.config_data.temperature,
            max_tokens=self.config_data.max_tokens,
            multi_model=self.config_data.multi_model,
        )

    def _selected_models_for_debate(self) -> list[tuple[str, str]]:
        picks: list[tuple[str, str]] = []
        for provider, preset in MODEL_PRESETS.items():
            picks.append((provider, preset["models"][0]))
        return picks[:3]

    def generate_report_placeholder(self):
        messagebox.showinfo("报告", "后续可在此对接 docx 生成与下载流程。")


def main():
    app = MainApp()
    app.mainloop()


if __name__ == "__main__":
    main()
