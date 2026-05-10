# -*- coding: utf-8 -*-
"""
对 data_proj_raw2.xlsx 执行完整分析：
1) 缺失值处理（缺失率<20%：时间序列回归填补）
2) 均值极差归一化（x-mean）/(max-min)
3) 描述统计（均值、方差、分位数、峭度）
4) 图1：按 fine_plot_2 模板风格绘制“特征-目标 Mantel 网络图 + 特征相关下三角”
5) 图2：特征变量 Spearman 相关热图
6) 图3：目标变量 Spearman 相关热图
7) 输出所有结果与报告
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
INPUT_FILE = Path(r"data_proj_raw2.xlsx")
OUTPUT_DIR = Path(r"data_ana_corr_results1")
INDEX_COL = "年份_"
MISSING_THRESHOLD = 0.2
MANTEL_PERMUTATIONS = 299  # 计算量较大，默认199；如需更严格可改999

# 目标变量（用户指定）
TARGET_COLUMNS = [
    "进出口总额_", "出口额_", "进口额_", "差额(+顺差，-逆差)_"
]

# 特征变量（用户指定，可选）
# - 留空 []：自动使用“除目标变量外的全部数值列”作为特征
# - 填写列名：仅使用下方列名中在数据里存在的变量作为特征
FEATURE_COLUMNS: List[str] = [
    # "国内生产总值_",
    # "世界出口总额_",
]
# "进出口总额_", "出口额_", "进口额_", "差额(+顺差，-逆差)_", "国内生产总值_", "出口额_.1",
# "出口额占国内生产总值的比重(％)_", "世界出口总额_", "中国出口额_", "中国出口额占世界出口总额的比重(％)_",
# "位次_", "一般贸易_出口", "一般贸易_进口", "加工贸易_出口", "加工贸易_进口", "其他贸易_出口",
# "其他贸易_进口", "一般贸易_出口增速", "一般贸易_进口增速", "加工贸易_出口增速", "加工贸易_进口增速",
# "其他贸易_出口增速", "其他贸易_进口增速", "初级产品_出口", "初级产品_进口", "工业制品_出口",
# "工业制品_进口", "初级产品增速_出口", "初级产品增速_进口", "工业制品增速_出口", "工业制品增速_进口",
# "新设立企业(个)_", "实际使用外资金额(亿美元)_", "外包工程合同数(份)", "外包工程合同金额(亿美元)",
# "外包工程完成营业额(亿美元)", "年末在外人数(万人)", "对外劳务合作_年末在外人数(万人)",

def configure_chinese_fonts() -> None:
    """修复中文显示问题，优先使用Windows常见中文字体。"""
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


def load_data(path: Path) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"未找到输入文件: {path}")
    return pd.read_excel(path)


def preprocess_dataframe(df: pd.DataFrame) -> Tuple[pd.DataFrame, Dict]:
    """缺失值处理 + 归一化（x-mean）/(max-min)。"""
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

    # 转数值（索引列除外）
    for col in work.columns:
        if col == INDEX_COL:
            continue
        work[col] = pd.to_numeric(work[col], errors="coerce")

    numeric_cols = [c for c in work.columns if c != INDEX_COL and pd.api.types.is_numeric_dtype(work[c])]
    report["numeric_columns"] = numeric_cols

    # 按年份排序（若可转为数字）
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

    # 归一化：(x-mean)/(max-min)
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


def compute_feature_target_mantel(df: pd.DataFrame, features: List[str], targets: List[str]) -> Tuple[pd.DataFrame, pd.DataFrame]:
    r_df = pd.DataFrame(0.0, index=features, columns=targets)
    p_df = pd.DataFrame(1.0, index=features, columns=targets)

    arr_f = df[features].values
    arr_t = df[targets].values

    for i, f in enumerate(features):
        for j, t in enumerate(targets):
            r, p = calculate_mantel_test(arr_f[:, i], arr_t[:, j])
            r_df.loc[f, t] = r
            p_df.loc[f, t] = p

    return r_df, p_df


def truncate_name(text: str, max_len: int = 16) -> str:
    if len(text) <= max_len:
        return text
    return text[: max_len - 1] + "…"


def plot_template_mantel(
    feature_corr: pd.DataFrame,
    mantel_r: pd.DataFrame,
    mantel_p: pd.DataFrame,
    save_png: Path,
    save_pdf: Path,
) -> None:
    """图1：模板风格（左：特征相关下三角；右：目标节点；连线：Mantel结果）。"""
    features = feature_corr.index.tolist()
    targets = mantel_r.columns.tolist()
    n_f, n_t = len(features), len(targets)

    # 使用全部特征变量
    features_disp = features
    fc = feature_corr.loc[features_disp, features_disp]
    mr = mantel_r.loc[features_disp, targets]
    mp = mantel_p.loc[features_disp, targets]
    n_f = len(features_disp)

    fig_w = max(24, n_f * 0.34 + 12)
    fig_h = max(16, n_f * 0.32 + 6)
    fig, ax = plt.subplots(figsize=(fig_w, fig_h), facecolor="white")
    ax.set_aspect("equal")

    # 颜色映射
    corr_cmap = plt.cm.RdBu_r
    corr_norm = mcolors.Normalize(vmin=-1, vmax=1)

    # 绘制左侧下三角相关方块
    for i in range(n_f):
        for j in range(i + 1):
            x, y = j, n_f - 1 - i
            if i == j:
                rect = patches.Rectangle((x, y), 1, 1, facecolor="#00b4d8", edgecolor="black", linewidth=0.6)
            else:
                val = fc.iloc[i, j]
                color = corr_cmap(corr_norm(val))
                rect = patches.Rectangle((x, y), 1, 1, facecolor=color, edgecolor="white", linewidth=0.2)
            ax.add_patch(rect)

    # 左侧特征节点中心
    left_nodes = [(i + 0.5, n_f - i - 0.5) for i in range(n_f)]

    # 右侧目标节点
    right_x = n_f + 4
    if n_t > 1:
        y_positions = np.linspace(n_f - 0.5, 0.5, n_t)
    else:
        y_positions = np.array([n_f / 2])
    right_nodes = [(right_x, float(y)) for y in y_positions]

    # 画节点
    lx, ly = zip(*left_nodes)
    rx, ry = zip(*right_nodes)
    ax.scatter(lx, ly, s=70, color="#0077b6", zorder=5, edgecolors="black", linewidths=0.4)
    ax.scatter(rx, ry, s=110, color="#00b4d8", zorder=6, edgecolors="black", linewidths=0.6)

    # 画连线（Mantel）
    for i, f in enumerate(features_disp):
        for j, t in enumerate(targets):
            p = mp.loc[f, t]
            r = mr.loc[f, t]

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

    # 标签
    fs_feature = 6 if n_f > 35 else 8
    fs_target = 7 if n_t > 20 else 9
    for i, name in enumerate(features_disp):
        ax.text(-0.2, n_f - i - 0.5, truncate_name(name, 20), ha="right", va="center", fontsize=fs_feature)
    for j, name in enumerate(targets):
        ax.text(right_x + 0.2, y_positions[j], truncate_name(name, 28), ha="left", va="center", fontsize=fs_target)

    # 边界与标题
    ax.set_xlim(-3, right_x + 9)
    ax.set_ylim(-1, n_f + 1)
    ax.axis("off")
    ax.set_title("图1：特征-目标 Mantel 检验网络图（含特征相关下三角）", fontsize=16, fontweight="bold")

    # 颜色条（相关）
    sm = plt.cm.ScalarMappable(cmap=corr_cmap, norm=corr_norm)
    sm.set_array([])
    cbar = fig.colorbar(sm, ax=ax, fraction=0.02, pad=0.02)
    cbar.set_label("Spearman 相关系数")

    # 图例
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

    # 轴标签（变量过多时缩小字体）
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


def write_report(
    report: Dict,
    feature_cols: List[str],
    target_cols: List[str],
    missing_target: List[str],
    missing_feature: List[str],
    output_path: Path,
) -> None:
    lines = [
        "# 数据处理与相关性分析报告",
        "",
        "## 1. 数据处理概况",
        f"- 输入文件：`{INPUT_FILE}`",
        f"- 行数：{report['rows_before']} -> {report['rows_after']}",
        f"- 列数：{report['cols_before']} -> {report['cols_after']}",
        f"- 缺失值填补阈值：{MISSING_THRESHOLD:.0%}",
        f"- Mantel置换次数：{MANTEL_PERMUTATIONS}",
        f"- 删除全空列数：{len(report['dropped_all_na_cols'])}",
        f"- 删除重复行数：{report['dropped_duplicate_rows']}",
        "",
        "## 2. 缺失值处理明细（<20% 时间序列回归填补）",
        "| 列名 | 缺失率 | 方法 | 填补前 | 填补后 | 填补数 |",
        "|---|---:|---|---:|---:|---:|",
    ]

    for item in report["imputation"]:
        lines.append(
            f"| {item['column']} | {item['missing_ratio']:.2%} | {item['method']} | {item['before_missing']} | {item['after_missing']} | {item['filled_count']} |"
        )

    lines.extend([
        "",
        "## 3. 归一化明细（(x-mean)/(max-min)）",
        "| 列名 | 原最小值 | 原最大值 | 原均值 | 方法 |",
        "|---|---:|---:|---:|---|",
    ])

    for item in report["normalization"]:
        lines.append(
            f"| {item['column']} | {item['min']:.6g} | {item['max']:.6g} | {item['mean']:.6g} | {item['method']} |"
        )

    lines.extend([
        "",
        "## 4. 变量集合",
        f"- 特征变量（用户指定）总数：{len(FEATURE_COLUMNS)}（0表示未手动指定，使用自动选择）",
        f"- 可用特征变量数：{len(feature_cols)}",
        f"- 缺失特征变量数：{len(missing_feature)}",
        f"- 缺失特征变量：{', '.join(missing_feature) if missing_feature else '无'}",
        f"- 目标变量（用户指定）总数：{len(TARGET_COLUMNS)}",
        f"- 可用目标变量数：{len(target_cols)}",
        f"- 缺失目标变量数：{len(missing_target)}",
        f"- 缺失目标变量：{', '.join(missing_target) if missing_target else '无'}",
        "",
        "## 5. 结果文件输出",
        "- 预处理后数据：`processed_mean_range_scaled_data.csv`",
        "- 描述统计：`descriptive_stats_all_numeric.csv` / `descriptive_stats_features.csv` / `descriptive_stats_targets.csv`",
        "- 相关矩阵：`spearman_corr_features.csv` / `spearman_corr_targets.csv`",
        "- Mantel结果：`mantel_r_feature_target.csv` / `mantel_p_feature_target.csv`",
        "- 图1：`fig1_template_mantel_network.png/.pdf`",
        "- 图2：`fig2_feature_spearman_heatmap.png/.pdf`",
        "- 图3：`fig3_target_spearman_heatmap.png/.pdf`",
    ])

    output_path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    configure_chinese_fonts()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1) 数据读取与处理
    raw_df = load_data(INPUT_FILE)
    processed_df, process_report = preprocess_dataframe(raw_df)
    processed_df.to_csv(OUTPUT_DIR / "processed_mean_range_scaled_data.csv", encoding="utf-8-sig")

    # 2) 变量划分
    numeric_df = processed_df.select_dtypes(include=[np.number])
    missing_target = [c for c in TARGET_COLUMNS if c not in numeric_df.columns]
    target_cols = [c for c in TARGET_COLUMNS if c in numeric_df.columns]

    if len(target_cols) < 2:
        raise ValueError("可用目标变量少于2个，无法完成目标相关与Mantel分析。")

    # 特征变量支持用户指定：FEATURE_COLUMNS
    # - 未指定（空列表）时，自动使用除目标变量外全部数值列
    # - 已指定时，仅使用存在于数据中的指定列
    if FEATURE_COLUMNS:
        missing_feature = [c for c in FEATURE_COLUMNS if c not in numeric_df.columns]
        feature_cols = [c for c in FEATURE_COLUMNS if c in numeric_df.columns and c not in target_cols]
        overlapped = [c for c in FEATURE_COLUMNS if c in target_cols]
        if overlapped:
            print(f"警告：以下列同时在FEATURE_COLUMNS和TARGET_COLUMNS中，已从特征变量中排除: {overlapped}")
    else:
        missing_feature = []
        feature_cols = [c for c in numeric_df.columns if c not in target_cols]

    if len(feature_cols) < 2:
        raise ValueError("可用特征变量少于2个，无法完成模板图与特征相关分析。")

    # 3) 描述统计
    descriptive_statistics(numeric_df).to_csv(OUTPUT_DIR / "descriptive_stats_all_numeric.csv", encoding="utf-8-sig")
    descriptive_statistics(numeric_df[feature_cols]).to_csv(OUTPUT_DIR / "descriptive_stats_features.csv", encoding="utf-8-sig")
    descriptive_statistics(numeric_df[target_cols]).to_csv(OUTPUT_DIR / "descriptive_stats_targets.csv", encoding="utf-8-sig")

    # 4) Spearman相关
    feature_corr = numeric_df[feature_cols].corr(method="spearman")
    target_corr = numeric_df[target_cols].corr(method="spearman")
    feature_corr.to_csv(OUTPUT_DIR / "spearman_corr_features.csv", encoding="utf-8-sig")
    target_corr.to_csv(OUTPUT_DIR / "spearman_corr_targets.csv", encoding="utf-8-sig")

    # 5) Mantel（全部特征 × 全部目标）
    mantel_r, mantel_p = compute_feature_target_mantel(numeric_df, feature_cols, target_cols)
    mantel_r.to_csv(OUTPUT_DIR / "mantel_r_feature_target.csv", encoding="utf-8-sig")
    mantel_p.to_csv(OUTPUT_DIR / "mantel_p_feature_target.csv", encoding="utf-8-sig")

    # 6) 图像1：模板图（全部特征）
    plot_template_mantel(
        feature_corr=feature_corr,
        mantel_r=mantel_r,
        mantel_p=mantel_p,
        save_png=OUTPUT_DIR / "fig1_template_mantel_network.png",
        save_pdf=OUTPUT_DIR / "fig1_template_mantel_network.pdf",
    )

    # 7) 图像2/3：相关热图
    plot_heatmap(
        feature_corr,
        "图2：特征变量 Spearman 相关性热图",
        OUTPUT_DIR / "fig2_feature_spearman_heatmap.png",
        OUTPUT_DIR / "fig2_feature_spearman_heatmap.pdf",
    )
    plot_heatmap(
        target_corr,
        "图3：目标变量 Spearman 相关性热图",
        OUTPUT_DIR / "fig3_target_spearman_heatmap.png",
        OUTPUT_DIR / "fig3_target_spearman_heatmap.pdf",
    )

    # 8) 报告
    write_report(
        report=process_report,
        feature_cols=feature_cols,
        target_cols=target_cols,
        missing_target=missing_target,
        missing_feature=missing_feature,
        output_path=OUTPUT_DIR / "analysis_report.md",
    )

    print("处理完成，输出目录:", OUTPUT_DIR)


if __name__ == "__main__":
    main()
