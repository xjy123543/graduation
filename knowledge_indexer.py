from __future__ import annotations

from pathlib import Path
from datetime import datetime
import json
import re
from collections import Counter

from .config import PROJECT_DIR, KNOWLEDGE_DIR


SCAN_ROOTS = [
    PROJECT_DIR / "p1",
    PROJECT_DIR / "p2",
    PROJECT_DIR / "p3",
    PROJECT_DIR / "selection_phase2",
    PROJECT_DIR / "data_ana_corr_results",
    PROJECT_DIR / "app" / "knowledge",
    PROJECT_DIR / "app" / "prompts",
]

TEXT_EXTS = {".md", ".txt", ".csv", ".json"}
EXCEL_EXTS = {".xlsx", ".xls"}

CATEGORY_MAP = {
    "原始数据": ["data_pro.csv", "phase1_selected_raw_dataset.csv", "processed_full_dataset.csv"],
    "过程数据": ["processed", "smoothing", "stationarity", "run_summary", "phase1", "phase2", "granger", "mediation"],
    "理论知识": ["default_theory_kb.md"],
    "论文知识": ["knowledge_base.md", "thesis_index_kb.md", "p1_corr_kb.md", "p2_granger_kb.md", "p3_mediation_kb.md"],
    "结果索引": ["results_index_kb.md", "default_total_knowledge.md", "project_data_index.md"],
}


def discover_result_files() -> list[Path]:
    files: list[Path] = []
    for root in SCAN_ROOTS:
        if not root.exists():
            continue
        for p in root.rglob("*"):
            if p.is_file() and p.suffix.lower() in TEXT_EXTS | EXCEL_EXTS:
                files.append(p)
    return sorted(files, key=lambda p: p.stat().st_mtime, reverse=True)


def _category_of(path: Path) -> str:
    name = path.name.lower()
    for category, keys in CATEGORY_MAP.items():
        for key in keys:
            if key.lower() in name:
                return category
    if path.parts and "knowledge" in path.parts:
        return "理论知识" if "theory" in name else "论文知识"
    if path.parts and any(part in path.parts for part in ["p1", "p2", "p3", "selection_phase2", "data_ana_corr_results"]):
        return "过程数据"
    return "结果索引"


def _read_text_any(path: Path) -> str:
    encodings = ["utf-8", "utf-8-sig", "gbk", "gb18030", "cp936", "latin1"]
    for enc in encodings:
        try:
            return path.read_text(encoding=enc)
        except Exception:
            continue
    return path.read_text(encoding="utf-8", errors="ignore")



def _extract_keywords(text: str, limit: int = 12) -> list[str]:
    tokens = re.findall(r"[\u4e00-\u9fff]{2,}|[A-Za-z][A-Za-z0-9_\-]{2,}", text)
    counts = Counter(tokens)
    return [w for w, _ in counts.most_common(limit)]



def _extract_stats(text: str) -> dict[str, list[str]]:
    stats = {
        "corr": re.findall(r"(?:Spearman|Pearson|相关系数|相关矩阵)[^\n]{0,120}", text, flags=re.I),
        "pvalue": re.findall(r"p\s*[<=>]\s*0?\.\d+|显著性[^\n]{0,60}", text, flags=re.I),
        "coef": re.findall(r"(?:系数|回归系数|β|beta)[^\n]{0,120}", text, flags=re.I),
        "lag": re.findall(r"(?:滞后|lag|lead)[^\n]{0,120}", text, flags=re.I),
        "group": re.findall(r"(?:分组|异质性|稳健性|稳健)[^\n]{0,120}", text, flags=re.I),
        "conclusion": re.findall(r"(?:结论|结果表明|表明|认为|说明)[^\n]{0,160}", text, flags=re.I),
    }
    for k, v in stats.items():
        stats[k] = v[:8]
    return stats



def _summarize_md(path: Path) -> str:
    text = _read_text_any(path)
    rel = path.relative_to(PROJECT_DIR) if path.is_relative_to(PROJECT_DIR) else path
    lines = text.splitlines()
    headings = [ln.strip() for ln in lines if ln.strip().startswith("#")][:12]
    keywords = _extract_keywords(text)
    stats = _extract_stats(text)
    return (
        f"MD {rel}: lines={len(lines)}, headings={headings[:6]}, keywords={keywords[:10]}, "
        f"corr={stats['corr']}, pvalue={stats['pvalue']}, coef={stats['coef']}, lag={stats['lag']}, "
        f"group={stats['group']}, conclusion={stats['conclusion']}"
    )



def summarize_result_file(path: Path) -> str:
    suf = path.suffix.lower()
    rel = path.relative_to(PROJECT_DIR) if path.is_relative_to(PROJECT_DIR) else path
    if suf == ".csv":
        try:
            import pandas as pd
            df = pd.read_csv(path)
            head = df.head(5).to_dict(orient="records")
            return f"CSV {rel}: shape={df.shape}, cols={list(df.columns[:20])}, head={head}"
        except Exception as e:
            return f"CSV {rel}: error={e!r}"
    if suf in {".md", ".txt"}:
        try:
            return _summarize_md(path)
        except Exception as e:
            return f"TEXT {rel}: error={e!r}"
    if suf in EXCEL_EXTS:
        try:
            import pandas as pd
            xls = pd.ExcelFile(path)
            return f"EXCEL {rel}: sheets={xls.sheet_names[:8]}"
        except Exception as e:
            return f"EXCEL {rel}: error={e!r}"
    if suf == ".json":
        try:
            data = json.loads(_read_text_any(path))
            if isinstance(data, dict):
                return f"JSON {rel}: keys={list(data.keys())[:20]}"
            return f"JSON {rel}: type=list len={len(data)}"
        except Exception as e:
            return f"JSON {rel}: error={e!r}"
    return f"{rel}: unsupported"


def _group_by_category(files: list[Path]) -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = {k: [] for k in CATEGORY_MAP}
    for p in files:
        grouped.setdefault(_category_of(p), []).append(summarize_result_file(p))
    return grouped



def _aggregate_category_summaries(files: list[Path]) -> dict[str, dict[str, object]]:
    grouped = _group_by_category(files)
    agg: dict[str, dict[str, object]] = {}
    for category, items in grouped.items():
        keywords: list[str] = []
        captions: list[str] = []
        for item in items:
            kws = re.findall(r"keywords=\[(.*?)\]", item)
            if kws:
                keywords.extend([k.strip(" '\"") for k in kws[0].split(",") if k.strip()])
            captions.extend(re.findall(r"conclusion=\[(.*?)\]", item))
        agg[category] = {
            "count": len(items),
            "top_keywords": Counter(keywords).most_common(20),
            "items": items,
        }
    return agg


def build_results_index_md() -> Path:
    KNOWLEDGE_DIR.mkdir(parents=True, exist_ok=True)
    files = discover_result_files()
    lines = ["# 项目结果文件自动索引", "", f"- 生成时间：{datetime.now().isoformat(timespec='seconds')}", f"- 扫描文件数：{len(files)}", ""]
    by_root: dict[str, list[str]] = {}
    for p in files:
        root = next((r.name for r in SCAN_ROOTS if r in p.parents), "other")
        by_root.setdefault(root, []).append(summarize_result_file(p))

    for root, summaries in by_root.items():
        lines.append(f"## {root}")
        lines.extend([f"- {s}" for s in summaries[:200]])
        lines.append("")

    out = KNOWLEDGE_DIR / "results_index_kb.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def collect_default_knowledge() -> Path:
    files = discover_result_files()
    lines = [
        "# 默认总知识库",
        "",
        f"- 生成时间：{datetime.now().isoformat(timespec='seconds')}",
        f"- 采集文件数：{len(files)}",
        "- 目标：将过程文件、结果索引、论文结论和数据摘要统一入库，便于后续检索与分析。",
        "",
    ]
    grouped = _aggregate_category_summaries(files)
    for category in ["原始数据", "过程数据", "理论知识", "论文知识", "结果索引"]:
        lines.append(f"## {category}")
        meta = grouped.get(category, {"count": 0, "top_keywords": [], "items": []})
        lines.append(f"- 文件数量：{meta['count']}")
        top_keywords = meta.get("top_keywords", [])
        if top_keywords:
            lines.append(f"- 高频关键词：{top_keywords[:20]}")
        items = meta.get("items", []) or []
        if not items:
            lines.append("- 暂无")
        else:
            for s in items[:300]:
                lines.append(f"- {s}")
        lines.append("")

    out = KNOWLEDGE_DIR / "default_total_knowledge.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def collect_category_knowledge(category: str) -> Path:
    files = discover_result_files()
    grouped = _aggregate_category_summaries(files)
    meta = grouped.get(category, {"count": 0, "top_keywords": [], "items": []})
    lines = [
        f"# 分类知识库 - {category}",
        "",
        f"- 生成时间：{datetime.now().isoformat(timespec='seconds')}",
        f"- 采集文件数：{meta['count']}",
        f"- 高频关键词：{meta.get('top_keywords', [])[:20]}",
        "- 目标：保留该类别的中间过程、证据链与结论摘要，方便论文写作时回溯。",
        "",
    ]
    for s in meta.get("items", []) or []:
        lines.append(f"- {s}")
    out = KNOWLEDGE_DIR / f"{category}_knowledge_kb.md"
    out.write_text("\n".join(lines), encoding="utf-8")
    return out
