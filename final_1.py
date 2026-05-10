# -*- coding: utf-8 -*-
"""
final_1.py

功能总览（不修改 data_ana_corr.py / tf_corr.py）：
1) 读取 pick_target_clust_kind.xlsx 与 data_proj_raw2.xlsx
2) 对指定目标变量逐个进行“Spearman + Mantel 综合评分”（评分逻辑参考 pick.py）
3) 为每个目标变量筛选 Top-N 特征变量（默认10）
4) 合并“筛选出的特征 + 目标变量”的原始数据，输出第一阶段特征筛选数据集
5) 对该数据集执行与 data_ana_corr.py 一致的数据预处理
6) 基于预处理后的数据，输出 data_ana_corr.py 与 tf_corr.py 风格图像和相关结果
7) 输出：全部图像、处理中间文件、相关矩阵、Mantel结果、数据处理报告、结果报告、目标-高相关特征对应表
"""

from pathlib import Path
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.colors as mcolors
import matplotlib as mpl
from scipy.spatial.distance import pdist
from scipy.stats import spearmanr
from sklearn.linear_model import LinearRegression


# -------------------------
# 基础配置
# -------------------------
BASE_DIR = Path(r"E:\Desktop\bishe_code")
RAW_DATA_FILE = BASE_DIR / "data_proj_raw2.xlsx"
TARGET_KIND_FILE = BASE_DIR / "pick_target_clust_kind.xlsx"
OUTPUT_DIR = BASE_DIR / "selection_phase2"

INDEX_COL = "年份_"
MISSING_THRESHOLD = 0.2
MANTEL_PERMUTATIONS = 299
TOPN_PER_TARGET = 10

# 全部目标变量总池（这些变量均不允许作为特征候选）
ALL_TARGET_COLUMNS = [
    "一般贸易_出口",
    "中国出口额_",
    "中国出口额占世界出口总额的比重(％)_",
    "其他贸易_出口",
    "出口额_",
    "出口额_.1",
    "国内生产总值_",
    "外包工程合同金额(亿美元)",
    "外包工程完成营业额(亿美元)",
    "实际使用外资金额(亿美元)_",
    "工业制品_出口",
    "差额(+顺差，-逆差)_",
    "进出口总额_",
    "一般贸易_进口",
    "世界出口总额_",
    "其他贸易_进口",
    "初级产品_出口",
    "初级产品_进口",
    "加工贸易_出口",
    "加工贸易_进口",
    "工业制品_进口",
    "进口额_",
    "一般贸易_出口增速",
    "初级产品增速_出口",
    "初级产品增速_进口",
    "工业制品增速_出口",
    "出口额占国内生产总值的比重(％)_",
    "对外劳务合作_年末在外人数(万人)",
    "年末在外人数(万人)",
    "一般贸易_进口增速",
    "工业制品增速_进口",
    "加工贸易_出口增速",
    "加工贸易_进口增速",
    "其他贸易_出口增速",
    "其他贸易_进口增速",
    "位次_",
    "新设立企业(个)_",
    "外包工程合同数(份)",
]

# 当前需要检索相关性的目标变量（只针对这批目标做排序）
TARGET_COLUMNS = [
    "中国出口额_",
    "进出口总额_",
    "进口额_",
    "初级产品增速_出口",
    "初级产品增速_进口",
    "对外劳务合作_年末在外人数(万人)",
    "年末在外人数(万人)",
    "一般贸易_进口增速",
    "工业制品增速_进口",
    "加工贸易_出口增速",
    "加工贸易_进口增速",
    "其他贸易_出口增速",
    "其他贸易_进口增速",
    "位次_",
    "新设立企业(个)_",
    "外包工程合同数(份)",
]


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


def load_raw_data(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"未找到原始数据文件: {path}")
    return pd.read_excel(path)


def to_numeric_df(df: pd.DataFrame, index_col: str = INDEX_COL) -> pd.DataFrame:
    work = df.copy()
    for col in work.columns:
        if col != index_col:
            work[col] = pd.to_numeric(work[col], errors="coerce")

    if index_col in work.columns:
        work = work.set_index(index_col)

    return work.select_dtypes(include=[np.number]).copy()


def calculate_mantel_test(var1: np.ndarray, var2: np.ndarray, permutations: int = MANTEL_PERMUTATIONS) -> Tuple[float, float]:
    mask = ~np.isnan(var1) & ~np.isnan(var2)
    v1, v2 = var1[mask], var2[mask]

    if len(v1) < 4:
        return 0.0, 1.0

    d1 = pdist(v1.reshape(-1, 1), metric="euclidean")
    d2 = pdist(v2.reshape(-1, 1), metric="euclidean")

    r_obs, _ = spearmanr(d1, d2)
    if np.isnan(r_obs):
        r_obs = 0.0

    r_perm = np.zeros(permutations)
    for i in range(permutations):
        perm = np.random.permutation(v2)
        d2p = pdist(perm.reshape(-1, 1), metric="euclidean")
        rp, _ = spearmanr(d1, d2p)
        r_perm[i] = 0.0 if np.isnan(rp) else rp

    p_value = (np.sum(np.abs(r_perm) >= abs(r_obs)) + 1) / (permutations + 1)
    return float(r_obs), float(max(p_value, 1e-8))


def mantel_significance_weight(p_value: float) -> float:
    if p_value < 0.01:
        return 1.0
    if p_value < 0.05:
        return 0.7
    return 0.35


def compute_feature_target_scores(
    numeric_df: pd.DataFrame,
    targets: List[str],
    all_targets_pool: List[str],
    topn: int = TOPN_PER_TARGET,
) -> Tuple[pd.DataFrame, Dict[str, List[str]], List[str], List[str]]:
    """
    评分参考 pick.py（单目标情形）：
    rank_score = 0.5 * mantel_strength + 0.5 * abs(spearman_corr)
    其中：mantel_strength = abs(mantel_r) * w(p)

    注意：候选特征变量会排除“全部目标变量总池”中的变量，
    确保目标变量不会参与特征排序。
    """
    all_numeric_cols = numeric_df.columns.tolist()
    available_targets = [t for t in targets if t in all_numeric_cols]
    missing_targets = [t for t in targets if t not in all_numeric_cols]

    if len(available_targets) < 1:
        raise ValueError("指定目标变量在数值列中一个都不可用，无法进行特征筛选。")

    excluded_target_set = set(all_targets_pool)
    candidate_features = [c for c in all_numeric_cols if c not in excluded_target_set]
    if len(candidate_features) < 1:
        raise ValueError("没有可用候选特征变量（已排除全部目标变量总池）。")

    score_rows = []
    target_to_top_features: Dict[str, List[str]] = {}

    for target in available_targets:
        y = numeric_df[target].values
        per_target = []

        for feat in candidate_features:
            x = numeric_df[feat].values

            # Spearman(feature, target)
            valid_mask = ~np.isnan(x) & ~np.isnan(y)
            if valid_mask.sum() >= 3:
                s_corr, s_p = spearmanr(x[valid_mask], y[valid_mask])
                s_corr = 0.0 if np.isnan(s_corr) else float(s_corr)
                s_p = 1.0 if np.isnan(s_p) else float(s_p)
            else:
                s_corr, s_p = 0.0, 1.0

            # Mantel(feature, target)
            m_r, m_p = calculate_mantel_test(x, y, permutations=MANTEL_PERMUTATIONS)
            w = mantel_significance_weight(m_p)
            mantel_strength = abs(m_r) * w

            rank_score = 0.5 * mantel_strength + 0.5 * abs(s_corr)

            per_target.append(
                {
                    "target": target,
                    "feature": feat,
                    "spearman_corr": s_corr,
                    "spearman_p": s_p,
                    "mantel_r": m_r,
                    "mantel_p": m_p,
                    "mantel_weight": w,
                    "mantel_strength": mantel_strength,
                    "rank_score": rank_score,
                }
            )

        target_df = pd.DataFrame(per_target).sort_values("rank_score", ascending=False).reset_index(drop=True)
        target_df["rank"] = np.arange(1, len(target_df) + 1)
        score_rows.append(target_df)

        top_features = target_df.loc[target_df["rank"] <= topn, "feature"].tolist()
        target_to_top_features[target] = top_features

    score_df = pd.concat(score_rows, axis=0, ignore_index=True)
    return score_df, target_to_top_features, available_targets, missing_targets


def preprocess_dataframe(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
    """与 data_ana_corr.py 相同的预处理：缺失值处理 + (x-mean)/(max-min) 归一化。"""
    work = df.copy()
    report: Dict = {
        "rows_before": int(len(work)),
        "cols_before": int(work.shape[1]),
        "dropped_all_na_cols": [],
        "dropped_duplicate_rows": 0,
        "numeric_columns": [],
        "imputation": [],
        "normalization": [],
    }

    # 删除全空列
    all_na_cols = work.columns[work.isna().all()].tolist()
    if all_na_cols:
        work = work.drop(columns=all_na_cols)
    report["dropped_all_na_cols"] = all_na_cols

    # 删除重复行
    dup_rows = int(work.duplicated().sum())
    if dup_rows:
        work = work.drop_duplicates().reset_index(drop=True)
    report["dropped_duplicate_rows"] = dup_rows

    if INDEX_COL not in work.columns:
        raise ValueError(f"未找到索引列: {INDEX_COL}")

    for col in work.columns:
        if col == INDEX_COL:
            continue
        work[col] = pd.to_numeric(work[col], errors="coerce")

    numeric_cols = [c for c in work.columns if c != INDEX_COL and pd.api.types.is_numeric_dtype(work[c])]
    report["numeric_columns"] = numeric_cols

    # 按年份排序
    year_num = pd.to_numeric(work[INDEX_COL], errors="coerce")
    if year_num.notna().any():
        work = work.assign(__year_num__=year_num)
        work = work.sort_values(by="__year_num__", na_position="last").reset_index(drop=True)
    else:
        work = work.reset_index(drop=True)

    x_full = np.arange(len(work)).reshape(-1, 1)

    # 缺失值填补
    for col in numeric_cols:
        s = work[col]
        miss_ratio = float(s.isna().mean())
        before_missing = int(s.isna().sum())

        item = {
            "column": col,
            "missing_ratio": miss_ratio,
            "before_missing": before_missing,
            "after_missing": before_missing,
            "method": "none",
            "filled_count": 0,
        }

        if before_missing > 0 and miss_ratio < MISSING_THRESHOLD:
            valid_mask = s.notna().values
            if valid_mask.sum() >= 3:
                model = LinearRegression()
                model.fit(x_full[valid_mask], s.values[valid_mask])
                pred = model.predict(x_full)
                filled = s.copy()
                miss_mask = filled.isna().values
                filled.loc[miss_mask] = pred[miss_mask]
                work[col] = filled
                item["method"] = "time_regression"
            else:
                work[col] = s.interpolate(method="linear", limit_direction="both").ffill().bfill()
                item["method"] = "linear_fallback"
        elif before_missing > 0:
            item["method"] = f"skip(缺失率>={MISSING_THRESHOLD:.0%})"
        else:
            item["method"] = "no_missing"

        after_missing = int(work[col].isna().sum())
        item["after_missing"] = after_missing
        item["filled_count"] = before_missing - after_missing
        report["imputation"].append(item)

    # 归一化
    for col in numeric_cols:
        s = work[col]
        cmin, cmax = s.min(skipna=True), s.max(skipna=True)
        cmean = s.mean(skipna=True)

        n_item = {
            "column": col,
            "min": float(cmin) if pd.notna(cmin) else np.nan,
            "max": float(cmax) if pd.notna(cmax) else np.nan,
            "mean": float(cmean) if pd.notna(cmean) else np.nan,
        }

        if pd.isna(cmin) or pd.isna(cmax) or pd.isna(cmean) or cmax == cmin:
            work[col] = 0.0
            n_item["method"] = "constant_to_0"
        else:
            work[col] = (s - cmean) / (cmax - cmin)
            n_item["method"] = "mean_range_scale"

        report["normalization"].append(n_item)

    if "__year_num__" in work.columns:
        work = work.drop(columns=["__year_num__"])

    work = work.set_index(INDEX_COL)
    report["rows_after"] = int(len(work))
    report["cols_after"] = int(work.shape[1])
    return work, report


def descriptive_statistics(df: pd.DataFrame) -> pd.DataFrame:
    out = pd.DataFrame(index=df.columns)
    out["mean"] = df.mean()
    out["variance"] = df.var()
    out["q25"] = df.quantile(0.25)
    out["median"] = df.quantile(0.5)
    out["q75"] = df.quantile(0.75)
    out["kurtosis"] = df.kurtosis()
    return out


def compute_feature_target_mantel(df: pd.DataFrame, features: List[str], targets: List[str]) -> Tuple[pd.DataFrame, pd.DataFrame]:
    r_df = pd.DataFrame(0.0, index=features, columns=targets)
    p_df = pd.DataFrame(1.0, index=features, columns=targets)

    arr_f = df[features].values
    arr_t = df[targets].values

    for i, f in enumerate(features):
        for j, t in enumerate(targets):
            r, p = calculate_mantel_test(arr_f[:, i], arr_t[:, j], permutations=MANTEL_PERMUTATIONS)
            r_df.loc[f, t] = r
            p_df.loc[f, t] = p

    return r_df, p_df


def plot_template_mantel(
    feature_corr: pd.DataFrame,
    mantel_r: pd.DataFrame,
    mantel_p: pd.DataFrame,
    save_png: Path,
    save_pdf: Path,
) -> None:
    features = feature_corr.index.tolist()
    targets = mantel_r.columns.tolist()
    n_f, n_t = len(features), len(targets)

    fig_w = max(24, n_f * 0.34 + 12)
    fig_h = max(16, n_f * 0.32 + 6)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), facecolor="white")
    ax.set_aspect("equal")

    corr_cmap = plt.cm.RdBu_r
    corr_norm = mcolors.Normalize(vmin=-1, vmax=1)

    for i in range(n_f):
        for j in range(i + 1):
            x, y = j, n_f - 1 - i
            if i == j:
                rect = patches.Rectangle((x, y), 1, 1, facecolor="#00b4d8", edgecolor="black", linewidth=0.6)
            else:
                val = feature_corr.iloc[i, j]
                color = corr_cmap(corr_norm(val))
                rect = patches.Rectangle((x, y), 1, 1, facecolor=color, edgecolor="white", linewidth=0.2)
            ax.add_patch(rect)

    left_nodes = [(i + 0.5, n_f - i - 0.5) for i in range(n_f)]

    right_x = n_f + 4
    if n_t > 1:
        y_positions = np.linspace(n_f - 0.5, 0.5, n_t)
    else:
        y_positions = np.array([n_f / 2])
    right_nodes = [(right_x, float(y)) for y in y_positions]

    lx, ly = zip(*left_nodes)
    rx, ry = zip(*right_nodes)
    ax.scatter(lx, ly, s=70, color="#0077b6", zorder=5, edgecolors="black", linewidths=0.4)
    ax.scatter(rx, ry, s=110, color="#00b4d8", zorder=6, edgecolors="black", linewidths=0.6)

    for i, f in enumerate(features):
        for j, t in enumerate(targets):
            p = float(mantel_p.loc[f, t])
            r = float(mantel_r.loc[f, t])

            if p < 0.01:
                color, ls, alpha = "#d62828", "-", 0.95
                lw = 1.2 + 2.0 * abs(r)
            elif p < 0.05:
                color, ls, alpha = "#f77f00", "-", 0.85
                lw = 0.8 + 1.6 * abs(r)
            else:
                color, ls, alpha = "#6c757d", "--", 0.35
                lw = 0.5

            x1, y1 = left_nodes[i]
            x2, y2 = right_nodes[j]
            ax.plot([x1, x2], [y1, y2], color=color, linestyle=ls, linewidth=lw, alpha=alpha, zorder=2)

    fs_feature = 6 if n_f > 35 else 8
    fs_target = 7 if n_t > 20 else 9
    for i, name in enumerate(features):
        ax.text(-0.2, n_f - i - 0.5, truncate_name(name, 20), ha="right", va="center", fontsize=fs_feature)
    for j, name in enumerate(targets):
        ax.text(right_x + 0.2, y_positions[j], truncate_name(name, 28), ha="left", va="center", fontsize=fs_target)

    ax.set_xlim(-3, right_x + 9)
    ax.set_ylim(-1, n_f + 1)
    ax.axis("off")
    ax.set_title("图1：特征-目标 Mantel 检验网络图（含特征相关下三角）", fontsize=16, fontweight="bold")

    sm = plt.cm.ScalarMappable(cmap=corr_cmap, norm=corr_norm)
    sm.set_array([])
    cbar = fig.colorbar(sm, ax=ax, fraction=0.02, pad=0.02)
    cbar.set_label("Spearman 相关系数")

    from matplotlib.lines import Line2D

    legend_elements = [
        Line2D([0], [0], color="#d62828", lw=2.5, label="Mantel p < 0.01"),
        Line2D([0], [0], color="#f77f00", lw=2.0, label="Mantel 0.01 ≤ p < 0.05"),
        Line2D([0], [0], color="#6c757d", lw=1.2, ls="--", label="Mantel p ≥ 0.05"),
    ]
    ax.legend(handles=legend_elements, loc="lower right", frameon=False)

    plt.tight_layout()
    plt.savefig(save_png, dpi=300, bbox_inches="tight")
    plt.savefig(save_pdf, bbox_inches="tight")
    plt.close(fig)


def plot_heatmap(matrix: pd.DataFrame, title: str, png_path: Path, pdf_path: Path, vmin: float = -1, vmax: float = 1) -> None:
    fig, ax = plt.subplots(figsize=(14, 12), facecolor="white")
    im = ax.imshow(matrix.values, cmap="RdBu_r", vmin=vmin, vmax=vmax, aspect="auto")

    ax.set_xticks(np.arange(len(matrix.columns)))
    ax.set_yticks(np.arange(len(matrix.index)))
    fs = 6 if len(matrix.columns) > 30 else 8
    ax.set_xticklabels([truncate_name(c, 20) for c in matrix.columns], rotation=90, fontsize=fs)
    ax.set_yticklabels([truncate_name(i, 20) for i in matrix.index], fontsize=fs)

    ax.set_title(title, fontsize=14, fontweight="bold")
    cbar = fig.colorbar(im, ax=ax)
    cbar.set_label("Spearman 相关系数")

    plt.tight_layout()
    plt.savefig(png_path, dpi=300, bbox_inches="tight")
    plt.savefig(pdf_path, bbox_inches="tight")
    plt.close(fig)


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


def write_process_report(
    process_report: Dict,
    output_path: Path,
    target_cols: List[str],
    selected_features_union: List[str],
    missing_targets: List[str],
) -> None:
    lines = [
        "# selection_phase2 数据处理报告",
        "",
        "## 1. 处理概况",
        f"- 原始数据文件：`{RAW_DATA_FILE}`",
        f"- 目标簇来源文件：`{TARGET_KIND_FILE}`",
        f"- 行数：{process_report['rows_before']} -> {process_report['rows_after']}",
        f"- 列数：{process_report['cols_before']} -> {process_report['cols_after']}",
        f"- 缺失值填补阈值：{MISSING_THRESHOLD:.0%}",
        f"- Mantel置换次数：{MANTEL_PERMUTATIONS}",
        f"- 每目标Top特征数：{TOPN_PER_TARGET}",
        f"- 删除全空列数：{len(process_report['dropped_all_na_cols'])}",
        f"- 删除重复行数：{process_report['dropped_duplicate_rows']}",
        "",
        "## 2. 变量集合",
        f"- 全部目标变量总池数量：{len(ALL_TARGET_COLUMNS)}",
        f"- 用户指定目标变量总数：{len(TARGET_COLUMNS)}",
        f"- 可用目标变量数：{len(target_cols)}",
        f"- 缺失目标变量数：{len(missing_targets)}",
        f"- 缺失目标变量：{', '.join(missing_targets) if missing_targets else '无'}",
        f"- 第一阶段筛选后特征并集数：{len(selected_features_union)}",
        f"- 可用数值列总数（预处理前）：{len(process_report['numeric_columns'])}",
        "",
        "## 3. 缺失值处理明细（<20% 时间序列回归填补）",
        "| 列名 | 缺失率 | 方法 | 填补前 | 填补后 | 填补数 |",
        "|---|---:|---|---:|---:|---:|",
    ]

    for item in process_report["imputation"]:
        lines.append(
            f"| {item['column']} | {item['missing_ratio']:.2%} | {item['method']} | {item['before_missing']} | {item['after_missing']} | {item['filled_count']} |"
        )

    lines.extend([
        "",
        "## 4. 归一化明细（(x-mean)/(max-min)）",
        "| 列名 | 原最小值 | 原最大值 | 原均值 | 方法 |",
        "|---|---:|---:|---:|---|",
    ])

    for item in process_report["normalization"]:
        lines.append(
            f"| {item['column']} | {item['min']:.6g} | {item['max']:.6g} | {item['mean']:.6g} | {item['method']} |"
        )

    lines.extend([
        "",
        "## 5. 输出文件",
        "- 第一阶段原始筛选数据：`phase1_selected_raw_dataset.xlsx`",
        "- 第二阶段预处理数据：`processed_mean_range_scaled_data.csv/.xlsx`",
        "- 评分明细与Top映射：`feature_target_score_details.csv` / `target_top_features_top10.csv` / `target_top_features_top10_wide.csv`",
        "- 相关矩阵：`spearman_corr_features.csv` / `spearman_corr_targets.csv` / `spearman_corr_all_variables.csv`",
        "- Mantel结果：`mantel_r_feature_target.csv` / `mantel_p_feature_target.csv`",
        "- 图像：`fig1_template_mantel_network.*` / `fig2_feature_spearman_heatmap.*` / `fig3_target_spearman_heatmap.*` / `fig_tf_corr_all_variables.*`",
        "- 报告：`data_process_report.md` / `data_result_report.md`",
    ])

    output_path.write_text("\n".join(lines), encoding="utf-8")


def write_result_report(
    output_path: Path,
    target_cols: List[str],
    selected_features_union: List[str],
    score_df: pd.DataFrame,
) -> None:
    lines = [
        "# selection_phase2 结果报告",
        "",
        "## 1. 第一阶段特征筛选说明",
        "- 评分公式（参考 pick.py）：",
        "  - `mantel_strength = |mantel_r| * weight(p)`",
        "  - `weight(p): p<0.01 -> 1.0; 0.01<=p<0.05 -> 0.7; 其余 -> 0.35`",
        "  - `rank_score = 0.5 * mantel_strength + 0.5 * |spearman_corr|`",
        f"- 每个目标变量选取 Top {TOPN_PER_TARGET} 特征",
        f"- 目标变量数量：{len(target_cols)}",
        f"- Top特征并集数量：{len(selected_features_union)}",
        "",
        "## 2. 各目标变量 Top 特征（Top10）",
    ]

    for t in target_cols:
        sub = score_df[score_df["target"] == t].sort_values("rank_score", ascending=False).head(TOPN_PER_TARGET)
        lines.extend([
            "",
            f"### 目标：{t}",
            "| rank | feature | rank_score | spearman_corr | mantel_r | mantel_p |",
            "|---:|---|---:|---:|---:|---:|",
        ])
        for i, row in sub.reset_index(drop=True).iterrows():
            lines.append(
                f"| {i + 1} | {row['feature']} | {row['rank_score']:.6f} | {row['spearman_corr']:.6f} | {row['mantel_r']:.6f} | {row['mantel_p']:.6g} |"
            )

    lines.extend([
        "",
        "## 3. 第二阶段相关分析与绘图",
        "- 已输出 data_ana_corr.py 风格图：图1/图2/图3",
        "- 已输出 tf_corr.py 风格图：全变量 Spearman 热图（阈值星号）",
        "- 已输出所有相关矩阵和 Mantel 结果文件",
    ])

    output_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    configure_chinese_fonts()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 0) 读取输入数据
    raw_df = load_raw_data(RAW_DATA_FILE)

    # 读取目标簇文件（用于留档；不影响目标清单）
    if TARGET_KIND_FILE.exists():
        try:
            target_kind_df = pd.read_excel(TARGET_KIND_FILE)
            target_kind_df.to_csv(OUTPUT_DIR / "pick_target_clust_kind_snapshot.csv", index=False, encoding="utf-8-sig")
        except Exception as e:
            (OUTPUT_DIR / "pick_target_clust_kind_read_error.txt").write_text(str(e), encoding="utf-8")

    numeric_raw = to_numeric_df(raw_df, index_col=INDEX_COL)

    # 1) 第一阶段：按目标逐个筛 Top10 特征
    score_df, available_targets, missing_targets = None, None, None
    score_df, target_to_top_features, available_targets, missing_targets = compute_feature_target_scores(
        numeric_df=numeric_raw,
        targets=TARGET_COLUMNS,
        all_targets_pool=ALL_TARGET_COLUMNS,
        topn=TOPN_PER_TARGET,
    )

    # 输出评分明细
    score_df.sort_values(["target", "rank_score"], ascending=[True, False]).to_csv(
        OUTPUT_DIR / "feature_target_score_details.csv", index=False, encoding="utf-8-sig"
    )

    # Top表（长表）
    top_rows = []
    for t in available_targets:
        feats = target_to_top_features[t]
        sub = score_df[score_df["target"] == t].sort_values("rank_score", ascending=False).head(TOPN_PER_TARGET)
        for i, (_, row) in enumerate(sub.iterrows(), start=1):
            top_rows.append(
                {
                    "target": t,
                    "rank": i,
                    "feature": row["feature"],
                    "rank_score": row["rank_score"],
                    "spearman_corr": row["spearman_corr"],
                    "mantel_r": row["mantel_r"],
                    "mantel_p": row["mantel_p"],
                }
            )
    top_df = pd.DataFrame(top_rows)
    top_df.to_csv(OUTPUT_DIR / "target_top_features_top10.csv", index=False, encoding="utf-8-sig")

    # Top表（宽表）
    top_wide = top_df.pivot(index="rank", columns="target", values="feature")
    top_wide.to_csv(OUTPUT_DIR / "target_top_features_top10_wide.csv", encoding="utf-8-sig")

    # 2) 构建第一阶段筛选后的原始数据集
    selected_features_union: List[str] = []
    seen = set()
    for t in available_targets:
        for f in target_to_top_features[t]:
            if f not in seen:
                seen.add(f)
                selected_features_union.append(f)

    final_cols = []
    if INDEX_COL in raw_df.columns:
        final_cols.append(INDEX_COL)
    final_cols.extend([c for c in available_targets if c in raw_df.columns])
    final_cols.extend([c for c in selected_features_union if c in raw_df.columns and c not in final_cols])

    phase1_selected_raw_df = raw_df[final_cols].copy()
    phase1_selected_raw_df.to_excel(OUTPUT_DIR / "phase1_selected_raw_dataset.xlsx", index=False)
    phase1_selected_raw_df.to_csv(OUTPUT_DIR / "phase1_selected_raw_dataset.csv", index=False, encoding="utf-8-sig")

    # 3) 第二阶段：按 data_ana_corr.py 方法预处理
    processed_df, process_report = preprocess_dataframe(phase1_selected_raw_df)
    processed_df.to_csv(OUTPUT_DIR / "processed_mean_range_scaled_data.csv", encoding="utf-8-sig")
    processed_df.reset_index().to_excel(OUTPUT_DIR / "processed_mean_range_scaled_data.xlsx", index=False)

    numeric_df = processed_df.select_dtypes(include=[np.number]).copy()
    target_cols = [c for c in available_targets if c in numeric_df.columns]
    feature_cols = [c for c in selected_features_union if c in numeric_df.columns and c not in target_cols]

    if len(target_cols) < 2:
        raise ValueError("第二阶段可用目标变量少于2个，无法完成目标相关热图与 Mantel 分析。")
    if len(feature_cols) < 2:
        raise ValueError("第二阶段可用特征变量少于2个，无法完成模板图与特征相关热图。")

    # 4) 描述统计
    descriptive_statistics(numeric_df).to_csv(OUTPUT_DIR / "descriptive_stats_all_numeric.csv", encoding="utf-8-sig")
    descriptive_statistics(numeric_df[feature_cols]).to_csv(OUTPUT_DIR / "descriptive_stats_features.csv", encoding="utf-8-sig")
    descriptive_statistics(numeric_df[target_cols]).to_csv(OUTPUT_DIR / "descriptive_stats_targets.csv", encoding="utf-8-sig")

    # 5) Spearman相关
    feature_corr = numeric_df[feature_cols].corr(method="spearman")
    target_corr = numeric_df[target_cols].corr(method="spearman")
    all_corr = numeric_df[feature_cols + target_cols].corr(method="spearman")

    feature_corr.to_csv(OUTPUT_DIR / "spearman_corr_features.csv", encoding="utf-8-sig")
    target_corr.to_csv(OUTPUT_DIR / "spearman_corr_targets.csv", encoding="utf-8-sig")
    all_corr.to_csv(OUTPUT_DIR / "spearman_corr_all_variables.csv", encoding="utf-8-sig")

    # 6) Mantel
    mantel_r, mantel_p = compute_feature_target_mantel(numeric_df, feature_cols, target_cols)
    mantel_r.to_csv(OUTPUT_DIR / "mantel_r_feature_target.csv", encoding="utf-8-sig")
    mantel_p.to_csv(OUTPUT_DIR / "mantel_p_feature_target.csv", encoding="utf-8-sig")

    # 7) 图像（data_ana_corr.py + tf_corr.py）
    plot_template_mantel(
        feature_corr=feature_corr,
        mantel_r=mantel_r,
        mantel_p=mantel_p,
        save_png=OUTPUT_DIR / "fig1_template_mantel_network.png",
        save_pdf=OUTPUT_DIR / "fig1_template_mantel_network.pdf",
    )

    plot_heatmap(
        matrix=feature_corr,
        title="图2：特征变量 Spearman 相关性热图",
        png_path=OUTPUT_DIR / "fig2_feature_spearman_heatmap.png",
        pdf_path=OUTPUT_DIR / "fig2_feature_spearman_heatmap.pdf",
    )

    plot_heatmap(
        matrix=target_corr,
        title="图3：目标变量 Spearman 相关性热图",
        png_path=OUTPUT_DIR / "fig3_target_spearman_heatmap.png",
        pdf_path=OUTPUT_DIR / "fig3_target_spearman_heatmap.pdf",
    )

    plot_all_vars_corr_with_stars(
        corr=all_corr,
        save_png=OUTPUT_DIR / "fig_tf_corr_all_variables.png",
        save_pdf=OUTPUT_DIR / "fig_tf_corr_all_variables.pdf",
    )

    # 8) 报告
    write_process_report(
        process_report=process_report,
        output_path=OUTPUT_DIR / "data_process_report.md",
        target_cols=target_cols,
        selected_features_union=selected_features_union,
        missing_targets=missing_targets,
    )

    write_result_report(
        output_path=OUTPUT_DIR / "data_result_report.md",
        target_cols=target_cols,
        selected_features_union=selected_features_union,
        score_df=score_df,
    )

    print("完成：输出目录 ->", OUTPUT_DIR)


if __name__ == "__main__":
    main()
