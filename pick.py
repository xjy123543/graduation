# -*- coding: utf-8 -*-
"""
基于已有分析结果绘制“目标簇-特征关系图”：
1) 使用目标变量间 Spearman 相关矩阵做谱聚类，将高相关目标聚成簇并放在图中央（气泡）
2) 其余特征变量环绕在外围
3) 从特征指向目标簇绘制箭头：
   - 箭头粗细：由 Mantel 检验结果决定（特征对簇内目标的 |r| 均值，并结合显著性加权）
   - 箭头颜色：由 Spearman 相关系数决定（特征对簇内目标相关均值）

输出：
- pick_target_cluster_feature_graph.png
- pick_target_cluster_feature_graph.pdf
"""

from pathlib import Path
from typing import Dict, List

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib as mpl
from matplotlib.patches import FancyArrowPatch, Circle
from sklearn.cluster import SpectralClustering


# -------------------------
# 路径配置
# -------------------------
BASE_DIR = Path(r"E:\Desktop\bishe_code")
RESULT_DIR = BASE_DIR / "data_ana_corr_results"
INPUT_FILE = BASE_DIR / "data_proj_raw2.xlsx"
INDEX_COL = "年份_"

TARGET_CORR_FILE = RESULT_DIR / "spearman_corr_targets.csv"
MANTEL_R_FILE = RESULT_DIR / "mantel_r_feature_target.csv"
MANTEL_P_FILE = RESULT_DIR / "mantel_p_feature_target.csv"

OUT_PNG = RESULT_DIR / "pick_target_cluster_feature_graph.png"
OUT_PDF = RESULT_DIR / "pick_target_cluster_feature_graph.pdf"

# 谱聚类簇数（按你的要求固定为4个目标簇）
SPECTRAL_N_CLUSTERS = 10
# 仅绘制较强关系箭头，避免过度拥挤
ARROW_STRENGTH_THRESHOLD = 0.50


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


def truncate_name(text: str, max_len: int = 14) -> str:
    return text if len(text) <= max_len else text[: max_len - 1] + "…"


def load_analysis_matrices() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    if not TARGET_CORR_FILE.exists() or not MANTEL_R_FILE.exists() or not MANTEL_P_FILE.exists():
        raise FileNotFoundError(
            "缺少分析结果文件，请先运行 data_ana_corr.py 生成：\n"
            "- spearman_corr_targets.csv\n"
            "- mantel_r_feature_target.csv\n"
            "- mantel_p_feature_target.csv"
        )

    target_corr = pd.read_csv(TARGET_CORR_FILE, index_col=0)
    mantel_r = pd.read_csv(MANTEL_R_FILE, index_col=0)
    mantel_p = pd.read_csv(MANTEL_P_FILE, index_col=0)

    common_targets = [c for c in target_corr.columns if c in mantel_r.columns]
    if len(common_targets) < 2:
        raise ValueError("可用于聚类的目标变量少于2个。")

    target_corr = target_corr.loc[common_targets, common_targets]
    mantel_r = mantel_r.loc[:, common_targets]
    mantel_p = mantel_p.loc[:, common_targets]
    return target_corr, mantel_r, mantel_p


def load_feature_target_spearman(features: List[str], targets: List[str]) -> pd.DataFrame:
    """从原始数据计算 feature-target 的 Spearman 相关矩阵。"""
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"未找到数据文件: {INPUT_FILE}")

    df = pd.read_excel(INPUT_FILE)

    # 转数值
    for col in df.columns:
        if col != INDEX_COL:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    if INDEX_COL in df.columns:
        df = df.set_index(INDEX_COL)

    numeric_df = df.select_dtypes(include=[np.number]).copy()

    features_ok = [c for c in features if c in numeric_df.columns]
    targets_ok = [c for c in targets if c in numeric_df.columns]

    if len(features_ok) < 1 or len(targets_ok) < 2:
        raise ValueError("原始数据中可用特征/目标数量不足，无法计算 Spearman 关系。")

    corr_all = numeric_df[features_ok + targets_ok].corr(method="spearman")
    corr_ft = corr_all.loc[features_ok, targets_ok]
    return corr_ft


def cluster_targets(target_corr: pd.DataFrame, n_clusters: int = SPECTRAL_N_CLUSTERS) -> Dict[int, List[str]]:
    """基于目标变量 Spearman 相关矩阵做谱聚类（固定簇数）。"""
    corr = target_corr.fillna(0.0).copy().clip(-1, 1)

    # 谱聚类需要非负相似度矩阵
    affinity = corr.values.copy()
    affinity = np.maximum(affinity, 0.0)
    np.fill_diagonal(affinity, 1.0)

    n = affinity.shape[0]
    if n == 1:
        return {1: [corr.index.tolist()[0]]}

    # 固定为4簇；若目标数不足则自动收缩
    k = max(2, min(int(n_clusters), n))

    model = SpectralClustering(
        n_clusters=k,
        affinity="precomputed",
        assign_labels="kmeans",
        random_state=42,
        n_init=20,
    )
    labels = model.fit_predict(affinity) + 1  # 从1开始编号

    clusters: Dict[int, List[str]] = {}
    for t, lab in zip(corr.index.tolist(), labels):
        clusters.setdefault(int(lab), []).append(t)

    # 按簇大小降序重排ID，便于视觉
    clusters_sorted = sorted(clusters.items(), key=lambda kv: len(kv[1]), reverse=True)
    renumbered: Dict[int, List[str]] = {}
    for i, (_, members) in enumerate(clusters_sorted, start=1):
        renumbered[i] = members

    return renumbered


def build_cluster_edge_metrics(
    clusters: Dict[int, List[str]],
    mantel_r: pd.DataFrame,
    mantel_p: pd.DataFrame,
    corr_ft: pd.DataFrame,
) -> pd.DataFrame:
    """
    生成 特征 -> 目标簇 的边属性：
    - mantel_strength: 使用 |Mantel r| 的簇内均值，并按显著性加权
      p<0.01 权重1.0, 0.01<=p<0.05 权重0.7, 否则0.35
    - color_score: Spearman(feature,target) 的簇内均值（用于颜色）

    同时输出用于表格排序的综合相关度：rank_score = 0.5*mantel_strength + 0.5*abs(color_score)
    """
    rows = []
    for feat in mantel_r.index:
        for cid, tlist in clusters.items():
            r_vals = []
            c_vals = []

            for t in tlist:
                r = float(mantel_r.loc[feat, t])
                p = float(mantel_p.loc[feat, t])
                c = float(corr_ft.loc[feat, t]) if t in corr_ft.columns else np.nan

                if p < 0.01:
                    w = 1.0
                elif p < 0.05:
                    w = 0.7
                else:
                    w = 0.35

                r_vals.append(abs(r) * w)
                if not np.isnan(c):
                    c_vals.append(c)

            mantel_strength = float(np.mean(r_vals)) if r_vals else 0.0
            color_score = float(np.mean(c_vals)) if c_vals else 0.0
            rank_score = 0.5 * mantel_strength + 0.5 * abs(color_score)

            rows.append(
                {
                    "feature": feat,
                    "cluster_id": cid,
                    "cluster_size": len(tlist),
                    "mantel_strength": mantel_strength,
                    "color_score": color_score,
                    "rank_score": rank_score,
                }
            )

    edge_df = pd.DataFrame(rows)
    return edge_df


def draw_pick_graph(clusters: Dict[int, List[str]], edge_df: pd.DataFrame) -> None:
    n_clusters = len(clusters)
    features = sorted(edge_df["feature"].unique().tolist())
    n_features = len(features)

    fig = plt.figure(figsize=(20, 20), facecolor="white")
    ax = fig.add_subplot(111)
    ax.set_aspect("equal")
    ax.axis("off")

    # -------------------------
    # 中央：目标簇气泡
    # -------------------------
    center = np.array([0.0, 0.0])

    if n_clusters == 1:
        cluster_angles = np.array([0.0])
    else:
        cluster_angles = np.linspace(0, 2 * np.pi, n_clusters, endpoint=False)

    cluster_ring_r = 4.0 + 0.35 * max(0, n_clusters - 4)

    cluster_positions: Dict[int, np.ndarray] = {}
    cluster_colors = plt.cm.Set2(np.linspace(0, 1, max(3, n_clusters)))

    for idx, cid in enumerate(sorted(clusters.keys())):
        theta = cluster_angles[idx]
        pos = center + cluster_ring_r * np.array([np.cos(theta), np.sin(theta)])
        cluster_positions[cid] = pos

        members = clusters[cid]
        bubble_r = 0.9 + 0.18 * np.sqrt(len(members))

        circle = Circle((pos[0], pos[1]), radius=bubble_r, facecolor=cluster_colors[idx], edgecolor="black", lw=1.4, alpha=0.85)
        ax.add_patch(circle)

        label = f"簇{cid} ({len(members)})\n" + "\n".join(truncate_name(m, 12) for m in members[:4])
        if len(members) > 4:
            label += "\n..."

        ax.text(pos[0], pos[1], label, ha="center", va="center", fontsize=9, fontweight="bold")

    # 中心标题
    ax.text(0, 0, "目标变量\n聚类中心", ha="center", va="center", fontsize=13, fontweight="bold")

    # -------------------------
    # 外围：特征节点
    # -------------------------
    feature_angles = np.linspace(0, 2 * np.pi, n_features, endpoint=False)
    feature_ring_r = cluster_ring_r + 8.0 + 0.03 * n_features

    feature_positions: Dict[str, np.ndarray] = {}
    for i, f in enumerate(features):
        theta = feature_angles[i]
        pos = center + feature_ring_r * np.array([np.cos(theta), np.sin(theta)])
        feature_positions[f] = pos

        ax.scatter(pos[0], pos[1], s=70, c="#0077b6", edgecolors="black", linewidths=0.6, zorder=4)

        ha = "left" if np.cos(theta) > 0 else "right"
        dx = 0.22 if ha == "left" else -0.22
        ax.text(pos[0] + dx, pos[1], truncate_name(f, 16), ha=ha, va="center", fontsize=8)

    # -------------------------
    # 箭头：特征 -> 目标簇
    # -------------------------
    cmap = plt.cm.RdYlBu_r  # 红（正）-蓝（负）
    norm = mpl.colors.Normalize(vmin=-1, vmax=1)

    # 每个特征最多连 strongest 的前k个簇，避免爆图
    topk = 3 if n_clusters > 3 else n_clusters

    for f in features:
        sub = edge_df[edge_df["feature"] == f].sort_values("mantel_strength", ascending=False).head(topk)
        for _, row in sub.iterrows():
            strength = float(row["mantel_strength"])
            if strength < ARROW_STRENGTH_THRESHOLD:
                continue

            cid = int(row["cluster_id"])
            color_score = float(row["color_score"])

            p1 = feature_positions[f]
            p2 = cluster_positions[cid]

            # 粗细映射到 mantel_strength
            lw = 0.6 + 9.0 * min(1.0, strength)
            color = cmap(norm(color_score))
            alpha = 0.30 + 0.60 * min(1.0, strength)

            arrow = FancyArrowPatch(
                (p1[0], p1[1]),
                (p2[0], p2[1]),
                arrowstyle="-|>",
                mutation_scale=8 + 8 * min(1.0, strength),
                linewidth=lw,
                color=color,
                alpha=alpha,
                zorder=2,
                connectionstyle="arc3,rad=0.0",
                shrinkA=10,
                shrinkB=12,
            )
            ax.add_patch(arrow)

    # 图例
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=norm)
    sm.set_array([])
    cbar = fig.colorbar(sm, ax=ax, fraction=0.03, pad=0.02)
    cbar.set_label("特征对目标簇 Spearman 均值（颜色）", fontsize=10)

    from matplotlib.lines import Line2D

    width_legend = [
        Line2D([0], [0], color="gray", lw=1.0, label="Mantel弱"),
        Line2D([0], [0], color="gray", lw=4.0, label="Mantel中"),
        Line2D([0], [0], color="gray", lw=7.0, label="Mantel强"),
    ]
    ax.legend(handles=width_legend, loc="lower left", frameon=False, title="箭头粗细")

    title = "特征-目标簇关系图\n(中心=目标聚类气泡；箭头粗细= Mantel；箭头颜色= Spearman均值)"
    ax.set_title(title, fontsize=15, fontweight="bold", pad=20)

    # 边界
    lim = feature_ring_r + 3
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)

    plt.tight_layout()
    plt.savefig(OUT_PNG, dpi=300, bbox_inches="tight")
    plt.savefig(OUT_PDF, bbox_inches="tight")
    plt.close(fig)


def main() -> None:
    configure_chinese_fonts()
    RESULT_DIR.mkdir(parents=True, exist_ok=True)

    target_corr, mantel_r, mantel_p = load_analysis_matrices()

    targets = target_corr.columns.tolist()
    features = mantel_r.index.tolist()

    # 计算 feature-target spearman（用于颜色）
    corr_ft = load_feature_target_spearman(features=features, targets=targets)

    # 目标聚类（固定4簇）
    clusters = cluster_targets(target_corr, n_clusters=SPECTRAL_N_CLUSTERS)

    # 计算边属性
    edge_df = build_cluster_edge_metrics(clusters, mantel_r, mantel_p, corr_ft)

    # 保存边属性
    edge_df.to_csv(RESULT_DIR / "pick_cluster_edge_metrics.csv", index=False, encoding="utf-8-sig")

    # 表1：目标变量分簇结果
    cluster_rows = []
    for cid, members in clusters.items():
        for m in members:
            cluster_rows.append({"cluster_id": cid, "target": m})
    target_cluster_df = pd.DataFrame(cluster_rows).sort_values(["cluster_id", "target"]).reset_index(drop=True)
    target_cluster_df.to_csv(RESULT_DIR / "pick_target_clusters.csv", index=False, encoding="utf-8-sig")

    # 表2：四个目标簇对应的因子相关度排序表
    # 按簇内 rank_score 从高到低排序
    factor_rank_df = edge_df.sort_values(["cluster_id", "rank_score"], ascending=[True, False]).reset_index(drop=True)
    factor_rank_df.to_csv(RESULT_DIR / "pick_cluster_factor_rankings.csv", index=False, encoding="utf-8-sig")

    # 同时输出一个透视版（每列一个簇，值为按序排列的因子名）
    pivot_rows = []
    for cid in sorted(clusters.keys()):
        feats = factor_rank_df.loc[factor_rank_df["cluster_id"] == cid, "feature"].tolist()
        for rk, feat in enumerate(feats, start=1):
            pivot_rows.append({"cluster_id": cid, "rank": rk, "feature": feat})
    pivot_df = pd.DataFrame(pivot_rows)
    wide = pivot_df.pivot(index="rank", columns="cluster_id", values="feature")
    wide = wide.rename(columns={c: f"cluster_{c}" for c in wide.columns})
    wide.to_csv(RESULT_DIR / "pick_cluster_factor_rankings_wide.csv", encoding="utf-8-sig")

    # 绘图
    draw_pick_graph(clusters, edge_df)

    print("关系图已输出：", OUT_PNG)
    print("已输出表格：pick_target_clusters.csv, pick_cluster_factor_rankings.csv, pick_cluster_factor_rankings_wide.csv")


if __name__ == "__main__":
    main()
