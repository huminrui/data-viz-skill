# Cookbook：可复制代码配方

所有配方都以这两行开头（`<SKILL>` 换成 skill 的实际路径）：

```python
import sys; sys.path.insert(0, r"<SKILL>/scripts")
import vizkit as vk
import numpy as np, pandas as pd
vk.use_theme("academic", palette="teal")     # deck / paper 可选
```

---

## 0. 三种典型版式

```python
# 单图（16×9 cm）
fig, axes = vk.figure(16, 9); ax = axes[0]

# 并排两图（共用标题块）
fig, axes = vk.figure(21, 9, ncols=2)
vk.slope(axes[0], ...); vk.dumbbell(axes[1], ...)
vk.finish(fig, title="...", subtitle="...", source="...", wspace=0.35)

# 复杂组合图（网格）：必须用 blank()，否则多一层空坐标轴
fig = vk.blank(19, 11)
gs = fig.add_gridspec(2, 2, width_ratios=[3.2, 1.0], height_ratios=[3.2, 1.0],
                      wspace=0.10, hspace=0.10)
ax_main = fig.add_subplot(gs[0, 0]); ax_side = fig.add_subplot(gs[0, 1])
ax_bottom = fig.add_subplot(gs[1, 0], sharex=ax_main)
```

`vk.finish()` 会同时兼容 `subplots` 与 `gridspec` 两种建轴方式，自动为坐标轴标题留边距。

---

## 1. 类别比较

```python
# 排序条形图 + 强调（横向用于长类别名）
vk.bar(ax, cats, vals, orient="h", unit="元", dec=0,
       highlight=["食品烟酒"], highlight_color=None)   # 其余自动转灰

# Top 10 + 其他（"其他"恒排最后且用灰色）
vk.bar(ax, cats, vals, orient="h", top_n=10, other_label="其他22省")

# 有序变量：保持自然序，不要按数值重排
vk.bar(ax, ["低收入", "中低收入", "中等收入", "中高收入", "高收入"], vals, sort=None)

# 带置信区间
vk.bar(ax, cats, vals, orient="v", ci=[120, 90, 75])   # 传入误差数组

# 分组（2–3 个系列）
df = pd.DataFrame({"农村": rur, "城镇": urb}, index=cats)
vk.grouped_bar(ax, cats, df, orient="h", sort=None)   # 自动：组内最长外标、其余内标白字

# 百分比堆积（必须把总量标在柱顶）
df = pd.DataFrame([urb, rur], index=["城镇", "农村"], columns=cats)
vk.stacked_bar(ax, ["城镇", "农村"], df, percent=True, totals=True, min_share=0.045)

# 发散（含负值）
vk.diverging_bar(ax, cats, cpi, unit="%", dec=1)      # 自动对称轴、0 中轴、正负两色

# 帕累托
vk.pareto(ax, cats, vals, unit="元", threshold=80)    # 右轴自动标"累计占比（%，右轴）"

# 斜率图（两个时点）
vk.slope(ax, ["第一产业", "第二产业", "第三产业"],
         ["第一产业", "第二产业", "第三产业"], [8.6, 43.1, 48.3], [6.8, 36.5, 56.7],
         unit="%", dec=1)
ax.set_xticklabels(["2014", "2024"])

# 哑铃图（两个对象）
vk.dumbbell(ax, cats, rur, urb, left_name="农村", right_name="城镇", unit="", dec=0)

# 棒棒糖 / 带状点图
vk.lollipop(ax, cats, vals, orient="h", unit="", dec=0)
vk.dot_strip(ax, cats, vals, ref=np.mean(vals))       # 可只标首尾

# 小倍数（共用刻度是硬规则）
fig, axes = vk.figure(22, 9, ncols=3)
vk.small_multiples_bar(fig, axes, cats, pd.DataFrame({"城镇": urb, "农村": rur, "全国": nat}),
                       unit="元")
```

---

## 2. 构成 / 流向

```python
# Marimekko：宽度=规模、高度=构成
vk.marimekko(ax, ["城镇", "农村"], [34557, 19280],
             pd.DataFrame({"食品烟酒": [...], "居住": [...], ...}), unit="元")

# 树图（只作概览）
vk.treemap(ax, labels, vals, groups=["基本生活"]*4 + ["发展型"]*4, unit="元")

# 瀑布图
vk.waterfall(ax, ["食品烟酒", "居住", "交通通信", "其他五项"], [220, 150, -60, 60],
             unit="元", total_label="净增")

# 漏斗图（环节转化率自动标在右侧）
vk.funnel(ax, ["曝光", "点击", "加购", "下单", "复购"], [100000, 62000, 38000, 21000, 12000],
          unit="人", show_drop=True)

# 桑基图（起点—终点—流量；同主题守恒）
links = [("第一产业", "农业就业", 100), ("第一产业", "农村非农就业", 30),
         ("第二产业", "制造业就业", 215), ("第二产业", "建筑业就业", 60)]
vk.sankey(ax, links, unit="万人")

# 网络图（节点 + 边权；≤30 节点）
vk.network(ax, nodes=["上游", "中游", "下游", "出口"],
           edges=[("上游", "中游", 8), ("中游", "下游", 6), ("中游", "出口", 4)],
           node_size=190, seed=11)
```

---

## 3. 趋势 / 时间序列

```python
# 折线（可不从 0 起，但标出起点；日期索引自动排刻度）
vk.line(ax, years, vals, unit="元", annotate="ends", marker=True)

# 折线 + 参照线（荣枯线/零线/目标线）
vk.line(ax, dates, pmi, annotate=None)
ax.axhline(50, color=vk.palette()["warn"], ls=(0, (4, 3)))

# 跨数量级：对数刻度（轴标题必须写明）
ax.set_yscale("log")
ax.set_ylabel("现价 GDP（亿元，对数刻度）")

# 5 条以上线：小多图，共用 y 尺
fig, axes = vk.figure(22, 9, ncols=5)
vk.small_multiples_line(fig, axes, dates, table)

# 迷你图（无坐标轴，只读形状）
vk.sparkline(ax, vals, unit="%", label="GDP 增长率")

# 指数化（双轴图的首选替代）
vk.indexed_lines(ax, years, pd.DataFrame({"收入": inc, "消费": exp}, index=years))

# 柱线组合：柱=总量（从 0），线=增速（另一轴，颜色绑定）
ax, ax2 = vk.column_line(ax, quarters, amount, rate,
                         unit_amount="GDP（万亿元）", unit_rate="%",
                         rate_label="同比")

# 两线间填充：上>下 / 上<下 分段着色
vk.band_area(ax, years, birth, death, segmented=True)

# 扇形图（预测区间；lo/hi 由窄到宽可画三层）
vk.fan_chart(ax, years, mid, [lo50, lo80, lo95], [hi50, hi80, hi95],
             actual=hist, actual_x=hist_x, label="基准情景")

# 堆积面积 / 百分比堆积面积（成分 ≤4；最大成分贴底）
vk.stacked_area(ax, years, df, percent=True, sort="sum", labels=False)

# 月份子序列图（先确认季节存在）
vk.month_plot(ax, series, unit="千人次")

# 分解四联图：经典（零依赖）或 STL（statsmodels）
vk.decompose_plot(fig, axes4, series, model="multiplicative",
                  period=12, method="classic")
vk.decompose(series, model="additive", period=12, method="stl", robust=True)

# 年×月热力图 / 日度日历热力图
vk.season_heatmap(ax, year_month_df, unit="千人次")
vk.calendar_daily(ax, daily_series, unit="人")

# 计算一行（渲染工具不接管计算）
yoy = s.pct_change(12) * 100
ma = s.rolling(12, center=True).mean()
idx = s / s.iloc[0] * 100
two_year = np.sqrt((1 + g1) * (1 + g2)) - 1
```

---

## 4. 关系

```python
# 散点 + 回归带 + r,n + 残差竖线 + 标签避让
vk.scatter(ax, inc, exp, labels=provinces, regline=True, band=True,
           annotate_r=True, residual=True, equal=True,
           unit_x="人均可支配收入（元）", unit_y="人均消费支出（元）",
           highlight=["浙江", "西藏"])

# 气泡（面积缩放 + 大小图例）
vk.bubble(ax, inc, urbrate, pop, size_ref=[500, 5000, 13000],
          size_label="常住人口（万人）", unit_x="...", unit_y="...")

# 连接散点（每点标年份 + 箭头示方向）
vk.connected_scatter(ax, inc_ts, exp_ts, labels=[str(y) for y in years],
                     unit_x="收入（元）", unit_y="消费（元）")

# 相关矩阵（发散色板、固定 −1~1、标数字、可遮上三角）
vk.heatmap_xy(ax, df.corr(), vmin=-1, vmax=1, mask_upper=True)

# 散点矩阵（3 个变量 → 3×3 axes）
inner = gs[0, 2].subgridspec(3, 3, wspace=0.18, hspace=0.18)
axes = [fig.add_subplot(inner[i, j]) for i in range(3) for j in range(3)]
vk.splom(fig, axes, df[["收入", "消费", "城镇化率"]], diag="hist", bins=8)

# 平行坐标（高亮 1–2 条）
vk.parallel_coords(ax, df.set_index("省份"), color_by=region_series,
                   highlight=["上海", "西藏"])

# 密度（5000+ 点）
vk.hexbin(ax, x, y, gridsize=26, unit_x="收入（千元）", unit_y="支出（千元）")
```

---

## 4.5 分布 / 局部整体 / 时间变体（对应 `chart-basics.md` 六族，vizkit 已封装）

```python
# ---- 分布：一组数怎么散 ----
vk.hist(ax, vals, bins=18, kde=True, unit="分", dec=0,
        xlabel="成绩（分）", mean_line=True, median_line=True)
# bins 会改变结论 → 副标题必写 bins；纵轴是频数，曲线已按计数缩放

groups = {"甲班": a, "乙班": b, "丙班": c, "丁班": d}
vk.box(ax, groups, unit="分", dec=0)          # 五数 + 离群，中位数标在箱右侧
vk.violin(ax, groups, unit="分")              # 多峰/偏度；内嵌白线=四分位，点=中位数
vk.beeswarm(ax, groups, unit="分")            # 逐点；刻度标签自动带 n=

# ---- 局部整体：100% 里占几个格子 ----
vk.waffle(ax, {"居家": 582, "社区": 214, "机构": 137, "其他": 67}, cols=10)
# 最大余数法，格子总数恒等于 cols²；1 格 = 1% 要写在图注

# 饼图/圆环/半圆：五条规矩已内置（降序、其他置底、12 点顺时针、直接标注）
vk.composition_check(parts)                    # 先验：负值/分块过多/总和≠100
vk.pie(ax, parts, hole=0.40, center=True, unit=" 元")   # 圆环，中心放总量
vk.pie(ax, parts, semi=True, max_slices=4)              # 半圆，扁版面

# 百分比堆积：50% 参考线 + 只标首尾
vk.stacked_bar(ax, years, df, percent=True, ref_line=50,
               label_mode="ends", totals=False, dec=1)

# 层次：树图（squarified 好比较 / slice_dice 保留顺序）
vk.treemap(ax, labels, vals, groups=industry, algorithm="squarified")
# 旭日：ax 必须是 polar；values 只填叶节点，父层自动汇总
ax_p = fig.add_subplot(111, projection="polar")
vk.sunburst(ax_p, labels, parents, leaf_values, min_angle=11)

# 马赛克：宽 = 组规模、高 = 组内构成；residual=True 判读独立性
vk.mosaic(ax, pd.crosstab(df["舱位"], df["是否生还"]), residual=True)

# 有负分量：瀑布图
vk.waterfall(ax, ["最终消费", "资本形成", "净出口"], [4.3, 1.5, -0.6],
             unit=" 个百分点", dec=1, total_label="GDP 增速")

# ---- 指标 vs 目标 ----
vk.bullet(ax, ["床位利用率", "火化率", "生态安葬率"],
          [68, 59, 34], targets=[75, 65, 50],
          ranges=[0.6, 0.85, 1.0], unit="%")

# ---- 极坐标：玫瑰图 / 径向柱 ----
ax = fig.add_subplot(gs[0, 1], projection="polar")     # 必须是 polar
vk.radial_bar(ax, months, vals, sort=None, unit="", dec=0,
              area=False)      # area=True 时半径取 √值，面积 ∝ 数值
# 类目 ≤12；要排名/读数请改横向条形图

# ---- 时间变体 ----
vk.streamgraph(ax, years, table)      # 河流图：基线在中间，只能读厚度不能读总量
vk.bump(ax, years, rank_table, top_n=3)   # 交替图：纵轴是名次（1 在顶部），对象 ≤8

# ---- 组合：极坐标面板与普通面板对齐 ----
# 极坐标的圆内切于框、刻度会探出框顶，组合图里先缩一点再放面板标题：
p = ax_polar.get_position()
ax_polar.set_position([p.x0, p.y0, p.width, p.height * 0.90])
```

## 4.6 叠加 / 复合分布（把 2–3 张图叠成一张）

```python
# ---- 雨云图：形状 + 五数 + 原始点 ----
vk.raincloud(ax, groups, unit="分", dec=0, show_mean=True)
# 云=半小提琴（形状）、伞=窄箱线（五数）、雨=抖动原始点（样本量/离群）
# 组数 >6 改 vk.ridge；每组 <10 点改 vk.box_strip

# ---- 箱线 + 原始点（小样本首选）----
vk.box_strip(ax, groups, unit="分", dec=0, show_mean=True)

# ---- 直方 + KDE + 毯子图（有界数据必须 cut=True）----
vk.hist(ax, vals, bins="fd", kde=True, rug=True, cut=True,
        unit="分", dec=0, median_line=True)

# ---- 多组密度叠图（2–6 组）----
vk.kde_overlay(ax, groups, unit="成绩（分）", bw_adjust=1.0)
# 曲线高度是密度，不能读成人数；副标题写 bw_adjust

# ---- 山脊图（5–30 组，必须有自然顺序）----
vk.ridge(ax, {"2019": a, "2020": b, "2021": c, "2022": d},
         unit="成绩（分）", sort=None)

# ---- 边际散点（必须用 blank 起画布）----
fig = vk.blank(17, 11.5)
vk.scatter_marginal(fig, x, y, labels=names, highlight=["上海", "西藏"],
                    label_all=False, bins=12,
                    unit_x="人均可支配收入（元）",
                    unit_y="人均消费支出（元）")
vk.finish(fig, title="……", subtitle="……", source="……", left=0.10, right=0.93)

# ---- 人口金字塔：本期实心 + 上期描边 ----
vk.population_pyramid(ax, age_groups, male, female, male_old, female_old,
                      as_share=True, old_label="2010 六普")

# ---- 累积 / 分位 / 不平等 ----
vk.ecdf(ax, groups, unit="成绩（分）", annotate_n=True)
vk.qq(ax, vals)                                  # 标准正态理论分位数
vk.lorenz(ax, [9542, 21608, 33925, 53359, 98809], unit="收入")

# ---- 叠加纪律（硬规则）----
# ① 同轴必须同单位；不同单位 → 指数化/分面，不用双轴
# ② 两组分布对照：一组实心、一组描边，不要两组都半透明
# ③ 文字/点在最上层（zorder 5–7）；箱体浅底彩边，点 alpha .4–.6
# ④ 每组写 n；副标题写 bins / bw_adjust / 口径
# ⑤ 雨云 2–6 组、山脊 5–30 组；超出就换图或拆图
```

---

## 4.7 进阶图型补充配方

> 配色一律用本技能九套配色，不照搬外部示例。

```python
# ---- 雷达图：ax 必须是 polar；轴序要写进图注 ----
ax = fig.add_subplot(gs[0, 0], projection="polar")
vk.radar(ax, ["速度","力量","耐力","技巧","防守"],
         {"甲":[8,7,6,9,5], "乙":[6,9,8,5,7]},
         normalize=False, rmax=10, ring_ticks=4)
# 指标量纲不同 → normalize=True（按轴 0—100），副标题写“各指标归一化”

# ---- 仪表盘：只做单指标快照 ----
vk.gauge(ax, 66.6, vmax=100,
         bands=[(0.6,"light"), (0.85,"sand"), (1.0,"warn")],
         unit="%", label="年度目标完成率")
# 多指标比较请改 vk.bullet；仪表盘不进论文

# ---- 多系列折线：颜色 + 点形双通道 ----
vk.multi_line(ax, years, df, unit="指数", dec=1,
              markers=["o","s","D","^"], label_ends=True)
# 2—4 条；≥5 条改 small_multiples_line

# ---- 极坐标堆积：只比同一扇区 ----
ax = fig.add_subplot(gs[0, 2], projection="polar")
vk.radial_stacked(ax, ["周一","周二","周三"], table, sort=None)
# 有序类别（星期/月份）保持自然序，别按总量重排

# ---- 竖向桑基 ----
vk.sankey(ax, [("总费用","住宿",2580), ("总费用","餐饮",1300),
               ("住宿","房租",2000), ("住宿","水电",580),
               ("餐饮","外卖",800), ("餐饮","聚餐",500)],
          orient="v", unit="元")
# 层数 ≤4、末端节点 ≤6；多了标签会自动竖排，再挤就减少层/节点

# ---- LOESS / 多项式平滑：先看形状再定模型 ----
vk.scatter(ax, x, y, fit="loess", lowess_span=0.55,
           band=True, n_boot=120)      # span 写进副标题；不外推
vk.scatter(ax, x, y, fit="poly", degree=2, band=False)   # 写阶数与 R²

# ---- KMeans + 95% 椭圆 ----
vk.cluster_scatter(ax, x, y, n_clusters=2, level=0.95,
                   standardize=True)   # k/标准化/距离写进图注；椭圆不是检验

# ---- 聚类树与聚类热图 ----
vk.dendrogram(ax, matrix, labels=names, method="ward", orientation="left")
# 变量先标准化；链接方法写图注
fig = vk.blank(17.5, 14.5)
vk.clustermap(fig, matrix, row_labels=rows, col_labels=cols,
              method="ward", annot=True, fmt="{:.1f}")
vk.finish(fig, title="……", subtitle="……", source="……",
          left=0.04, right=0.94, top_pad_in=1.18)

# ---- 词云：只做文本概览 ----
vk.wordcloud(ax, text=text, max_words=100, seed=42)
# 中文自动找 msyh.ttc；未装 wordcloud 包时自动降级为螺旋排布
# 要比较词频 → Top-N 条形图；图注写分词工具/停止词/随机种子

# ---- 分组箱线＋抖动（类别×子组）----
groups = {"A": {"组1": a1, "组2": a2}, "B": {"组1": b1, "组2": b2}}
vk.grouped_box(ax, groups, unit="响应值")
# 箱体与散点共用 dodge 位置；组数 ≤3、每组 ≥10 点

# ---- 三级树图（多级 TreeMap：大类→子类→细类）----
vk.hier_treemap(ax, labels, parents, leaf_values, unit="人")
# labels 唯一；parents 顶层写 ""；values 只给叶节点，父层自动汇总

# ---- 河流图排序：小带在外、大带居中 ----
vk.streamgraph(ax, years, table, order="interleave")

# ---- 3D 演示图不进交付 ----
# 3D 曲面/3D 瀑布/3D 柱：改 2D 热力图、分面面积图或 vk.ridge
```

---

## 5. 常用修图操作（vizkit 未封装时）

```python
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# ① 行内标注代替图例
ax.annotate("城镇", (x_last, y_last), xytext=(6, 0), textcoords="offset points",
            va="center", fontsize=8, color=col)

# ② 图内面板标题
vk.title_block(ax, "城镇（合计 34 557 元）", x=0.0, y=1.04)

# ③ 只保留左轴与底轴 + 淡网格
vk._clean(ax, grid="y", spines=("left",))

# ④ 加背景水印/参考区
ax.axvspan(x0, x1, color=vk.palette()["sand"], alpha=0.35, zorder=0)

# ⑤ 颜色条放到不挤压主体的位置（组合图里给它单独一列）
gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 0.26, 1.02], wspace=0.10)

# ⑥ 数值标签统一用窄空格千分位与真减号
vk.fmt_num(41314)          # '41 314'
vk.fmt_num(-60, 0, "元")   # '−60 元'
vk.fmt_pct(3.8, 1, signed=True)   # '+3.8%'

# ⑦ 导出
vk.save(fig, "fig.png", also_pdf=True)   # 300dpi PNG + 矢量 PDF
```

---

## 6. 从数据文件到图（典型流水线）

```python
import pandas as pd
df = pd.read_excel("data.xlsx", sheet_name="2024")

# 1) 口径检查：单位、年份、是否含汇总行
assert df["地区"].nunique() == len(df), "存在重复对象"
df = df[~df["地区"].isin(["全国", "合计"])]          # 去掉汇总行，避免双重计数

# 2) 排序（名义变量按数值降序）
df = df.sort_values("人均消费", ascending=False)

# 3) 渲染
fig, axes = vk.figure(16, 10); ax = axes[0]
vk.bar(ax, df["地区"].tolist(), df["人均消费"].tolist(), orient="h", unit="元")
vk.finish(fig, title="……", subtitle="2024 年｜单位：元/人｜全体居民｜当年价",
          source="数据来源：……，YYYY-MM-DD。")
vk.save(fig, "out/fig.png")
```

**AI 出图后必须核对四件事**（VisEval 实测 AI 的三大系统性弱点：排序错、丢行/编数、图例溢出）：

1. 点的个数/柱的根数 = 你给的行数？
2. 抽 2 个点回原表核对坐标。
3. 回归线是算出来的，还是手写的两个端点？
4. 标题、图注里有没有偷偷加入因果判断？
