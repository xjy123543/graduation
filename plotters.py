from __future__ import annotations

from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


def configure_chinese_font():
    plt.rcParams["font.sans-serif"] = ["SimHei", "Microsoft YaHei", "Arial Unicode MS", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False


def line_plot(df: pd.DataFrame, x_col: str, y_cols: list[str], title: str, out_path: Path):
    configure_chinese_font()
    plt.figure(figsize=(12, 6))
    for c in y_cols:
        plt.plot(df[x_col], df[c], marker="o", label=c)
    plt.title(title)
    plt.xlabel(x_col)
    plt.ylabel("值")
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close()
    return out_path


def heatmap_plot(corr: pd.DataFrame, title: str, out_path: Path):
    configure_chinese_font()
    plt.figure(figsize=(12, 10))
    plt.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1, aspect="auto")
    plt.xticks(range(len(corr.columns)), corr.columns, rotation=90)
    plt.yticks(range(len(corr.index)), corr.index)
    plt.title(title)
    plt.colorbar(label="相关系数")
    plt.tight_layout()
    plt.savefig(out_path, dpi=300)
    plt.close()
    return out_path
