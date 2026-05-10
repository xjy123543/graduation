# P1 相关性与特征筛选知识库

## 1. 主要结果文件类别
P1 阶段及相关筛选结果主要包含：
- Spearman 相关矩阵
- Mantel 相关矩阵
- 特征-目标 Top 排序表
- 预处理后的数据集
- 相关分析报告

## 2. 典型文件索引
建议优先读取：
- `selection_phase2/spearman_corr_all_variables.csv`
- `selection_phase2/spearman_corr_targets.csv`
- `selection_phase2/spearman_corr_features.csv`
- `selection_phase2/mantel_r_feature_target.csv`
- `selection_phase2/mantel_p_feature_target.csv`
- `selection_phase2/feature_target_score_details.csv`
- `selection_phase2/target_top_features_top10.csv`
- `selection_phase2/target_top_features_top10_wide.csv`
- `selection_phase2/data_process_report.md`
- `selection_phase2/data_result_report.md`

## 3. 相关分析方法索引
### 3.1 Spearman
- 用于描述变量之间的单调关系
- 适合非正态、偏态、小样本宏观时序数据

### 3.2 Mantel
- 用于比较两个变量的距离结构一致性
- 通过置换检验获得显著性 p 值

### 3.3 综合评分
- `mantel_strength = |mantel_r| * weight(p)`
- `rank_score = 0.5 * mantel_strength + 0.5 * |spearman_corr|`
- 按 rank_score 对特征变量进行排序

## 4. 经验性结论索引
- 社会消费品零售总额、城乡人口结构、外汇储备、外债规模、入境旅游等变量在多目标上重复出现
- 规模型目标的相关结构更稳定
- 增速型目标更容易受到短期冲击影响
- 部分制度变量和制裁变量在特定贸易子系统中重要性较高

## 5. 常见问答检索模板
### 5.1 当用户问“哪些变量最重要”
优先从 top_features 结果中检索对应目标的前十名变量。

### 5.2 当用户问“为什么这个目标和这些特征相关”
结合 Spearman + Mantel + 论文机制解释给出答案。

### 5.3 当用户问“是否有多重共线性”
查看特征相关热图中高相关块，并提示回归中应考虑变量筛选或分组建模。
