# -*- coding: utf-8 -*-
"""生成 assets/00_index.png —— 全部示例图的视觉索引（联系表）。"""
import os
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")

ORDER = [
    "g01_sorted_bar", "g02_grouped_bar", "g03_percent_stacked", "g04_diverging_bar",
    "g05_pareto", "g06_slope_dumbbell", "g07_scatter_regression", "g08_bubble",
    "g09_connected_indexed", "g10_heatmap_splom", "g11_parallel_hexbin",
    "g12_sankey_network", "g13_smallmultiples_treemap",
    "g14_waterfall_funnel_marimekko", "g15_composite", "g16_lollipop_dotstrip",
    "g17_distribution", "g18_streamgraph_bump", "g19_waffle_radial_bullet",
    "g20_composite_dist", "g21_special_dist", "g22_marginal_scatter",
    "g23_time_series_core", "g24_seasonality", "g25_decompose_forecast",
    "g26_ts_combo", "g27_part_to_whole", "g28_sunburst",
    "g29_radar_gauge_radial", "g30_wordcloud_dendrogram", "g31_clustermap",
    "g32_relation_upgrades", "g33_grouped_box_hier_treemap",
]
LABELS = ["排序条形图", "分组条形图", "百分比堆积", "发散条形图", "帕累托图",
          "斜率图+哑铃图", "散点+回归+残差", "气泡图", "连接散点+指数化",
          "热力图+散点矩阵", "平行坐标+分箱", "桑基图+网络图", "小倍数+树图",
          "瀑布/漏斗/Marimekko", "组合图（关系+残差+分布）", "棒棒糖+带状点图",
          "分布族四件套", "河流图+交替图", "华夫饼+玫瑰图+子弹图",
          "叠加型分布四联", "特殊分布四联", "边际散点图",
          "折线四用法（参照/对数/小多图/迷你图）", "子序列图+年×月热力图",
          "季节分解四联+扇形预测", "柱线组合+两线间填充+百分比面积",
          "局部整体六图", "旭日图",
          "雷达/仪表盘/极坐标堆积", "词云+聚类树", "聚类热图",
          "LOESS/聚类散点/多系列折线", "分组箱线+抖动/三级树图"]

CELL_W = 900
PAD = 18
COLS = 4

ims = []
for name in ORDER:
    p = os.path.join(ASSETS, name + ".png")
    im = Image.open(p).convert("RGB")
    k = CELL_W / im.width
    ims.append(im.resize((CELL_W, int(im.height * k)), Image.LANCZOS))

rows = (len(ims) + COLS - 1) // COLS
row_h = [max(ims[r * COLS + c].height for c in range(COLS) if r * COLS + c < len(ims))
         for r in range(rows)]
W = CELL_W * COLS + PAD * (COLS + 1)
H = sum(row_h) + PAD * (rows + 1)
canvas = Image.new("RGB", (W, H), "#F2F2F2")
draw = ImageDraw.Draw(canvas)

y = PAD
for r in range(rows):
    x = PAD
    for c in range(COLS):
        i = r * COLS + c
        if i >= len(ims):
            break
        canvas.paste(ims[i], (x, y))
        draw.rectangle([x, y, x + CELL_W - 1, y + ims[i].height - 1], outline="#D8D8D8")
        x += CELL_W + PAD
    y += row_h[r] + PAD

out = os.path.join(ASSETS, "00_index.png")
canvas.save(out)
print(out, canvas.size)
