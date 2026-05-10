# 项目数据与结果索引

## 1. 目录说明
- `p1/`：相关性分析、特征筛选、预处理与图像结果
- `p2/`：格兰杰因果分析、平稳化数据与路径结果
- `p3/exp_outputs/`：中介效应分析结果、报告与图像
- `selection_phase2/`：第二阶段数据处理、筛选与图表结果
- `data_ana_corr_results/`：全局相关分析结果

## 2. 推荐优先索引的关键文件
### 2.1 相关分析
- `data_ana_corr_results/analysis_report.md`
- `data_ana_corr_results/spearman_corr_all_variables.csv`
- `data_ana_corr_results/mantel_r_feature_target.csv`
- `data_ana_corr_results/mantel_p_feature_target.csv`
- `selection_phase2/data_result_report.md`

### 2.2 格兰杰因果
- `p2/p2_run_report.txt`
- `p2/granger_best_per_direction.csv`
- `p2/granger_full_results_lag1_3.csv`
- `p2/granger_full_results_lag1_5.csv`
- `p2/processed_stationary_dataset.csv`
- `p2/stationarity_before.csv`
- `p2/stationarity_after.csv`

### 2.3 中介效应
- `p3/exp_outputs/all_mediation_analysis_report.md`
- `p3/exp_outputs/all_mediation_results.csv`
- `p3/exp_outputs/all_mediation_results.json`
- `p3/exp_outputs/granger_candidates.csv`

## 3. Agent 检索建议
当用户给出某个变量名称时：
1. 先判断它属于哪一类目标/特征
2. 再在对应结果文件中查找相关分析、因果分析或中介分析
3. 如果是趋势预测，则优先使用历史年数据和同类变量的传导路径
4. 如果是报告生成，则优先汇总多个结果文件的结论

## 4. 结果组织建议
建议后续继续补充：
- 文件清单 JSON
- 自动目录扫描脚本
- 文件摘要缓存
- 变量别名映射表
