import pandas as pd
import numpy as np
from io import StringIO

# 读取数据
data = """case_id	sanctioned_state	sanctioning_state	begin	end	trade	descr_trade	arms	military	financial	travel	other	target_mult	sender_mult	objective	success
6	China	CoCom	1950	1985	1	exp_part	0	0	0	0	0	0	1	destab_regime	nego_settlement
7	China	New Zealand	1950	1956	1	exp_part	0	0	0	0	0	0	0	destab_regime	failed
8	China	Organization of American States	1950	1985	1	exp_part	0	0	0	0	0	0	1	destab_regime	failed
9	China	South Africa	1950	1985	1	exp_part	0	0	0	0	0	0	0	destab_regime	failed
10	China	United Kingdom	1950	1956	1	exp_part	0	0	0	0	0	0	0	destab_regime	failed
11	China	United States	1950	1972	1	exp_compl,imp_compl	0	0	0	1	0	0	0	destab_regime	nego_settlement
21	China	Hong Kong	1951	1954	1	exp_part	0	0	0	0	0	0	0	destab_regime	failed
22	China	UN	1951	1953	0		1	0	0	0	0	0	1	end_war,destab_regime	success_total,failed
23	China	United States	1951	1979	0		0	0	1	0	0	0	0	destab_regime	success_part
28	China	ChinCom	1952	1958	1	exp_part	0	0	0	0	0	0	1	destab_regime	failed
29	China	Japan	1952	1954	1	exp_part	0	0	0	0	0	0	0	destab_regime	failed
56	China	Soviet Union	1960	1970	1	exp_part,imp_part	0	1	1	0	0	0	0	destab_regime,territorial_conflict	success_part,nego_settlement
357	China	Australia	1989	1989	0		0	0	1	0	0	0	0	human_rights	failed
358	China	Canada	1989	1989	0		0	0	1	0	0	0	0	human_rights	failed
359	China	EEC	1989	1992	0		1	1	0	1	0	0	1	human_rights	failed
360	China	Germany	1989	1989	0		0	0	1	0	0	0	0	human_rights	failed
361	China	Italy, Belgium	1989	1989	0		0	0	1	0	0	0	1	destab_regime	failed
362	China	Japan	1989	1990	0		0	0	1	0	0	0	0	democracy	success_part
363	China	United States	1989	2023	0		1	1	0	0	0	0	0	human_rights	ongoing
431	China	EU	1992	2023	0		1	1	0	0	0	0	1	human_rights	ongoing
475	China	United States	1993	1994	1	exp_part	0	0	0	0	0	0	0	policy_change	success_total
527	China	Japan	1995	1997	0		0	0	1	0	0	0	0	policy_change	success_total
1067	China	United States	2017	2023	1	exp_part,imp_part	0	0	1	0	0	0	0	policy_change	ongoing
1098	China	United States	2018	2018	1	exp_part,imp_part	0	0	0	0	0	0	0	policy_change	success_total
1099	China	United States	2018	2023	1	exp_part,imp_part	1	0	1	0	0	0	0	policy_change	ongoing
1128	China	United States	2019	2023	1	exp_part,imp_part	0	0	0	1	0	0	0	human_rights	ongoing
1168	China	United States	2020	2023	1	exp_part,imp_part	0	0	1	1	0	0	0	human_rights,other	ongoing,ongoing
1232	China	Canada	2021	2023	0		0	0	1	1	0	0	0	human_rights	ongoing
1233	China	EU	2021	2023	0		0	0	1	1	0	0	1	policy_change,human_rights	ongoing,ongoing
1234	China	United Kingdom	2021	2023	0		1	1	1	1	0	0	0	human_rights	ongoing
1235	China	United States	2021	2023	0		0	0	1	1	0	0	0	human_rights	ongoing
1236	China	United States	2021	2023	0		0	0	1	0	0	0	0	democracy	ongoing
1332	China	United States	2022	2023	0		0	0	0	1	0	0	0	policy_change	ongoing
1333	China	United States	2022	2023	1	exp_part	0	0	0	0	0	0	0	policy_change	ongoing
1334	China	United States	2022	2023	1	exp_part,imp_part	0	0	1	0	0	0	0	human_rights,other	ongoing,ongoing
1335	China	United States	2022	2023	1	exp_part,imp_part	0	0	1	0	0	0	0	human_rights	ongoing
1444	China	United States	2023	2023	0		0	0	1	1	0	0	0	human_rights	ongoing"""

# 将数据转换为DataFrame
df = pd.read_csv(StringIO(data), sep='\t')

# 确保数据类型正确
df['begin'] = df['begin'].astype(int)
df['end'] = df['end'].astype(int)

# 创建年份范围：1978-2023
years = list(range(1978, 2024))

# 创建空的DataFrame，用0初始化
result_df = pd.DataFrame(0, index=years, columns=[])

# 制裁类型列表
sanction_types = ['trade', 'arms', 'military', 'financial', 'travel', 'other']

# 遍历每一行制裁数据
for idx, row in df.iterrows():
    case_id = row['case_id']
    sanctioning_state = row['sanctioning_state']
    start_year = row['begin']
    end_year = row['end']

    # 检查制裁是否在1978-2023年区间内有效
    if end_year < 1978:
        continue  # 制裁在1978年之前结束，跳过

    # 调整开始年份，确保不小于1978
    effective_start = max(start_year, 1978)

    # 调整结束年份，确保不大于2023
    effective_end = min(end_year, 2023)

    # 确保有效的年份范围
    if effective_start > effective_end:
        continue

    # 为每个制裁类型创建列
    for sanction_type in sanction_types:
        if row[sanction_type] == 1:  # 如果该制裁类型存在
            # 创建列名：制裁方_制裁类型_案例ID
            col_name = f"{sanctioning_state}_{sanction_type}_{case_id}"

            # 添加列（如果不存在）
            if col_name not in result_df.columns:
                result_df[col_name] = 0

            # 在该制裁有效年份内标记为1
            for year in range(effective_start, effective_end + 1):
                if year in result_df.index:
                    result_df.at[year, col_name] = 1

    # 处理trade的特殊情况：descr_trade
    if row['trade'] == 1 and pd.notna(row['descr_trade']) and row['descr_trade'] != "":
        trade_types = str(row['descr_trade']).split(',')
        for trade_type in trade_types:
            col_name = f"{sanctioning_state}_trade_{trade_type}_{case_id}"
            if col_name not in result_df.columns:
                result_df[col_name] = 0
            for year in range(effective_start, effective_end + 1):
                if year in result_df.index:
                    result_df.at[year, col_name] = 1

# 将索引列名设置为'year'
result_df.index.name = 'year'

# 按字母顺序排序列
result_df = result_df.reindex(sorted(result_df.columns), axis=1)

# 显示信息
print("数据整理完成！")
print(f"数据集形状: {result_df.shape}")
print(f"总共有 {len(result_df.columns)} 个制裁案例列")
print(f"时间范围: {years[0]} 到 {years[-1]}")

# 显示制裁方信息
sanctioning_parties = set([col.split('_')[0] for col in result_df.columns])
print(f"\n涉及 {len(sanctioning_parties)} 个不同的制裁方:")
print(", ".join(sorted(sanctioning_parties)))

# 显示制裁类型分布
sanction_type_counts = {}
for col in result_df.columns:
    parts = col.split('_')
    if len(parts) >= 2:
        sanction_type = parts[1]
        if sanction_type not in sanction_type_counts:
            sanction_type_counts[sanction_type] = 0
        sanction_type_counts[sanction_type] += 1

print(f"\n制裁类型分布:")
for sanction_type, count in sorted(sanction_type_counts.items()):
    print(f"  {sanction_type}: {count} 个案例")

# 显示示例数据
print(f"\n前5年数据预览（显示前10列）:")
print(result_df.iloc[:5, :10])

print(f"\n后5年数据预览（显示前10列）:")
print(result_df.iloc[-5:, :10])

# 计算每年的制裁总数
result_df['total_sanctions'] = result_df.sum(axis=1)
print(f"\n每年的制裁总数:")
print(result_df['total_sanctions'].describe())

# 显示制裁最多的年份
top_years = result_df['total_sanctions'].nlargest(5)
print(f"\n制裁最多的5个年份:")
for year, count in top_years.items():
    print(f"  {year}: {count} 个制裁案例生效")

# 保存到Excel文件
output_file = 'sanctions_binary_1978_2023.xlsx'
result_df.to_excel(output_file)
print(f"\n数据已保存到: {output_file}")

# 可选：创建统计摘要
summary_df = pd.DataFrame({
    'Year': result_df.index,
    'Total_Sanctions': result_df['total_sanctions']
})

# 计算每个制裁方的制裁年份数
party_year_counts = {}
for party in sanctioning_parties:
    party_cols = [col for col in result_df.columns if col.startswith(party + '_')]
    if party_cols:
        party_year_counts[party] = result_df[party_cols].sum(axis=1).sum()

print(f"\n各制裁方的制裁案例年份总数（按案例年份累计）:")
sorted_parties = sorted(party_year_counts.items(), key=lambda x: x[1], reverse=True)
for party, count in sorted_parties[:10]:  # 显示前10个
    print(f"  {party}: {count} 案例年份")

# 保存统计摘要
summary_file = 'sanctions_summary_1978_2023.xlsx'
with pd.ExcelWriter(summary_file) as writer:
    result_df.to_excel(writer, sheet_name='Binary_Data')
    summary_df.to_excel(writer, sheet_name='Yearly_Summary', index=False)

print(f"\n详细信息已保存到: {summary_file}")
