# 数据处理与相关性分析报告

## 1. 数据处理概况
- 输入文件：`c:\Users\Administrator\Desktop\bishe_code\data_proj_raw2.xlsx`
- 行数：45 -> 45
- 列数：189 -> 188
- 缺失值填补阈值：20%
- Mantel置换次数：299
- 删除全空列数：0
- 删除重复行数：0

## 2. 缺失值处理明细（<20% 时间序列回归填补）
| 列名 | 缺失率 | 方法 | 填补前 | 填补后 | 填补数 |
|---|---:|---|---:|---:|---:|
| 国民总收入_ | 0.00% | no_missing | 0 | 0 | 0 |
| 国内生产总值指数_ | 0.00% | no_missing | 0 | 0 | 0 |
| 第一产业指数_ | 0.00% | no_missing | 0 | 0 | 0 |
| 第二产业指数_ | 0.00% | no_missing | 0 | 0 | 0 |
| 第三产业指数_ | 0.00% | no_missing | 0 | 0 | 0 |
| _#批发与零售业指数 | 0.00% | no_missing | 0 | 0 | 0 |
| 人均国内生产总值指数_ | 0.00% | no_missing | 0 | 0 | 0 |
| 国内生产总值(%)构成_ | 0.00% | no_missing | 0 | 0 | 0 |
| 第一产业价格_ | 0.00% | no_missing | 0 | 0 | 0 |
| 第二产业价格_ | 0.00% | no_missing | 0 | 0 | 0 |
| 第三产业价格_ | 0.00% | no_missing | 0 | 0 | 0 |
| _#批发与零售业价格 | 0.00% | no_missing | 0 | 0 | 0 |
| 国内生产总值_贡献率 | 24.44% | skip(缺失率>=20%) | 11 | 11 | 0 |
| 第一产业_第一产业贡献率 | 24.44% | skip(缺失率>=20%) | 11 | 11 | 0 |
| 第二产业_第二产业贡献率 | 24.44% | skip(缺失率>=20%) | 11 | 11 | 0 |
| 第三产业_第三产业贡献率 | 24.44% | skip(缺失率>=20%) | 11 | 11 | 0 |
| 最终消费支出_贡献率(%) | 0.00% | no_missing | 0 | 0 | 0 |
| 最终消费支出_拉动(百分点） | 0.00% | no_missing | 0 | 0 | 0 |
| 资本形成总额_贡献率(%) | 0.00% | no_missing | 0 | 0 | 0 |
| 资本形成总额_拉动(百分点） | 0.00% | no_missing | 0 | 0 | 0 |
| 货物和服务净出口_贡献率(%) | 0.00% | no_missing | 0 | 0 | 0 |
| 货物和服务净出口_拉动(百分点） | 0.00% | no_missing | 0 | 0 | 0 |
| 年底人口数_ | 0.00% | no_missing | 0 | 0 | 0 |
| 男_人口数 | 0.00% | no_missing | 0 | 0 | 0 |
| 男_占比 | 0.00% | no_missing | 0 | 0 | 0 |
| 女_人口数 | 0.00% | no_missing | 0 | 0 | 0 |
| 女_占比 | 0.00% | no_missing | 0 | 0 | 0 |
| 城镇_人口数 | 0.00% | no_missing | 0 | 0 | 0 |
| 城镇_比重(％) | 0.00% | no_missing | 0 | 0 | 0 |
| 乡村_人口数 | 0.00% | no_missing | 0 | 0 | 0 |
| 乡村_比重(％) | 0.00% | no_missing | 0 | 0 | 0 |
| 居民消费价格指数_ | 0.00% | no_missing | 0 | 0 | 0 |
| 居民消费价格指数__城市 | 0.00% | no_missing | 0 | 0 | 0 |
| 居民消费价格指数__乡村 | 13.33% | time_regression | 6 | 0 | 6 |
| 社会消费品零售总额(亿元）_ | 0.00% | no_missing | 0 | 0 | 0 |
| 比上年增长(％)_ | 0.00% | no_missing | 0 | 0 | 0 |
| 经常账户差额_ | 6.67% | time_regression | 3 | 0 | 3 |
| 资本和金融账户差额_ | 6.67% | time_regression | 3 | 0 | 3 |
| 净误差与遗漏_ | 6.67% | time_regression | 3 | 0 | 3 |
| 合计_ | 13.33% | time_regression | 6 | 0 | 6 |
| 中长期外债_ | 13.33% | time_regression | 6 | 0 | 6 |
| 短期外债_ | 13.33% | time_regression | 6 | 0 | 6 |
| 偿债率_ | 13.33% | time_regression | 6 | 0 | 6 |
| 负债率_ | 13.33% | time_regression | 6 | 0 | 6 |
| 债务率_ | 13.33% | time_regression | 6 | 0 | 6 |
| 美元_ | 4.44% | time_regression | 2 | 0 | 2 |
| 欧元_ | 51.11% | skip(缺失率>=20%) | 23 | 23 | 0 |
| 日元_ | 4.44% | time_regression | 2 | 0 | 2 |
| 港币_ | 4.44% | time_regression | 2 | 0 | 2 |
| 英镑_ | 62.22% | skip(缺失率>=20%) | 28 | 28 | 0 |
| 黄金储备(万盎司)_ | 2.22% | time_regression | 1 | 0 | 1 |
| 外汇储备(亿美元)_ | 2.22% | time_regression | 1 | 0 | 1 |
| 外债余额(亿美元)_ | 13.33% | time_regression | 6 | 0 | 6 |
| 游客增长速度合计_ | 8.89% | time_regression | 4 | 0 | 4 |
| 游客增长速度_#入境过夜游客 | 8.89% | time_regression | 4 | 0 | 4 |
| 外国人游客增长速度_ | 8.89% | time_regression | 4 | 0 | 4 |
| 港澳台同胞游客增长速度_ | 8.89% | time_regression | 4 | 0 | 4 |
| 台湾同胞游客增长速度_#台湾同胞游客增长速度 | 31.11% | skip(缺失率>=20%) | 14 | 14 | 0 |
| 入境过夜游客(万人次)_ | 6.67% | time_regression | 3 | 0 | 3 |
| 入境过夜游客增速(%)_ | 11.11% | time_regression | 5 | 0 | 5 |
| 入境游客总花费合计(亿美元)_ | 6.67% | time_regression | 3 | 0 | 3 |
| 入境游客总花费增速(％)_ | 11.11% | time_regression | 5 | 0 | 5 |
| WHO_ | 0.00% | no_missing | 0 | 0 | 0 |
| 中国-东盟全面经济合作框架协议_ | 0.00% | no_missing | 0 | 0 | 0 |
| 中国-智利自由贸易协定_ | 0.00% | no_missing | 0 | 0 | 0 |
| 中国-巴基斯坦自由贸易协定_ | 0.00% | no_missing | 0 | 0 | 0 |
| 中国-新西兰自由贸易协定_ | 0.00% | no_missing | 0 | 0 | 0 |
| 中国-新加坡自由贸易协定_ | 0.00% | no_missing | 0 | 0 | 0 |
| 中国-秘鲁自由贸易协定_ | 0.00% | no_missing | 0 | 0 | 0 |
| 中国-哥斯达黎加自由贸易协定_ | 0.00% | no_missing | 0 | 0 | 0 |
| 中国-冰岛自由贸易协定_ | 0.00% | no_missing | 0 | 0 | 0 |
| 中国-瑞士自由贸易协定_ | 0.00% | no_missing | 0 | 0 | 0 |
| 中国-韩国自由贸易协定_ | 0.00% | no_missing | 0 | 0 | 0 |
| 中国-澳大利亚自由贸易协定_ | 0.00% | no_missing | 0 | 0 | 0 |
| 中国-格鲁吉亚自由贸易协定_ | 0.00% | no_missing | 0 | 0 | 0 |
| 中国-马尔代夫自由贸易协定_ | 0.00% | no_missing | 0 | 0 | 0 |
| 中国-毛里求斯自由贸易协定_ | 0.00% | no_missing | 0 | 0 | 0 |
| 中国-柬埔寨自由贸易协定_ | 0.00% | no_missing | 0 | 0 | 0 |
| RCEP_ | 0.00% | no_missing | 0 | 0 | 0 |
| 进出口总额_ | 0.00% | no_missing | 0 | 0 | 0 |
| 出口额_ | 0.00% | no_missing | 0 | 0 | 0 |
| 进口额_ | 0.00% | no_missing | 0 | 0 | 0 |
| 差额(+顺差，-逆差)_ | 0.00% | no_missing | 0 | 0 | 0 |
| 国内生产总值_ | 2.22% | time_regression | 1 | 0 | 1 |
| 出口额_.1 | 2.22% | time_regression | 1 | 0 | 1 |
| 出口额占国内生产总值的比重(％)_ | 2.22% | time_regression | 1 | 0 | 1 |
| 世界出口总额_ | 2.22% | time_regression | 1 | 0 | 1 |
| 中国出口额_ | 2.22% | time_regression | 1 | 0 | 1 |
| 中国出口额占世界出口总额的比重(％)_ | 2.22% | time_regression | 1 | 0 | 1 |
| 位次_ | 2.22% | time_regression | 1 | 0 | 1 |
| 一般贸易_出口 | 4.44% | time_regression | 2 | 0 | 2 |
| 一般贸易_进口 | 4.44% | time_regression | 2 | 0 | 2 |
| 加工贸易_出口 | 4.44% | time_regression | 2 | 0 | 2 |
| 加工贸易_进口 | 4.44% | time_regression | 2 | 0 | 2 |
| 其他贸易_出口 | 4.44% | time_regression | 2 | 0 | 2 |
| 其他贸易_进口 | 4.44% | time_regression | 2 | 0 | 2 |
| 一般贸易_出口增速 | 6.67% | time_regression | 3 | 0 | 3 |
| 一般贸易_进口增速 | 6.67% | time_regression | 3 | 0 | 3 |
| 加工贸易_出口增速 | 6.67% | time_regression | 3 | 0 | 3 |
| 加工贸易_进口增速 | 6.67% | time_regression | 3 | 0 | 3 |
| 其他贸易_出口增速 | 6.67% | time_regression | 3 | 0 | 3 |
| 其他贸易_进口增速 | 6.67% | time_regression | 3 | 0 | 3 |
| 初级产品_出口 | 2.22% | time_regression | 1 | 0 | 1 |
| 初级产品_进口 | 2.22% | time_regression | 1 | 0 | 1 |
| 工业制品_出口 | 2.22% | time_regression | 1 | 0 | 1 |
| 工业制品_进口 | 2.22% | time_regression | 1 | 0 | 1 |
| 初级产品增速_出口 | 4.44% | time_regression | 2 | 0 | 2 |
| 初级产品增速_进口 | 4.44% | time_regression | 2 | 0 | 2 |
| 工业制品增速_出口 | 4.44% | time_regression | 2 | 0 | 2 |
| 工业制品增速_进口 | 4.44% | time_regression | 2 | 0 | 2 |
| 新设立企业(个)_ | 0.00% | no_missing | 0 | 0 | 0 |
| 实际使用外资金额(亿美元)_ | 0.00% | no_missing | 0 | 0 | 0 |
| 外包工程合同数(份) | 0.00% | no_missing | 0 | 0 | 0 |
| 外包工程合同金额(亿美元) | 0.00% | no_missing | 0 | 0 | 0 |
| 外包工程完成营业额(亿美元) | 4.44% | time_regression | 2 | 0 | 2 |
| 年末在外人数(万人) | 11.11% | time_regression | 5 | 0 | 5 |
| 对外劳务合作_派出劳务人数(万人) | 55.56% | skip(缺失率>=20%) | 25 | 25 | 0 |
| 对外劳务合作_年末在外人数(万人) | 11.11% | time_regression | 5 | 0 | 5 |
| Australia_financial_357 | 0.00% | no_missing | 0 | 0 | 0 |
| Canada_financial_1232 | 0.00% | no_missing | 0 | 0 | 0 |
| Canada_financial_358 | 0.00% | no_missing | 0 | 0 | 0 |
| Canada_travel_1232 | 0.00% | no_missing | 0 | 0 | 0 |
| CoCom_trade_6 | 0.00% | no_missing | 0 | 0 | 0 |
| CoCom_trade_exp_part_6 | 0.00% | no_missing | 0 | 0 | 0 |
| EEC_arms_359 | 0.00% | no_missing | 0 | 0 | 0 |
| EEC_military_359 | 0.00% | no_missing | 0 | 0 | 0 |
| EEC_travel_359 | 0.00% | no_missing | 0 | 0 | 0 |
| EU_arms_431 | 0.00% | no_missing | 0 | 0 | 0 |
| EU_financial_1233 | 0.00% | no_missing | 0 | 0 | 0 |
| EU_military_431 | 0.00% | no_missing | 0 | 0 | 0 |
| EU_travel_1233 | 0.00% | no_missing | 0 | 0 | 0 |
| Germany_financial_360 | 0.00% | no_missing | 0 | 0 | 0 |
| Italy, Belgium_financial_361 | 0.00% | no_missing | 0 | 0 | 0 |
| Japan_financial_362 | 0.00% | no_missing | 0 | 0 | 0 |
| Japan_financial_527 | 0.00% | no_missing | 0 | 0 | 0 |
| Organization of American States_trade_8 | 0.00% | no_missing | 0 | 0 | 0 |
| Organization of American States_trade_exp_part_8 | 0.00% | no_missing | 0 | 0 | 0 |
| South Africa_trade_9 | 0.00% | no_missing | 0 | 0 | 0 |
| South Africa_trade_exp_part_9 | 0.00% | no_missing | 0 | 0 | 0 |
| United Kingdom_arms_1234 | 0.00% | no_missing | 0 | 0 | 0 |
| United Kingdom_financial_1234 | 0.00% | no_missing | 0 | 0 | 0 |
| United Kingdom_military_1234 | 0.00% | no_missing | 0 | 0 | 0 |
| United Kingdom_travel_1234 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_arms_1099 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_arms_363 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_financial_1067 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_financial_1099 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_financial_1168 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_financial_1235 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_financial_1236 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_financial_1334 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_financial_1335 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_financial_1444 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_financial_23 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_military_363 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_1067 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_1098 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_1099 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_1128 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_1168 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_1333 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_1334 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_1335 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_475 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_exp_part_1067 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_exp_part_1098 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_exp_part_1099 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_exp_part_1128 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_exp_part_1168 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_exp_part_1333 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_exp_part_1334 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_exp_part_1335 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_exp_part_475 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_imp_part_1067 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_imp_part_1098 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_imp_part_1099 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_imp_part_1128 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_imp_part_1168 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_imp_part_1334 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_trade_imp_part_1335 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_travel_1128 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_travel_1168 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_travel_1235 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_travel_1332 | 0.00% | no_missing | 0 | 0 | 0 |
| United States_travel_1444 | 0.00% | no_missing | 0 | 0 | 0 |
| total_sanctions | 0.00% | no_missing | 0 | 0 | 0 |
| military_sanctions_count | 0.00% | no_missing | 0 | 0 | 0 |
| 科研经费投入 | 0.00% | no_missing | 0 | 0 | 0 |

## 3. 归一化明细（(x-mean)/(max-min)）
| 列名 | 原最小值 | 原最大值 | 原均值 | 方法 |
|---|---:|---:|---:|---|
| 国民总收入_ | 101.7 | 115.3 | 109.049 | mean_range_scale |
| 国内生产总值指数_ | 102.2 | 115.2 | 109.062 | mean_range_scale |
| 第一产业指数_ | 98.5 | 112.9 | 104.353 | mean_range_scale |
| 第二产业指数_ | 101.9 | 121 | 110.151 | mean_range_scale |
| 第三产业指数_ | 101.9 | 119.4 | 110.04 | mean_range_scale |
| _#批发与零售业指数 | 89.3 | 133.5 | 110.164 | mean_range_scale |
| 人均国内生产总值指数_ | 102 | 113.7 | 108.136 | mean_range_scale |
| 国内生产总值(%)构成_ | 100 | 100 | 100 | constant_to_0 |
| 第一产业价格_ | 7 | 32.8 | 16.64 | mean_range_scale |
| 第二产业价格_ | 37.8 | 48.1 | 43.9778 | mean_range_scale |
| 第三产业价格_ | 22.3 | 54.6 | 39.3844 | mean_range_scale |
| _#批发与零售业价格 | 3.2 | 9.9 | 8.09333 | mean_range_scale |
| 国内生产总值_贡献率 | 100 | 100 | 100 | constant_to_0 |
| 第一产业_第一产业贡献率 | 2.7 | 40.2 | 6.67353 | mean_range_scale |
| 第二产业_第二产业贡献率 | 32.6 | 66.3 | 49.7676 | mean_range_scale |
| 第三产业_第三产业贡献率 | 20 | 63.5 | 43.5471 | mean_range_scale |
| 最终消费支出_贡献率(%) | -6.8 | 89.4 | 57.2956 | mean_range_scale |
| 最终消费支出_拉动(百分点） | -0.2 | 10.5 | 5.12889 | mean_range_scale |
| 资本形成总额_贡献率(%) | -69.4 | 85.3 | 38.3533 | mean_range_scale |
| 资本形成总额_拉动(百分点） | -2.7 | 10.7 | 3.74222 | mean_range_scale |
| 货物和服务净出口_贡献率(%) | -51.5 | 80.5 | 4.35556 | mean_range_scale |
| 货物和服务净出口_拉动(百分点） | -6.9 | 4.1 | 0.195556 | mean_range_scale |
| 年底人口数_ | 96259 | 141260 | 124433 | mean_range_scale |
| 男_人口数 | 49567 | 72357 | 63877.3 | mean_range_scale |
| 男_占比 | 50.82 | 51.7 | 51.3447 | mean_range_scale |
| 女_人口数 | 46692 | 68969 | 60555.5 | mean_range_scale |
| 女_占比 | 48.3 | 49.18 | 48.6553 | mean_range_scale |
| 城镇_人口数 | 17245 | 93267 | 51566.2 | mean_range_scale |
| 城镇_比重(％) | 17.92 | 66.16 | 39.8936 | mean_range_scale |
| 乡村_人口数 | 47700 | 85947 | 72866.6 | mean_range_scale |
| 乡村_比重(％) | 33.84 | 82.08 | 60.1064 | mean_range_scale |
| 居民消费价格指数_ | 98.6 | 124.1 | 104.56 | mean_range_scale |
| 居民消费价格指数__城市 | 98.7 | 125 | 104.749 | mean_range_scale |
| 居民消费价格指数__乡村 | 98.5 | 123.4 | 105.522 | mean_range_scale |
| 社会消费品零售总额(亿元）_ | 1558.6 | 471495 | 121703 | mean_range_scale |
| 比上年增长(％)_ | -3.9 | 30.2 | 13.62 | mean_range_scale |
| 经常账户差额_ | -814.107 | 4433.74 | 1006.73 | mean_range_scale |
| 资本和金融账户差额_ | -4394.13 | 1532.27 | -647.561 | mean_range_scale |
| 净误差与遗漏_ | -2185.87 | 458.257 | -359.17 | mean_range_scale |
| 合计_ | -9299.91 | 27465.6 | 5048.18 | mean_range_scale |
| 中长期外债_ | -3394.9 | 13003.3 | 2160.73 | mean_range_scale |
| 短期外债_ | -5905.01 | 14462.3 | 2887.44 | mean_range_scale |
| 偿债率_ | 1.6 | 15.4 | 6.59399 | mean_range_scale |
| 负债率_ | 5.1 | 17 | 12.1644 | mean_range_scale |
| 债务率_ | 24.7 | 96.5 | 64.0183 | mean_range_scale |
| 美元_ | 170.5 | 861.87 | 614.169 | mean_range_scale |
| 欧元_ | 691.41 | 1041.75 | 855.179 | mean_range_scale |
| 日元_ | 0.76 | 8.92 | 5.37505 | mean_range_scale |
| 港币_ | 27.36 | 111.53 | 79.4287 | mean_range_scale |
| 英镑_ | 829.81 | 1522.13 | 996.363 | mean_range_scale |
| 黄金储备(万盎司)_ | -270.181 | 7187 | 2615.73 | mean_range_scale |
| 外汇储备(亿美元)_ | -10309.1 | 38430.2 | 12153 | mean_range_scale |
| 外债余额(亿美元)_ | -9299.91 | 27465.6 | 5048.18 | mean_range_scale |
| 游客增长速度合计_ | -22.7 | 132.4 | 10.8404 | mean_range_scale |
| 游客增长速度_#入境过夜游客 | -24.3 | 128.9 | 11.7621 | mean_range_scale |
| 外国人游客增长速度_ | -20.7 | 57.8 | 12.6488 | mean_range_scale |
| 港澳台同胞游客增长速度_ | -22.8 | 144.7 | 10.6272 | mean_range_scale |
| 台湾同胞游客增长速度_#台湾同胞游客增长速度 | -25.4 | 75.2 | 10.0774 | mean_range_scale |
| 入境过夜游客(万人次)_ | 71.6 | 6768.57 | 3376.14 | mean_range_scale |
| 入境过夜游客增速(%)_ | -24.3 | 128.9 | 10.279 | mean_range_scale |
| 入境游客总花费合计(亿美元)_ | 2.63 | 1312.54 | 345.808 | mean_range_scale |
| 入境游客总花费增速(％)_ | -17.2 | 56.4 | 13.6311 | mean_range_scale |
| WHO_ | 0 | 1 | 0.533333 | mean_range_scale |
| 中国-东盟全面经济合作框架协议_ | 0 | 1 | 0.488889 | mean_range_scale |
| 中国-智利自由贸易协定_ | 0 | 1 | 0.422222 | mean_range_scale |
| 中国-巴基斯坦自由贸易协定_ | 0 | 1 | 0.4 | mean_range_scale |
| 中国-新西兰自由贸易协定_ | 0 | 1 | 0.355556 | mean_range_scale |
| 中国-新加坡自由贸易协定_ | 0 | 1 | 0.355556 | mean_range_scale |
| 中国-秘鲁自由贸易协定_ | 0 | 1 | 0.333333 | mean_range_scale |
| 中国-哥斯达黎加自由贸易协定_ | 0 | 1 | 0.311111 | mean_range_scale |
| 中国-冰岛自由贸易协定_ | 0 | 1 | 0.244444 | mean_range_scale |
| 中国-瑞士自由贸易协定_ | 0 | 1 | 0.244444 | mean_range_scale |
| 中国-韩国自由贸易协定_ | 0 | 1 | 0.2 | mean_range_scale |
| 中国-澳大利亚自由贸易协定_ | 0 | 1 | 0.2 | mean_range_scale |
| 中国-格鲁吉亚自由贸易协定_ | 0 | 1 | 0.155556 | mean_range_scale |
| 中国-马尔代夫自由贸易协定_ | 0 | 1 | 0.155556 | mean_range_scale |
| 中国-毛里求斯自由贸易协定_ | 0 | 1 | 0.111111 | mean_range_scale |
| 中国-柬埔寨自由贸易协定_ | 0 | 1 | 0.0888889 | mean_range_scale |
| RCEP_ | 0 | 1 | 0.0888889 | mean_range_scale |
| 进出口总额_ | 355 | 417510 | 119900 | mean_range_scale |
| 出口额_ | 167.7 | 237656 | 65710 | mean_range_scale |
| 进口额_ | 187.4 | 180391 | 54190.5 | mean_range_scale |
| 差额(+顺差，-逆差)_ | -701.4 | 57802.6 | 11519.5 | mean_range_scale |
| 国内生产总值_ | -285089 | 1.26058e+06 | 306694 | mean_range_scale |
| 出口额_.1 | -53573.1 | 237656 | 64515.8 | mean_range_scale |
| 出口额占国内生产总值的比重(％)_ | 5.9 | 35.4 | 18.8285 | mean_range_scale |
| 世界出口总额_ | -22564.6 | 249175 | 96789.5 | mean_range_scale |
| 中国出口额_ | -8097.21 | 35444 | 9505.2 | mean_range_scale |
| 中国出口额占世界出口总额的比重(％)_ | -1.79049 | 14.9 | 6.34021 | mean_range_scale |
| 位次_ | 1 | 26 | 7.91374 | mean_range_scale |
| 一般贸易_出口 | -5318.29 | 22478.2 | 4967.98 | mean_range_scale |
| 一般贸易_进口 | -4387.31 | 17339.9 | 4337.95 | mean_range_scale |
| 加工贸易_出口 | -2220.27 | 8842.18 | 3371.29 | mean_range_scale |
| 加工贸易_进口 | -1165.48 | 5240.85 | 1994.7 | mean_range_scale |
| 其他贸易_出口 | -1303.78 | 4990.03 | 967.091 | mean_range_scale |
| 其他贸易_进口 | -1329.12 | 5158.66 | 1366.18 | mean_range_scale |
| 一般贸易_出口增速 | -20.1 | 42.5 | 12.49 | mean_range_scale |
| 一般贸易_进口增速 | -26.4 | 56.3 | 12.7576 | mean_range_scale |
| 加工贸易_出口增速 | -13.8 | 58.3 | 19.7812 | mean_range_scale |
| 加工贸易_进口增速 | -16.2 | 49.5 | 16.9676 | mean_range_scale |
| 其他贸易_出口增速 | -44.6 | 520.4 | 38.8167 | mean_range_scale |
| 其他贸易_进口增速 | -18.1 | 275.9 | 29.4933 | mean_range_scale |
| 初级产品_出口 | -237.497 | 1690.22 | 541.205 | mean_range_scale |
| 初级产品_进口 | -2457.98 | 10883.1 | 2515.84 | mean_range_scale |
| 工业制品_出口 | -7859.64 | 33754.1 | 8963.55 | mean_range_scale |
| 工业制品_进口 | -3840.37 | 17044.4 | 5338.57 | mean_range_scale |
| 初级产品增速_出口 | -19 | 29.4 | 7.6243 | mean_range_scale |
| 初级产品增速_进口 | -27 | 74.1 | 14.6633 | mean_range_scale |
| 工业制品增速_出口 | -15.8 | 45.5 | 15.8642 | mean_range_scale |
| 工业制品增速_进口 | -16.6 | 66.5 | 13.1656 | mean_range_scale |
| 新设立企业(个)_ | 638 | 83437 | 26286.3 | mean_range_scale |
| 实际使用外资金额(亿美元)_ | 9.2 | 1891.3 | 661.88 | mean_range_scale |
| 外包工程合同数(份) | 27 | 22774 | 5351.67 | mean_range_scale |
| 外包工程合同金额(亿美元) | 0.33 | 2652.76 | 803.24 | mean_range_scale |
| 外包工程完成营业额(亿美元) | -542.488 | 1729.01 | 507.159 | mean_range_scale |
| 年末在外人数(万人) | -8.93318 | 40.89 | 14.3829 | mean_range_scale |
| 对外劳务合作_派出劳务人数(万人) | 16.23 | 30.02 | 22.815 | mean_range_scale |
| 对外劳务合作_年末在外人数(万人) | -1.06785 | 62.41 | 29.9583 | mean_range_scale |
| Australia_financial_357 | 0 | 1 | 0.0222222 | mean_range_scale |
| Canada_financial_1232 | 0 | 1 | 0.0666667 | mean_range_scale |
| Canada_financial_358 | 0 | 1 | 0.0222222 | mean_range_scale |
| Canada_travel_1232 | 0 | 1 | 0.0666667 | mean_range_scale |
| CoCom_trade_6 | 0 | 1 | 0.155556 | mean_range_scale |
| CoCom_trade_exp_part_6 | 0 | 1 | 0.155556 | mean_range_scale |
| EEC_arms_359 | 0 | 1 | 0.0888889 | mean_range_scale |
| EEC_military_359 | 0 | 1 | 0.0888889 | mean_range_scale |
| EEC_travel_359 | 0 | 1 | 0.0888889 | mean_range_scale |
| EU_arms_431 | 0 | 1 | 0.711111 | mean_range_scale |
| EU_financial_1233 | 0 | 1 | 0.0666667 | mean_range_scale |
| EU_military_431 | 0 | 1 | 0.711111 | mean_range_scale |
| EU_travel_1233 | 0 | 1 | 0.0666667 | mean_range_scale |
| Germany_financial_360 | 0 | 1 | 0.0222222 | mean_range_scale |
| Italy, Belgium_financial_361 | 0 | 1 | 0.0222222 | mean_range_scale |
| Japan_financial_362 | 0 | 1 | 0.0444444 | mean_range_scale |
| Japan_financial_527 | 0 | 1 | 0.0666667 | mean_range_scale |
| Organization of American States_trade_8 | 0 | 1 | 0.155556 | mean_range_scale |
| Organization of American States_trade_exp_part_8 | 0 | 1 | 0.155556 | mean_range_scale |
| South Africa_trade_9 | 0 | 1 | 0.155556 | mean_range_scale |
| South Africa_trade_exp_part_9 | 0 | 1 | 0.155556 | mean_range_scale |
| United Kingdom_arms_1234 | 0 | 1 | 0.0666667 | mean_range_scale |
| United Kingdom_financial_1234 | 0 | 1 | 0.0666667 | mean_range_scale |
| United Kingdom_military_1234 | 0 | 1 | 0.0666667 | mean_range_scale |
| United Kingdom_travel_1234 | 0 | 1 | 0.0666667 | mean_range_scale |
| United States_arms_1099 | 0 | 1 | 0.133333 | mean_range_scale |
| United States_arms_363 | 0 | 1 | 0.777778 | mean_range_scale |
| United States_financial_1067 | 0 | 1 | 0.155556 | mean_range_scale |
| United States_financial_1099 | 0 | 1 | 0.133333 | mean_range_scale |
| United States_financial_1168 | 0 | 1 | 0.0888889 | mean_range_scale |
| United States_financial_1235 | 0 | 1 | 0.0666667 | mean_range_scale |
| United States_financial_1236 | 0 | 1 | 0.0666667 | mean_range_scale |
| United States_financial_1334 | 0 | 1 | 0.0444444 | mean_range_scale |
| United States_financial_1335 | 0 | 1 | 0.0444444 | mean_range_scale |
| United States_financial_1444 | 0 | 1 | 0.0222222 | mean_range_scale |
| United States_financial_23 | 0 | 1 | 0.0222222 | mean_range_scale |
| United States_military_363 | 0 | 1 | 0.777778 | mean_range_scale |
| United States_trade_1067 | 0 | 1 | 0.155556 | mean_range_scale |
| United States_trade_1098 | 0 | 1 | 0.0222222 | mean_range_scale |
| United States_trade_1099 | 0 | 1 | 0.133333 | mean_range_scale |
| United States_trade_1128 | 0 | 1 | 0.111111 | mean_range_scale |
| United States_trade_1168 | 0 | 1 | 0.0888889 | mean_range_scale |
| United States_trade_1333 | 0 | 1 | 0.0444444 | mean_range_scale |
| United States_trade_1334 | 0 | 1 | 0.0444444 | mean_range_scale |
| United States_trade_1335 | 0 | 1 | 0.0444444 | mean_range_scale |
| United States_trade_475 | 0 | 1 | 0.0444444 | mean_range_scale |
| United States_trade_exp_part_1067 | 0 | 1 | 0.155556 | mean_range_scale |
| United States_trade_exp_part_1098 | 0 | 1 | 0.0222222 | mean_range_scale |
| United States_trade_exp_part_1099 | 0 | 1 | 0.133333 | mean_range_scale |
| United States_trade_exp_part_1128 | 0 | 1 | 0.111111 | mean_range_scale |
| United States_trade_exp_part_1168 | 0 | 1 | 0.0888889 | mean_range_scale |
| United States_trade_exp_part_1333 | 0 | 1 | 0.0444444 | mean_range_scale |
| United States_trade_exp_part_1334 | 0 | 1 | 0.0444444 | mean_range_scale |
| United States_trade_exp_part_1335 | 0 | 1 | 0.0444444 | mean_range_scale |
| United States_trade_exp_part_475 | 0 | 1 | 0.0444444 | mean_range_scale |
| United States_trade_imp_part_1067 | 0 | 1 | 0.155556 | mean_range_scale |
| United States_trade_imp_part_1098 | 0 | 1 | 0.0222222 | mean_range_scale |
| United States_trade_imp_part_1099 | 0 | 1 | 0.133333 | mean_range_scale |
| United States_trade_imp_part_1128 | 0 | 1 | 0.111111 | mean_range_scale |
| United States_trade_imp_part_1168 | 0 | 1 | 0.0888889 | mean_range_scale |
| United States_trade_imp_part_1334 | 0 | 1 | 0.0444444 | mean_range_scale |
| United States_trade_imp_part_1335 | 0 | 1 | 0.0444444 | mean_range_scale |
| United States_travel_1128 | 0 | 1 | 0.111111 | mean_range_scale |
| United States_travel_1168 | 0 | 1 | 0.0888889 | mean_range_scale |
| United States_travel_1235 | 0 | 1 | 0.0666667 | mean_range_scale |
| United States_travel_1332 | 0 | 1 | 0.0444444 | mean_range_scale |
| United States_travel_1444 | 0 | 1 | 0.0222222 | mean_range_scale |
| total_sanctions | 0 | 46 | 8 | mean_range_scale |
| military_sanctions_count | 9 | 77 | 39.5111 | mean_range_scale |
| 科研经费投入 | 0 | 3335.71 | 632.724 | mean_range_scale |

## 4. 变量集合
- 特征变量数：150
- 目标变量（用户指定）总数：38
- 可用目标变量数：38
- 缺失目标变量数：0
- 缺失目标变量：无

## 5. 结果文件输出
- 预处理后数据：`processed_mean_range_scaled_data.csv`
- 描述统计：`descriptive_stats_all_numeric.csv` / `descriptive_stats_features.csv` / `descriptive_stats_targets.csv`
- 相关矩阵：`spearman_corr_features.csv` / `spearman_corr_targets.csv`
- Mantel结果：`mantel_r_feature_target.csv` / `mantel_p_feature_target.csv`
- 图1：`fig1_template_mantel_network.png/.pdf`
- 图2：`fig2_feature_spearman_heatmap.png/.pdf`
- 图3：`fig3_target_spearman_heatmap.png/.pdf`