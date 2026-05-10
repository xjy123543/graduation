from __future__ import annotations

from pathlib import Path
import json
import os
from typing import Any

import pandas as pd

from .config import DATA_DIR


DATA_EXTS = {".csv", ".xlsx", ".xls", ".md", ".txt", ".json"}


def discover_data_files() -> list[Path]:
    if not DATA_DIR.exists():
        return []
    files: list[Path] = []
    for p in DATA_DIR.rglob("*"):
        if p.is_file() and p.suffix.lower() in DATA_EXTS:
            files.append(p)
    return sorted(files, key=lambda x: x.stat().st_mtime, reverse=True)


def summarize_csv(path: Path, head_rows: int = 3) -> str:
    df = pd.read_csv(path)
    cols = ", ".join(map(str, df.columns[:12]))
    head = df.head(head_rows).to_dict(orient="records")
    return f"CSV {path.name}: shape={df.shape}, columns=[{cols}]，head={json.dumps(head, ensure_ascii=False)[:800]}"


def summarize_excel(path: Path, head_rows: int = 3) -> str:
    xls = pd.ExcelFile(path)
    sheet_info = []
    for s in xls.sheet_names[:3]:
        df = pd.read_excel(path, sheet_name=s)
        sheet_info.append(f"sheet={s}, shape={df.shape}, cols={list(df.columns[:10])}")
    return f"Excel {path.name}: sheets={xls.sheet_names[:6]} | {'; '.join(sheet_info)}"


def summarize_text(path: Path, limit: int = 1800) -> str:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        text = path.read_text(encoding="utf-8-sig", errors="ignore")
    text = text.replace("\r\n", "\n")
    return f"TEXT {path.name}: {text[:limit]}"


def summarize_data_file(path: Path) -> str:
    suf = path.suffix.lower()
    try:
        if suf == ".csv":
            return summarize_csv(path)
        if suf in {".xlsx", ".xls"}:
            return summarize_excel(path)
        if suf in {".md", ".txt", ".json"}:
            return summarize_text(path)
    except Exception as e:
        return f"{path.name}: summarize_error={e!r}"
    return f"{path.name}: unsupported"


def load_tabular_for_analysis(path: Path) -> pd.DataFrame:
    suf = path.suffix.lower()
    if suf == ".csv":
        return pd.read_csv(path)
    if suf in {".xlsx", ".xls"}:
        return pd.read_excel(path)
    raise ValueError(f"不支持的数据格式: {path}")
