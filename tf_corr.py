# -*- coding: utf-8 -*-
"""
绘制“全部变量（目标+特征）”的 Spearman 相关性热力图。
仅输出这一张图，并在“所有变量间”的相关方块中标注：
- 相关系数 > 0.90：红色星号 *
- 相关系数 > 0.75：橙色星号 *
"""

from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl


INPUT_FILE = Path(r"data_proj_raw2.xlsx")
OUTPUT_DIR = Path(r"data_ana_corr_results")
INDEX_COL = "年份_"


def configure_chinese_fonts() -> None:
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = [
        "Microsoft YaHei",
        "SimHei",
        "Noto Sans CJK SC",
        "Arial Unicode MS",
        "DejaVu Sans",
    ]
    plt.rcParams["axes.unicode_minus"] = False
    mpl.rcParams["pdf.fonttype"] = 42
    mpl.rcParams["ps.fonttype"] = 42


def truncate_name(text: str, max_len: int = 18) -> str:
    return text if len(text) <= max_len else text[: max_len - 1] + "…"


def load_numeric_data(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"未找到输入文件: {path}")

    df = pd.read_excel(path)

    if INDEX_COL in df.columns:
        for col in df.columns:
            if col != INDEX_COL:
                df[col] = pd.to_numeric(df[col], errors="coerce")
        df = df.set_index(INDEX_COL)
    else:
        for col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    numeric_df = df.select_dtypes(include=[np.number]).copy()
    if numeric_df.shape[1] < 2:
        raise ValueError("可用数值变量少于2个，无法绘制相关性热图。")

    return numeric_df


def plot_all_vars_corr_with_stars(corr: pd.DataFrame, save_png: Path, save_pdf: Path) -> None:
    n = len(corr.columns)
    fig_size = max(12, n * 0.35)

    fig, ax = plt.subplots(figsize=(fig_size, fig_size), facecolor="white")
    im = ax.imshow(corr.values, cmap="RdBu_r", vmin=-1, vmax=1, aspect="equal")

    ax.set_xticks(np.arange(n))
    ax.set_yticks(np.arange(n))

    fs = 6 if n > 30 else 8
    ax.set_xticklabels([truncate_name(c, 20) for c in corr.columns], rotation=90, fontsize=fs)
    ax.set_yticklabels([truncate_name(i, 20) for i in corr.index], fontsize=fs)

    # 在“所有变量间”的方块打星号（不含对角线）
    for i in range(n):
        for j in range(n):
            if i == j:
                continue

            val = corr.iloc[i, j]
            if pd.isna(val):
                continue

            if val > 0.90:
                ax.text(j, i, "*", ha="center", va="center", color="red", fontsize=12, fontweight="bold")
            elif val > 0.75:
                ax.text(j, i, "*", ha="center", va="center", color="orange", fontsize=11, fontweight="bold")

    ax.set_title("全部变量 Spearman 相关性热图（全变量阈值星号标注）", fontsize=14, fontweight="bold")
    cbar = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.02)
    cbar.set_label("Spearman 相关系数")

    plt.tight_layout()
    plt.savefig(save_png, dpi=300, bbox_inches="tight")
    plt.savefig(save_pdf, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    configure_chinese_fonts()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    numeric_df = load_numeric_data(INPUT_FILE)
    corr_all = numeric_df.corr(method="spearman")

    corr_all.to_csv(OUTPUT_DIR / "spearman_corr_all_variables.csv", encoding="utf-8-sig")

    plot_all_vars_corr_with_stars(
        corr=corr_all,
        save_png=OUTPUT_DIR / "fig_tf_corr_all_variables.png",
        save_pdf=OUTPUT_DIR / "fig_tf_corr_all_variables.pdf",
    )

    print("绘图完成：", OUTPUT_DIR / "fig_tf_corr_all_variables.png")


if __name__ == "__main__":
    main()
