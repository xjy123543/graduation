import pandas as pd
import numpy as np
from io import StringIO

# 读取数据（假设数据在变量data中）
data = """sanctioned_state	sanctioning_state	begin	end
Israel	United States	1956	1983
Chile	United States	1974	1983
India	United States	1974	2008
Turkey	United States	1975	1978
Chile	United States	1976	1990
Argentina	United States	1977	1989
El Salvador	United States	1977	1980
Ethiopia (excludes Eritrea)	United States	1977	1992
Guatemala	United States	1977	1986
Nicaragua	United States	1977	1979
Paraguay	United States	1977	1981
South Africa	UN	1977	1994
United States	Brazil	1977	1984
Uruguay	United States	1977	1981
Albania	China	1978	1983
Bolivia	United States	1978	1978
Afghanistan	United States	1979	1979
Bolivia	United States	1979	1982
Pakistan	United States	1979	1981
Bolivia	United States	1980	1982
Nicaragua	United States	1982	1990
Lebanon	United States	1984	1992
South Africa	Commonwealth	1985	1994
South Africa	EEC	1986	1994
Fiji	Australia	1987	1992
Fiji	New Zealand	1987	1992
Fiji	United States	1987	1992
Haiti	United States	1987	1990
Panama	United States	1987	1989
Somalia	United States	1988	1990
China	EEC	1989	1992
China	United States	1989	2023
Congo, Democratic Republic of the	United States	1990	1997
El Salvador	United States	1990	1993
Guatemala	United States	1990	2005
Iraq	EU	1990	2003
Iraq	UN	1990	2003
Kenya	United States	1990	1993
Kuwait	UN	1990	1991
Pakistan	United States	1990	2001
Sudan	United States	1990	2023
Transjordan	United States	1990	1993
Yemen, North	United States	1990	1991
Cambodia	Paris Agreement Signatories	1991	1998
Haiti	Organization of American States	1991	1994
Haiti	United States	1991	1994
Iraq	UN	1991	2003
Thailand	United States	1991	1992
Algeria	United States	1992	2002
Azerbaijan	United States	1992	2002
China	EU	1992	2023
Indonesia	United States	1992	1995
Libya	UN	1992	2003
Peru	United States	1992	1994
Togo	France	1992	1994
Togo	United States	1992	2001
Yugoslavia	UN	1992	1996
Angola	UN	1993	2002
Guatemala	United States	1993	1993
Haiti	UN	1993	1994
Nigeria	Canada	1993	1999
Nigeria	EU	1993	1999
Nigeria	United Kingdom	1993	1999
Nigeria	United States	1993	1999
Russia	Ukraine	1993	1996
Albania	Greece	1994	1994
Gambia, The	EU	1994	1998
Gambia, The	United Kingdom	1994	1995
Gambia, The	United States	1994	2002
Haiti	United States	1994	2023
Ecuador	United States	1995	1995
France	Australia	1995	1996
France	New Zealand	1995	1996
Peru	United States	1995	1995
Afghanistan	EU, Cyprus, Malta, Turkey, Croatia, Macedonia, Montenegro, Iceland, Albania, Serbia, Bosnia and Herzegovina, Liechtenstein, Norway, Ukraine, Moldova, Armenia, Georgia, Switzerland	1996	2001
Burundi	Belgium	1996	2005
Burundi	France	1996	2005
Niger	France	1996	1996
Niger	United States	1996	2000
Rwanda	UN	1996	2008
Cambodia	Australia	1997	1997
India	Australia	1998	2001
India	United States	1998	2001
Pakistan	Australia	1998	2001
Pakistan	United States	1998	2001
Yugoslavia	UN	1998	2001
Indonesia	EU	1999	2000
Indonesia	United States	1999	2010
Indonesia	United States	1999	2005
Yugoslavia	Switzerland	1999	2001
Afghanistan	UN	2000	2002
Cote d'Ivoire	France	2000	2002
Eritrea	UN	2000	2001
Ethiopia (excludes Eritrea)	UN	2000	2001
Fiji	Australia	2000	2001
Fiji	New Zealand	2000	2001
Fiji	United Kingdom	2000	2001
Fiji	United States	2000	2014
Myanmar	EU, Croatia, Macedonia, Montenegro, Iceland, Albania, Bosnia and Herzegovina, Liechtenstein, Norway, Moldova, Armenia	2000	2003
Myanmar	Switzerland	2000	2006
Afghanistan	EU, Cyprus, Malta, Turkey, Croatia, Macedonia, Montenegro, Iceland, Albania, Serbia, Bosnia and Herzegovina, Liechtenstein, Norway, Ukraine, Moldova, Armenia, Georgia, Switzerland	2001	2002
Costa Rica	United States	2001	2006
Liberia	EU	2001	2016
Liberia	UN	2001	2003
Sierra Leone	Liberia	2001	2003
Afghanistan	EU, Cyprus, Czech Republic, Estonia, Hungary, Latvia, Lithuania, Malta, Poland, Slovakia,  Slovenia, Bulgaria, Romania, Turkey, Iceland, Liechtenstein, Norway	2002	2023
Afghanistan	UN	2002	2023
Congo, Democratic Republic of the	EU	2002	2005
ICC Rome Statute Signatories	United States	2002	2008
Terrorist Organizations (Taliban and Al-Qaeda)	UN	2002	2011
Zimbabwe	Australia	2002	2023
Zimbabwe	EU, Turkey, Croatia, Macedonia, Montenegro, Iceland, Albania, Bosnia and Herzegovina, Liechtenstein, Norway, Ukraine, Moldova, Armenia, Georgia, Serbia	2002	2023
Zimbabwe	Switzerland	2002	2023
Zimbabwe	United Kingdom	2002	2023
Benin	United States	2003	2005
Colombia	United States	2003	2003
Congo, Democratic Republic of the	UN	2003	2022
Costa Rica	United States	2003	2016
Croatia	United States	2003	2008
Croatia	United States	2003	2006
Dominica	United States	2003	2004
Fiji	United States	2003	2003
Guinea	United States	2003	2004
Guinea-Bissau	United States	2003	2004
Lesotho	United States	2003	2006
Liberia	UN	2003	2015
Malawi	United States	2003	2003
Myanmar	EU, Croatia, Macedonia, Montenegro, Iceland, Albania, Bosnia and Herzegovina, Liechtenstein, Norway, Moldova, Armenia	2003	2010
Nigeria	United States	2003	2023
Uzbekistan	United States	2003	2012
Cote d'Ivoire	UN	2004	2016
Sudan	EU	2004	2005
Sudan	UN	2004	2023
Congo, Democratic Republic of the	EU	2005	2023
Cote d'Ivoire	Canada	2005	2017
Nepal	India	2005	2005
Nepal	United Kingdom	2005	2005
Nepal	United States	2005	2005
Sudan	EU, Turkey, Croatia, Macedonia, Montenegro, Iceland, Albania, Serbia, Liechtenstein, Norway, Armenia	2005	2023
Uzbekistan	EU	2005	2009
Fiji	Australia	2006	2014
Fiji	New Zealand	2006	2014
Fiji	United States	2006	2014
Korea, North	Australia	2006	2023
Korea, North	EU	2006	2023
Korea, North	UN	2006	2023
Lebanon	EU	2006	2023
Lebanon	UN	2006	2023
Myanmar	Switzerland	2006	2012
Thailand	United States	2006	2008
Uzbekistan	Switzerland	2006	2009
Afghanistan	New Zealand	2007	2023
Iran	Australia	2008	2016
Somalia	UN	2008	2023
Zimbabwe	Canada	2008	2023
Eritrea	Russia	2009	2018
Eritrea	UN	2009	2018
Guinea	EU, Turkey, Croatia, Macedonia, Montenegro, Albania, Bosnia and Herzegovina, Serbia, Liechtenstein, Norway, Ukraine, Moldova, Armenia, Georgia, Iceland	2009	2014
Honduras	United States	2009	2009
Somalia	EU, Turkey, Croatia, Macedonia, Montenegro, Iceland, Albania, Bosnia and Herzegovina, Serbia, Liechtenstein, Norway, Ukraine, Moldova, Armenia	2009	2023
Somalia	Switzerland	2009	2023
Eritrea	EU	2010	2018
Guinea	Switzerland	2010	2014
Iran	UN	2010	2020
Myanmar	EU, Croatia, Macedonia, Montenegro, Iceland, Albania, Bosnia and Herzegovina, Liechtenstein, Norway, Moldova, Armenia	2010	2013
Sudan	UN	2010	2023
Afghanistan	EU, Turkey, Croatia, Macedonia, Montenegro, Iceland, Albania, Bosnia and Herzegovina, Serbia, Liechtenstein, Norway, Ukraine, Moldova, Armenia, Georgia	2011	2023
Afghanistan	United States	2011	2023
Belarus	EU, Croatia, Macedonia, Montenegro, Bosnia and Herzegovina, Iceland, Albania, Serbia, Liechtenstein, Norway	2011	2016
Libya	Australia	2011	2023
Libya	Canada	2011	2023
Libya	UN	2011	2023
South Sudan	EU, Turkey, Croatia, Macedonia, Montenegro, Iceland, Albania, Serbia, Liechtenstein, Norway, Armenia	2011	2023
Syria	Australia	2011	2023
Syria	EU, Croatia, Macedonia, Montenegro, Iceland, Albania, Serbia, Liechtenstein, Norway, Moldova	2011	2013
Syria	Switzerland	2011	2012
Terrorist Organizations (Al-Qaeda)	UN	2011	2023
Terrorist Organizations (Taliban)	UN	2011	2023
Kenya	UN	2012	2014
Mali	Algeria	2012	2012
Mali	France	2012	2012
Mali	United States	2012	2013
Myanmar	Australia	2012	2023
Myanmar	Canada	2012	2023
Myanmar	Switzerland	2012	2023
Pakistan	United States	2012	2013
Rwanda	United States	2012	2013
Syria	Switzerland	2012	2023
Egypt, Arab Rep.	United States	2013	2015
Myanmar	EU, Croatia, Macedonia, Montenegro, Iceland, Serbia, Albania, Bosnia and Herzegovina, Liechtenstein, Norway, Moldova, Armenia	2013	2023
Central African Republic	EU	2014	2023
Russia	Australia	2014	2023
Russia	EU	2014	2023
Russia	Japan	2014	2023
Russia	Switzerland	2014	2023
Terrorist Organizations (ISIL and ANF)	UN	2014	2023
Ukraine	Japan	2014	2023
Liberia	UN	2015	2016
Yemen, North	EU	2015	2023
Yemen, North	UN	2015	2023
Iran	Australia	2016	2023
Iran	UN	2016	2023
Lebanon	Saudi Arabia	2016	2023
Liberia	Canada	2016	2017
Egypt, Arab Rep.	United States	2017	2018
Venezuela	EU, Macedonia, Montenegro, Albania, Bosnia and Herzegovina, Iceland, Liechtenstein,  Norway, Moldova, Georgia	2017	2023
Cambodia	United States	2018	2023
Pakistan	United States	2018	2019
Afghanistan	United Kingdom	2020	2023
Mali	United States	2020	2023
Afghanistan	United Kingdom	2021	2023
Belarus	New Zealand	2021	2023
Central African Republic	EU	2021	2023
Central African Republic	United Kingdom	2021	2023
China	United Kingdom	2021	2023
Congo, Democratic Republic of the	United Kingdom	2021	2023
Iran	United States	2021	2023
Lebanon	United Kingdom	2021	2023
Mali	France	2021	2021
Myanmar	United Kingdom	2021	2023
Russia	United Kingdom	2021	2023
Somalia	United Kingdom	2021	2023
South Sudan	United Kingdom	2021	2023
Sudan	United Kingdom	2021	2023
Venezuela	United Kingdom	2021	2023
Yemen, North	United Kingdom	2021	2023
Zimbabwe	United Kingdom	2021	2023
Egypt, Arab Rep.	United States	2022	2023
Russia	New Zealand	2022	2023
Chad	EU	2023	2023
Colombia	Israel	2023	2023
Rwanda	United States	2023	2023
Ukraine	Slovakia	2023	2023"""

# 将数据转换为DataFrame
df = pd.read_csv(StringIO(data), sep='\t')

# 确保数据类型正确
df['begin'] = df['begin'].astype(int)
df['end'] = df['end'].astype(int)

# 创建年份范围：1978-2023
years = list(range(1978, 2024))

# 初始化一个字典来存储每年的制裁数量
sanction_counts = {year: 0 for year in years}

# 遍历每一行制裁数据，统计每年的制裁数量
for idx, row in df.iterrows():
    start_year = row['begin']
    end_year = row['end']

    # 如果制裁在1978年之前结束，跳过
    if end_year < 1978:
        continue

    # 调整开始年份，确保不小于1978
    effective_start = max(start_year, 1978)

    # 调整结束年份，确保不大于2023
    effective_end = min(end_year, 2023)

    # 确保有效的年份范围
    if effective_start > effective_end:
        continue

    # 在有效的年份范围内增加计数
    for year in range(effective_start, effective_end + 1):
        if year in sanction_counts:
            sanction_counts[year] += 1

# 将结果转换为DataFrame
result_df = pd.DataFrame({
    'year': years,
    'military_sanctions_count': [sanction_counts[year] for year in years]
})

# 设置year为索引
result_df.set_index('year', inplace=True)

# 显示信息
print("军事制裁数据整理完成！")
print(f"数据集形状: {result_df.shape}")
print("\n每年的军事制裁数量:")
print(result_df)

# 计算统计信息
print("\n=== 统计摘要 ===")
print(f"总计制裁年份数: {len(result_df)} 年")
print(f"总制裁数量（累计）: {result_df['military_sanctions_count'].sum()}")
print(f"年平均制裁数量: {result_df['military_sanctions_count'].mean():.2f}")
print(f"年最大制裁数量: {result_df['military_sanctions_count'].max()}")
print(f"年最小制裁数量: {result_df['military_sanctions_count'].min()}")

# 显示制裁最多的年份
top_years = result_df.nlargest(5, 'military_sanctions_count')
print(f"\n制裁数量最多的5个年份:")
for year, count in top_years['military_sanctions_count'].items():
    print(f"  {year}: {count} 个制裁")

# 显示制裁最少的年份（非零）
non_zero_counts = result_df[result_df['military_sanctions_count'] > 0]
if len(non_zero_counts) > 0:
    bottom_years = non_zero_counts.nsmallest(5, 'military_sanctions_count')
    print(f"\n制裁数量最少的5个年份（非零）:")
    for year, count in bottom_years['military_sanctions_count'].items():
        print(f"  {year}: {count} 个制裁")

# 显示零制裁的年份
zero_years = result_df[result_df['military_sanctions_count'] == 0]
print(f"\n零制裁年份数: {len(zero_years)} 年")
if len(zero_years) > 0:
    print("零制裁年份:", ", ".join(map(str, zero_years.index.tolist())))

# 保存到Excel文件
output_file = 'military_sanctions_1978_2023_summary.xlsx'
result_df.to_excel(output_file)
print(f"\n数据已保存到: {output_file}")

# 可选：创建图表
try:
    import matplotlib.pyplot as plt

    plt.figure(figsize=(12, 6))
    plt.plot(result_df.index, result_df['military_sanctions_count'], marker='o', linewidth=2)
    plt.title('Military Sanctions by Year (1978-2023)', fontsize=14, fontweight='bold')
    plt.xlabel('Year', fontsize=12)
    plt.ylabel('Number of Sanctions', fontsize=12)
    plt.grid(True, alpha=0.3)
    plt.xticks(rotation=45)
    plt.tight_layout()

    # 标记最高点和最低点
    max_year = result_df['military_sanctions_count'].idxmax()
    max_count = result_df['military_sanctions_count'].max()
    plt.annotate(f'Max: {max_count}', xy=(max_year, max_count),
                 xytext=(max_year, max_count + 3),
                 arrowprops=dict(arrowstyle='->', color='red'),
                 fontsize=10, color='red')

    plt.savefig('military_sanctions_trend.png', dpi=300, bbox_inches='tight')
    plt.show()
    print("趋势图已保存为: military_sanctions_trend.png")

except ImportError:
    print("\n注意：如需生成趋势图，请安装matplotlib库：pip install matplotlib")
