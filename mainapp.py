from __future__ import annotations

import json
from pathlib import Path
import threading

import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import filedialog, messagebox

from .config import AppSettings, ensure_dirs, DATA_DIR, EXPORT_DIR, DEFAULT_PROVIDER_CONFIGS
from .analysis_agent import AnalysisAgent
from .reporter import create_structured_report, append_images_section
from .knowledge_indexer import build_results_index_md, collect_default_knowledge, collect_category_knowledge


class MainApp(ttk.Window):
    def __init__(self):
        super().__init__(themename="flatly")
        ensure_dirs()
        self.title("外贸数据分析与预测助手")
        self.geometry("1680x980")
        self.minsize(1440, 900)
        self.settings = AppSettings.load()
        self.current_page = "chat"
        self.chat_sessions: list[dict] = []
        self.current_chat_id = None
        self.current_images: list[Path] = []
        self.latest_report_path: Path | None = None
        self.agent = AnalysisAgent(self.settings)
        self._build_ui()
        self._refresh_all_sidebars()
        self.show_page("chat")

    def _build_ui(self):
        self.columnconfigure(0, weight=1)
        self.columnconfigure(1, weight=4)
        self.rowconfigure(0, weight=1)

        self.nav_panel = ttk.Frame(self, padding=12)
        self.nav_panel.grid(row=0, column=0, sticky="nsew")
        self.nav_panel.rowconfigure(20, weight=1)
        self.nav_panel.columnconfigure(0, weight=1)

        self.content_panel = ttk.Frame(self, padding=12)
        self.content_panel.grid(row=0, column=1, sticky="nsew")
        self.content_panel.rowconfigure(0, weight=1)
        self.content_panel.columnconfigure(0, weight=1)

        self._build_nav()
        self._build_pages()

    def _nav_button(self, text: str, page: str, bootstyle: str = SECONDARY):
        return ttk.Button(self.nav_panel, text=text, bootstyle=bootstyle, command=lambda: self.show_page(page))

    def _build_nav(self):
        ttk.Label(self.nav_panel, text="外贸 Agent", font=("Microsoft YaHei", 18, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 12))
        self._nav_button("聊天主页", "chat", PRIMARY).grid(row=1, column=0, sticky="ew", pady=4)
        self._nav_button("模型设置", "models").grid(row=2, column=0, sticky="ew", pady=4)
        self._nav_button("数据库设置", "database").grid(row=3, column=0, sticky="ew", pady=4)
        self._nav_button("知识库", "knowledge").grid(row=4, column=0, sticky="ew", pady=4)
        self._nav_button("结果索引", "results").grid(row=5, column=0, sticky="ew", pady=4)
        self._nav_button("导出与图像", "export").grid(row=6, column=0, sticky="ew", pady=4)
        ttk.Separator(self.nav_panel).grid(row=7, column=0, sticky="ew", pady=10)
        ttk.Button(self.nav_panel, text="保存设置", bootstyle=SUCCESS, command=self.persist_settings).grid(row=8, column=0, sticky="ew", pady=4)
        ttk.Button(self.nav_panel, text="刷新索引", bootstyle=WARNING, command=self.refresh_all_indexes).grid(row=9, column=0, sticky="ew", pady=4)
        ttk.Button(self.nav_panel, text="导入数据文件", bootstyle=INFO, command=self.import_data_files).grid(row=10, column=0, sticky="ew", pady=4)
        ttk.Button(self.nav_panel, text="生成示例图", bootstyle=INFO, command=self.generate_sample_plot).grid(row=11, column=0, sticky="ew", pady=4)
        ttk.Button(self.nav_panel, text="清空对话", bootstyle=DANGER, command=self.clear_chat).grid(row=12, column=0, sticky="ew", pady=4)
        ttk.Button(self.nav_panel, text="历史对话", bootstyle=SECONDARY, command=self.open_history).grid(row=13, column=0, sticky="ew", pady=4)

    def _build_pages(self):
        self.pages: dict[str, ttk.Frame] = {}
        for name in ["chat", "models", "database", "knowledge", "results", "export"]:
            frame = ttk.Frame(self.content_panel)
            frame.grid(row=0, column=0, sticky="nsew")
            self.pages[name] = frame

        self._build_chat_page()
        self._build_models_page()
        self._build_database_page()
        self._build_knowledge_page()
        self._build_results_page()
        self._build_export_page()

    def show_page(self, name: str):
        self.current_page = name
        for n, frame in self.pages.items():
            frame.grid_remove()
        self.pages[name].grid()

    def _build_chat_page(self):
        page = self.pages["chat"]
        page.rowconfigure(2, weight=1)
        page.columnconfigure(0, weight=1)

        topbar = ttk.Frame(page)
        topbar.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        ttk.Button(topbar, text="报告", bootstyle=SECONDARY, command=lambda: self._set_query("请把当前分析整理成适合写入Word的报告正文。 ")).pack(side="left", padx=4)
        ttk.Button(topbar, text="预测", bootstyle=PRIMARY, command=lambda: self._set_query("请根据知识库对最重要的外贸指标做预测，并说明依据。 ")).pack(side="left", padx=4)
        ttk.Button(topbar, text="预测", bootstyle=PRIMARY, command=lambda: self._set_query("请根据知识库对最重要的外贸指标做预测，并说明依据。 ")).pack(side="left", padx=4)
        ttk.Button(topbar, text="报告", bootstyle=SECONDARY, command=lambda: self._set_query("请把当前分析整理成适合写入Word的报告正文。 ")).pack(side="left", padx=4)

        self.collapse_btn = ttk.Button(page, text="展开/收起思考区", bootstyle=SECONDARY, command=self.toggle_thought_panel)
        self.collapse_btn.grid(row=1, column=0, sticky="ew", pady=(0, 4))

        self.thought_visible = True
        self.split = ttk.Panedwindow(page, orient=HORIZONTAL)
        self.split.grid(row=2, column=0, sticky="nsew")

        self.thought_frame = ttk.Labelframe(self.split, text="模型思考内容", padding=10)
        self.reply_frame = ttk.Labelframe(self.split, text="回复内容", padding=10)
        self.split.add(self.thought_frame, weight=1)
        self.split.add(self.reply_frame, weight=4)

        self.thought_text = ttk.Text(self.thought_frame, wrap="word", height=30)
        self.thought_text.pack(fill="both", expand=True)
        self.thought_text.insert("end", "思考内容将显示在这里，可折叠查看。\n")

        self.reply_text = ttk.Text(self.reply_frame, wrap="word", height=30)
        self.reply_text.pack(fill="both", expand=True)
        self.reply_text.insert("end", "回复内容将显示在这里。\n")

        input_bar = ttk.Frame(page)
        input_bar.grid(row=3, column=0, sticky="ew", pady=(8, 0))
        input_bar.columnconfigure(0, weight=1)
        self.user_input = ttk.Entry(input_bar)
        self.user_input.grid(row=0, column=0, sticky="ew", padx=(0, 8))
        self.user_input.bind("<Return>", lambda e: self.send_message())
        ttk.Button(input_bar, text="发送", bootstyle=PRIMARY, command=self.send_message).grid(row=0, column=1)

        self.export_download_btn = ttk.Button(page, text="Word下载", bootstyle="warning-outline", command=self.download_latest_word)
        self.export_download_btn.place(relx=0.96, rely=0.93, anchor="se")
        self.export_download_btn.lift()
        self.export_download_btn.state(["disabled"])

        self.image_download_btn = ttk.Button(page, text="图像下载", bootstyle="info-outline", command=self.download_latest_image)
        self.image_download_btn.place(relx=0.96, rely=0.86, anchor="se")
        self.image_download_btn.lift()
        self.image_download_btn.state(["disabled"])

    def toggle_thought_panel(self):
        if self.thought_visible:
            self.split.forget(self.thought_frame)
            self.thought_visible = False
        else:
            self.split.insert(0, self.thought_frame, weight=1)
            self.thought_visible = True

    def _build_models_page(self):
        page = self.pages["models"]
        page.columnconfigure(0, weight=1)
        ttk.Label(page, text="模型设置", font=("Microsoft YaHei", 16, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 12))
        box = ttk.Labelframe(page, text="模型配置", padding=14)
        box.grid(row=1, column=0, sticky="ew")
        box.columnconfigure(1, weight=1)
        self._build_settings_widgets(box)

    def _build_database_page(self):
        page = self.pages["database"]
        page.columnconfigure(0, weight=1)
        ttk.Label(page, text="数据库与数据文件设置", font=("Microsoft YaHei", 16, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 12))
        box = ttk.Labelframe(page, text="数据路径", padding=14)
        box.grid(row=1, column=0, sticky="ew")
        ttk.Label(box, text=f"数据目录：{DATA_DIR}").pack(anchor="w", pady=4)
        ttk.Button(box, text="导入数据文件", bootstyle=INFO, command=self.import_data_files).pack(anchor="w", pady=4)
        ttk.Button(box, text="刷新数据摘要", bootstyle=WARNING, command=self.refresh_all_indexes).pack(anchor="w", pady=4)

    def _build_knowledge_page(self):
        page = self.pages["knowledge"]
        page.rowconfigure(1, weight=1)
        page.columnconfigure(0, weight=1)
        ttk.Label(page, text="知识库", font=("Microsoft YaHei", 16, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 12))
        self.knowledge_text = ttk.Text(page, wrap="word")
        self.knowledge_text.grid(row=1, column=0, sticky="nsew")

    def _build_results_page(self):
        page = self.pages["results"]
        page.rowconfigure(1, weight=1)
        page.columnconfigure(0, weight=1)
        ttk.Label(page, text="结果索引", font=("Microsoft YaHei", 16, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 12))
        self.results_text = ttk.Text(page, wrap="word")
        self.results_text.grid(row=1, column=0, sticky="nsew")

    def _build_export_page(self):
        page = self.pages["export"]
        page.columnconfigure(0, weight=1)
        ttk.Label(page, text="导出与图像", font=("Microsoft YaHei", 16, "bold")).grid(row=0, column=0, sticky="w", pady=(0, 12))
        box = ttk.Labelframe(page, text="导出操作", padding=14)
        box.grid(row=1, column=0, sticky="ew")
        ttk.Button(box, text="生成 DOCX 报告", bootstyle=SUCCESS, command=self.export_docx_dialog).pack(anchor="w", pady=4)
        ttk.Button(box, text="生成示例图", bootstyle=INFO, command=self.generate_sample_plot).pack(anchor="w", pady=4)
        ttk.Button(box, text="查看当前图像列表", bootstyle=SECONDARY, command=self.show_images_list).pack(anchor="w", pady=4)
        ttk.Button(box, text="收集总知识库", bootstyle=WARNING, command=self.collect_total_knowledge).pack(anchor="w", pady=4)
        ttk.Button(box, text="按类别生成知识库", bootstyle=PRIMARY, command=self.collect_category_prompt).pack(anchor="w", pady=4)
        ttk.Button(box, text="下载最近生成的 Word", bootstyle=INFO, command=self.download_latest_word).pack(anchor="w", pady=4)

    def _build_settings_widgets(self, parent):
        self.provider_var = ttk.StringVar(value=self.settings.provider)
        self.api_key_var = ttk.StringVar(value=self.settings.api_key)
        self.api_base_var = ttk.StringVar(value=self.settings.api_base)
        self.model_var = ttk.StringVar(value=self.settings.model_name)
        self.temp_var = ttk.DoubleVar(value=self.settings.temperature)
        self.max_tokens_var = ttk.IntVar(value=self.settings.max_tokens)
        self.multi_var = ttk.BooleanVar(value=self.settings.multi_model_enabled)
        self.multi_models_var = ttk.StringVar(value=",".join(self.settings.multi_model_list))
        self.provider_choice = ttk.StringVar(value=self.settings.provider)

        ttk.Label(parent, text="供应商选择").grid(row=0, column=0, sticky="w", pady=4)
        provider_box = ttk.Combobox(parent, textvariable=self.provider_choice, values=list(DEFAULT_PROVIDER_CONFIGS.keys()), state="readonly")
        provider_box.grid(row=0, column=1, sticky="ew", pady=4)
        provider_box.bind("<<ComboboxSelected>>", self.on_provider_change)

        fields = [
            ("API Key", self.api_key_var),
            ("API Base", self.api_base_var),
            ("模型名", self.model_var),
            ("多模型列表", self.multi_models_var),
        ]
        for i, (label, var) in enumerate(fields, start=1):
            ttk.Label(parent, text=label).grid(row=i, column=0, sticky="w", pady=4)
            ttk.Entry(parent, textvariable=var).grid(row=i, column=1, sticky="ew", pady=4)
        ttk.Label(parent, text="Temperature").grid(row=5, column=0, sticky="w", pady=4)
        ttk.Scale(parent, from_=0.0, to=1.5, variable=self.temp_var).grid(row=5, column=1, sticky="ew", pady=4)
        ttk.Label(parent, text="Max Tokens").grid(row=6, column=0, sticky="w", pady=4)
        ttk.Spinbox(parent, from_=256, to=8192, textvariable=self.max_tokens_var).grid(row=6, column=1, sticky="ew", pady=4)
        ttk.Checkbutton(parent, text="多模型协作模式", variable=self.multi_var).grid(row=7, column=0, columnspan=2, sticky="w", pady=6)
        ttk.Button(parent, text="测试连接", bootstyle=INFO, command=self.test_connection).grid(row=8, column=0, sticky="ew", pady=(8, 0))
        ttk.Button(parent, text="恢复默认", bootstyle=SECONDARY, command=self.restore_provider_default).grid(row=8, column=1, sticky="ew", pady=(8, 0))
        ttk.Button(parent, text="保存设置", bootstyle=SUCCESS, command=self.persist_settings).grid(row=9, column=0, sticky="ew", pady=(8, 0))

    def on_provider_change(self, _event=None):
        provider = self.provider_choice.get().strip().lower()
        cfg = DEFAULT_PROVIDER_CONFIGS.get(provider)
        if not cfg:
            return
        self.provider_var.set(provider)
        self.api_key_var.set(cfg.get("api_key", ""))
        self.api_base_var.set(cfg.get("api_base", ""))
        self.model_var.set(cfg.get("model_name", ""))

    def restore_provider_default(self):
        self.on_provider_change()
        messagebox.showinfo("完成", "已恢复当前供应商默认配置。")

    def _refresh_data_preview(self):
        from .data_context import discover_data_files, summarize_data_file
        files = discover_data_files()
        if hasattr(self, "data_text"):
            self.data_text.delete("1.0", "end")
            if not files:
                self.data_text.insert("end", f"未找到 app/data 下的数据文件。\n建议把 p1-p3 的 CSV/MD/XLSX 备份到该目录。")
                return
            for p in files[:20]:
                self.data_text.insert("end", summarize_data_file(p) + "\n\n")

    def _refresh_result_index_preview(self):
        out = build_results_index_md()
        text = out.read_text(encoding="utf-8", errors="ignore")
        if hasattr(self, "results_text"):
            self.results_text.delete("1.0", "end")
            self.results_text.insert("end", text[:8000])
        if hasattr(self, "knowledge_text"):
            self.knowledge_text.delete("1.0", "end")
            self.knowledge_text.insert("end", collect_default_knowledge().read_text(encoding="utf-8", errors="ignore")[:6000])

    def _refresh_all_sidebars(self):
        self._refresh_data_preview()
        self._refresh_result_index_preview()

    def refresh_all_indexes(self):
        self._refresh_all_sidebars()
        messagebox.showinfo("完成", "已刷新数据与结果索引。")

    def collect_total_knowledge(self):
        out = collect_default_knowledge()
        messagebox.showinfo("完成", f"默认总知识库已生成：{out}")
        self._refresh_all_sidebars()

    def collect_category_prompt(self):
        categories = ["原始数据", "过程数据", "理论知识", "论文知识", "结果索引"]
        from . import knowledge_indexer
        for category in categories:
            knowledge_indexer.collect_category_knowledge(category)
        messagebox.showinfo("完成", "各类别知识库已生成。")
        self._refresh_all_sidebars()

    def persist_settings(self):
        self._sync_settings()
        self.settings.save()
        messagebox.showinfo("完成", "设置已保存。")

    def test_connection(self):
        self._sync_settings()
        self.agent.settings = self.settings
        provider = self.provider_var.get().strip()
        cfg = self.settings.get_provider_config(provider)
        if not cfg.api_key:
            messagebox.showwarning("未配置", f"{provider} 的 API Key 为空。")
            return
        try:
            self.agent._invoke_one(provider, "请只回复：连接成功")
            messagebox.showinfo("成功", f"{provider} 连接成功。")
        except Exception as e:
            messagebox.showerror("失败", str(e))

    def import_data_files(self):
        paths = filedialog.askopenfilenames(title="选择数据文件", filetypes=[("Data files", "*.csv *.xlsx *.xls *.md *.txt *.json")])
        if not paths:
            return
        for p in paths:
            src = Path(p)
            dst = DATA_DIR / src.name
            dst.write_bytes(src.read_bytes())
        self.refresh_all_indexes()
        messagebox.showinfo("完成", "文件已复制到 app/data 目录。")

    def new_chat(self):
        self.clear_chat()
        self.chat_sessions.append({"id": len(self.chat_sessions) + 1, "messages": []})

    def clear_chat(self):
        if hasattr(self, "thought_text"):
            self.thought_text.delete("1.0", "end")
            self.thought_text.insert("end", "思考内容将显示在这里，可折叠查看。\n")
        if hasattr(self, "reply_text"):
            self.reply_text.delete("1.0", "end")
            self.reply_text.insert("end", "回复内容将显示在这里。\n")

    def open_history(self):
        history_text = json.dumps(self.chat_sessions[-20:], ensure_ascii=False, indent=2)
        messagebox.showinfo("历史对话", history_text or "暂无历史对话")

    def _sync_settings(self):
        self.settings.provider = self.provider_var.get().strip()
        self.settings.api_key = self.api_key_var.get().strip()
        self.settings.api_base = self.api_base_var.get().strip()
        self.settings.model_name = self.model_var.get().strip()
        self.settings.temperature = float(self.temp_var.get())
        self.settings.max_tokens = int(self.max_tokens_var.get())
        self.settings.multi_model_enabled = bool(self.multi_var.get())
        self.settings.multi_model_list = [s.strip() for s in self.multi_models_var.get().split(",") if s.strip()]
        self.settings.set_provider_config(self.settings.provider, self.settings.api_key, self.settings.api_base, self.settings.model_name)

    def send_message(self):
        user_query = self.user_input.get().strip()
        if not user_query:
            return
        self.user_input.delete(0, "end")
        self.chat_sessions.append({"role": "user", "content": user_query})
        self._append_user_request(user_query)
        threading.Thread(target=self._worker, args=(user_query,), daemon=True).start()

    def _append_user_request(self, text: str):
        self.reply_text.insert("end", f"用户：{text}\n\n")
        self.reply_text.see("end")

    def _is_report_command(self, text: str) -> bool:
        q = text.lower()
        return any(k in q for k in ["报告", "word", "docx", "导出"])

    def send_workflow_demo(self):
        self._set_query("请基于论文知识库说明我国对外经济贸易发展的机制、结果和政策启示，并给出适合写入论文的结构化内容。")
        self.send_message()

    def _set_query(self, text: str):
        self.user_input.delete(0, "end")
        self.user_input.insert(0, text)
        self.user_input.focus_set()

    def _worker(self, user_query: str):
        try:
            self.after(0, self._sync_settings)
            self.agent.settings = self.settings
            result = self.agent.run(user_query)
            thought = (
                f"[任务类型: {result.task_type}]\n"
                f"[工作流: {' -> '.join(result.workflow_trace)}]\n"
                f"[产物建议: {', '.join(result.artifacts)}]\n"
                f"[知识文件: {', '.join(result.used_knowledge_files)}]\n"
            )
            if result.prediction_value:
                thought += f"[预测值: {result.prediction_value}] [区间: {result.prediction_interval}]\n"
            if result.debug_log:
                thought += f"[调试日志: {result.debug_log}]\n"
            thought += f"\n{result.thought_summary}\n"
            self.after(0, lambda: self._append_answer(thought, result.final_answer))
        except Exception as e:
            err = str(e)
            self.after(0, lambda err=err: self._append_answer("", f"调用失败：{err}"))

    def _flash_ready(self, btn):
        btn.configure(bootstyle="success")
        self.after(250, lambda: btn.configure(bootstyle="warning-outline"))
        self.after(500, lambda: btn.configure(bootstyle="success"))

    def _append_answer(self, thought: str, answer: str):
        if thought:
            self.thought_text.insert("end", thought + "\n")
            self.thought_text.see("end")
        self.reply_text.insert("end", f"AI：{answer}\n\n")
        self.reply_text.see("end")
        self.chat_sessions.append({"role": "assistant", "content": answer, "thought": thought})

    def _build_report_with_images(self):
        body = self.reply_text.get("1.0", "end")
        body = append_images_section(body, self.current_images)
        out = EXPORT_DIR / "conversation_report.docx"
        sections = [
            ("回复内容", body),
            ("设置", f"provider={self.provider_var.get()}, model={self.model_var.get()}, temperature={self.temp_var.get():.2f}, max_tokens={self.max_tokens_var.get()}, multi_model={self.multi_var.get()}"),
        ]
        create_structured_report("外贸数据分析与预测对话报告", sections, out, self.current_images)
        self.latest_report_path = out
        return out

    def export_docx_dialog(self):
        try:
            out = self._build_report_with_images()
            self.export_download_btn.state(["!disabled"])
            self.export_download_btn.configure(text="Word下载已就绪")
            self._flash_ready(self.export_download_btn)
            messagebox.showinfo("完成", f"已导出：{out}")
        except Exception as e:
            messagebox.showerror("导出失败", str(e))

    def download_latest_word(self):
        if self.latest_report_path is None or not self.latest_report_path.exists():
            messagebox.showwarning("未生成", "尚未生成可下载的 Word 文档。请先执行一次报告导出或绘图任务。")
            return
        dest = filedialog.asksaveasfilename(defaultextension=".docx", filetypes=[("Word document", "*.docx")], initialfile=self.latest_report_path.name)
        if not dest:
            return
        Path(dest).write_bytes(self.latest_report_path.read_bytes())
        messagebox.showinfo("完成", f"已保存到：{dest}")

    def download_latest_image(self):
        messagebox.showwarning("已移除", "图像绘制功能已关闭。")

    def generate_sample_plot(self):
        messagebox.showwarning("已移除", "示例图功能已关闭。")

    def show_images_list(self):
        messagebox.showwarning("已移除", "当前不再管理图像列表。")


def main():
    app = MainApp()
    app.mainloop()


if __name__ == "__main__":
    main()
