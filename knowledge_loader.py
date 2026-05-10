from __future__ import annotations

from pathlib import Path
from typing import Iterable


def load_knowledge_text(paths: Iterable[Path]) -> str:
    parts: list[str] = []
    for path in paths:
        if not path.exists():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            text = path.read_text(encoding="utf-8-sig", errors="ignore")
        parts.append(f"\n\n# Source: {path.name}\n\n{text}")
    return "\n".join(parts).strip()


def build_context_summary(file_summaries: list[str], knowledge_text: str) -> str:
    chunks = ["【项目知识库】", knowledge_text or "（暂无知识库内容）", "", "【文件摘要】"]
    chunks.extend(file_summaries or ["（暂无文件摘要）"])
    return "\n".join(chunks)


def build_context_for_prompt(file_summaries: list[str], knowledge_paths: Iterable[Path]) -> str:
    return build_context_summary(file_summaries, load_knowledge_text(knowledge_paths))
