# -*- coding: utf-8 -*-
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression


INPUT_FILE = "sw_result.csv"
OUTPUT_FILE = "sw_result_annotated.csv"
REPORT_FILE = "data_processing_report.md"
ALPHA = 0.05


# =========================
# sw_result 正态性标注功能
# =========================
def classify_normality(p_value: float, alpha: float = ALPHA) -> str:
    """根据 p 值给出正态性结论。"""
    if pd.isna(p_value):
        return "无法判断（p_value缺失）"
    if p_value >= alpha:
        return f"符合正态分布（p≥{alpha}）"
    return f"不符合正态分布（p<{alpha}）"


# ==========================================
# 通用数据清洗与缺失处理（供 fine_plot_2.py 调用）
# ==========================================
def clean_and_impute_timeseries(
    df: pd.DataFrame,
    time_col: Optional[str] = None,
    missing_threshold: float = 0.2,
) -> Tuple[pd.DataFrame, Dict]:
    """
    数据清洗 + 缺失值处理：
    1) 去除全空列、重复行
    2) 数值列转 numeric
    3) 若提供时间列则按时间排序
    4) 缺失率 < missing_threshold 的列，执行时间序列回归填补；否则保留缺失
    """
    work = df.copy()

    report = {
        "rows_before": int(len(work)),
        "cols_before": int(work.shape[1]),
        "dropped_all_na_cols": [],
        "dropped_duplicate_rows": 0,
        "numeric_columns": [],
        "time_col": None,
        "imputation": [],
    }

    # 1) 去除全空列、重复行
    all_na_cols = work.columns[work.isna().all()].tolist()
    if all_na_cols:
        work = work.drop(columns=all_na_cols)
    report["dropped_all_na_cols"] = all_na_cols

    dup_count = int(work.duplicated().sum())
    if dup_count:
        work = work.drop_duplicates()
    report["dropped_duplicate_rows"] = dup_count

    # 2) 数值列转换
    for c in work.columns:
        if pd.api.types.is_numeric_dtype(work[c]):
            continue
        converted = pd.to_numeric(work[c], errors="coerce")
        # 只在转换后至少存在一个非空时，认为是数值列
        if converted.notna().any():
            work[c] = converted

    numeric_cols = work.select_dtypes(include=[np.number]).columns.tolist()
    report["numeric_columns"] = numeric_cols

    # 3) 时间列处理
    if time_col and time_col in work.columns:
        t = pd.to_datetime(work[time_col], errors="coerce")
        if t.notna().any():
            work[time_col] = t
            work = work.sort_values(by=time_col).reset_index(drop=True)
            report["time_col"] = time_col

    # 用序号作为时间回归自变量
    x_full = np.arange(len(work)).reshape(-1, 1)

    # 4) 缺失值填补（缺失率 < 阈值）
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

        if before_missing == 0:
            item["method"] = "no_missing"
            report["imputation"].append(item)
            continue

        if miss_ratio >= missing_threshold:
            item["method"] = f"skip(缺失率>={missing_threshold:.0%})"
            report["imputation"].append(item)
            continue

        valid_mask = s.notna().values
        if valid_mask.sum() < 3:
            # 样本太少，退化到线性插值+前后向
            filled = s.interpolate(method="linear", limit_direction="both").ffill().bfill()
            work[col] = filled
            item["method"] = "linear_interpolate_fallback"
        else:
            # 时间序列回归填补
            model = LinearRegression()
            model.fit(x_full[valid_mask], s.values[valid_mask])
            pred = model.predict(x_full)
            filled = s.copy()
            miss_mask = filled.isna().values
            filled.loc[miss_mask] = pred[miss_mask]
            work[col] = filled
            item["method"] = "time_regression"

        after_missing = int(work[col].isna().sum())
        item["after_missing"] = after_missing
        item["filled_count"] = before_missing - after_missing
        report["imputation"].append(item)

    report["rows_after"] = int(len(work))
    report["cols_after"] = int(work.shape[1])
    return work, report


def absolute_minmax_normalize(
    df: pd.DataFrame,
    columns: Optional[List[str]] = None,
) -> Tuple[pd.DataFrame, Dict]:
    """绝对值归一化：x -> |x|，再做 Min-Max 到 [0,1]。"""
    work = df.copy()
    if columns is None:
        columns = work.select_dtypes(include=[np.number]).columns.tolist()

    info = {"columns": [], "skipped_constant": []}

    for col in columns:
        if col not in work.columns:
            continue
        s = pd.to_numeric(work[col], errors="coerce").abs()
        cmin, cmax = s.min(skipna=True), s.max(skipna=True)
        if pd.isna(cmin) or pd.isna(cmax) or cmax == cmin:
            work[col] = 0.0
            info["skipped_constant"].append(col)
            continue
        work[col] = (s - cmin) / (cmax - cmin)
        info["columns"].append(col)

    return work, info


# =========================
# sw_result 报告主流程
# =========================
def main() -> None:
    # 1. 读取 sw_result.csv
    input_path = Path(INPUT_FILE)
    if not input_path.exists():
        raise FileNotFoundError(f"未找到输入文件: {INPUT_FILE}")

    df = pd.read_csv(input_path)

    # 2. 基础检查
    required_columns = ["variable", "p_value"]
    missing_cols = [c for c in required_columns if c not in df.columns]
    if missing_cols:
        raise ValueError(f"sw_result.csv 缺少必要列: {missing_cols}")

    # 3. 数据处理与标注
    operations_log = []

    # 3.1 variable 列处理：去首尾空格（便于展示与匹配）
    old_variable = df["variable"].copy()
    df["variable"] = df["variable"].astype(str).str.strip()
    changed_variable_count = int((old_variable != df["variable"]).sum())
    operations_log.append(
        f"- `variable`：去除首尾空格，受影响行数 {changed_variable_count}。"
    )

    # 3.2 数值列统一转为数值类型（非法值转 NaN）
    numeric_cols = [
        "p_value", "median", "q25", "q75", "min", "max", "mean", "std"
    ]
    existing_numeric_cols = [c for c in numeric_cols if c in df.columns]

    for col in existing_numeric_cols:
        before_na = int(df[col].isna().sum())
        df[col] = pd.to_numeric(df[col], errors="coerce")
        after_na = int(df[col].isna().sum())
        newly_na = after_na - before_na
        operations_log.append(
            f"- `{col}`：转为数值类型（非法值设为 NaN），新增缺失 {newly_na}。"
        )

    # 3.3 p_value 合法性标注
    df["p_value_valid"] = np.where(
        df["p_value"].between(0, 1, inclusive="both") | df["p_value"].isna(),
        "合法/缺失",
        "异常（超出[0,1]）",
    )
    abnormal_p_count = int((df["p_value_valid"] == "异常（超出[0,1]）").sum())
    operations_log.append(
        f"- `p_value`：范围检查（应在[0,1]），异常行数 {abnormal_p_count}。"
    )

    # 3.4 正态性检验结论标注
    df["normality_alpha"] = ALPHA
    df["normality_result"] = df["p_value"].apply(classify_normality)

    normal_count = int((df["normality_result"].str.contains("符合正态分布", na=False)).sum())
    non_normal_count = int((df["normality_result"].str.contains("不符合正态分布", na=False)).sum())
    unknown_count = int((df["normality_result"].str.contains("无法判断", na=False)).sum())

    operations_log.append(
        "- 新增 `normality_alpha` 与 `normality_result`：基于 Shapiro-Wilk 的 p 值进行正态性判定。"
    )

    # 4. 保存标注结果
    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

    # 5. 生成数据处理报告
    report_lines = [
        "# 数据处理报告（sw_result.csv）",
        "",
        "## 一、处理对象",
        f"- 输入文件：`{INPUT_FILE}`",
        f"- 输出文件：`{OUTPUT_FILE}`",
        f"- 总行数：{len(df)}",
        f"- 总列数：{len(df.columns)}",
        "",
        "## 二、对数据列执行的操作",
        *operations_log,
        "",
        "## 三、正态性检验结论（Shapiro-Wilk）",
        f"- 判定阈值：α={ALPHA}",
        f"- 符合正态分布：{normal_count} 列",
        f"- 不符合正态分布：{non_normal_count} 列",
        f"- 无法判断：{unknown_count} 列",
        "",
        "## 四、各数据列是否符合正态性检验",
        "",
        "| 数据列(variable) | p_value | 正态性结论 |",
        "|---|---:|---|",
    ]

    for _, row in df.iterrows():
        p_text = "NaN" if pd.isna(row["p_value"]) else f"{row['p_value']:.6g}"
        report_lines.append(f"| {row['variable']} | {p_text} | {row['normality_result']} |")

    Path(REPORT_FILE).write_text("\n".join(report_lines), encoding="utf-8")

    print("处理完成：")
    print(f"- 标注结果文件：{OUTPUT_FILE}")
    print(f"- 数据处理报告：{REPORT_FILE}")


if __name__ == "__main__":
    main()
