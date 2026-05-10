# -*- coding: gbk -*-
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import matplotlib.colorbar as colorbar
from matplotlib.lines import Line2D
import matplotlib.colors as mcolors
import matplotlib as mpl
from scipy.spatial.distance import pdist, squareform
import scipy.stats as stats
import matplotlib.gridspec as gridspec
import os

# 设置中文显示
plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['SimHei']  # Windows系统请使用SimHei
plt.rcParams['axes.unicode_minus'] = False
mpl.rcParams['pdf.fonttype'] = 42
mpl.rcParams['ps.fonttype'] = 42

# 全局颜色库
color_library = {
    10: {
        'heatmap_negative': "#03045e", 'heatmap_zero': "#90e0ef", 'heatmap_positive': "#ffd60a",
        'nodes': "#00b4d8",
        'mantel_p_high_sig': "#d62828", 'mantel_p_low_sig': "#f77f00", 'mantel_p_no_sig': "#6c757d"
    }
}


def clean_data(data):
    """数据清洗函数，处理缺失值和异常值（不再创建罚金分类）"""
    print("=" * 80)
    print("开始数据清洗")
    print("=" * 80)
    print(f"清洗前数据形状: {data.shape}")

    try:
        # 1. 删除空列和重复行
        data = data.dropna(axis=1, how='all')
        if not data.empty:
            data = data.drop_duplicates()
        print(f"删除空列和重复行后数据形状: {data.shape}")

        if data.empty:
            print("清洗后数据为空!")
            return data

        # 2. 识别数值列
        numeric_columns = []
        for col in data.columns:
            # 尝试转换列为数值型
            try:
                data[col] = pd.to_numeric(data[col], errors='coerce')
                # 如果不是常量，添加到数值列
                if data[col].nunique() > 1:
                    numeric_columns.append(col)
            except:
                continue

        if not numeric_columns:
            print("没有找到有效的数值列!")
            return data

        print(f"识别到数值列: {', '.join(numeric_columns)}")

        # 3. 转换时间戳列
        timestamp_found = False
        for col in data.columns:
            if 'timestamp' in col.lower() or 'time' in col.lower() or 'date' in col.lower():
                try:
                    data[col] = pd.to_datetime(data[col], errors='coerce')
                    if not data[col].isnull().all():
                        data = data.set_index(col)
                        print(f"已将'{col}'设置为索引")
                        timestamp_found = True
                        break
                except:
                    continue

        if not timestamp_found:
            print("未找到有效的时间戳列，使用默认索引")

        # 4. 处理缺失值
        # 缺失值比例
        missing_percent = data.isnull().mean() * 100
        missing_percent = missing_percent[missing_percent > 0]
        if len(missing_percent) > 0:
            print("\n缺失值比例:")
            print(missing_percent)
        else:
            print("\n没有缺失值")

        # 填充缺失值 - 只处理数值列
        for col in numeric_columns:
            # 首先尝试向前填充然后向后填充
            data[col] = data[col].ffill().bfill()
            # 如果还有缺失，用均值填充
            if data[col].isnull().any():
                mean_val = data[col].mean()
                if pd.isna(mean_val):
                    mean_val = 0
                data[col] = data[col].fillna(mean_val)
                print(f"填充了 {col} 列的缺失值 (均值: {mean_val:.2f})")

        # 5. 处理异常值 (使用更稳健的方法)
        print("\n处理异常值...")

        # 计算四分位数
        Q1 = data[numeric_columns].quantile(0.25)
        Q3 = data[numeric_columns].quantile(0.75)
        IQR = Q3 - Q1

        # 定义异常值边界
        lower_bound = Q1 - 1.5 * IQR
        upper_bound = Q3 + 1.5 * IQR

        # 标记异常值
        for col in numeric_columns:
            # 跳过只有很少值的列
            if data[col].nunique() < 5:
                continue

            outliers = (data[col] < lower_bound[col]) | (data[col] > upper_bound[col])
            if outliers.any():
                # 用中位数填充异常值
                median_val = data[col].median()
                data.loc[outliers, col] = median_val
                print(f"将 {col} 中的 {outliers.sum()} 个异常值替换为中位数({median_val:.2f})")

        # 6. 保存清理后的数据
        data.to_csv('cleaned_data.csv', index=True)
        print("已保存清洗后的数据到 cleaned_data.csv")

        return data

    except Exception as e:
        print(f"数据清洗过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        return data.copy() if not data.empty else None


def create_and_save_plot(left_vars, right_vars, corr_matrix, corr_p_values, mantel_r, mantel_p,
                         output_filename="mantel_plot", color_choice=10, output_dir="mantel_plots",
                         center_focus="all"):
    """创建并保存Mantel图（更新为分析主罪罚金）"""
    n_left = len(left_vars)
    n_right = len(right_vars)
    selected_colors = color_library[color_choice] if color_choice in color_library else color_library[10]

    # 创建输出目录
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # 增大图表尺寸以确保空间足够
    fig = plt.figure(figsize=(22, 16), facecolor='white')

    # 优化布局：减少底部图例区域的高度
    gs = gridspec.GridSpec(2, 2, width_ratios=[0.9, 0.1], height_ratios=[0.85, 0.15])

    # 主绘图区域，占用大部分空间
    ax = plt.subplot(gs[0, 0])

    # 网格线设置
    grid_line_width = 1.0
    grid_line_color = 'black'
    ax.plot([0, 0], [0, n_left], color=grid_line_color, linewidth=grid_line_width, zorder=1.5)
    ax.plot([0, n_left], [0, 0], color=grid_line_color, linewidth=grid_line_width, zorder=1.5)

    # 绘制网格线
    for i in range(1, n_left + 1):
        ax.plot([0, n_left], [i, i], color=grid_line_color, linewidth=grid_line_width, zorder=1.5)

    for j in range(1, n_left):
        ax.plot([j, j], [0, n_left], color=grid_line_color, linewidth=grid_line_width, zorder=1.5)

    # 创建颜色映射
    norm = mcolors.Normalize(vmin=-1, vmax=1)
    zero_point_norm = (0 - (-1)) / (1 - (-1))
    corr_cmap = mcolors.LinearSegmentedColormap.from_list(
        "custom_corr_cmap",
        [(0, selected_colors['heatmap_negative']),
         (zero_point_norm, selected_colors['heatmap_zero']),
         (1, selected_colors['heatmap_positive'])]
    )

    # 绘制相关性热图 (只显示下三角区域)
    for i in range(n_left):
        for j in range(i + 1):  # 包含对角线
            if i == j:  # 对角线特殊处理
                # 使用节点的颜色填充对角线
                rect = patches.Rectangle(
                    (j - 0.1, i - 0.1), 0.2, 0.2,
                    facecolor=selected_colors['nodes'], edgecolor='black', linewidth=1, zorder=3
                )
                ax.add_patch(rect)
            elif j < i:  # 下三角区域
                corr_val = corr_matrix[i, j]
                size = abs(corr_val) * 0.8  # 减小框的大小以便更容易看到连接线
                color = corr_cmap(norm(corr_val))
                # 计算矩形的位置，确保在网格单元内居中
                center_x = j + 0.5
                center_y = i + 0.5
                bottom_left_x = center_x - size / 2
                bottom_left_y = center_y - size / 2

                rect = patches.Rectangle(
                    (bottom_left_x, bottom_left_y), size, size,
                    facecolor=color, edgecolor='black', alpha=0.7, linewidth=0.5, zorder=2
                )
                ax.add_patch(rect)

                # 添加显著性标记
                p_val = corr_p_values[i, j]
                sig_marker = ''
                if p_val < 0.001:
                    sig_marker = '***'
                elif p_val < 0.01:
                    sig_marker = '**'
                elif p_val < 0.05:
                    sig_marker = '*'

                if sig_marker:  # 只在显著时添加标记
                    ax.text(center_x, center_y, sig_marker,
                            ha='center', va='center', color='black', fontsize=16, fontweight='bold', zorder=3)

    # === 节点和连线 ===
    # 左侧节点位置 (每个变量对应一个网格行/列)
    left_node_coords = [(i + 0.5, i + 0.5) for i in range(n_left)]

    # 右侧节点位置 (放置在热图右侧垂直居中)
    # 计算热图中心位置
    center_y = n_left / 2

    # 基于中心点焦点调整布局
    if center_focus == "penalty":
        # 焦点在主罪罚金 - 右侧节点更大更突出
        node_size = 250
        font_size = 30
    elif center_focus == "factors":
        # 焦点在影响因素 - 左侧节点更大更突出
        node_size = 250
        font_size = 30
    else:
        # 默认设置
        node_size = 200
        font_size = 28

    # 节点间距
    node_spacing = min(1.5, (n_left - 1) / max(1, n_right - 1)) if n_right > 1 else 1

    # 右侧节点的起始y位置 (居中)
    start_y = center_y - (n_right - 1) * node_spacing / 2
    right_node_coords = [(n_left + 0.8, start_y + j * node_spacing) for j in range(n_right)]

    # 绘制左侧节点 - 根据焦点调整大小
    left_size = node_size * 1.5 if center_focus == "factors" else node_size
    left_x, left_y = zip(*left_node_coords)
    ax.scatter(left_x, left_y, s=left_size, facecolor=selected_colors['nodes'],
               edgecolor='black', linewidth=2, zorder=10, alpha=0.9)

    # 绘制右侧节点 - 根据焦点调整大小
    right_size = node_size * 1.5 if center_focus == "penalty" else node_size
    right_x, right_y = zip(*right_node_coords)
    ax.scatter(right_x, right_y, s=right_size, facecolor=selected_colors['nodes'],
               edgecolor='black', linewidth=2, zorder=10, alpha=0.9)

    # 添加左侧标签 (热图的行列标题)
    left_font_size = font_size if center_focus != "factors" else font_size + 2
    for i, name in enumerate(left_vars):
        # 行标签 (y轴)
        ax.text(-0.5, i + 0.5, name,
                ha='right', va='center', fontsize=left_font_size,
                fontweight='bold', rotation=0,
                color='red' if center_focus == "factors" and "罚金" in name else 'black')
        # 列标签 (x轴)
        ax.text(i + 0.5, -0.5, name,
                ha='center', va='top', fontsize=left_font_size,
                fontweight='bold', rotation=90)

    # 添加右侧标签
    right_font_size = font_size if center_focus != "penalty" else font_size + 2
    for j, name in enumerate(right_vars):
        text_color = 'red' if center_focus == "penalty" and ("主罪罚金" in name or "罚金" in name) else 'black'
        ax.text(right_node_coords[j][0] + 0.1, right_node_coords[j][1], name,
                ha='left', va='center', fontsize=right_font_size,
                fontweight='bold', zorder=12, color=text_color)

    # === 添加右侧节点与左侧节点的连线 ===
    for i in range(n_left):
        for j in range(n_right):
            p_val = mantel_p[i, j]
            r_val = mantel_r[i, j]

            # 确定连线样式
            if p_val < 0.01:  # 高度显著
                line_style = '-'  # 实线
                line_color = selected_colors['mantel_p_high_sig']
                line_width = min(5.0, 5.0 + 2.0 * abs(r_val))  # 基础线宽+根据r值加粗
                line_alpha = 1.0
            elif p_val <= 0.05:  # 显著
                line_style = '-'  # 实线
                line_color = selected_colors['mantel_p_low_sig']
                line_width = min(3.0, 3.0 + 2.0 * abs(r_val))
                line_alpha = 0.9
            else:  # 不显著
                line_style = '--'  # 虚线
                line_color = selected_colors['mantel_p_no_sig']
                line_width = 1.5
                line_alpha = 0.5

            # 创建连线
            ax.plot(
                [left_node_coords[i][0], right_node_coords[j][0]],
                [left_node_coords[i][1], right_node_coords[j][1]],
                linestyle=line_style,
                color=line_color,
                linewidth=line_width,
                alpha=line_alpha,
                zorder=5
            )

    # === 设置坐标轴和布局 ===
    ax.set_xlim(-1, n_left + 2.5)  # 扩展右侧空间以适应右侧节点
    ax.set_ylim(-1.5, n_left + 0.5)  # 上下留出空间

    # 隐藏坐标轴
    ax.axis('off')

    # 添加热图颜色条 (使用左侧节点旁边的新区域)
    cbar_ax = plt.subplot(gs[0, 1])
    cb = colorbar.ColorbarBase(cbar_ax, cmap=corr_cmap, norm=norm, orientation='vertical')
    cb.set_label("斯皮尔曼相关系数", size=font_size, labelpad=7, fontweight='bold')
    cb.ax.tick_params(labelsize=font_size, width=0.2, length=3)
    cb.set_ticks([-1, -0.5, 0.0, 0.5, 1])
    cb.ax.yaxis.set_label_position('left')

    # === 添加图例 ===
    legend_ax = plt.subplot(gs[1, :])  # 底部图例区域
    legend_ax.axis('off')

    # Mantel检验的p值图例
    p_text = [
        plt.Line2D([0], [0], color=selected_colors['mantel_p_high_sig'], lw=5, linestyle='-',
                   label="高度显著 (p < 0.01)"),
        plt.Line2D([0], [0], color=selected_colors['mantel_p_low_sig'], lw=3, linestyle='-',
                   label="显著 (0.001 ≤ p < 0.05)"),
        plt.Line2D([0], [0], color=selected_colors['mantel_p_no_sig'], lw=1.5, linestyle='--',
                   label="不显著 (p ≥ 0.05)")
    ]

    # 相关系数(r)大小图例
    r_text = [
        plt.Line2D([0], [0], color='black', lw=1.5, linestyle='-', label="低 (|r| < 0.1)"),
        plt.Line2D([0], [0], color='black', lw=3.0, linestyle='-', label="中 (0.1 ≤ |r| < 0.3)"),
        plt.Line2D([0], [0], color='black', lw=5.0, linestyle='-', label="高 (|r| ≥ 0.3)")
    ]

    # 创建图例
    legend1 = legend_ax.legend(handles=p_text, loc='center',
                               ncol=3, frameon=False,
                               fontsize=font_size)

    # 添加图例标题
    legend_ax.text(0.5, 0.3, "Mantel检验显著性", fontsize=font_size, fontweight='bold',
                   ha='center', va='center', transform=legend_ax.transAxes)

    # 创建第二个图例
    plt.gca().add_artist(legend1)  # 先添加第一个图例
    legend2 = legend_ax.legend(handles=r_text, loc='center', frameon=False,
                               fontsize=font_size)

    # 添加第二个图例标题
    legend_ax.text(0.5, -0.3, "Mantel检验相关系数", fontsize=font_size, fontweight='bold',
                   ha='center', va='center', transform=legend_ax.transAxes)

    # 添加中心焦点标题 (更新标题)
    if center_focus == "penalty":
        fig.suptitle("主罪罚金为核心的分析", fontsize=40, fontweight='bold', y=0.95)
    elif center_focus == "factors":
        fig.suptitle("影响因素为核心的分析", fontsize=40, fontweight='bold', y=0.95)

    plt.tight_layout()

    # 保存图像
    os.makedirs(output_dir, exist_ok=True)
    center_suffix = "" if center_focus == "all" else f"_{center_focus}"
    png_path = os.path.join(output_dir, f'{output_filename}{center_suffix}_{color_choice}.png')
    pdf_path = os.path.join(output_dir, f'{output_filename}{center_suffix}_{color_choice}.pdf')
    plt.savefig(png_path, dpi=300, bbox_inches='tight')
    plt.savefig(pdf_path, bbox_inches='tight')
    plt.close(fig)

    print(f"绘图已成功保存至 '{png_path}' 和 '{pdf_path}'")
    return png_path


def calculate_mantel_test(var1, var2, permutations=100):
    """使用置换检验计算Mantel检验的相关系数和p值"""
    # 移除NAN值
    mask = ~np.isnan(var1) & ~np.isnan(var2)
    val1 = var1[mask]
    val2 = var2[mask]

    n = len(val1)
    if n < 4:
        return 0, 1.0  # 样本量太小返回不显著

    # 计算观测距离矩阵
    dist1 = pdist(val1.reshape(-1, 1), 'euclidean')
    dist2 = pdist(val2.reshape(-1, 1), 'euclidean')

    # 计算观测相关系数
    r_obs, _ = stats.spearmanr(dist1, dist2)

    # 置换检验
    r_perm = np.zeros(permutations)

    for i in range(permutations):
        # 随机置换第二个变量的顺序
        np.random.shuffle(val2)

        # 计算距离矩阵
        dist2_perm = pdist(val2.reshape(-1, 1), 'euclidean')

        # 计算置换相关系数
        r_perm[i], _ = stats.spearmanr(dist1, dist2_perm)

    # 计算双侧p值
    # 计数置换相关系数大于等于（或小于等于）观测值的次数
    # 使用绝对值，因为我们可以有正相关和负相关
    abs_r_obs = abs(r_obs)
    count_greater = np.sum(np.abs(r_perm) >= abs_r_obs)
    count_total = permutations + 1  # 包括观测值本身

    # p值的计算需要包括观测值本身
    p_value = (count_greater + 1) / count_total

    # 防止出现inf或-nan
    if np.isnan(r_obs) or np.isinf(r_obs):
        r_obs = 0
    if np.isnan(p_value) or np.isinf(p_value):
        p_value = 1.0

    return r_obs, max(p_value, 1e-8)  # 确保p值不为0


def analyze_and_plot(data_path, color_choice=10, output_dir="mantel_plots"):
    """分析数据并绘制两个不同中心点的Mantel图（分析主罪罚金）"""
    # 1. 读取数据
    if data_path.endswith('.xlsx'):
        df = pd.read_excel(data_path)
    elif data_path.endswith('.csv'):
        df = pd.read_csv(data_path)
    else:
        raise ValueError("仅支持Excel(.xlsx)或CSV(.csv)文件格式")

    # 2. 数据清洗
    cleaned_df = clean_data(df)

    # 3. 分割数据
    total_columns = len(cleaned_df.columns)

    # 检查数据是否包含"主罪罚金"列
    if '主罪罚金' not in cleaned_df.columns:
        raise ValueError("数据中未找到'主罪罚金'列，无法进行分析")

    # 构建排除列：主罪罚金列作为右侧变量，不能出现在左侧
    penalty_col = '主罪罚金'
    exclude_cols = [penalty_col]

    # 也可能排除其他罚金相关列
    other_penalty_cols = [col for col in cleaned_df.columns if '罚金' in col and col != penalty_col]
    exclude_cols.extend(other_penalty_cols)

    left_vars = cleaned_df.columns.difference(exclude_cols).tolist()
    right_vars = [penalty_col]

    n_left = len(left_vars)
    n_right = len(right_vars)

    print(f"左侧变量数: {n_left}, 右侧变量数: {n_right}")

    # 4. 提取数据值
    if penalty_col in cleaned_df.columns and cleaned_df[penalty_col].isna().all():
        print("警告：主罪罚金列无数据，使用默认值")
        cleaned_df[penalty_col] = 0  # 设置默认值

    left_data = cleaned_df[left_vars].values
    right_data = cleaned_df[right_vars].values

    print(f"\n开始计算斯皮尔曼相关系数矩阵...")

    # 5. 计算左侧变量之间的相关性
    corr_matrix = np.eye(n_left)  # 初始化为单位矩阵，对角为1，其余为0
    corr_p_values = np.ones((n_left, n_left))  # p值默认设为1
    corr_matrix = np.zeros((n_left, n_left))
    corr_p_values = np.ones((n_left, n_left))  # p值默认设为1

    for i in range(n_left):
        for j in range(i + 1):  # 只计算下三角区域
            # 跳过相同变量
            if i == j:
                corr_matrix[i][j] = 1.0
                corr_p_values[i][j] = 0.0
                continue

            valid_data = np.logical_and(~np.isnan(left_data[:, i]), ~np.isnan(left_data[:, j]))
            valid_count = np.sum(valid_data)

            if valid_count >= 3:  # 有效样本足够
                # 使用斯皮尔曼系数（更稳健）
                r, p = stats.spearmanr(left_data[valid_data, i], left_data[valid_data, j])
                corr_matrix[i][j] = r
                corr_matrix[j][i] = r  # 对称矩阵
                corr_p_values[i][j] = p
                corr_p_values[j][i] = p
            else:
                # 样本不足，设为0
                corr_matrix[i][j] = 0
                corr_matrix[j][i] = 0

    print("左侧变量相关性矩阵计算完成")
    # 6. 执行更稳健的Mantel检验
    print("\n开始执行Mantel检验...")

    mantel_r = np.zeros((n_left, n_right))
    mantel_p = np.ones((n_left, n_right))  # p值默认设为1（不显著）

    # 使用自定义的Mantel检验函数
    for i in range(n_left):
        for j in range(n_right):
            if right_data[:, j].var() < 1e-10 or left_data[:, i].var() < 1e-10:
                # 方差为0，设为不显著
                mantel_r[i, j] = 0
                mantel_p[i, j] = 1.0
                continue

            # 使用自定义函数计算
            r_val, p_val = calculate_mantel_test(left_data[:, i], right_data[:, j])
            mantel_r[i, j] = r_val
            mantel_p[i, j] = p_val
            # 打印结果
            print(f"Mantel test for {left_vars[i]} and {right_vars[j]}: r = {r_val:.4f}, p = {p_val:.6f}")

    print("Mantel检验完成\n")

    # 7. 创建并保存两个不同中心点的图表
    prefix = os.path.splitext(os.path.basename(data_path))[0]

    # 版本1: 主罪罚金作为中心焦点
    plot_path1 = create_and_save_plot(
        left_vars, right_vars, corr_matrix, corr_p_values,
        mantel_r, mantel_p,
        output_filename=prefix,
        color_choice=color_choice,
        output_dir=output_dir,
        center_focus="penalty"
    )

    # 版本2: 影响因素作为中心焦点
    plot_path2 = create_and_save_plot(
        left_vars, right_vars, corr_matrix, corr_p_values,
        mantel_r, mantel_p,
        output_filename=prefix,
        color_choice=color_choice,
        output_dir=output_dir,
        center_focus="factors"
    )

    return cleaned_df, corr_matrix, corr_p_values, mantel_r, mantel_p, plot_path1, plot_path2


def main(data_path, color_choice=10, output_dir="penalty_mantel_results"):
    """主函数（更新为主罪罚金分析）"""
    print("=" * 80)
    print("主罪罚金Mantel分析绘图工具")
    print("=" * 80)

    # 检查数据文件是否存在
    if not os.path.exists(data_path):
        print(f"错误: 数据文件 '{data_path}' 不存在")
        return

    # 执行分析并绘图
    try:
        results = analyze_and_plot(data_path, color_choice, output_dir)

        cleaned_df = results[0]
        print("\n分析完成，创建了两个中心点的可视化!")
        print(f"- 清洗后的数据已保存到: cleaned_data.csv")
        print(f"- 绘图结果1 (罚金中心): {results[5]}" if len(results) > 5 else "")
        print(f"- 绘图结果2 (因素中心): {results[6]}" if len(results) > 6 else "")

        # 保存结果矩阵
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)

        if len(results) > 1:
            # 保存左侧变量相关系数
            try:
                pd.DataFrame(results[1], index=cleaned_df.columns[:results[1].shape[0]][:results[1].shape[1]],
                             columns=cleaned_df.columns[:results[1].shape[0]][:results[1].shape[1]]).to_csv(
                    os.path.join(output_dir, 'spearman_correlation.csv'))
            except:
                pass

            # 保存Mantel检验结果
            mantel_r_df = pd.DataFrame(results[3] if len(results) > 3 else np.zeros((cleaned_df.shape[1] - 1, 1)),
                                       index=cleaned_df.columns.difference(['主罪罚金'])[:results[3].shape[0]],
                                       columns=['主罪罚金'] if results[3].shape[1] == 1 else [])
            mantel_r_df.to_csv(os.path.join(output_dir, 'mantel_r_values.csv'))

            mantel_p_df = pd.DataFrame(results[4] if len(results) > 4 else np.zeros((cleaned_df.shape[1] - 1, 1)),
                                       index=cleaned_df.columns.difference(['主罪罚金'])[:results[4].shape[0]],
                                       columns=['主罪罚金'] if results[4].shape[1] == 1 else [])
            mantel_p_df.to_csv(os.path.join(output_dir, 'mantel_p_values.csv'))

    except Exception as e:
        print(f"分析过程中出现错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # 在这里设置您的数据路径
    DATA_PATH = 'fine_classification.xlsx'  # 替换为您的Excel文件路径
    main(DATA_PATH, color_choice=10, output_dir="main_penalty_mantel_results")
