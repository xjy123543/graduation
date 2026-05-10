# -*- coding: utf-8 -*-
from __future__ import annotations

from pathlib import Path
import json
from itertools import permutations

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import statsmodels.api as sm
from statsmodels.tsa.stattools import grangercausalitytests

# 中文显示与负号修复
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "SimSun", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

BASE_DIR = Path(r"e:\Desktop\bishe_code")
P2_DIR = BASE_DIR / "p2"
OUT_DIR = BASE_DIR / "p3" / "exp_outputs"
DATA_FILE = P2_DIR / "processed_stationary_dataset.csv"
ALPHA = 0.05
BOOTSTRAP_N = 1000
RANDOM_SEED = 42
MAX_GRANGER_LAG = 1
MIN_OBS = 12
MAX_CANDIDATES_PER_TARGET = 12

# 如果某些变量名在数据中不存在，会自动跳过
MANUAL_TARGETS = [
    "中国出口额_",
    "进口额_",
    "初级产品增速_进口",
    "年末在外人数(万人)",
    "工业制品增速_进口",
    "加工贸易_进口增速",
    "加工贸易_出口增速",
    "其他贸易_出口增速",
    "位次_",
]

# 若你仍想保留原来的 16 条人工假设，可在此开关控制
USE_MANUAL_HYPOTHESES = False

HYPOTHESES = [
    {
        "id": "H1",
        "group_id": 1,
        "X": "社会消费品零售总额(亿元）_",
        "M": "外汇储备(亿美元)_",
        "Y": "中国出口额_",
        "desc": "消费通过外汇储备影响中国出口额",
    },
    {
        "id": "H2",
        "group_id": 2,
        "X": "社会消费品零售总额(亿元）_",
        "M": "短期外债_",
        "Y": "进口额_",
        "desc": "消费通过短期外债影响进口额",
    },
    {
        "id": "H3",
        "group_id": 3,
        "X": "第二产业指数_",
        "M": "日元_",
        "Y": "初级产品增速_进口",
        "desc": "第二产业通过日元影响初级产品进口增速",
    },
    {
        "id": "H4",
        "group_id": 4,
        "X": "入境游客总花费合计(亿美元)_",
        "M": "入境过夜游客(万人次)_",
        "Y": "年末在外人数(万人)",
        "desc": "旅游消费通过入境过夜游客影响年末在外人数",
    },
    {
        "id": "H5",
        "group_id": 5,
        "X": "资本形成总额_拉动(百分点）",
        "M": "第二产业指数_",
        "Y": "工业制品增速_进口",
        "desc": "资本形成通过第二产业影响工业制品进口增速",
    },
    {
        "id": "H6",
        "group_id": 6,
        "X": "第三产业价格_",
        "M": "加工贸易_出口增速",
        "Y": "加工贸易_进口增速",
        "desc": "第三产业价格通过加工贸易出口增速影响加工贸易进口增速",
    },
    {
        "id": "H7",
        "group_id": 7,
        "X": "第二产业指数_",
        "M": "其他贸易_进口增速",
        "Y": "其他贸易_出口增速",
        "desc": "第二产业通过其他贸易进口增速影响其他贸易出口增速",
    },
    {
        "id": "H8",
        "group_id": 8,
        "X": "第一产业价格_",
        "M": "第三产业价格_",
        "Y": "位次_",
        "desc": "第一产业价格通过第三产业价格影响位次",
    },
]


def _fit_ols(y: pd.Series, X: pd.DataFrame):
    Xc = sm.add_constant(X, has_constant="add")
    model = sm.OLS(y, Xc, missing="drop").fit()
    return model


def _granger_pvalue(df: pd.DataFrame, source: str, target: str, maxlag: int = MAX_GRANGER_LAG) -> float:
    pair = df[[target, source]].dropna().copy()
    if len(pair) < max(8, 2 * maxlag + 4):
        return np.nan
    try:
        res = grangercausalitytests(pair[[target, source]], maxlag=maxlag, verbose=False)
        pvals = [float(res[lag][0]["ssr_ftest"][1]) for lag in res]
        return float(np.nanmin(pvals)) if pvals else np.nan
    except Exception:
        return np.nan


def _bootstrap_indirect(df: pd.DataFrame, x: str, m: str, y: str, n: int = BOOTSTRAP_N, seed: int = RANDOM_SEED):
    rng = np.random.default_rng(seed)
    vals = []
    nrow = len(df)
    if nrow < MIN_OBS:
        return np.nan, np.nan, np.nan

    for _ in range(n):
        idx = rng.integers(0, nrow, size=nrow)
        b = df.iloc[idx]
        try:
            m1 = _fit_ols(b[m], b[[x]])
            a = float(m1.params.get(x, np.nan))
            m2 = _fit_ols(b[y], b[[x, m]])
            b_coef = float(m2.params.get(m, np.nan))
            vals.append(a * b_coef)
        except Exception:
            continue

    if not vals:
        return np.nan, np.nan, np.nan

    arr = np.array(vals, dtype=float)
    lo = float(np.percentile(arr, 2.5))
    hi = float(np.percentile(arr, 97.5))
    return float(np.mean(arr)), lo, hi


def validate_one(df: pd.DataFrame, h: dict) -> dict:
    hid, x, m, y = h["id"], h["X"], h["M"], h["Y"]
    row = {
        "id": hid,
        "group_id": h.get("group_id", "auto"),
        "X": x,
        "M": m,
        "Y": y,
        "desc": h.get("desc", ""),
        "granger_p_x_to_y": h.get("granger_p_x_to_y", np.nan),
        "granger_p_x_to_m": h.get("granger_p_x_to_m", np.nan),
        "granger_p_m_to_y": h.get("granger_p_m_to_y", np.nan),
        "n_obs": 0,
        "a_coef_X_to_M": np.nan,
        "a_p": np.nan,
        "b_coef_M_to_Y|X": np.nan,
        "b_p": np.nan,
        "cprime_coef_X_to_Y|M": np.nan,
        "cprime_p": np.nan,
        "c_total_coef_X_to_Y": np.nan,
        "c_total_p": np.nan,
        "indirect_ab": np.nan,
        "indirect_boot_mean": np.nan,
        "indirect_boot_ci_low": np.nan,
        "indirect_boot_ci_high": np.nan,
        "indirect_significant": False,
        "supported": False,
        "status": "ok",
        "note": "",
    }

    needed = [x, m, y]
    miss = [c for c in needed if c not in df.columns]
    if miss:
        row["status"] = "missing_columns"
        row["note"] = f"缺少列: {miss}"
        return row

    d = df[needed].dropna().copy()
    row["n_obs"] = int(len(d))
    if len(d) < MIN_OBS:
        row["status"] = "insufficient_samples"
        row["note"] = f"样本不足: {len(d)}"
        return row

    try:
        m_a = _fit_ols(d[m], d[[x]])
        row["a_coef_X_to_M"] = float(m_a.params.get(x, np.nan))
        row["a_p"] = float(m_a.pvalues.get(x, np.nan))

        m_b = _fit_ols(d[y], d[[x, m]])
        row["b_coef_M_to_Y|X"] = float(m_b.params.get(m, np.nan))
        row["b_p"] = float(m_b.pvalues.get(m, np.nan))
        row["cprime_coef_X_to_Y|M"] = float(m_b.params.get(x, np.nan))
        row["cprime_p"] = float(m_b.pvalues.get(x, np.nan))

        m_c = _fit_ols(d[y], d[[x]])
        row["c_total_coef_X_to_Y"] = float(m_c.params.get(x, np.nan))
        row["c_total_p"] = float(m_c.pvalues.get(x, np.nan))

        row["indirect_ab"] = float(row["a_coef_X_to_M"] * row["b_coef_M_to_Y|X"])
        boot_mean, ci_low, ci_high = _bootstrap_indirect(d, x, m, y)
        row["indirect_boot_mean"] = boot_mean
        row["indirect_boot_ci_low"] = ci_low
        row["indirect_boot_ci_high"] = ci_high

        sig = (row["a_p"] < ALPHA) and (row["b_p"] < ALPHA) and not (ci_low <= 0 <= ci_high)
        row["indirect_significant"] = bool(sig)
        row["supported"] = bool(sig)
    except Exception as e:
        row["status"] = "fit_error"
        row["note"] = repr(e)

    return row


def build_granger_candidates(df: pd.DataFrame, targets: list[str]) -> pd.DataFrame:
    records = []
    cols = [c for c in df.columns if c in df.columns]
    for y in targets:
        if y not in df.columns:
            continue
        for source in cols:
            if source == y:
                continue
            p = _granger_pvalue(df, source, y, maxlag=MAX_GRANGER_LAG)
            records.append({"source": source, "target": y, "granger_p": p, "granger_sig": bool(pd.notna(p) and p < ALPHA)})
    return pd.DataFrame(records)


def build_all_mediation_hypotheses(df: pd.DataFrame) -> tuple[list[dict], pd.DataFrame]:
    target_candidates = []
    for y in MANUAL_TARGETS:
        if y not in df.columns:
            continue
        cand = []
        for source in df.columns:
            if source == y:
                continue
            p = _granger_pvalue(df, source, y, maxlag=MAX_GRANGER_LAG)
            if pd.notna(p) and p < ALPHA:
                cand.append((source, p))
        cand.sort(key=lambda t: t[1])
        if MAX_CANDIDATES_PER_TARGET is not None:
            cand = cand[:MAX_CANDIDATES_PER_TARGET]
        target_candidates.append((y, cand))

    hyps = []
    granger_rows = []
    idx = 1
    for y, cand in target_candidates:
        for source, p_sy in cand:
            granger_rows.append({"source": source, "target": y, "granger_p": p_sy, "granger_sig": True})
        # 对同一目标，遍历候选因子中的全部有序 X-M 组合
        for x, m in permutations([c[0] for c in cand], 2):
            p_xy = next((p for s, p in cand if s == x), np.nan)
            p_my = next((p for s, p in cand if s == m), np.nan)
            hyps.append({
                "id": f"AUTO{idx:05d}",
                "group_id": y,
                "X": x,
                "M": m,
                "Y": y,
                "desc": f"自动遍历：{x} -> {m} -> {y}",
                "granger_p_x_to_y": p_xy,
                "granger_p_m_to_y": p_my,
            })
            idx += 1
    granger_df = pd.DataFrame(granger_rows).drop_duplicates()
    return hyps, granger_df


def plot_hypothesis_network(results: pd.DataFrame, out_png: Path):
    G = nx.DiGraph()

    for _, r in results.iterrows():
        hid = r["id"]
        x, m, y = r["X"], r["M"], r["Y"]
        sup = bool(r["supported"])

        G.add_node(x, kind="X")
        G.add_node(m, kind="M")
        G.add_node(y, kind="Y")

        color = "#2ca02c" if sup else "#d62728"
        width = 2.6 if sup else 1.3

        G.add_edge(x, m, color=color, width=width, label=f"{hid}:a")
        G.add_edge(m, y, color=color, width=width, label=f"{hid}:b")
        G.add_edge(x, y, color="#7f7f7f", width=1.0, label=f"{hid}:c'")

    plt.figure(figsize=(26, 18), facecolor="white")
    pos = nx.spring_layout(G, seed=RANDOM_SEED, k=1.5)

    node_colors = []
    for n in G.nodes:
        kind = G.nodes[n].get("kind", "X")
        node_colors.append({"X": "#8ecae6", "M": "#ffb703", "Y": "#219ebc"}.get(kind, "#cccccc"))

    edge_colors = [G[u][v]["color"] for u, v in G.edges]
    edge_widths = [G[u][v]["width"] for u, v in G.edges]

    nx.draw_networkx_nodes(G, pos, node_color=node_colors, node_size=1600, alpha=0.95)
    nx.draw_networkx_labels(G, pos, font_size=10)
    nx.draw_networkx_edges(G, pos, edge_color=edge_colors, width=edge_widths, arrows=True, arrowsize=18)

    plt.title("自动遍历中介效应关系图（绿=支持，红=不支持）", fontsize=18)
    plt.axis("off")
    plt.tight_layout()
    plt.savefig(out_png, dpi=300, bbox_inches="tight")
    plt.close()


def write_markdown_report(results: pd.DataFrame, out_md: Path, granger_df: pd.DataFrame | None = None):
    supported = results[results["supported"] == True]
    unsupported = results[results["supported"] == False]

    lines = []
    lines.append("# 自动遍历中介效应验证报告")
    lines.append("")
    lines.append(f"- 显著性阈值: ALPHA = {ALPHA}")
    lines.append(f"- Bootstrap次数: {BOOTSTRAP_N}")
    lines.append(f"- 格兰杰检验滞后阶数: {MAX_GRANGER_LAG}")
    lines.append(f"- 假设总数: {len(results)}")
    lines.append(f"- 支持数: {len(supported)}")
    lines.append(f"- 不支持数: {len(unsupported)}")
    lines.append("")

    if granger_df is not None and not granger_df.empty:
        lines.append("## 格兰杰筛选结果概览")
        lines.append("")
        for y, g in granger_df.groupby("target"):
            srcs = g.sort_values("granger_p")["source"].tolist()
            lines.append(f"- 目标 `{y}` 的候选因子数: {len(srcs)}")
            lines.append(f"  - 候选集合: {', '.join(srcs)}")
        lines.append("")

    lines.append("## 逐条结果")
    lines.append("")
    for _, r in results.iterrows():
        lines.append(f"### {r['id']}（target={r['Y']}）")
        lines.append(f"- 路径: {r['X']} -> {r['M']} -> {r['Y']}")
        lines.append(f"- 描述: {r['desc']}")
        lines.append(f"- n_obs: {r['n_obs']}")
        if pd.notna(r.get("granger_p_x_to_y", np.nan)):
            lines.append(f"- Granger p(X->Y): {r['granger_p_x_to_y']:.6g}")
        if pd.notna(r.get("granger_p_m_to_y", np.nan)):
            lines.append(f"- Granger p(M->Y): {r['granger_p_m_to_y']:.6g}")
        lines.append(f"- a路径: coef={r['a_coef_X_to_M']:.6g}, p={r['a_p']:.6g}")
        lines.append(f"- b路径: coef={r['b_coef_M_to_Y|X']:.6g}, p={r['b_p']:.6g}")
        lines.append(f"- c'路径: coef={r['cprime_coef_X_to_Y|M']:.6g}, p={r['cprime_p']:.6g}")
        lines.append(f"- c总效应: coef={r['c_total_coef_X_to_Y']:.6g}, p={r['c_total_p']:.6g}")
        lines.append(f"- 间接效应ab: {r['indirect_ab']:.6g}")
        lines.append(
            f"- Bootstrap间接效应均值/95%CI: {r['indirect_boot_mean']:.6g} / [{r['indirect_boot_ci_low']:.6g}, {r['indirect_boot_ci_high']:.6g}]"
        )
        lines.append(f"- 是否支持: {'是' if bool(r['supported']) else '否'}")
        if isinstance(r.get("note", ""), str) and r.get("note", ""):
            lines.append(f"- 备注: {r['note']}")
        lines.append("")

    out_md.write_text("\n".join(lines), encoding="utf-8")


def _dedup_and_validate_hypotheses(hyps: list[dict]) -> list[dict]:
    cleaned = []
    used = set()
    for h in hyps:
        x, m, y = h.get("X"), h.get("M"), h.get("Y")
        if not h.get("id"):
            continue
        if h["id"] in used:
            continue
        if x == m or m == y or x == y:
            continue
        used.add(h["id"])
        cleaned.append(h)
    return cleaned


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    if not DATA_FILE.exists():
        raise FileNotFoundError(f"未找到输入数据文件: {DATA_FILE}")

    df = pd.read_csv(DATA_FILE)

    if USE_MANUAL_HYPOTHESES:
        hyps = _dedup_and_validate_hypotheses(HYPOTHESES)
        granger_df = pd.DataFrame()
    else:
        hyps, granger_df = build_all_mediation_hypotheses(df)

    rows = []
    for h in hyps:
        rows.append(validate_one(df, h))
    res = pd.DataFrame(rows)

    res_csv = OUT_DIR / "all_mediation_results.csv"
    res_json = OUT_DIR / "all_mediation_results.json"
    net_png = OUT_DIR / "all_mediation_network.png"
    report_md = OUT_DIR / "all_mediation_analysis_report.md"
    granger_csv = OUT_DIR / "granger_candidates.csv"

    res.to_csv(res_csv, index=False, encoding="utf-8-sig")
    res_json.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    if granger_df is not None and not granger_df.empty:
        granger_df.to_csv(granger_csv, index=False, encoding="utf-8-sig")

    plot_hypothesis_network(res, net_png)
    write_markdown_report(res, report_md, granger_df)

    print("实验完成，产物如下:")
    print(f"- {res_csv}")
    print(f"- {res_json}")
    if granger_df is not None and not granger_df.empty:
        print(f"- {granger_csv}")
    print(f"- {net_png}")
    print(f"- {report_md}")


if __name__ == "__main__":
    main()
