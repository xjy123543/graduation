from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

import numpy as np
import pandas as pd

from .config import DATA_DIR, EXPORT_DIR
from .plotters import line_plot, heatmap_plot, configure_chinese_font
from .reporter import create_structured_report


@dataclass
class LocalAnalysisResult:
    task_type: str
    title: str
    summary: str
    image_paths: list[Path]
    report_path: Path | None
    debug_log: str
    figure_kind: str | None = None
    source_file: str | None = None



def _find_csv(name: str = "data_pro.csv") -> Path | None:
    candidates = [DATA_DIR / name, DATA_DIR / "data" / name, DATA_DIR.parent / "data" / name]
    for p in candidates:
        if p.exists():
            return p
    for p in DATA_DIR.rglob(name):
        if p.exists():
            return p
    return None



def _read_csv(path: Path) -> pd.DataFrame:
    encodings = ["utf-8-sig", "utf-8", "gbk", "gb18030", "cp936"]
    last_err: Exception | None = None
    for enc in encodings:
        try:
            return pd.read_csv(path, encoding=enc)
        except Exception as e:
            last_err = e
    return pd.read_csv(path, encoding="latin1") if last_err else pd.read_csv(path)



def _numeric_df(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in out.columns:
        out[col] = pd.to_numeric(out[col], errors="ignore")
    return out.select_dtypes(include=[np.number])



def _auto_year_col(df: pd.DataFrame) -> str:
    for c in df.columns:
        if re.search(r"year|年份|时间|date|季度", str(c), re.I):
            return c
    return df.columns[0]



def _build_heatmap(df: pd.DataFrame, out: Path) -> tuple[str, str]:
    num = _numeric_df(df)
    if num.shape[1] < 2:
        raise ValueError("data_pro.csv 中可用于热力图的数值列少于2个")
    corr = num.corr(method="spearman")
    heatmap_plot(corr, "相关热力图（Spearman）", out)
    summary = (
        "图表标题：相关热力图（Spearman）\n"
        "图例说明：红色表示正相关，蓝色表示负相关，颜色越深代表相关越强。\n"
        "论文式解读：该图基于 `data_pro.csv` 的数值列计算 Spearman 相关系数，\n"
        "用于识别外贸核心指标与驱动因素之间的单调关联，并为后续机制分析提供数据依据。"
    )
    return str(out), summary



def _build_line_plot(df: pd.DataFrame, out: Path) -> tuple[str, str]:
    num = _numeric_df(df)
    if num.shape[1] < 1:
        raise ValueError("data_pro.csv 中没有可绘制折线图的数值列")
    x_col = _auto_year_col(df)
    y_cols = [c for c in num.columns[: min(3, len(num.columns))]]
    if x_col in y_cols and df.shape[1] > 1:
        x_col = df.columns[0]
    line_plot(df, x_col, y_cols, "时间折线图", out)
    summary = (
        f"图表标题：时间折线图\n"
        f"图例说明：横轴为 `{x_col}`，纵轴为自动选取的数值指标。\n"
        "论文式解读：该图展示了主要外贸指标的时间变化趋势，便于识别增长、波动和拐点。"
    )
    return str(out), summary



def _build_network_plot(df: pd.DataFrame, out: Path) -> tuple[str, str]:
    num = _numeric_df(df)
    if num.shape[1] < 2:
        raise ValueError("data_pro.csv 中可用于网络图的数值列少于2个")

    import networkx as nx
    import matplotlib.pyplot as plt
    import matplotlib

    matplotlib.use("Agg")
    configure_chinese_font()
    corr = num.corr(method="spearman")
    G = nx.Graph()
    cols = list(corr.columns)
    G.add_nodes_from(cols)
    for i, a in enumerate(cols):
        for b in cols[i + 1:]:
            w = float(corr.loc[a, b])
            if abs(w) >= 0.35:
                G.add_edge(a, b, weight=abs(w))

    plt.figure(figsize=(12, 8))
    pos = nx.spring_layout(G, seed=42)
    nx.draw_networkx_nodes(G, pos, node_size=800, node_color="#d9edf7")
    nx.draw_networkx_labels(G, pos, font_size=8)
    if G.edges():
        widths = [G[u][v]["weight"] * 2 for u, v in G.edges()]
        nx.draw_networkx_edges(G, pos, width=widths, alpha=0.7, edge_color="#2a6f97")
    plt.title("因果网络图（相关阈值关系）")
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(out, dpi=300)
    plt.close()

    summary = (
        "图表标题：因果网络图（相关阈值关系）\n"
        "图例说明：节点表示变量，连线表示相关关系超过阈值的变量对。\n"
        "论文式解读：该图用于展示变量之间的联系结构，为后续因果识别、机制链条分析提供候选边。"
    )
    return str(out), summary



def run_local_analysis(command: str) -> LocalAnalysisResult:
    csv_path = _find_csv("data_pro.csv")
    if csv_path is None:
        raise FileNotFoundError("未找到 data_pro.csv，请放在 app/data/ 或 data/ 目录下")

    df = _read_csv(csv_path)
    cmd = command.lower()
    image_paths: list[Path] = []
    report_path: Path | None = None
    debug = [f"source_file={csv_path}", f"shape={df.shape}"]

    if any(k in cmd for k in ["热力图", "heatmap", "相关"]):
        out = EXPORT_DIR / "local_heatmap_data_pro.png"
        img, summary = _build_heatmap(df, out)
        image_paths = [Path(img)]
        report_path = EXPORT_DIR / "local_heatmap_report.docx"
        create_structured_report("相关热力图报告", [("图表说明", summary), ("数据来源", f"`{csv_path.name}`")], report_path, image_paths)
        return LocalAnalysisResult("plot", "相关热力图", summary, image_paths, report_path, "; ".join(debug), "heatmap", csv_path.name)

    if any(k in cmd for k in ["折线图", "趋势图", "时间"]):
        out = EXPORT_DIR / "local_lineplot_data_pro.png"
        img, summary = _build_line_plot(df, out)
        image_paths = [Path(img)]
        report_path = EXPORT_DIR / "local_lineplot_report.docx"
        create_structured_report("时间折线图报告", [("图表说明", summary), ("数据来源", f"`{csv_path.name}`")], report_path, image_paths)
        return LocalAnalysisResult("plot", "时间折线图", summary, image_paths, report_path, "; ".join(debug), "line", csv_path.name)

    if any(k in cmd for k in ["网络图", "因果", "关系网", "granger"]):
        out = EXPORT_DIR / "local_network_data_pro.png"
        img, summary = _build_network_plot(df, out)
        image_paths = [Path(img)]
        report_path = EXPORT_DIR / "local_network_report.docx"
        create_structured_report("因果网络图报告", [("图表说明", summary), ("数据来源", f"`{csv_path.name}`")], report_path, image_paths)
        return LocalAnalysisResult("plot", "因果网络图", summary, image_paths, report_path, "; ".join(debug), "network", csv_path.name)

    out = EXPORT_DIR / "local_heatmap_data_pro.png"
    img, summary = _build_heatmap(df, out)
    image_paths = [Path(img)]
    report_path = EXPORT_DIR / "local_heatmap_report.docx"
    create_structured_report("相关热力图报告", [("图表说明", summary), ("数据来源", f"`{csv_path.name}`")], report_path, image_paths)
    return LocalAnalysisResult("plot", "相关热力图", summary, image_paths, report_path, "; ".join(debug), "heatmap", csv_path.name)
