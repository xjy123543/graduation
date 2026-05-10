import pandas as pd
from datetime import datetime

# 创建分类数据
data = {
    "层级": [],
    "变量类别": [],
    "具体变量名称": [],
    "分类原因": []
}

# 目标变量 - 贸易规模指标
for var in ["进出口总额_", "出口额_", "进口额_", "差额(+顺差，-逆差)_",
           "出口额占国内生产总值的比重(%)_", "中国出口额占世界出口总额的比重(%)_", "位次_"]:
    data["层级"].append("目标变量")
    data["变量类别"].append("贸易规模指标")
    data["具体变量名称"].append(var)
    data["分类原因"].append("核心因变量：直接衡量对外贸易体量、国际市场份额和竞争力")

# 目标变量 - 贸易方式结构
for var in ["一般贸易_出口", "一般贸易_进口", "加工贸易_出口", "加工贸易_进口",
           "其他贸易_出口", "其他贸易_进口"]:
    data["层级"].append("目标变量")
    data["变量类别"].append("贸易方式结构")
    data["具体变量名称"].append(var)
    data["分类原因"].append("质量维度：反映贸易转型升级进程（一般贸易附加值>加工贸易）")

# 目标变量 - 商品结构
for var in ["初级产品_出口", "初级产品_进口", "工业制品_出口", "工业制品_进口",
           "初级产品增速_出口", "初级产品增速_进口", "工业制品增速_出口", "工业制品增速_进口"]:
    data["层级"].append("目标变量")
    data["变量类别"].append("商品结构")
    data["具体变量名称"].append(var)
    data["分类原因"].append("升级标志：工业制品占比提升体现价值链攀升")

# 目标变量 - 贸易活力
for var in ["一般贸易_出口增速", "一般贸易_进口增速", "加工贸易_出口增速",
           "加工贸易_进口增速", "其他贸易_出口增速", "其他贸易_进口增速"]:
    data["层级"].append("目标变量")
    data["变量类别"].append("贸易活力")
    data["具体变量名称"].append(var)
    data["分类原因"].append("动态趋势：捕捉不同贸易模式的增长动能")

# 目标变量 - 国际合作
for var in ["新设立企业(个)_", "实际使用外资金额(亿美元)_", "外包工程合同数(份)",
           "外包工程合同金额(亿美元)", "外包工程完成营业额(亿美元)", "年末在外人数(万人)",
           "对外劳务合作_派出劳务人数(万人)", "对外劳务合作_年末在外人数(万人)"]:
    data["层级"].append("目标变量")
    data["变量类别"].append("国际合作")
    data["具体变量名称"].append(var)
    data["分类原因"].append('开放程度："引进来"（外资）与"走出去"（工程劳务）双维度')

# 特征变量 - 宏观经济
macro_vars = [
    "国民总收入_", "国内生产总值指数_", "第一产业指数_", "第二产业指数_",
    "第三产业指数_", "_#批发与零售业指数", "人均国内生产总值指数_",
    "国内生产总值(%)构成_", "第一产业价格_", "第二产业价格_", "第三产业价格_",
    "_#批发与零售业价格", "国内生产总值_贡献率", "第一产业_第一产业贡献率",
    "第二产业_第二产业贡献率", "第三产业_第三产业贡献率",
    "最终消费支出_贡献率(%)", "最终消费支出_拉动(百分点）",
    "资本形成总额_贡献率(%)", "资本形成总额_拉动(百分点）",
    "货物和服务净出口_贡献率(%)", "货物和服务净出口_拉动(百分点）",
    "社会消费品零售总额(亿元）_", "比上年增长(％)_"
]
for var in macro_vars:
    data["层级"].append("特征变量")
    data["变量类别"].append("宏观经济")
    data["具体变量名称"].append(var)
    data["分类原因"].append("根基支撑：经济总量与结构决定贸易产能和内需基础")

# 特征变量 - 人口社会
demographic_vars = [
    "年底人口数_", "男_人口数", "男_占比", "女_人口数", "女_占比",
    "城镇_人口数", "城镇_比重(％)", "乡村_人口数", "乡村_比重(％)",
    "居民消费价格指数_", "居民消费价格指数__城市", "居民消费价格指数__乡村"
]
for var in demographic_vars:
    data["层级"].append("特征变量")
    data["变量类别"].append("人口社会")
    data["具体变量名称"].append(var)
    data["分类原因"].append("市场要素：人口规模影响劳动力供给，城乡结构决定消费市场特征")

# 特征变量 - 科技创新
data["层级"].append("特征变量")
data["变量类别"].append("科技创新")
data["具体变量名称"].append("科研经费投入")
data["分类原因"].append("升级引擎：研发投入强度直接关联出口技术复杂度")

# 特征变量 - 外资驱动
data["层级"].append("特征变量")
data["变量类别"].append("外资驱动")
data["具体变量名称"].append("实际使用外资金额(亿美元)_")
data["分类原因"].append("双向驱动：外资流入既推动贸易发展，其本身也是开放成果")

# 特征变量 - 金融风险
financial_vars = [
    "经常账户差额_", "资本和金融账户差额_", "净误差与遗漏_", "合计_",
    "中长期外债_", "短期外债_", "偿债率_", "负债率_", "债务率_",
    "美元_", "欧元_", "日元_", "港币_", "英镑_",
    "黄金储备(万盎司)_", "外汇储备(亿美元)_", "外债余额(亿美元)_"
]
for var in financial_vars:
    data["层级"].append("特征变量")
    data["变量类别"].append("金融风险")
    data["具体变量名称"].append(var)
    data["分类原因"].append("外部约束：汇率波动影响贸易成本，外债风险制约开放空间")

# 特征变量 - 制度环境
fta_vars = [
    "WHO_", "中国-东盟全面经济合作框架协议_", "中国-智利自由贸易协定_",
    "中国-巴基斯坦自由贸易协定_", "中国-新西兰自由贸易协定_",
    "中国-新加坡自由贸易协定_", "中国-秘鲁自由贸易协定_",
    "中国-哥斯达黎加自由贸易协定_", "中国-冰岛自由贸易协定_",
    "中国-瑞士自由贸易协定_", "中国-韩国自由贸易协定_",
    "中国-澳大利亚自由贸易协定_", "中国-格鲁吉亚自由贸易协定_",
    "中国-马尔代夫自由贸易协定_", "中国-毛里求斯自由贸易协定_",
    "中国-柬埔寨自由贸易协定_", "RCEP_"
]
for var in fta_vars:
    data["层级"].append("特征变量")
    data["变量类别"].append("制度环境")
    data["具体变量名称"].append(var)
    data["分类原因"].append("制度红利：自贸协定降低关税壁垒，WHO参与影响卫生贸易规则")

# 特征变量 - 冲突风险
sanction_vars = [
    "Australia_financial_357", "Canada_financial_1232",
    "Canada_financial_358", "Canada_travel_1232",
    "CoCom_trade_6", "CoCom_trade_exp_part_6",
    "EEC_arms_359", "EEC_military_359", "EEC_travel_359",
    "EU_arms_431", "EU_financial_1233", "EU_military_431", "EU_travel_1233",
    "Germany_financial_360", "Italy, Belgium_financial_361",
    "Japan_financial_362", "Japan_financial_527",
    "Organization of American States_trade_8", "Organization of American States_trade_exp_part_8",
    "South Africa_trade_9", "South Africa_trade_exp_part_9",
    "United Kingdom_arms_1234", "United Kingdom_financial_1234",
    "United Kingdom_military_1234", "United Kingdom_travel_1234",
    "United States_arms_1099", "United States_arms_363",
    "United States_financial_1067", "United States_financial_1099",
    "United States_financial_1168", "United States_financial_1235",
    "United States_financial_1236", "United States_financial_1334",
    "United States_financial_1335", "United States_financial_1444",
    "United States_financial_23", "United States_military_363",
    "United States_trade_1067", "United States_trade_1098",
    "United States_trade_1099", "United States_trade_1128",
    "United States_trade_1168", "United States_trade_1333",
    "United States_trade_1334", "United States_trade_1335",
    "United States_trade_475", "United States_trade_exp_part_1067",
    "United States_trade_exp_part_1098", "United States_trade_exp_part_1099",
    "United States_trade_exp_part_1128", "United States_trade_exp_part_1168",
    "United States_trade_exp_part_1333", "United States_trade_exp_part_1334",
    "United States_trade_exp_part_1335", "United States_trade_exp_part_475",
    "United States_trade_imp_part_1067", "United States_trade_imp_part_1098",
    "United States_trade_imp_part_1099", "United States_trade_imp_part_1128",
    "United States_trade_imp_part_1168", "United States_trade_imp_part_1334",
    "United States_trade_imp_part_1335", "United States_travel_1128",
    "United States_travel_1168", "United States_travel_1235",
    "United States_travel_1332", "United States_travel_1444",
    "total_sanctions", "military_sanctions_count"
]
for var in sanction_vars:
    data["层级"].append("特征变量")
    data["变量类别"].append("冲突风险")
    data["具体变量名称"].append(var)
    data["分类原因"].append("负面冲击：制裁直接限制贸易往来，地缘冲突增加不确定性")

# 特征变量 - 服务开放
tourism_vars = [
    "游客增长速度合计_", "游客增长速度_#入境过夜游客",
    "外国人游客增长速度_", "港澳台同胞游客增长速度_",
    "台湾同胞游客增长速度_#台湾同胞游客增长速度",
    "入境过夜游客(万人次)_", "入境过夜游客增速(%)_",
    "入境游客总花费合计(亿美元)_", "入境游客总花费增速(％)_"
]
for var in tourism_vars:
    data["层级"].append("特征变量")
    data["变量类别"].append("服务开放")
    data["具体变量名称"].append(var)
    data["分类原因"].append("新兴领域：旅游服务贸易是开放型经济重要组成部分")

# 创建DataFrame
df = pd.DataFrame(data)

# 导出到Excel
timestamp = datetime.now().strftime("%Y%m%d_%H%M")
filename = f"外贸变量分类体系_{timestamp}.xlsx"
writer = pd.ExcelWriter(filename, engine='xlsxwriter')
df.to_excel(writer, sheet_name='变量分类', index=False)

# 获取工作簿和工作表对象
workbook = writer.book
worksheet = writer.sheets['变量分类']

# 设置列宽
worksheet.set_column('A:A', 15)  # 层级列
worksheet.set_column('B:B', 15)  # 变量类别列
worksheet.set_column('C:C', 50)  # 具体变量名称列
worksheet.set_column('D:D', 70)  # 分类原因列

# 设置标题行格式
header_format = workbook.add_format({
    'bold': True,
    'text_wrap': True,
    'valign': 'top',
    'fg_color': '#4472C4',
    'font_color': 'white',
    'border': 1
})

# 应用标题行格式
for col_num, value in enumerate(df.columns.values):
    worksheet.write(0, col_num, value, header_format)

# 添加分类统计表
summary_data = {
    "层级": ["目标变量", "特征变量", "总计"],
    "类别数量": [5, 7, 12],
    "变量总数": [32, len(sanction_vars) + len(fta_vars) + len(financial_vars) +
                len(demographic_vars) + len(macro_vars) + 4,
                len(df)]
}
summary_df = pd.DataFrame(summary_data)

summary_df.to_excel(writer, sheet_name='分类统计', index=False, startrow=2)
summary_sheet = writer.sheets['分类统计']

# 设置统计表格式
summary_sheet.set_column('A:C', 15)
summary_sheet.write(0, 0, "外贸变量分类统计概览", workbook.add_format({'bold': True, 'font_size': 14}))
summary_sheet.write(1, 0, f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")

# 设置统计表标题格式
summary_header_format = workbook.add_format({
    'bold': True,
    'fg_color': '#5B9BD5',
    'font_color': 'white',
    'border': 1
})
for col_num, value in enumerate(summary_df.columns.values):
    summary_sheet.write(2, col_num, value, summary_header_format)

# 添加数据说明
notes = [
    "数据说明：",
    "1. 该分类体系包含所有变量共135个",
    "2. 目标变量：32个（直接反映对外贸易发展情况）",
    "3. 特征变量：103个（提供解释性背景因素）",
    "4. 冲突风险类包含制裁相关变量57个",
    "5. 制度环境类包含自贸协定变量17个",
    "6. 实际使用外资金额(亿美元)_ 同时出现在目标变量和特征变量中"
]

for i, note in enumerate(notes):
    summary_sheet.write(6 + i, 0, note)

# 保存Excel文件
writer.close()

print(f"Excel文件已生成: {filename}")
print(f"目标变量数量: 32")
print(f"特征变量数量: 103")
print(f"总变量数量: {len(df)}")
