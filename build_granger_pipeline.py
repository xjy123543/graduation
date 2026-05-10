# -*- coding: utf-8 -*-
from pathlib import Path
import math
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patheffects as pe
import matplotlib.colors as mcolors
from matplotlib.path import Path as MplPath
from matplotlib.patches import FancyArrowPatch, PathPatch

# 尽量兼容 Windows 下中文显示，按顺序回退字体
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

from statsmodels.tsa.stattools import adfuller, kpss, grangercausalitytests

BASE_DIR = Path(r"e:\Desktop\bishe_code")
BY_TARGET_DIR = BASE_DIR / "selection_phase2" / "by_target"
RAW_FILE = BASE_DIR / "data_proj_raw2.xlsx"
OUT_DIR = BASE_DIR / "p2"
INDEX_COL = "年份_"
MAX_LAG = 3
ALPHA = 0.05


def safe_adf(x: pd.Series):
    x = x.dropna()
    if len(x) < 8:
        return np.nan, np.nan
    try:
        stat, p, *_ = adfuller(x, autolag="AIC")
        return float(stat), float(p)
    except Exception:
        return np.nan, np.nan


def safe_kpss(x: pd.Series):
    x = x.dropna()
    if len(x) < 8:
        return np.nan, np.nan
    try:
        stat, p, *_ = kpss(x, regression="c", nlags="auto")
        return float(stat), float(p)
    except Exception:
        return np.nan, np.nan


def stationarity_pass(adf_p: float, kpss_p: float, alpha: float = ALPHA) -> bool:
    if np.isnan(adf_p) or np.isnan(kpss_p):
        return False
    # ADF reject unit-root + KPSS not reject stationarity
    return (adf_p < alpha) and (kpss_p >= alpha)


def smooth_to_stationary(s: pd.Series, max_diff: int = 3):
    current = s.copy()
    logs = []
    for d in range(max_diff + 1):
        adf_stat, adf_p = safe_adf(current)
        kpss_stat, kpss_p = safe_kpss(current)
        ok = stationarity_pass(adf_p, kpss_p)
        logs.append({
            "diff_order": d,
            "adf_stat": adf_stat,
            "adf_p": adf_p,
            "kpss_stat": kpss_stat,
            "kpss_p": kpss_p,
            "is_stationary": ok,
            "n_obs": int(current.dropna().shape[0]),
        })
        if ok:
            return current, d, logs
        if d < max_diff:
            current = current.diff()
    return current, max_diff, logs


def load_prob_relation() -> pd.DataFrame:
    rows = []
    for g in range(1, 11):
        p = BY_TARGET_DIR / str(g) / "target_top_features_top10.csv"
        if not p.exists():
            continue
        dfg = pd.read_csv(p)
        dfg["group_id"] = g
        rows.append(dfg)
    if not rows:
        raise FileNotFoundError("未找到 target_top_features_top10.csv")
    rel = pd.concat(rows, ignore_index=True)
    rel = rel[["group_id", "target", "rank", "feature", "rank_score", "spearman_corr", "mantel_r", "mantel_p"]]
    rel = rel.sort_values(["group_id", "target", "rank"]).reset_index(drop=True)
    return rel


def run_granger_pair(df: pd.DataFrame, cause: str, effect: str, max_lag: int = MAX_LAG):
    # grangercausalitytests expects [effect, cause]
    sub = df[[effect, cause]].dropna()
    if len(sub) <= max_lag + 5:
        return []

    try:
        result = grangercausalitytests(sub, maxlag=max_lag, verbose=False)
    except Exception:
        return []

    rows = []
    for lag in range(1, max_lag + 1):
        if lag not in result:
            continue
        test_dict = result[lag][0]
        p_ftest = float(test_dict["ssr_ftest"][1])
        p_chi2 = float(test_dict["ssr_chi2test"][1])
        p_lr = float(test_dict["lrtest"][1])
        p_params = float(test_dict["params_ftest"][1])
        p_min = min(p_ftest, p_chi2, p_lr, p_params)
        rows.append({
            "cause": cause,
            "effect": effect,
            "lag": lag,
            "n_obs": int(len(sub)),
            "p_ssr_ftest": p_ftest,
            "p_ssr_chi2": p_chi2,
            "p_lr": p_lr,
            "p_params_ftest": p_params,
            "p_min": p_min,
            "is_significant": p_min < ALPHA,
            "confidence": float(max(0.0, 1.0 - p_min)),
        })
    return rows


def blend_with_white(base_color: str, strength: float) -> tuple:
    """strength in [0,1], 越大颜色越深"""
    s = float(np.clip(strength, 0.0, 1.0))
    base = np.array(mcolors.to_rgb(base_color))
    white = np.array([1.0, 1.0, 1.0])
    return tuple(white * (1.0 - s) + base * s)


def normalize_series(v: pd.Series, low: float = 0.0, high: float = 1.0) -> pd.Series:
    if v.empty:
        return v
    vmin, vmax = float(v.min()), float(v.max())
    if math.isclose(vmin, vmax):
        return pd.Series(np.full(len(v), (low + high) / 2.0), index=v.index)
    return low + (v - vmin) * (high - low) / (vmax - vmin)


def draw_curved_arrow(ax, x0, y0, x1, y1, color, lw, alpha=0.95, rad=0.25):
    con_style = f"arc3,rad={rad}"
    arrow = FancyArrowPatch(
        (x0, y0),
        (x1, y1),
        connectionstyle=con_style,
        arrowstyle="-|>",
        mutation_scale=18 + 2.8 * lw,
        linewidth=lw,
        color=color,
        alpha=alpha,
        zorder=2,
        capstyle="round",
        joinstyle="round",
    )
    arrow.set_path_effects([
        pe.Stroke(linewidth=lw + 1.8, foreground=(0, 0, 0, 0.30)),
        pe.Normal(),
    ])
    ax.add_patch(arrow)


def add_lag_label(ax, x0, y0, x1, y1, rad, lag_label, fontsize=12):
    mx = (x0 + x1) / 2.0
    my = (y0 + y1) / 2.0
    dx = x1 - x0
    dy = y1 - y0
    nx, ny = -dy, dx
    norm = max((nx ** 2 + ny ** 2) ** 0.5, 1e-8)
    nx, ny = nx / norm, ny / norm
    shift = 0.012 + 0.03 * abs(rad)
    lx = mx + np.sign(rad) * nx * shift
    ly = my + np.sign(rad) * ny * shift
    ax.text(
        lx,
        ly,
        f"L{lag_label}",
        fontsize=fontsize,
        ha="center",
        va="center",
        color="#111111",
        zorder=6,
    )


def draw_sankey_style(left_links: pd.DataFrame, right_links: pd.DataFrame, out_png: Path, out_pdf: Path):
    left_nodes = sorted(left_links["source"].unique().tolist()) if not left_links.empty else []
    mid_nodes = sorted(set(left_links["target"]).union(set(right_links["source"])))
    right_nodes = sorted(right_links["target"].unique().tolist()) if not right_links.empty else []

    # 更大画布与更高分辨率下的重排（底部预留图例区）
    fig, ax = plt.subplots(figsize=(42, 30), facecolor="white")
    ax.axis("off")
    x_left, x_mid, x_right = 0.06, 0.50, 0.94

    def y_positions(nodes):
        if not nodes:
            return {}
        ys = np.linspace(0.955, 0.12, len(nodes))
        return {n: y for n, y in zip(nodes, ys)}

    y_left = y_positions(left_nodes)
    y_mid = y_positions(mid_nodes)
    y_right = y_positions(right_nodes)

    # 总图字号维持较大，但不使用白色框
    left_fs, mid_fs, right_fs, title_fs = 30, 33, 30, 44

    for n, y in y_left.items():
        ax.text(x_left, y, n, ha="right", va="center", fontsize=left_fs)
    for n, y in y_mid.items():
        ax.text(x_mid, y, n, ha="center", va="center", fontsize=mid_fs, fontweight="bold")
    for n, y in y_right.items():
        ax.text(x_right, y, n, ha="left", va="center", fontsize=right_fs)

    # 箭头粗细：相关性综合评分(corr_score)；颜色深浅：Granger 置信度(confidence)
    # 先画更细线，再画更粗线，减少粗箭头遮挡细箭头
    if not left_links.empty:
        left_links = left_links.copy()
        left_links["lw_scaled"] = normalize_series(left_links["corr_score"], 2.0, 14.0)
        left_links["depth"] = normalize_series(left_links["confidence"], 0.35, 1.0)
        left_links = left_links.sort_values("lw_scaled", ascending=True)
        for _, r in left_links.iterrows():
            color = blend_with_white("#d62728", float(r["depth"]))
            x0, y0 = x_left + 0.012, y_left[r["source"]]
            x1, y1 = x_mid - 0.022, y_mid[r["target"]]
            draw_curved_arrow(
                ax,
                x0,
                y0,
                x1,
                y1,
                color=color,
                lw=float(r["lw_scaled"]),
                alpha=0.97,
                rad=0.20,
            )
            add_lag_label(ax, x0, y0, x1, y1, rad=0.20, lag_label=r.get("lag_label", str(int(r["lag"]))), fontsize=14)

    if not right_links.empty:
        right_links = right_links.copy()
        right_links["lw_scaled"] = normalize_series(right_links["corr_score"], 2.0, 14.0)
        right_links["depth"] = normalize_series(right_links["confidence"], 0.35, 1.0)
        right_links = right_links.sort_values("lw_scaled", ascending=True)
        for _, r in right_links.iterrows():
            color = blend_with_white("#1f77b4", float(r["depth"]))
            x0, y0 = x_mid + 0.022, y_mid[r["source"]]
            x1, y1 = x_right - 0.012, y_right[r["target"]]
            draw_curved_arrow(
                ax,
                x0,
                y0,
                x1,
                y1,
                color=color,
                lw=float(r["lw_scaled"]),
                alpha=0.97,
                rad=-0.20,
            )
            add_lag_label(ax, x0, y0, x1, y1, rad=-0.20, lag_label=r.get("lag_label", str(int(r["lag"]))), fontsize=14)

    # 删除顶部标题，改为底部图例说明
    legend_y = 0.055
    text_y = 0.022

    # 粗细图例（相关性综合评分）
    width_x0 = 0.10
    for i, w in enumerate([2.0, 6.0, 10.0, 14.0]):
        x0 = width_x0 + i * 0.08
        x1 = x0 + 0.05
        ax.plot([x0, x1], [legend_y, legend_y], color="#333333", linewidth=w, solid_capstyle="round", zorder=5)
    ax.text(0.10, text_y, "线宽 ∝ 相关性综合评分(corr_score): 细 → 粗 = 低 → 高", fontsize=22, ha="left", va="center")

    # 左侧红色深浅图例（feature→target）
    grad_x0 = 0.43
    nbin = 6
    for i in range(nbin):
        s = 0.35 + (1.0 - 0.35) * i / (nbin - 1)
        c = blend_with_white("#d62728", s)
        ax.add_patch(
            plt.Rectangle((grad_x0 + i * 0.022, legend_y - 0.010), 0.020, 0.020, color=c, ec="black", lw=0.4, zorder=5)
        )
    ax.text(0.43, text_y, "红色深浅 ∝ Granger置信度(confidence): 浅 → 深 = 低 → 高 (feature→target)", fontsize=20, ha="left", va="center")

    # 右侧蓝色深浅图例（target→feature）
    grad2_x0 = 0.73
    for i in range(nbin):
        s = 0.35 + (1.0 - 0.35) * i / (nbin - 1)
        c = blend_with_white("#1f77b4", s)
        ax.add_patch(
            plt.Rectangle((grad2_x0 + i * 0.022, legend_y - 0.010), 0.020, 0.020, color=c, ec="black", lw=0.4, zorder=5)
        )
    ax.text(0.73, text_y, "蓝色深浅 ∝ Granger置信度(confidence): 浅 → 深 = 低 → 高 (target→feature)", fontsize=20, ha="left", va="center")

    # 额外统计说明（通过标准 + 置信度定义）
    ax.text(
        0.10,
        0.090,
        f"Granger通过标准: p_min < {ALPHA:.2f}（在 lag=1~{MAX_LAG} 的最小p值）; 置信度定义: confidence = 1 - p_min",
        fontsize=20,
        ha="left",
        va="center",
        color="#111111",
        bbox=dict(boxstyle="round,pad=0.20", facecolor="white", edgecolor="#888888", alpha=0.92),
        zorder=7,
    )

    fig.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.02)
    fig.savefig(out_png, dpi=600, bbox_inches="tight", facecolor="white")
    try:
        fig.savefig(out_pdf, bbox_inches="tight", facecolor="white")
    except PermissionError:
        fallback_pdf = out_pdf.with_name(out_pdf.stem + "_v2.pdf")
        fig.savefig(fallback_pdf, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def _draw_width_legend(ax, fs_main=18, fs_sub=16):
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    ax.text(0.02, 0.92, "线宽图例", fontsize=fs_main, fontweight="bold", ha="left", va="top")
    width_x0 = 0.06
    for i, w in enumerate([2.0, 6.0, 10.0, 14.0]):
        x0 = width_x0
        x1 = width_x0 + 0.55
        y = 0.75 - i * 0.12
        ax.plot([x0, x1], [y, y], color="#333333", linewidth=w, solid_capstyle="round")
        ax.text(0.68, y, f"粗细等级 {i + 1}", fontsize=fs_sub, ha="left", va="center")

    ax.text(
        0.02,
        0.18,
        "线宽 ∝ 相关性综合评分(corr_score)\n细 → 粗 = 低 → 高",
        fontsize=fs_sub,
        ha="left",
        va="center",
    )


def _draw_color_legend(ax, fs_main=18, fs_sub=16):
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    ax.text(0.02, 0.95, "颜色深浅图例", fontsize=fs_main, fontweight="bold", ha="left", va="top")
    nbin = 8
    # 红色竖条
    for i in range(nbin):
        s = 0.35 + (1.0 - 0.35) * i / (nbin - 1)
        c = blend_with_white("#d62728", s)
        ax.add_patch(plt.Rectangle((0.10, 0.10 + i * 0.08), 0.18, 0.07, color=c, ec="black", lw=0.4))
    ax.text(0.10, 0.04, "红色( feature→target )", fontsize=fs_sub, ha="left", va="center")

    # 蓝色竖条
    for i in range(nbin):
        s = 0.35 + (1.0 - 0.35) * i / (nbin - 1)
        c = blend_with_white("#1f77b4", s)
        ax.add_patch(plt.Rectangle((0.46, 0.10 + i * 0.08), 0.18, 0.07, color=c, ec="black", lw=0.4))
    ax.text(0.46, 0.04, "蓝色( target→feature )", fontsize=fs_sub, ha="left", va="center")

    ax.text(
        0.02,
        0.86,
        "颜色深浅 ∝ Granger置信度(confidence)\n浅 → 深 = 低 → 高",
        fontsize=fs_sub,
        ha="left",
        va="top",
    )


def _draw_one_group(ax, ll: pd.DataFrame, rr: pd.DataFrame, gi: int, scale=1.0):
    ax.axis("off")
    left_nodes = sorted(ll["source"].unique().tolist()) if not ll.empty else []
    mid_nodes = sorted(set(ll["target"]).union(set(rr["source"])))
    right_nodes = sorted(rr["target"].unique().tolist()) if not rr.empty else []

    x_left, x_mid, x_right = 0.06, 0.50, 0.94

    def y_positions(nodes):
        if not nodes:
            return {}
        ys = np.linspace(0.90, 0.12, len(nodes))
        return {n: y for n, y in zip(nodes, ys)}

    y_left = y_positions(left_nodes)
    y_mid = y_positions(mid_nodes)
    y_right = y_positions(right_nodes)

    # 十分类拼图中缩小字号，避免遮挡；不使用白色框
    fs_l = int(21 * scale)
    fs_m = int(23 * scale)
    fs_g = int(26 * scale)
    fs_note = int(14 * scale)
    fs_lag = int(15 * scale)

    for n, y in y_left.items():
        ax.text(x_left, y, n, ha="right", va="center", fontsize=fs_l)
    for n, y in y_mid.items():
        ax.text(x_mid, y, n, ha="center", va="center", fontsize=fs_m, fontweight="bold")
    for n, y in y_right.items():
        ax.text(x_right, y, n, ha="left", va="center", fontsize=fs_l)

    if not ll.empty:
        ll = ll.copy()
        ll["lw_scaled"] = normalize_series(ll["corr_score"], 2.0, 14.0)
        ll["depth"] = normalize_series(ll["confidence"], 0.35, 1.0)
        ll = ll.sort_values("lw_scaled", ascending=True)
        for _, r in ll.iterrows():
            c = blend_with_white("#d62728", float(r["depth"]))
            x0, y0 = x_left + 0.01, y_left[r["source"]]
            x1, y1 = x_mid - 0.02, y_mid[r["target"]]
            draw_curved_arrow(ax, x0, y0, x1, y1, color=c, lw=float(r["lw_scaled"]), alpha=0.96, rad=0.18)
            add_lag_label(ax, x0, y0, x1, y1, rad=0.18, lag_label=r.get("lag_label", str(int(r["lag"]))), fontsize=fs_lag)

    if not rr.empty:
        rr = rr.copy()
        rr["lw_scaled"] = normalize_series(rr["corr_score"], 2.0, 14.0)
        rr["depth"] = normalize_series(rr["confidence"], 0.35, 1.0)
        rr = rr.sort_values("lw_scaled", ascending=True)
        for _, r in rr.iterrows():
            c = blend_with_white("#1f77b4", float(r["depth"]))
            x0, y0 = x_mid + 0.02, y_mid[r["source"]]
            x1, y1 = x_right - 0.01, y_right[r["target"]]
            draw_curved_arrow(ax, x0, y0, x1, y1, color=c, lw=float(r["lw_scaled"]), alpha=0.96, rad=-0.18)
            add_lag_label(ax, x0, y0, x1, y1, rad=-0.18, lag_label=r.get("lag_label", str(int(r["lag"]))), fontsize=fs_lag)

    ax.text(0.02, 0.98, f"类别 {gi}", transform=ax.transAxes, ha="left", va="top", fontsize=fs_g, fontweight="bold")
    ax.text(
        0.02,
        0.02,
        f"通过标准: p_min<{ALPHA:.2f}; 置信度=1-p_min",
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=fs_note,
        color="#222",
        bbox=dict(boxstyle="round,pad=0.15", facecolor="white", edgecolor="none", alpha=0.90),
    )


def draw_group_sankey_grid(left_links: pd.DataFrame, right_links: pd.DataFrame, out_png: Path, out_pdf: Path):
    # 左侧10图(5x2) + 右侧图例(上下两块)，宽度占比4:1
    fig = plt.figure(figsize=(60, 46), facecolor="white")
    outer = fig.add_gridspec(1, 2, width_ratios=[4, 1], wspace=0.06)

    left_gs = outer[0, 0].subgridspec(5, 2, hspace=0.24, wspace=0.16)
    right_gs = outer[0, 1].subgridspec(2, 1, height_ratios=[1, 1], hspace=0.10)

    axes = []
    for i in range(10):
        r, c = divmod(i, 2)
        axes.append(fig.add_subplot(left_gs[r, c]))

    for gi in range(1, 11):
        ax = axes[gi - 1]
        ll = left_links[left_links["group_id"] == gi].copy() if not left_links.empty else pd.DataFrame()
        rr = right_links[right_links["group_id"] == gi].copy() if not right_links.empty else pd.DataFrame()
        _draw_one_group(ax, ll, rr, gi=gi, scale=0.9)

    # 右侧上方：粗细图例 + 全部说明
    ax_top = fig.add_subplot(right_gs[0, 0])
    _draw_width_legend(ax_top, fs_main=22, fs_sub=18)
    ax_top.text(
        0.02,
        0.02,
        f"说明:\n- Granger通过标准: p_min < {ALPHA:.2f}\n- 检验期数范围: lag=1~{MAX_LAG}\n- 多期通过显示: L1,3（逗号分隔）\n- 线宽映射: corr_score",
        fontsize=16,
        ha="left",
        va="bottom",
        color="#111111",
    )

    # 右侧下方：纵向双柱深浅图例 + 合并说明
    ax_bottom = fig.add_subplot(right_gs[1, 0])
    _draw_color_legend(ax_bottom, fs_main=22, fs_sub=17)

    fig.savefig(out_png, dpi=600, bbox_inches="tight", facecolor="white")
    try:
        fig.savefig(out_pdf, bbox_inches="tight", facecolor="white")
    except PermissionError:
        fallback_pdf = out_pdf.with_name(out_pdf.stem + "_v2.pdf")
        fig.savefig(fallback_pdf, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def _draw_consistent_legend(ax, fs_main=16, fs_sub=14):
    """兼容旧调用：在单个轴上组合线宽图例与颜色图例。"""
    ax.axis("off")
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)

    # 上半区：线宽图例
    ax.text(0.02, 0.95, "图例说明", fontsize=fs_main, fontweight="bold", ha="left", va="top")
    for i, w in enumerate([2.0, 6.0, 10.0, 14.0]):
        y = 0.78 - i * 0.08
        ax.plot([0.06, 0.30], [y, y], color="#333333", linewidth=w, solid_capstyle="round")
    ax.text(0.34, 0.66, "线宽 ∝ corr_score\n细→粗 = 低→高", fontsize=fs_sub, ha="left", va="center")

    # 下半区：颜色深浅双柱
    nbin = 6
    for i in range(nbin):
        s = 0.35 + (1.0 - 0.35) * i / (nbin - 1)
        cr = blend_with_white("#d62728", s)
        cb = blend_with_white("#1f77b4", s)
        y0 = 0.08 + i * 0.07
        ax.add_patch(plt.Rectangle((0.58, y0), 0.08, 0.055, color=cr, ec="black", lw=0.3))
        ax.add_patch(plt.Rectangle((0.70, y0), 0.08, 0.055, color=cb, ec="black", lw=0.3))
    ax.text(0.58, 0.04, "红: feature→target", fontsize=fs_sub, ha="left", va="center")
    ax.text(0.70, 0.04, "蓝: target→feature", fontsize=fs_sub, ha="left", va="center")


def draw_group_sankey_individual(left_links: pd.DataFrame, right_links: pd.DataFrame, out_dir: Path):
    out_dir.mkdir(parents=True, exist_ok=True)
    for gi in range(1, 11):
        fig, ax = plt.subplots(figsize=(30, 20), facecolor="white")
        ll = left_links[left_links["group_id"] == gi].copy() if not left_links.empty else pd.DataFrame()
        rr = right_links[right_links["group_id"] == gi].copy() if not right_links.empty else pd.DataFrame()
        _draw_one_group(ax, ll, rr, gi=gi, scale=1.0)

        # 每张小图也放一致图例
        leg = fig.add_axes([0.05, 0.00, 0.90, 0.16])
        _draw_consistent_legend(leg, fs_main=16, fs_sub=14)
        fig.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.16)

        png = out_dir / f"granger_group_{gi}.png"
        pdf = out_dir / f"granger_group_{gi}.pdf"
        fig.savefig(png, dpi=600, bbox_inches="tight", facecolor="white")
        try:
            fig.savefig(pdf, bbox_inches="tight", facecolor="white")
        except PermissionError:
            fig.savefig(out_dir / f"granger_group_{gi}_v2.pdf", bbox_inches="tight", facecolor="white")
        plt.close(fig)


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1) build mapping table
    relation = load_prob_relation()
    relation.to_csv(OUT_DIR / "prob_relation.csv", index=False, encoding="utf-8-sig")

    # 2) load raw and keep required vars
    raw = pd.read_excel(RAW_FILE)
    if INDEX_COL in raw.columns:
        years = raw[INDEX_COL]
    else:
        years = pd.Series(np.arange(len(raw)), name=INDEX_COL)

    vars_needed = sorted(set(relation["target"]).union(set(relation["feature"])))
    work = pd.DataFrame({INDEX_COL: years})
    for c in vars_needed:
        if c in raw.columns:
            work[c] = pd.to_numeric(raw[c], errors="coerce")

    # basic fill for test readiness
    for c in vars_needed:
        if c not in work.columns:
            continue
        work[c] = work[c].interpolate(method="linear", limit_direction="both").ffill().bfill()

    # 3) stationarity test + smoothing
    test_rows_before = []
    test_rows_after = []
    smooth_logs = []

    processed = pd.DataFrame({INDEX_COL: work[INDEX_COL]})

    for c in vars_needed:
        if c not in work.columns:
            continue
        s = work[c].copy()

        adf_s, adf_p = safe_adf(s)
        kpss_s, kpss_p = safe_kpss(s)
        test_rows_before.append({
            "variable": c,
            "adf_stat": adf_s,
            "adf_p": adf_p,
            "kpss_stat": kpss_s,
            "kpss_p": kpss_p,
            "is_stationary": stationarity_pass(adf_p, kpss_p),
            "n_obs": int(s.dropna().shape[0]),
        })

        s2, diff_order, logs = smooth_to_stationary(s, max_diff=3)
        processed[c] = s2

        for item in logs:
            smooth_logs.append({"variable": c, **item})

        adf_s2, adf_p2 = safe_adf(s2)
        kpss_s2, kpss_p2 = safe_kpss(s2)
        test_rows_after.append({
            "variable": c,
            "adf_stat": adf_s2,
            "adf_p": adf_p2,
            "kpss_stat": kpss_s2,
            "kpss_p": kpss_p2,
            "is_stationary": stationarity_pass(adf_p2, kpss_p2),
            "n_obs": int(s2.dropna().shape[0]),
            "final_diff_order": diff_order,
        })

    # trim to complete rows for causality
    processed = processed.dropna().reset_index(drop=True)

    before_df = pd.DataFrame(test_rows_before)
    after_df = pd.DataFrame(test_rows_after)
    smooth_df = pd.DataFrame(smooth_logs)

    before_df.to_csv(OUT_DIR / "stationarity_before.csv", index=False, encoding="utf-8-sig")
    after_df.to_csv(OUT_DIR / "stationarity_after.csv", index=False, encoding="utf-8-sig")
    smooth_df.to_csv(OUT_DIR / "smoothing_process_log.csv", index=False, encoding="utf-8-sig")
    processed.to_csv(OUT_DIR / "processed_stationary_dataset.csv", index=False, encoding="utf-8-sig")

    # 4) granger both directions for each relation row
    granger_rows = []
    for _, r in relation.iterrows():
        t = r["target"]
        f = r["feature"]
        if t not in processed.columns or f not in processed.columns:
            continue

        # forward: feature -> target
        fw = run_granger_pair(processed, cause=f, effect=t, max_lag=MAX_LAG)
        for item in fw:
            item.update({"group_id": r["group_id"], "pair_type": "feature_to_target", "target": t, "feature": f})
            granger_rows.append(item)

        # reverse: target -> feature
        rv = run_granger_pair(processed, cause=t, effect=f, max_lag=MAX_LAG)
        for item in rv:
            item.update({"group_id": r["group_id"], "pair_type": "target_to_feature", "target": t, "feature": f})
            granger_rows.append(item)

    granger_df = pd.DataFrame(granger_rows)
    granger_df.to_csv(OUT_DIR / "granger_full_results_lag1_3.csv", index=False, encoding="utf-8-sig")

    # best lag summary + all significant lags label (e.g., 1,2,3)
    if not granger_df.empty:
        idx = granger_df.groupby(["pair_type", "cause", "effect"])["p_min"].idxmin()
        best_df = granger_df.loc[idx].sort_values(["pair_type", "p_min"]).reset_index(drop=True)

        sig_lags_df = (
            granger_df[granger_df["is_significant"] == True]
            .groupby(["pair_type", "cause", "effect"])["lag"]
            .apply(lambda s: ",".join(str(int(v)) for v in sorted(s.unique())))
            .reset_index(name="lag_label")
        )
        best_df = best_df.merge(sig_lags_df, on=["pair_type", "cause", "effect"], how="left")
        best_df["lag_label"] = best_df["lag_label"].fillna(best_df["lag"].astype(int).astype(str))
    else:
        best_df = pd.DataFrame(columns=["pair_type", "cause", "effect", "lag", "lag_label", "p_min", "confidence", "is_significant"])
    best_df.to_csv(OUT_DIR / "granger_best_per_direction.csv", index=False, encoding="utf-8-sig")

    # significant links for sankey
    sig = best_df[best_df["is_significant"] == True].copy() if not best_df.empty else best_df.copy()

    # 关联相关性综合评分（用于箭头粗细）
    rel_score = relation[["group_id", "target", "feature", "rank_score"]].copy()
    rel_score = rel_score.rename(columns={"rank_score": "corr_score"})

    sig = sig.merge(rel_score, on=["group_id", "target", "feature"], how="left")
    sig["corr_score"] = sig["corr_score"].fillna(0.5)

    left_links = sig[sig["pair_type"] == "feature_to_target"][
        ["group_id", "cause", "effect", "confidence", "p_min", "lag", "lag_label", "corr_score"]
    ].rename(columns={"cause": "source", "effect": "target"})

    right_links = sig[sig["pair_type"] == "target_to_feature"][
        ["group_id", "cause", "effect", "confidence", "p_min", "lag", "lag_label", "corr_score"]
    ].rename(columns={"cause": "source", "effect": "target"})

    left_links.to_csv(OUT_DIR / "sankey_left_links.csv", index=False, encoding="utf-8-sig")
    right_links.to_csv(OUT_DIR / "sankey_right_links.csv", index=False, encoding="utf-8-sig")

    # 5) plot sankey-style diagram (overall)
    draw_sankey_style(
        left_links=left_links,
        right_links=right_links,
        out_png=OUT_DIR / "granger_causal_sankey_style.png",
        out_pdf=OUT_DIR / "granger_causal_sankey_style.pdf",
    )

    # 5.1) per-group mini sankey + 10-panel merged figure
    draw_group_sankey_grid(
        left_links=left_links,
        right_links=right_links,
        out_png=OUT_DIR / "granger_causal_sankey_by_group_10panel.png",
        out_pdf=OUT_DIR / "granger_causal_sankey_by_group_10panel.pdf",
    )

    # 5.2) 10 individual group figures
    draw_group_sankey_individual(
        left_links=left_links,
        right_links=right_links,
        out_dir=OUT_DIR / "group_figures",
    )

    # 6) text report
    report_lines = []
    report_lines.append("=== P2 全流程处理报告 ===")
    report_lines.append(f"映射关系条数(prob_relation): {len(relation)}")
    report_lines.append(f"参与变量数: {len(vars_needed)}")
    report_lines.append(f"平稳性前通过数: {int(before_df['is_stationary'].sum())}/{len(before_df)}")
    report_lines.append(f"平稳性后通过数: {int(after_df['is_stationary'].sum())}/{len(after_df)}")
    if not granger_df.empty:
        report_lines.append(f"Granger检验总条目(双向, lag1-3): {len(granger_df)}")
        report_lines.append(f"显著因果边(最佳lag): {len(sig)}")
        report_lines.append("\nTop 160 显著边(按p_min升序):")
        top20 = sig.sort_values("p_min").head(160)
        for _, r in top20.iterrows():
            report_lines.append(
                f"- {r['cause']} -> {r['effect']} | lag={int(r['lag'])} | p_min={r['p_min']:.6g} | confidence={r['confidence']:.4f}"
            )
    else:
        report_lines.append("Granger结果为空，请检查数据长度或变量有效性。")

    (OUT_DIR / "p2_run_report.txt").write_text("\n".join(report_lines), encoding="utf-8")

    print("\n".join(report_lines))


if __name__ == "__main__":
    main()
