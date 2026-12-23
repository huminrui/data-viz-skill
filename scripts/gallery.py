# -*- coding: utf-8 -*-
"""Gallery — 逐图验证 vizkit 的全部图型，并生成 skill 的 assets 示例。

运行：  python gallery.py            # 全部
        python gallery.py g07 g10    # 指定
输出：  ../assets/g0x_*.png
"""
import os
import sys
import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import vizkit as vk

OUT = os.path.join(HERE, "..", "assets")


def canvas(w, h, ncols=1, nrows=1):
    """建画布：返回 (fig, axes)；单图用 axes[0]。"""
    return vk.figure(w, h, nrows=nrows, ncols=ncols)
os.makedirs(OUT, exist_ok=True)

# ---------------------------------------------------------------------------
# 数据：取自公开统计公报口径（仅作示例）
# ---------------------------------------------------------------------------
CAT8 = ["食品烟酒", "居住", "交通通信", "教育文化娱乐", "医疗保健",
        "生活用品及服务", "衣着", "其他用品及服务"]
NAT8 = np.array([8411, 6263, 3976, 3189, 2547, 1547, 1521, 773], float)
URB8 = np.array([9957, 8008, 4876, 3928, 2925, 1903, 1913, 1047], float)
RUR8 = np.array([3731, 4207, 2174, 1784, 913, 947, 859, 662], float)
CPI8 = np.array([3.8, 1.5, 1.4, 1.3, 0.5, 0.1, -0.1, -1.9], float)

PROV = ["上海", "北京", "浙江", "江苏", "天津", "广东", "福建", "山东", "湖南",
        "湖北", "安徽", "江西", "西藏", "黑龙江", "云南", "贵州"]
INC = np.array([88366, 85415, 67013, 55415, 53581, 51474, 47857, 42077, 37679,
                36947, 36782, 36007, 31358, 31269, 29932, 28561], float)
EXP = np.array([52722, 49748, 45107, 37346, 35804, 35818, 33876, 25645, 26760,
                27888, 24996, 24726, 18983, 23467, 22280, 20871], float)
URBRATE = np.array([90.2, 88.2, 75.5, 76.3, 85.9, 75.9, 72.9, 66.5, 61.9, 66.8,
                    60.6, 63.6, 38.9, 67.1, 53.1, 57.1], float)
POP = np.array([2475, 2183, 6670, 8526, 1364, 12780, 4193, 10123, 6539, 5838,
                6121, 4515, 370, 3062, 4673, 3865], float)
YEAR = np.arange(2014, 2025)
INC_TS = np.array([20167, 21966, 23821, 25974, 28228, 30733, 32189, 35128, 36883,
                   39218, 41314], float)
EXP_TS = np.array([14491, 15712, 17111, 18322, 19853, 21559, 21210, 24100, 24538,
                   26796, 28227], float)

# ---------------------------------------------------------------------------
# 时间序列专题的示意数据
# ---------------------------------------------------------------------------
GDP_YEARS = np.arange(1978, 2026)
GDP_GROWTH = np.array([
    11.7, 7.6, 7.8, 5.1, 9.0, 10.8, 15.2, 13.4, 8.9, 11.7, 11.2, 4.2,
    3.9, 9.3, 14.2, 13.9, 13.1, 10.9, 10.0, 9.2, 7.8, 7.7, 8.5, 8.3,
    9.1, 10.0, 10.1, 11.4, 12.7, 14.2, 9.7, 9.4, 10.6, 9.6, 7.9, 7.8,
    7.4, 7.0, 6.8, 6.9, 6.7, 6.0, 2.2, 8.4, 3.0, 5.2, 5.0, 5.0], float)
GDP_CURRENT = 3685 * (1.131 ** np.arange(len(GDP_YEARS)))

PMI_IDX = pd.date_range("2023-07-01", periods=38, freq="MS")
PMI = np.array([
    49.3, 49.7, 50.2, 49.5, 49.4, 49.0, 49.2, 49.1, 50.8, 50.4, 49.5,
    49.5, 49.4, 49.1, 49.8, 50.1, 50.3, 50.1, 49.1, 50.2, 50.5, 49.0,
    49.5, 49.7, 49.3, 49.4, 49.8, 50.1, 50.3, 50.1, 49.1, 49.0, 50.4,
    50.5, 49.9, 50.2, 49.7, 49.8], float)
_rng = np.random.default_rng(11)
PMI_SUB = pd.DataFrame({
    "生产": PMI + _rng.normal(0.2, 0.55, len(PMI)),
    "新订单": PMI + 0.45 + _rng.normal(0, 0.55, len(PMI)),
    "原材料库存": PMI - 0.75 + _rng.normal(0, 0.5, len(PMI)),
    "从业人员": PMI - 0.30 + _rng.normal(0, 0.45, len(PMI)),
    "供应商配送时间": 50 + (PMI - 50) * 0.35 + _rng.normal(0, 0.35, len(PMI)),
}, index=PMI_IDX)

_MONTH_FACTOR = np.array([0.91, 0.88, 1.01, 0.98, 0.98, 1.11,
                          1.23, 1.22, 1.06, 0.92, 0.80, 0.90])
_AIR_T = np.arange(144)
AIR = pd.Series(
    (105 + 1.85 * _AIR_T) * _MONTH_FACTOR[_AIR_T % 12]
    + np.random.default_rng(7).normal(0, 2.0, 144),
    index=pd.date_range("1949-01-01", periods=144, freq="MS"), name="航空旅客")

Q_LABELS = ["2019Q1", "2019Q2", "2019Q3", "2019Q4", "2020Q1", "2020Q2",
            "2020Q3", "2020Q4", "2021Q1", "2021Q2", "2021Q3", "2021Q4"]
Q_AMOUNT = np.array([21.8, 24.0, 24.9, 27.0, 20.7, 25.0, 26.6, 29.6,
                     24.9, 28.3, 29.1, 32.4], float)
Q_RATE = np.array([6.4, 6.2, 6.0, 5.8, -6.8, 3.2, 4.9, 6.5,
                   18.3, 7.9, 4.9, 4.0], float)

BD_YEARS = np.array([1960, 1963, 1970, 1980, 1990, 2000, 2005, 2010,
                     2015, 2018, 2019, 2020, 2021, 2022, 2023])
BIRTH = np.array([20.9, 43.4, 33.4, 18.2, 23.3, 14.0, 12.4, 11.9,
                  12.1, 10.9, 10.5, 8.5, 7.5, 6.8, 6.4], float)
DEATH = np.array([25.4, 10.0, 7.6, 6.3, 6.7, 6.5, 6.5, 7.1,
                  7.1, 7.1, 7.1, 7.1, 7.2, 7.4, 7.9], float)

AGE_YEARS = np.arange(1960, 2026)
_x = (AGE_YEARS - 1960) / (2025 - 1960)
AGE_014 = 40.3 - 24.9 * _x ** 1.4
AGE_65 = 4.0 + 10.9 * _x ** 2.2
AGE_DF = pd.DataFrame({
    "0—14 岁": AGE_014,
    "15—64 岁": 100 - AGE_014 - AGE_65,
    "65 岁及以上": AGE_65,
}, index=AGE_YEARS)


def _save(fig, name):
    p = vk.save(fig, os.path.join(OUT, name + ".png"), also_pdf=False)
    print("[ok]", p[0])
    import matplotlib.pyplot as plt
    plt.close(fig)


# ---------------------------------------------------------------------------
def g01_bar():
    vk.use_theme("academic", palette="teal")
    fig, axes = canvas(15.5, 9.2)
    ax = axes[0]
    vk.bar(ax, CAT8, NAT8, orient="h", sort="desc", unit="元", dec=0,
           highlight=["食品烟酒", "居住"])
    vk.finish(fig, title="食品烟酒与居住两项占居民消费的一半以上",
              subtitle="2024 年｜全国居民人均消费支出八大类｜单位：元/人｜当年价名义值｜n = 8",
              source="数据来源：国家统计局《2024年居民收入和消费支出情况》，2025-01-17。"
                     "排序：按数值降序；零基线：已锁定。",
              left=0.16)
    _save(fig, "g01_sorted_bar")


def g02_grouped():
    vk.use_theme("academic", palette="teal")
    fig, axes = canvas(16, 9.6)
    ax = axes[0]
    df = pd.DataFrame({"农村": RUR8, "城镇": URB8}, index=CAT8)
    vk.grouped_bar(ax, CAT8, df, orient="h", sort=None, unit="", dec=0,
                   labels=True, series_names=["农村", "城镇"])
    vk.finish(fig, title="城镇八大类消费全面高于农村，居住差距最大",
              subtitle="2024 年｜单位：元/人｜口径：城镇 vs 农村｜当年价｜2 个系列（上限 3 个）",
              source="数据来源：国家统计局《2024年居民收入和消费支出情况》，2025-01-17。"
                     "同色系深浅区分系列，组内顺序固定。",
              left=0.16)
    _save(fig, "g02_grouped_bar")


def g03_stacked():
    vk.use_theme("academic", palette="teal")
    fig, axes = canvas(15.5, 9.2)
    ax = axes[0]
    df = pd.DataFrame([URB8, RUR8], index=["城镇", "农村"], columns=CAT8)
    vk.stacked_bar(ax, ["城镇", "农村"], df, percent=True, sort=None, totals=True,
                   unit="元", dec=0, min_share=0.062)
    vk.finish(fig, title="农村消费结构更偏食品烟酒，城镇更偏交通通信",
              subtitle="2024 年｜百分比堆积｜柱顶标注八大类合计（元/人）｜只比结构、不比总量",
              source="数据来源：国家统计局《2024年居民收入和消费支出情况》，2025-01-17。"
                     "百分比堆积会丢掉总量，故把合计写在柱顶。",
              left=0.10)
    _save(fig, "g03_percent_stacked")


def g04_diverging():
    vk.use_theme("academic", palette="teal")
    fig, axes = canvas(15.5, 8.6)
    ax = axes[0]
    vk.diverging_bar(ax, CAT8, CPI8, sort="desc", unit="%", dec=1)
    vk.finish(fig, title="CPI 八大类：两类下跌、六类上涨，交通通信跌得最深",
              subtitle="2024 年｜全国居民消费价格同比涨跌｜单位：%｜0 为中轴",
              source="数据来源：国家统计局《中华人民共和国2024年国民经济和社会发展统计公报》，"
                     "2025-02-28，表 2。两侧刻度对称，负值不取绝对值。",
              left=0.20)
    _save(fig, "g04_diverging_bar")


def g05_pareto():
    vk.use_theme("academic", palette="teal")
    fig, axes = canvas(16, 9.0)
    ax = axes[0]
    vk.pareto(ax, CAT8, NAT8, unit="元", dec=0)
    vk.finish(fig, title="前四类消费合计占 77.4%（关键的少数）",
              subtitle="2024 年｜全国居民人均消费支出八大类｜柱：元/人（左轴）｜线：累计占比（右轴）",
              source="数据来源：国家统计局《2024年居民收入和消费支出情况》，2025-01-17。"
                     "帕累托图要求类别互斥穷尽、数值可加；右轴仅一条累计线并已标明归属。",
              left=0.09, right=0.91)
    _save(fig, "g05_pareto")


def g06_slope_dumbbell():
    vk.use_theme("academic", palette="teal")
    fig, axes = vk.figure(21, 9.0, ncols=2)
    vk.slope(axes[0], ["第一产业", "第二产业", "第三产业"],
             ["第一产业", "第二产业", "第三产业"],
             [8.6, 43.1, 48.3], [6.8, 36.5, 56.7], dec=1, unit="%")
    axes[0].set_xticklabels(["2014", "2024"])
    axes[0].set_title("三次产业占 GDP 比重（%）", loc="left", fontsize=9,
                      fontweight="bold", pad=10)
    vk.dumbbell(axes[1], CAT8, RUR8, URB8, left_name="农村", right_name="城镇",
                sort="desc", unit="", dec=0)
    axes[1].set_title("城乡八大类消费差距（元/人）", loc="left", fontsize=9,
                      fontweight="bold", pad=10)
    vk.finish(fig, title="两个时点看变化用斜率图，两个对象看差距用哑铃图",
              subtitle="左：2014 → 2024 年占 GDP 比重｜右：2024 年城乡对比（线长 = 差额）",
              source="数据来源：国家统计局《2024年国民经济和社会发展统计公报》，2025-02-28；"
                     "2014 年比重取自 2014 年统计公报。",
              left=0.14, right=0.97, wspace=0.42)
    _save(fig, "g06_slope_dumbbell")


def g07_scatter():
    vk.use_theme("academic", palette="teal")
    fig, axes = canvas(13.6, 10.2)
    ax = axes[0]
    vk.scatter(ax, INC, EXP, labels=PROV, regline=True, band=True,
               annotate_r=True, equal=True, residual=False,
               unit_x="全体居民人均可支配收入（元）",
               unit_y="全体居民人均消费支出（元）",
               highlight=["浙江", "西藏", "北京", "上海"])
    vk.finish(fig, title="收入越高的省份，人均消费支出也越高（r = 0.98）",
              subtitle="2024 年｜16 个省（区、市）｜全体居民口径｜元/人｜各轴两端留约 7% 空白",
              source="数据来源：各省统计局 2024 年统计公报及国家统计局调查总队数据公告。"
                     "r 由本图数据计算；绘图区接近正方形，坐标轴未截断离群点。",
              left=0.13, right=0.97)
    _save(fig, "g07_scatter_regression")


def g08_bubble():
    vk.use_theme("academic", palette="teal")
    fig, axes = canvas(15.0, 10.0)
    ax = axes[0]
    vk.bubble(ax, INC, URBRATE, POP, labels=None, size_ref=[500, 5000, 13000],
              size_label="常住人口（万人）",
              unit_x="全体居民人均可支配收入（元）",
              unit_y="常住人口城镇化率（%）", dec=0)
    vk.finish(fig, title="收入越高的省份城镇化率也越高，气泡大小是人口规模",
              subtitle="2024 年｜16 省（区、市）｜气泡面积 ∝ 年末常住人口｜位置编码主信息",
              source="数据来源：各省 2024 年统计公报；城镇化率与常住人口为公报口径。"
                     "气泡按面积缩放，另给大小图例；精确比较请读位置而非面积。",
              left=0.12, right=0.93)
    _save(fig, "g08_bubble")


def g09_connected_index():
    vk.use_theme("academic", palette="teal")
    fig, axes = vk.figure(21, 9.0, ncols=2)
    vk.connected_scatter(axes[0], INC_TS, EXP_TS,
                         labels=[str(y) for y in YEAR], unit_x="人均可支配收入（元）",
                         unit_y="人均消费支出（元）", dec=0)
    axes[0].set_title("连接散点图：关系随时间移动", loc="left", fontsize=9,
                      fontweight="bold", pad=10)
    df = pd.DataFrame({"可支配收入": INC_TS, "消费支出": EXP_TS}, index=YEAR)
    vk.indexed_lines(axes[1], YEAR, df, base=0, label_ends=True)
    axes[1].set_title("指数化折线（2014 = 100）：双轴图的替代", loc="left",
                      fontsize=9, fontweight="bold", pad=10)
    vk.finish(fig, title="2014—2024 年收入与消费同步上行，2020 年出现唯一一次回落",
              subtitle="全国居民人均可支配收入与消费支出｜名义值｜单位：元",
              source="数据来源：国家统计局 2014—2024 年各年《居民收入和消费支出情况》及年度统计公报。",
              left=0.09, right=0.95, wspace=0.30)
    _save(fig, "g09_connected_indexed")


def g10_heat_splom():
    vk.use_theme("academic", palette="teal")
    fig = vk.blank(22, 9.6)
    gs = fig.add_gridspec(1, 3, width_ratios=[1.0, 0.26, 1.02], wspace=0.10)
    ax = fig.add_subplot(gs[0, 0])
    df = pd.DataFrame({"人均收入": INC, "人均消费": EXP, "城镇化率": URBRATE,
                       "常住人口": POP})
    vk.heatmap_xy(ax, df.corr(), vmin=-1, vmax=1, mask_upper=True,
                  label_fontsize=7)
    ax.set_title("相关系数矩阵（Pearson）", loc="left", fontsize=8.6,
                 fontweight="bold", pad=8)
    # SPLOM：3 个变量 → 3×3 子网格（放在第 3 列，中间一列留给 colorbar）
    inner = gs[0, 2].subgridspec(3, 3, wspace=0.18, hspace=0.18)
    axes = [fig.add_subplot(inner[i, j]) for i in range(3) for j in range(3)]
    vk.splom(fig, axes, df[["人均收入", "人均消费", "城镇化率"]], diag="hist", bins=8)
    vk.finish(fig, title="变量一多：先用热力图找线索，再用散点矩阵核对形状",
              subtitle="2024 年｜16 省｜对角线为各变量分布｜上三角为 r｜发散色板固定 −1 ~ +1",
              source="说明：相关系数由本页 16 省数据计算；热力图固定刻度且标注数字，"
                     "避免颜色分辨误差。",
              left=0.07, right=0.99)
    _save(fig, "g10_heatmap_splom")


def g11_parallel_hexbin():
    vk.use_theme("academic", palette="teal")
    fig, axes = vk.figure(21, 8.8, ncols=2)
    df = pd.DataFrame({"人均收入": INC, "人均消费": EXP, "城镇化率": URBRATE,
                       "常住人口": POP}, index=PROV)
    vk.parallel_coords(axes[0], df, color_by=pd.Series(
        ["东部" if p in ("上海", "北京", "浙江", "江苏", "天津", "广东", "福建", "山东")
         else "其他" for p in PROV], index=PROV), highlight=["上海", "西藏"])
    axes[0].set_title("平行坐标：高亮两条看清轮廓", loc="left", fontsize=9,
                      fontweight="bold", pad=8)
    rng = np.random.default_rng(3)
    x = np.concatenate([rng.normal(38, 4.4, 2600), rng.normal(55, 3.6, 2400)])
    y = np.concatenate([rng.normal(26, 3.6, 2600), rng.normal(38, 4.2, 2400)])
    vk.hexbin(axes[1], x, y, unit_x="人均可支配收入（千元）",
              unit_y="人均消费支出（千元）", gridsize=26)
    axes[1].set_title("5000 个点：分箱计数避免过度绘制", loc="left", fontsize=9,
                      fontweight="bold", pad=10)
    vk.finish(fig, title="多变量看轮廓、大数据看密度",
              subtitle="左：16 省 4 变量（各列 min–max 归一化）｜右：模拟 5000 户家庭（示例数据）",
              source="左图数据同前；右图为程序生成的示意数据，仅用于演示过度绘制的处理。",
              left=0.07, right=0.96, wspace=0.28, bottom_pad_in=0.72)
    _save(fig, "g11_parallel_hexbin")


def g12_sankey_network():
    vk.use_theme("academic", palette="teal")
    fig, axes = vk.figure(26.5, 9.4, ncols=3)
    links = [("第一产业", "农业就业", 100), ("第一产业", "农村非农就业", 30),
             ("第二产业", "制造业就业", 215), ("第二产业", "建筑业就业", 60),
             ("第三产业", "生产性服务", 180), ("第三产业", "生活性服务", 240)]
    vk.sankey(axes[0], links, unit="万人", dec=0)
    axes[0].set_title("桑基图（横向）：边宽 = 流量", loc="left", fontsize=9,
                      fontweight="bold", pad=10)
    vlinks = [("总费用", "住宿", 2580), ("总费用", "餐饮", 1300),
              ("总费用", "交通", 500), ("住宿", "房租", 2000),
              ("住宿", "水电", 580), ("餐饮", "外卖", 800),
              ("餐饮", "聚餐", 500), ("交通", "地铁", 150),
              ("交通", "打车", 350)]
    vk.sankey(axes[1], vlinks, orient="v", unit="元", dec=0)
    axes[1].set_title("桑基图（竖向）：层从上往下", loc="left", fontsize=9,
                      fontweight="bold", pad=10)
    nodes = ["上游材料", "中游制造", "下游消费", "出口", "金融", "物流"]
    edges = [("上游材料", "中游制造", 8), ("中游制造", "下游消费", 6),
             ("中游制造", "出口", 4), ("金融", "中游制造", 3),
             ("物流", "下游消费", 2.5), ("物流", "出口", 2),
             ("上游材料", "出口", 1.5), ("金融", "下游消费", 1.2)]
    vk.network(axes[2], nodes, edges, node_size=190, seed=11)
    axes[2].set_title("网络图：谁和谁相连、强度多大", loc="left", fontsize=9,
                      fontweight="bold", pad=10)
    vk.finish(fig, title="流向与连接：桑基看流量守恒，网络看关系结构",
              subtitle="三幅均为结构示意（非真实统计值）｜左：横向桑基｜中：月度开支竖向桑基",
              source="说明：桑基图要求起点与终点观测同一主题；网络图边宽编码关系强度。",
              left=0.04, right=0.985, wspace=0.14)
    _save(fig, "g12_sankey_network")


def g13_smallmult_treemap():
    vk.use_theme("academic", palette="teal")
    fig = vk.blank(22, 9.2)
    gs = fig.add_gridspec(1, 3, width_ratios=[1, 1, 1.15], wspace=0.55)
    ax_a = fig.add_subplot(gs[0, 0])
    vk.bar(ax_a, CAT8, URB8, orient="h", sort=None, unit="", dec=0,
           color="#4E8C8B")
    ax_a.set_xlim(0, 11800)
    ax_a.set_title("城镇（合计 34 557 元）", loc="left", fontsize=8.5,
                   fontweight="bold", pad=8)
    ax_b = fig.add_subplot(gs[0, 1])
    vk.bar(ax_b, CAT8, RUR8, orient="h", sort=None, unit="", dec=0,
           color="#4E8C8B")
    ax_b.set_xlim(0, 11800)
    ax_b.set_title("农村（合计 19 280 元）——同一把尺子", loc="left",
                   fontsize=8.5, fontweight="bold", pad=8)
    ax_c = fig.add_subplot(gs[0, 2])
    groups = ["基本生活"] * 4 + ["发展型"] * 4
    vk.treemap(ax_c, CAT8, URB8, groups=groups, unit="元", dec=0)
    ax_c.set_title("树图：层级概览（不用于精确比较）", loc="left", fontsize=8.5,
                   fontweight="bold", pad=8)
    vk.finish(fig, title="系列多就拆小倍数；要看层级才用树图",
              subtitle="小倍数各面板刻度必须一致（左两图同为 0—11 800 元）｜树图面积编码，仅作概览",
              source="数据来源：国家统计局《2024年居民收入和消费支出情况》，2025-01-17。"
                     "小倍数图共用刻度是硬规则，否则城乡差距会被虚线抹平。",
              left=0.13, right=0.98)
    _save(fig, "g13_smallmultiples_treemap")


def g14_flow_variants():
    vk.use_theme("academic", palette="teal")
    fig, axes = vk.figure(22, 8.6, ncols=3)
    vk.waterfall(axes[0], ["食品烟酒", "居住", "交通通信", "其他五项"],
                 [220, 150, -60, 60], unit="元", dec=0, total_label="净增")
    axes[0].set_title("瀑布图：增长从哪来", loc="left", fontsize=9,
                      fontweight="bold", pad=10)
    vk.funnel(axes[1], ["曝光", "点击", "加购", "下单", "复购"],
              [100000, 62000, 38000, 21000, 12000], unit="人", dec=0)
    axes[1].set_title("漏斗图：环节转化率", loc="left", fontsize=9,
                      fontweight="bold", pad=10)
    vk.marimekko(axes[2], ["城镇", "农村"], [34557, 19280],
                 pd.DataFrame({"食品烟酒": [9957, 3731], "居住": [8008, 4207],
                               "交通通信": [4876, 2174], "教育文娱": [3928, 1784],
                               "其他四项": [7788, 7384]}),
                 unit="元", dec=0)
    axes[2].set_title("Marimekko：宽度=规模，高度=构成", loc="left", fontsize=9,
                      fontweight="bold", pad=10)
    vk.finish(fig, title="三种「为什么 / 转化 / 构成」专用图型",
              subtitle="左：结构示意（示例数据）｜中：AARRR 漏斗（示例数据）｜右：2024 年城乡消费（真实公报值）",
              source="右图数据来源：国家统计局《2024年居民收入和消费支出情况》，2025-01-17；"
                     "左、中为演示用示例数据，不代表任何真实统计。",
              left=0.05, right=0.97, wspace=0.42)
    _save(fig, "g14_waterfall_funnel_marimekko")


def g15_composite():
    """复杂组合图：主散点 + 右残差条 + 下分布条（一张图讲完一个关系故事）。"""
    vk.use_theme("academic", palette="teal")
    fig = vk.blank(19, 11.0)
    gs = fig.add_gridspec(2, 2, width_ratios=[3.2, 1.0], height_ratios=[3.2, 1.0],
                          wspace=0.10, hspace=0.10)
    ax = fig.add_subplot(gs[0, 0])
    k, b = np.polyfit(INC, EXP, 1)
    yhat = k * INC + b
    resid = EXP - yhat
    vk.scatter(ax, INC, EXP, labels=PROV, regline=True, band=True,
               annotate_r=True, equal=False, residual=True,
               unit_x="人均可支配收入（元）", unit_y="人均消费支出（元）",
               highlight=["浙江", "西藏"])
    ax.set_xlabel("")
    ax.set_xticklabels([])
    # 残差条：独立纵轴（按残差大小排序），不与主图共享 y
    ax_res = fig.add_subplot(gs[0, 1])
    order = np.argsort(resid)
    pal = vk.palette()
    ax_res.barh(np.arange(len(order)), resid[order], height=0.62,
                color=[pal["secondary"] if r >= 0 else pal["accent"]
                       for r in resid[order]])
    ax_res.set_yticks([])
    ax_res.set_ylim(-0.8, len(order) - 0.2)
    ax_res.axvline(0, color=pal["muted"], lw=0.8)
    ax_res.set_title("残差 = 实际 − 预测（元）", loc="left", fontsize=8, pad=6)
    vk._clean(ax_res, grid="x", spines=("bottom",))
    ax_h = fig.add_subplot(gs[1, 0], sharex=ax)
    ax_h.hist(INC, bins=8, color=pal["light"], edgecolor="white", linewidth=0.6)
    ax_h.set_ylabel("省份数", fontsize=7)
    ax_h.set_xlabel("人均可支配收入（元）")
    vk._clean(ax_h, grid="y", spines=("left",))
    vk.finish(fig, title="收入与消费：关系 + 残差 + 分布，一张图讲完",
              subtitle="2024 年｜16 省｜全体居民口径｜元/人｜右侧按残差排序、下方为收入分布",
              note="读法：① 点几乎排成一条线（r 见左上）；② 线上方 = 同等收入下消费更高；"
                   "③ 西藏在趋势线下方最多；④ 残差 ≠ 原因，需额外数据验证。",
              source="数据来源：各省统计局 2024 年统计公报。回归线为最小二乘拟合，"
                     "阴影为 ±2 倍标准误；残差只说明「与其他省的模式不同」，不说明原因。",
              left=0.09, right=0.97)
    _save(fig, "g15_composite")


def g16_variants():
    """几种"少用但必须会"的图：棒棒糖、带状点图、扇图、堆积面积。"""
    vk.use_theme("academic", palette="teal")
    fig, axes = vk.figure(22, 8.4, ncols=2)
    vk.lollipop(axes[0], CAT8, NAT8, orient="h", sort="desc", unit="", dec=0)
    axes[0].set_title("棒棒糖图：精度不变、墨水更少", loc="left", fontsize=9,
                      fontweight="bold", pad=8)
    vk.dot_strip(axes[1], CAT8, NAT8, unit="", dec=0, ref=NAT8.mean())
    axes[1].set_title("带状点图：一条带看 8 类分布与排名", loc="left", fontsize=9,
                      fontweight="bold", pad=8)
    axes[1].set_ylabel("")
    vk.finish(fig, title="同类数据的两个省墨版本", subtitle="2024 年全国居民人均消费支出（元/人）",
              source="数据来源：国家统计局《2024年居民收入和消费支出情况》，2025-01-17。",
              left=0.14, right=0.98, wspace=0.30)
    _save(fig, "g16_lollipop_dotstrip")


def g17_distribution():
    """分布族四件套：直方图 / 箱线图 / 小提琴 / 蜂群图——同一组数的四个侧面。"""
    vk.use_theme("academic", palette="teal")
    rng = np.random.default_rng(20240115)
    allv = np.r_[rng.normal(61, 12, 620), rng.normal(84, 6.5, 190)]
    groups = {"甲班": rng.normal(62, 11, 96), "乙班": rng.normal(68, 7.5, 96),
              "丙班": rng.normal(65, 15, 96), "丁班": rng.normal(73, 6.0, 96)}
    fig, axes = vk.figure(21, 15.6, nrows=2, ncols=2)
    vk.hist(axes[0], allv, bins=18, kde=True, unit="分", dec=0,
            xlabel="成绩（分）", mean_line=True, median_line=True)
    axes[0].set_title("① 直方图：看形状（左偏、有高分段）", loc="left",
                         fontsize=9, fontweight="bold", pad=8)
    vk.box(axes[1], groups, unit="分", dec=0)
    axes[1].set_title("② 箱线图：看五数与离群点", loc="left", fontsize=9,
                         fontweight="bold", pad=8)
    vk.violin(axes[2], groups, unit="分", dec=0)
    axes[2].set_title("③ 小提琴图：看偏度与双峰（丙班最散）", loc="left",
                         fontsize=9, fontweight="bold", pad=8)
    vk.beeswarm(axes[3], groups, unit="分", dec=0)
    axes[3].set_title("④ 蜂群图：看样本量与堆积位置", loc="left", fontsize=9,
                         fontweight="bold", pad=8)
    vk.finish(fig, title="同一组数据，四种问法：形状 / 五数 / 密度 / 样本量",
              subtitle="图型演示｜数据为固定随机种子生成的示意值，非真实统计｜单位：分｜n = 810（含 4 班各 96）",
              note="读法：直方图能看多峰，箱线图会把它抹平；小提琴轮廓按组缩放，别把胖瘦读成人数；"
                   "蜂群图最诚实但点多就糊。",
              source="示意图，仅用于演示图型；真实研究/论文请换成官方统计口径的数据并标注来源。",
              left=0.08, right=0.98, wspace=0.22, hspace=0.42)
    _save(fig, "g17_distribution")


def g18_time_variants():
    """时间序列的两个变体：河流图（构成此消彼长）、交替图（名次换位）。"""
    vk.use_theme("academic", palette="teal")
    yrs = np.arange(2016, 2026)
    comp = pd.DataFrame({
        "殡仪馆": [58, 57, 55, 53, 51, 49, 47, 45, 43, 41],
        "公墓": [22, 23, 25, 27, 29, 31, 33, 35, 37, 39],
        "管理机构": [12, 11, 11, 10, 10, 9, 8, 8, 7, 7],
        "其他": [8, 9, 9, 10, 10, 11, 12, 12, 13, 13],
    }, index=yrs)
    rank = pd.DataFrame({
        "A 城": [3, 4, 5, 6, 7, 8], "B 城": [8, 7, 5, 4, 3, 2],
        "C 城": [1, 1, 2, 2, 3, 3], "D 城": [2, 2, 1, 1, 1, 1],
        "E 城": [5, 3, 3, 5, 6, 6], "F 城": [6, 6, 6, 7, 8, 7],
        "G 城": [4, 5, 4, 3, 2, 4], "H 城": [7, 8, 8, 8, 5, 5],
    }, index=np.arange(2019, 2025))
    fig, axes = vk.figure(21, 8.8, ncols=2)
    vk.streamgraph(axes[0], yrs, comp, order="interleave")
    axes[0].set_title("河图：构成比例的此消彼长（基线非零）", loc="left",
                      fontsize=9, fontweight="bold", pad=8)
    vk.bump(axes[1], rank.index, rank, top_n=3)
    axes[1].set_title("交替图：名次换位（1 在顶部）", loc="left", fontsize=9,
                      fontweight="bold", pad=8)
    vk.finish(fig, title="构成变迁用河流图，名次换位用交替图",
              subtitle="图型演示｜左：四类主体占比（示意）｜右：8 个对象 6 年的名次（示意）",
              note="河流图基线在中间，只能读厚度不能读总量；已按峰值升序再奇偶交错排序"
                   "（小带在外、大带居中）。交替图纵轴是名次，是派生量，绝对值要另配折线图。",
              source="示意图，仅用于演示图型；真实数据请用官方统计并注明来源与口径。",
              left=0.08, right=0.97, wspace=0.26)
    _save(fig, "g18_streamgraph_bump")


def g19_whole_radial():
    """局部整体与指标对比的三个替代方案：华夫饼、玫瑰图、子弹图。"""
    vk.use_theme("academic", palette="teal")
    fig = vk.blank(22, 8.8)
    gs = fig.add_gridspec(1, 3, width_ratios=[1.30, 1.00, 1.05], wspace=0.30)

    ax1 = fig.add_subplot(gs[0, 0])
    vk.waffle(ax1, {"居家": 582, "社区": 214, "机构": 137, "其他": 67}, cols=10,
              unit="", dec=0)

    months = ["%d月" % m for m in range(1, 13)]
    vals = np.array([1580, 1420, 1360, 1290, 1240, 1210,
                     1230, 1270, 1330, 1420, 1560, 1730], float)
    ax2 = fig.add_subplot(gs[0, 1], projection="polar")
    vk.radial_bar(ax2, months, vals, sort=None, unit="", dec=0, ring_ticks=3)

    ax3 = fig.add_subplot(gs[0, 2])
    vk.bullet(ax3, ["床位利用率", "火化率", "生态安葬率", "惠民补贴覆盖率"],
              [68, 59, 34, 82], targets=[75, 65, 50, 100],
              ranges=[0.6, 0.85, 1.0], unit="%", dec=0)

    vk.finish(fig, title="三个「别再用饼图和仪表盘」的替代方案",
              subtitle="图型演示｜数据为示意值，仅演示图型；单位：%、人；玫瑰图环线只作尺度参考",
              note="饼图读数靠角度（第 4 级精度），华夫饼可以数格子；仪表盘只有一根指针，"
                   "子弹图能并排比 4 个指标并挂上目标；玫瑰图的半径会被高估，类目多时优先条形图。",
              source="示意图，仅用于演示图型。",
              left=0.03, right=0.99)

    caps = ["① 华夫饼：100 格 = 100%，格子能数",
            "② 玫瑰图：12 个月，半径 = 数值（示意）",
            "③ 子弹图：实心条 = 现值，竖线 = 目标"]
    # 极坐标的圆内切于框，刻度标签会探出框顶；先把圆稍微缩小，再按刻度实际高度放面板标题
    p2 = ax2.get_position()
    ax2.set_position([p2.x0, p2.y0, p2.width, p2.height * 0.90])
    fig.canvas.draw()
    rnd = fig.canvas.get_renderer()
    tops = [t.get_window_extent(renderer=rnd).transformed(fig.transFigure.inverted()).y1
            for t in ax2.get_xticklabels() if t.get_text().strip()]
    y_cap = (max(tops) if tops else p2.y1) + 0.007
    for ax, s in zip([ax1, ax2, ax3], caps):
        fig.text(ax.get_position().x0, y_cap, s, ha="left", va="bottom",
                 fontsize=9, fontweight="bold")
    _save(fig, "g19_waffle_radial_bullet")


def g20_composite_dist():
    """叠加型分布四联：直方+毯子、箱线+原始点、雨云、山脊——信息逐层加密。"""
    vk.use_theme("academic", palette="teal")
    rng = np.random.default_rng(20241111)
    bimodal = np.r_[rng.normal(52, 7, 300), rng.normal(78, 9, 220)]
    groups = {"甲班": rng.normal(62, 11, 120), "乙班": rng.normal(68, 7.5, 90),
              "丙班": rng.normal(65, 15, 150), "丁班": rng.normal(73, 6.0, 80)}
    by_year = {str(y): rng.normal(60 + (y - 2019) * 2.0, 10, 200)
               for y in range(2019, 2025)}
    fig, axes = vk.figure(21, 15.6, nrows=2, ncols=2)
    vk.hist(axes[0], bimodal, bins="fd", kde=True, rug=True, cut=True,
            unit="分", dec=0, xlabel="成绩（分）", median_line=True)
    axes[0].set_title("① 直方＋核密度＋毯子图：形状与每个观测", loc="left",
                      fontsize=9, fontweight="bold", pad=8)
    vk.box_strip(axes[1], groups, unit="分", dec=0, show_mean=True)
    axes[1].set_title("② 箱线＋原始点：五数、样本量、离群", loc="left",
                      fontsize=9, fontweight="bold", pad=8)
    vk.raincloud(axes[2], groups, unit="分", dec=0, show_mean=True)
    axes[2].set_title("③ 雨云图：形状＋五数＋原始点三合一", loc="left",
                      fontsize=9, fontweight="bold", pad=8)
    vk.ridge(axes[3], by_year, unit="成绩（分）")
    axes[3].set_title("④ 山脊图：6 年分布整体右移", loc="left",
                      fontsize=9, fontweight="bold", pad=8)
    vk.finish(fig, title="一张图能讲多少：从「只看形状」到「形状+五数+每个点」",
              subtitle="图型演示｜固定随机种子生成的示意值，非真实统计｜单位：分",
              note="叠加纪律：① 每层回答不同问题（形状/五数/样本量）；② 同轴共享尺度；"
                   "③ 文字与点永远在最上层；④ 组数 >6 改用山脊，别硬叠雨云。",
              source="示意图，仅用于演示图型；真实研究/论文请换官方统计口径并注明来源。",
              left=0.08, right=0.98, wspace=0.22, hspace=0.42)
    _save(fig, "g20_composite_dist")


def g21_special_dist():
    """特殊分布四联：人口金字塔（年份叠加）、ECDF、Q-Q、洛伦兹曲线。"""
    vk.use_theme("academic", palette="teal")
    age = ["0—4", "5—9", "10—14", "15—19", "20—24", "25—29", "30—34",
           "35—39", "40—44", "45—49", "50—54", "55—59", "60—64", "65—69",
           "70—74", "75—79", "80—84", "85+"]
    male = np.array([4097, 4802, 5120, 4890, 4520, 4700, 6210, 5600, 5450,
                     5120, 6050, 4800, 3900, 3200, 2400, 1600, 916, 610], float)
    female = np.array([3691, 4223, 4550, 4350, 4100, 4300, 6180, 5520, 5350,
                       5050, 6020, 4760, 3920, 3280, 2520, 1750, 1123, 932], float)
    rng = np.random.default_rng(77)
    cohorts = {"2010": rng.normal(58, 9, 180), "2016": rng.normal(63, 10, 180),
               "2024": rng.normal(69, 11, 180)}
    fig = vk.blank(21, 15.2)
    gs = fig.add_gridspec(2, 2, wspace=0.24, hspace=0.42)

    ax1 = fig.add_subplot(gs[0, 0])
    vk.population_pyramid(ax1, age, male, female, male * 0.92, female * 0.95,
                          as_share=True, old_label="2010 六普")
    ax1.set_title("① 人口金字塔：实心=本期，描边=上期", loc="left",
                  fontsize=9, fontweight="bold", pad=8)

    ax2 = fig.add_subplot(gs[0, 1])
    vk.ecdf(ax2, cohorts, unit="成绩（分）", annotate_n=True)
    ax2.set_title("② ECDF：不用分箱，直接读分位数", loc="left",
                  fontsize=9, fontweight="bold", pad=8)

    ax3 = fig.add_subplot(gs[1, 0])
    vk.qq(ax3, np.exp(rng.normal(3.2, 0.55, 220)))
    ax3.set_title("③ Q-Q：右上翘 = 右偏", loc="left", fontsize=9,
                  fontweight="bold", pad=8)

    ax4 = fig.add_subplot(gs[1, 1])
    vk.lorenz(ax4, [9542, 21608, 33925, 53359, 98809], unit="收入")
    ax4.set_title("④ 洛伦兹曲线：最低 60% 占 30%", loc="left", fontsize=9,
                  fontweight="bold", pad=8)

    vk.finish(fig, title="四个「形状特殊」的分布图：年龄、累积、正态检验、不平等",
              subtitle="图型演示｜人口金字塔为示意值；洛伦兹曲线用 2024 年全国五等份真实数据",
              note="读法：金字塔看年龄结构的历史；ECDF 横读分位数、竖读比例；"
                   "Q-Q 看尾部是否偏离正态；洛伦兹看曲线离对角线多远。",
              source="洛伦兹数据来源：国家统计局《2024年居民收入和消费支出情况》，"
                     "2025-01-17；其余为固定随机种子示意值。",
              left=0.07, right=0.98, wspace=0.26, hspace=0.46)
    _save(fig, "g21_special_dist")


def g22_marginal():
    """边际散点：主关系 + 上/右两个变量的分布（共享坐标轴）。"""
    vk.use_theme("academic", palette="teal")
    fig = vk.blank(17, 11.5)
    vk.scatter_marginal(fig, INC, EXP, labels=PROV,
                        highlight=["浙江", "西藏", "北京", "上海"],
                        label_all=False,
                        bins=8, unit_x="全体居民人均可支配收入（元）",
                        unit_y="全体居民人均消费支出（元）")
    vk.finish(fig, title="收入与消费：主关系 + 两个变量的边际分布",
              subtitle="2024 年｜16 省（区、市）｜上/右为边际直方图，与主图共用坐标轴",
              note="边际分布不是装饰：它同时回答「两省为什么在同一条线上」——"
                   "一个收入高、一个消费低，位置就不同。",
              source="数据来源：各省统计局 2024 年统计公报及国家统计局调查总队数据公告。",
              left=0.10, right=0.93)
    _save(fig, "g22_marginal_scatter")


def g23_time_series_core():
    """折线图的四种标准用法：参照线、对数轴、小多图、迷你图。"""
    vk.use_theme("academic", palette="teal")
    pal = vk.palette()
    fig = vk.blank(22, 11.8)
    gs = fig.add_gridspec(2, 3, height_ratios=[1, 1.05],
                          width_ratios=[1.25, 1.0, 1.12],
                          hspace=0.66, wspace=0.50)

    # ① 折线 + 荣枯线 + 关键点
    ax = fig.add_subplot(gs[0, 0])
    vk.line(ax, PMI_IDX, PMI, annotate=None)
    ax.axhline(50, color=pal["warn"], lw=1.0, ls=(0, (4, 3)), zorder=2)
    ax.text(PMI_IDX[1], 50.08, "荣枯线 50", color=pal["warn"], fontsize=7,
            va="bottom")
    lo_i, hi_i = int(np.argmin(PMI)), int(np.argmax(PMI))
    ax.annotate("最高 %.1f" % PMI[hi_i], (PMI_IDX[hi_i], PMI[hi_i]),
                xytext=(0, 9), textcoords="offset points", ha="center",
                fontsize=7, color=pal["ink"])
    ax.annotate("最低 %.1f" % PMI[lo_i], (PMI_IDX[lo_i], PMI[lo_i]),
                xytext=(0, -14), textcoords="offset points", ha="center",
                fontsize=7, color=pal["ink"])
    ax.set_ylim(48.4, 51.5)
    ax.set_title("① 折线 + 参照线（可不从 0 起）", loc="left", fontsize=9,
                 fontweight="bold", pad=8)

    # ② 对数轴：跨数量级
    ax = fig.add_subplot(gs[0, 1])
    vk.line(ax, GDP_YEARS, GDP_CURRENT, annotate=None, dec=0)
    ax.set_yscale("log")
    ax.annotate("3 685 亿元", (GDP_YEARS[0], GDP_CURRENT[0]), xytext=(4, 8),
                textcoords="offset points", ha="left", fontsize=7,
                color=pal["ink"],
                bbox=dict(facecolor="white", edgecolor="none", pad=1.2,
                          alpha=0.85))
    ax.annotate("140 万亿元", (GDP_YEARS[-1], GDP_CURRENT[-1]),
                xytext=(-2, -16), textcoords="offset points", ha="right",
                fontsize=7, color=pal["ink"],
                bbox=dict(facecolor="white", edgecolor="none", pad=1.2,
                          alpha=0.85))
    ax.text(1980, 2.2e5, "47 年约 380 倍", fontsize=7, color=pal["muted"])
    ax.set_ylabel("现价 GDP（亿元）")
    ax.set_title("② 跨数量级：对数刻度", loc="left", fontsize=9,
                 fontweight="bold", pad=8)

    # ③ 迷你图：三行指标，无坐标轴
    sub = gs[0, 2].subgridspec(3, 1, hspace=0.95)
    spark_rows = [
        ("GDP 增长率", GDP_GROWTH, "%"),
        ("出生率", np.interp(np.arange(1978, 2026),
                            [1978, 1987, 2000, 2010, 2020, 2025],
                            [18.3, 23.3, 14.0, 11.9, 8.5, 6.4]), "‰"),
        ("CO₂ 浓度", 336 + 1.86 * np.arange(48), "ppm"),
    ]
    for i, (lab, vals, u) in enumerate(spark_rows):
        axs = fig.add_subplot(sub[i])
        vk.sparkline(axs, vals, unit=u, dec=1, label=lab)
        if i == 0:
            axs.set_title("③ 迷你图：表格里的一行", loc="left", fontsize=9,
                          fontweight="bold", pad=16)

    # ④ 小多图：5 条线拆成 5 格，共用 y 刻度
    sub2 = gs[1, :].subgridspec(1, 5, wspace=0.30)
    axes = [fig.add_subplot(sub2[0, i]) for i in range(5)]
    vk.small_multiples_line(fig, axes, PMI_IDX, PMI_SUB, dec=1)
    axes[0].set_title("④ " + str(PMI_SUB.columns[0]), loc="left",
                      fontsize=8.2, fontweight="bold", pad=6)

    vk.finish(fig, title="折线图的四种标准用法：参照线、对数轴、小多图、迷你图",
              subtitle="图型演示｜PMI 为示意序列；GDP 增长路径按 1978—2025 年历史大致值；"
                       "CO₂ 为示意值",
              note="折线可不从 0 起，但必须有参照线与清晰刻度；跨数量级用对数轴并写明；"
                   "5 条以上线放进小多图共用 y 尺；迷你图只读形状，不比较高度。",
              source="图型演示；PMI/GDP 路径参考国家统计局与世界银行口径，数值经平滑处理，"
                     "不作数据引用。",
              left=0.11, right=0.98, hspace=0.66)
    _save(fig, "g23_time_series_core")


def g24_seasonality():
    """季节性的两张先行图：月份子序列图 + 年×月热力图。"""
    vk.use_theme("academic", palette="teal")
    fig = vk.blank(22, 10.8)
    gs = fig.add_gridspec(1, 2, width_ratios=[1.28, 1.0], wspace=0.24)

    ax = fig.add_subplot(gs[0, 0])
    vk.month_plot(ax, AIR, unit="旅客（千人次）")
    ax.set_title("① 月份子序列图：红线=该月多年平均，段内斜率=该月趋势",
                 loc="left", fontsize=9, fontweight="bold", pad=8)

    m = pd.DataFrame({"v": AIR.values, "年": AIR.index.year,
                      "月": AIR.index.month}).pivot(index="年", columns="月",
                                                    values="v")
    ax = fig.add_subplot(gs[0, 1])
    vk.season_heatmap(ax, m, unit="千人次")
    ax.set_title("② 年×月热力图：竖读趋势、横读季节", loc="left",
                 fontsize=9, fontweight="bold", pad=8)

    vk.finish(fig, title="先确认季节真的存在：子序列图看模式，热力图看节律",
              subtitle="1949—1960 年｜国际航空旅客月均值｜单位：千人次｜示意数据",
              note="子序列图先检验“每年季节形状差不多”的假设；热力图把 12 年×12 月折成格子，"
                   "颜色只能读大概，精确值需加标注。",
              source="图型演示数据按 Box & Jenkins 航空旅客序列的结构生成，"
                     "仅用于演示图型。",
              left=0.085, right=0.98)
    _save(fig, "g24_seasonality")


def g25_decompose_forecast():
    """把季节拆开、把未来画成一片：分解四联图 + 三层扇形预测。"""
    vk.use_theme("academic", palette="teal")
    pal = vk.palette()
    fig = vk.blank(22, 13.0)
    gs = fig.add_gridspec(1, 2, width_ratios=[1.04, 1.0], wspace=0.26)

    sub = gs[0].subgridspec(4, 1, hspace=0.30)
    axes = [fig.add_subplot(sub[i]) for i in range(4)]
    vk.decompose_plot(fig, axes, AIR, model="multiplicative", period=12,
                      method="classic", unit="千人次")
    axes[0].set_title("① 乘法分解：原始 = 趋势 × 季节 × 残差", loc="left",
                      fontsize=9, fontweight="bold", pad=6)

    ax = fig.add_subplot(gs[0, 1])
    hist = AIR.loc[:"1958"]
    xf = pd.date_range("1959-01-01", "1960-12-01", freq="MS")
    k = np.arange(1, len(xf) + 1)
    base = 105 + 1.85 * (120 + k - 1)
    f = _MONTH_FACTOR[xf.month - 1]
    mid = base * f
    w = 0.015 + 0.0032 * k
    lo = [mid * (1 - w), mid * (1 - 2 * w), mid * (1 - 3 * w)]
    hi = [mid * (1 + w), mid * (1 + 2 * w), mid * (1 + 3 * w)]
    vk.fan_chart(ax, xf, mid, lo, hi, label="预测中位", actual=hist.values,
                 actual_x=hist.index)
    actual_fc = AIR.loc["1959":]
    inside = ((actual_fc.values >= lo[2]) & (actual_fc.values <= hi[2])).mean()
    ax.annotate("真实值落入 95%% 区间：%.0f%%" % (inside * 100),
                (xf[len(xf) // 2], hi[2][len(xf) // 2]), xytext=(0, 10),
                textcoords="offset points", ha="center", fontsize=7,
                color=pal["primary"],
                bbox=dict(facecolor="white", edgecolor="none", pad=1.6,
                          alpha=0.85))
    ax.legend(loc="upper left", fontsize=7, frameon=False)
    ax.set_ylabel("旅客（千人次）")
    ax.set_title("② 扇形预测：50% / 80% / 95% 三层区间", loc="left",
                 fontsize=9, fontweight="bold", pad=8)

    vk.finish(fig, title="把季节拆开、把未来画成一片：分解四联图与扇形预测",
              subtitle="1949—1960 年｜国际航空旅客月均值｜单位：千人次｜示意数据"
                       "｜分解为乘法模型",
              note="分解的读法：先看趋势，再看季节，最后找残差里的异常点；"
                   "预测只画一条线会被读成“一定会发生”，至少给一层区间。",
              source="图型演示数据按 Box & Jenkins 航空旅客序列的结构生成；"
                     "分解与预测均为示意计算，不作数据引用。",
              left=0.085, right=0.98)
    _save(fig, "g25_decompose_forecast")


def g26_ts_combo():
    """三个时间序列组合图：柱线组合、两线间填充、百分比堆积面积。"""
    vk.use_theme("academic", palette="teal")
    pal = vk.palette()
    fig = vk.blank(22, 9.8)
    gs = fig.add_gridspec(1, 3, width_ratios=[1.12, 1.0, 1.05], wspace=0.55)

    # ① 柱线组合：柱=总量，线=增速
    ax = fig.add_subplot(gs[0, 0])
    ax, ax2 = vk.column_line(ax, Q_LABELS, Q_AMOUNT, Q_RATE,
                             unit_amount="GDP（万亿元）", unit_rate="%",
                             rate_label="同比", dec_rate=1)
    ax2.annotate("18.3%（低基数）", (Q_LABELS[8], Q_RATE[8]), xytext=(10, 2),
                 textcoords="offset points", ha="left", fontsize=7,
                 color=pal["warn"])
    ax.set_xticks(np.arange(0, 12, 2))
    ax.set_xticklabels(Q_LABELS[::2])
    ax.set_title("① 柱线组合：柱=总量，线=增速", loc="left", fontsize=9,
                 fontweight="bold", pad=8)

    # ② 两线间填充：出生率 vs 死亡率，正负分段着色
    ax = fig.add_subplot(gs[0, 1])
    vk.band_area(ax, BD_YEARS, BIRTH, DEATH, segmented=True)
    ax.set_ylabel("‰")
    ax.set_xticks([1960, 1980, 2000, 2020])
    ax.annotate("出生 > 死亡", (1985, 24.5), fontsize=7, color=pal["primary"],
                ha="center")
    ax.annotate("死亡 > 出生", xy=(1961, 24), xytext=(1972, 37),
                fontsize=7, color=pal["accent"], ha="left",
                arrowprops=dict(arrowstyle="-", color=pal["accent"], lw=0.6))
    ax.set_title("② 两线间填充：出生率 vs 死亡率", loc="left", fontsize=9,
                 fontweight="bold", pad=8)

    # ③ 百分比堆积面积：年龄结构（层内直接写标签，省掉图例）
    ax = fig.add_subplot(gs[0, 2])
    vk.stacked_area(ax, AGE_YEARS, AGE_DF, percent=True, sort="sum",
                    labels=False)
    ax.text(1991, 31, "15—64 岁", color="white", fontsize=7.2, va="center")
    ax.text(1991, 78, "0—14 岁", color=pal["ink"], fontsize=7.2, va="center")
    ax.text(1991, 97, "65 岁及以上", color=pal["ink"], fontsize=6.6,
            va="center")
    ax.set_xticks(AGE_YEARS[::13])
    ax.set_title("③ 百分比堆积面积：年龄结构", loc="left", fontsize=9,
                 fontweight="bold", pad=8)

    vk.finish(fig, title="量与率、差与构成：三个时间序列组合图",
              subtitle="图型演示｜柱线：季度 GDP 总量与同比（示意）；"
                       "填充：出生率/死亡率（‰）；面积：年龄结构（%）",
              note="柱线组合是双轴唯一相对安全的用法：两轴颜色与系列一致，且不暗示相关；"
                   "两线间填充用分段色标出正负；百分比面积只看构成、会丢总量。",
              source="图型演示；数据按国家统计局公报口径构造，经简化处理，不作数据引用。",
              left=0.055, right=0.985)
    _save(fig, "g26_ts_combo")


def g27_part_to_whole():
    """局部整体专题：圆环、华夫饼、百分比堆积、树图、马赛克、旭日。"""
    vk.use_theme("academic", palette="ink")
    fig = vk.blank(24, 13.5)
    gs = fig.add_gridspec(2, 3, wspace=0.34, hspace=0.62)

    # ① 圆环：前五大＋其他，中心放总量
    ax = fig.add_subplot(gs[0, 0])
    parts = {"食品烟酒": 8411, "居住": 6263, "交通通信": 3976,
             "教育文化娱乐": 3189, "医疗保健": 2547,
             "生活用品及服务": 1547, "衣着": 1521, "其他用品及服务": 773}
    vk.pie(ax, parts, hole=0.44, center=True, unit=" 元")
    ax.set_title("① 圆环：≤6 块，中心放总量", loc="left", fontsize=9,
                 fontweight="bold", pad=6)

    # ② 华夫饼：一格 = 1%
    ax = fig.add_subplot(gs[0, 1])
    vk.waffle(ax, {"火电": 63438, "水电": 12742, "风电": 9360,
                   "核电": 4449, "太阳能": 4191}, cols=10, legend=False,
              unit="")
    ax.text(0, -0.85, "火电 67 · 水电 14 · 风电 10 · 核电 5 · 太阳能 4",
            fontsize=7.0, color=vk.palette()["muted"], ha="left", va="top")
    ax.set_title("② 华夫饼：数格子比估角度准", loc="left", fontsize=9,
                 fontweight="bold", pad=6)

    # ③ 百分比堆积：50% 参考线、只标首尾
    ax = fig.add_subplot(gs[0, 2])
    years = [2013, 2018, 2022, 2024]
    tab = pd.DataFrame({"第一产业": [8.6, 7.5, 7.3, 7.0],
                        "第二产业": [43.9, 40.5, 38.3, 36.4],
                        "第三产业": [46.1, 51.6, 53.3, 56.8]},
                       index=years)
    vk.stacked_bar(ax, years, tab, percent=True, ref_line=50,
                   label_mode="ends", totals=False, legend=False, dec=1)
    ax.legend(loc="upper left", bbox_to_anchor=(0.0, 1.0), ncol=3,
              frameon=False, fontsize=6.6, handlelength=1.1,
              columnspacing=0.9, borderaxespad=0.1)
    ax.set_title("③ 百分比堆积：50% 线看过半", loc="left", fontsize=9,
                 fontweight="bold", pad=6)

    # ④ 树图：面积 = 份额，只看结构不读数
    ax = fig.add_subplot(gs[1, 0])
    names = ["制造业", "其他行业", "批发零售", "农林牧渔", "金融业", "建筑业",
             "房地产", "信息传输", "交通运输", "租赁商务", "住宿餐饮"]
    vals = [334881, 232676, 139192, 96976, 96956, 88863, 84047, 63958,
            59045, 56941, 24894]
    vk.treemap(ax, names, vals, unit="亿元")
    ax.set_title("④ 树图：层级看结构，不读倍数", loc="left", fontsize=9,
                 fontweight="bold", pad=6)

    # ⑤ 马赛克：宽 = 组规模，高 = 组内构成
    ax = fig.add_subplot(gs[1, 1])
    tit = pd.DataFrame([[200, 123], [119, 158], [181, 525], [212, 673]],
                       index=["一等舱", "二等舱", "三等舱", "船员"],
                       columns=["生还", "遇难"])
    vk.mosaic(ax, tit, legend=False, dec=0)
    ax.text(0.0, -0.13, "每列内：上＝生还，下＝遇难；列宽＝该舱位人数占比",
            transform=ax.transAxes, fontsize=7.0,
            color=vk.palette()["muted"], ha="left", va="top")
    ax.set_title("⑤ 马赛克：组间大小＋组内构成", loc="left", fontsize=9,
                 fontweight="bold", pad=6)

    # ⑥ 瀑布：有负分量时用它
    ax = fig.add_subplot(gs[1, 2])
    vk.waterfall(ax, ["最终消费", "资本形成", "净出口"], [4.3, 1.5, -0.6],
                 unit=" 个百分点", dec=1, total_label="GDP 增速")
    ax.set_title("⑥ 瀑布：有负分量时用它", loc="left", fontsize=9,
                 fontweight="bold", pad=6)

    vk.finish(fig,
              title="把「一个 100%」拆开：六种图形，六条不同的精度",
              subtitle="图型演示｜圆环/华夫/堆积为 2024 年全国居民消费与三次产业（示意）；"
                       "树图为 2024 年 GDP 分行业（示意）；马赛克为泰坦尼克号列联表；"
                       "瀑布为 2023 年三大需求（示意）",
              note="构成图先验互斥、完备、同号；饼图≤6 块、12 点顺时针、直接标注；"
                   "华夫饼数格子、玫瑰半径取√；树图/旭日只看结构；堆积图重点层放底部；"
                   "组间大小与组内构成同时要看时用马赛克；有负分量改瀑布图。",
              source="图型演示；数据按国家统计局公报口径构造，经简化处理，不作数据引用。",
              left=0.028, right=0.985)
    _save(fig, "g27_part_to_whole")


def g28_sunburst():
    """旭日图单独一张：同心环看层级，标签沿角度排布。"""
    vk.use_theme("academic", palette="ink")
    fig = vk.blank(14, 12)
    ax = fig.add_subplot(111, projection="polar")
    labels = ["总计", "第一产业", "第二产业", "第三产业",
              "农林牧渔", "制造业", "建筑业",
              "批发零售", "金融地产", "其他服务"]
    parents = ["", "总计", "总计", "总计", "第一产业", "第二产业", "第二产业",
               "第三产业", "第三产业", "第三产业"]
    vals = [0, 0, 0, 0, 96976, 334881, 88863, 139192, 181003, 204838]
    vk.sunburst(ax, labels, parents, vals, unit="亿元", legend=False,
                min_angle=11)
    vk.finish(fig,
              title="旭日图：内环是产业，外环是行业，只看角度不看面积",
              subtitle="2024 年 GDP 分行业（示意）｜单位：亿元｜外环半径更大，"
                       "同样的角度外环面积更大，不能按面积判重要",
              note="读旭日图只看扇区角度；要精确读数请改用条形图或表格。"
                   "父层数值由叶节点自动汇总，避免父行与子行重复相加。",
              source="图型演示；数据按国家统计局公报口径构造，经简化处理，不作数据引用。",
              left=0.04, right=0.96)
    _save(fig, "g28_sunburst")


def g29_polar_trio():
    """三种非直角图型：雷达、仪表盘、极坐标堆积。"""
    vk.use_theme("academic", palette="ink")
    fig = vk.blank(25.5, 10.0)
    gs = fig.add_gridspec(1, 3, width_ratios=[1.10, 0.88, 1.00], wspace=0.52)

    ax1 = fig.add_subplot(gs[0, 0], projection="polar")
    cats = ["速度", "力量", "耐力", "技巧", "防守", "经验"]
    vk.radar(ax1, cats, {"甲班": [82, 74, 68, 90, 66, 78],
                         "乙班": [70, 88, 80, 62, 74, 72]},
             rmax=100, ring_ticks=4)

    ax2 = fig.add_subplot(gs[0, 1])
    vk.gauge(ax2, 66.6, vmax=100,
             bands=[(0.6, "light"), (0.85, "sand"), (1.0, "warn")],
             unit="%", label="年度目标完成率")

    ax3 = fig.add_subplot(gs[0, 2], projection="polar")
    days = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    tab = pd.DataFrame({"甲": [10, 60, 50, 20, 10, 90, 30],
                        "乙": [20, 50, 10, 10, 30, 60, 50],
                        "丙": [30, 50, 20, 40, 10, 40, 50]}, index=days)
    vk.radial_stacked(ax3, days, tab, sort=None, unit="")

    vk.finish(fig, title="三种「非直角」图型：雷达、仪表盘、极坐标堆积",
              subtitle="图型演示｜数据为示意值｜雷达=6 维能力画像｜仪表盘=单指标｜"
                       "极坐标堆积=一周三类活动",
              note="雷达的轴序会改变轮廓，类别顺序必须有业务含义；仪表盘只做单指标快照，"
                   "多指标比较请用子弹图；极坐标堆积只比较同一扇区内部，跨扇区读总量会被角度放大。",
              source="示意图，仅用于演示图型；真实研究/论文请换官方口径数据并注明来源。",
              left=0.02, right=0.985)
    fig.canvas.draw()
    caps = ["① 雷达：≤6 维看轮廓", "② 仪表盘：单指标快照",
            "③ 极坐标堆积：同一扇区看构成"]
    for ax, s in zip([ax1, ax2, ax3], caps):
        fig.text(ax.get_position().x0, 0.885, s, ha="left", va="bottom",
                 fontsize=9, fontweight="bold")
    _save(fig, "g29_radar_gauge_radial")


def g30_text_tree():
    """文本词云 + 层次聚类树：词云与层次聚类树。"""
    vk.use_theme("academic", palette="forest")
    fig = vk.blank(23.5, 10.8)
    gs = fig.add_gridspec(1, 2, width_ratios=[1.10, 1.00], wspace=0.34)

    ax1 = fig.add_subplot(gs[0, 0])
    text = ("数据可视化 把 数据 变成 图表 图表 让 读者 看见 趋势 趋势 与 异常 异常 "
            "位置 长度 编码 最准 颜色 只能 分组 坐标轴 网格 来源 口径 标注 标题 结论 "
            "读者 读者 先 看 标题 再 看 单位 最后 才 看 图形 图形 图形 设计 设计 "
            "少 即是 多 去掉 装饰 留下 数据 数据 墨水")
    vk.wordcloud(ax1, text=text, max_words=18, seed=12,
                 prefer_horizontal=0.95, max_font_size=92,
                 width=1000, height=620)
    ax1.set_title("① 词云：字号只是词频概览", loc="left", fontsize=9,
                  fontweight="bold", pad=8)

    ax2 = fig.add_subplot(gs[0, 1])
    rng = np.random.default_rng(2026)
    base = rng.normal(size=(14, 5))
    base[:5] += 1.2
    base[5:9] -= 0.8
    names = ["京", "沪", "粤", "苏", "浙", "鲁", "豫", "川", "鄂", "湘",
             "闽", "皖", "赣", "滇"]
    vk.dendrogram(ax2, base, labels=names, method="ward", orientation="left")
    ax2.set_title("② 聚类树：谁和谁更像、在哪合并", loc="left", fontsize=9,
                  fontweight="bold", pad=8)

    vk.finish(fig, title="文本与结构：词云看词频概览，聚类树看相似性结构",
              subtitle="图型演示｜词云文本为示意语料｜聚类树为 14 个对象的 5 项标准化指标（示意）",
              note="词云的字号是面积编码，布局随随机种子变化，不能比较两张词云；"
                   "聚类树只说明相似性，链接方法与是否标准化会改变树形，必须写进图注。",
              source="示意图，仅用于演示图型；真实研究/论文请换真实语料/指标并注明口径。",
              left=0.03, right=0.98)
    _save(fig, "g30_wordcloud_dendrogram")


def g31_clustermap():
    """聚类热图：行列都按层次聚类重排，看块状结构。"""
    vk.use_theme("academic", palette="ink")
    rng = np.random.default_rng(88)
    data = rng.normal(size=(12, 5))
    data[:4] += 1.4          # 制造两个明显的块
    data[4:8] -= 0.9
    data = (data - data.mean(axis=0)) / data.std(axis=0, ddof=1)
    rows = ["京", "沪", "粤", "苏", "浙", "鲁", "豫", "川", "鄂", "湘", "闽", "皖"]
    cols = ["收入", "消费", "城镇化", "教育", "研发"]
    fig = vk.blank(17.5, 14.5)
    vk.clustermap(fig, data, row_labels=rows, col_labels=cols,
                  method="ward", annot=True, fmt="{:.1f}")
    vk.finish(fig, title="聚类热图：先按相似性重排，再看块状结构",
              subtitle="图型演示｜12 个对象 × 5 项指标｜各列已标准化｜颜色为相对高低，不是原始值",
              note="聚类只重排行列、不改变数值；换链接方法或不做标准化，块可能重新排列。"
                   "热力图颜色只能读大概，精确值看图注或表格。",
              source="示意数据，仅用于演示图型；真实研究/论文请换官方统计并注明口径。",
              left=0.04, right=0.94, top_pad_in=1.18)
    _save(fig, "g31_clustermap")


def g32_relation_upgrades():
    """关系族升级：LOESS 平滑、KMeans 聚类椭圆、多系列带点形折线。"""
    vk.use_theme("academic", palette="ink")
    rng = np.random.default_rng(606)
    fig, axes = vk.figure(26.0, 9.0, ncols=3)

    x = np.linspace(0, 10, 160)
    y = 3 + 0.5 * x + 0.12 * x ** 2 + rng.normal(0, 1.1, len(x))
    vk.scatter(axes[0], x, y, fit="loess", lowess_span=0.55, band=True,
               n_boot=80, annotate_r=True, equal=False,
               unit_x="投入强度", unit_y="产出指数")
    axes[0].set_title("① LOESS 平滑：先看形状再定模型", loc="left",
                      fontsize=9, fontweight="bold", pad=8)

    cx = np.r_[rng.normal(0, 1.0, 100), rng.normal(5, 1.2, 100)]
    cy = np.r_[rng.normal(0, 1.0, 100), rng.normal(4.2, 1.0, 100)]
    vk.cluster_scatter(axes[1], cx, cy, n_clusters=2, level=0.95,
                       unit_x="指标一", unit_y="指标二")
    axes[1].set_title("② KMeans + 95% 椭圆：k 是研究者定的", loc="left",
                      fontsize=9, fontweight="bold", pad=8)

    yrs = np.arange(2000, 2020)
    tab = pd.DataFrame({
        "甲": np.cumsum(rng.normal(0.25, 0.9, 20)) + 2,
        "乙": np.cumsum(rng.normal(0.10, 0.8, 20)) + 1,
        "丙": np.cumsum(rng.normal(0.32, 1.0, 20)) + 3,
    }, index=yrs)
    vk.multi_line(axes[2], yrs, tab, unit="指数", dec=1)
    axes[2].set_title("③ 多系列折线：颜色 + 点形双通道", loc="left",
                      fontsize=9, fontweight="bold", pad=8)

    vk.finish(fig, title="三处关系图升级：平滑趋势、聚类轮廓、多系列点形",
              subtitle="图型演示｜左：LOESS 与 bootstrap 带｜中：两个簇的 95% 椭圆｜右：3 条序列",
              note="LOESS 的 span 越小越贴数据、越大越平滑，副标题要写 span；"
                   "聚类前先想清楚 k 与是否标准化，椭圆不是显著性检验；"
                   "折线颜色之外补点形，黑白打印仍能区分系列。",
              source="示意数据，仅用于演示图型；真实研究/论文请注明数据来源与口径。",
              left=0.05, right=0.985, wspace=0.34)
    _save(fig, "g32_relation_upgrades")


def g33_grouped_box_hier_treemap():
    """分组箱线＋抖动与三级树图。"""
    vk.use_theme("academic", palette="forest")
    rng = np.random.default_rng(20261223)
    fig, axes = vk.figure(24.0, 10.2, ncols=2)
    groups = {"A": {"组1": rng.normal(5, 1, 100), "组2": rng.normal(2, 1, 100)},
              "B": {"组1": rng.normal(1, 1, 100), "组2": rng.normal(3, 1, 100)}}
    vk.grouped_box(axes[0], groups, unit="响应值")
    axes[0].set_title("① 分组箱线＋抖动：箱与点共用 dodge 位置", loc="left",
                      fontsize=9, fontweight="bold", pad=8)

    labels = ["零售业务", "华东区", "华南区", "华北区", "华东-1", "华东-2",
              "华南-1", "华南-2", "华北-1", "华北-2", "服务业务", "咨询",
              "运维", "咨询-1", "运维-1"]
    parents = ["", "零售业务", "零售业务", "零售业务", "华东区", "华东区",
               "华南区", "华南区", "华北区", "华北区", "", "服务业务",
               "服务业务", "咨询", "运维"]
    vals = [0, 0, 0, 0, 20, 40, 20, 40, 30, 30, 0, 0, 0, 53, 42]
    vk.hier_treemap(axes[1], labels, parents, vals, unit="人", dec=0,
                    legend=False)
    axes[1].set_title("② 多层级树图：业务线→区域→门店", loc="left",
                      fontsize=9, fontweight="bold", pad=8)

    vk.finish(fig, title="分组箱线要 dodge 对齐，多层级结构才用嵌套树图",
              subtitle="图型演示｜左：2 类×2 组、每组 100 个观测（示意）｜"
                       "右：2 条业务线→3 个区域→门店人数（示意）",
              note="分组箱线：箱体与散点必须共用同一组位置，否则点会落到相邻箱体；"
                   "每组写 n。树图：只看层级与大致面积，不用于读倍数；叶子太小会自动隐藏文字。",
              source="示意数据，仅用于演示图型；真实研究/论文请换真实数据并注明口径。",
              left=0.07, right=0.93, wspace=0.42)
    _save(fig, "g33_grouped_box_hier_treemap")


ALL = {k: v for k, v in sorted(globals().items()) if k.startswith("g") and callable(v)}

if __name__ == "__main__":
    want = sys.argv[1:] or list(ALL)
    for key in want:
        names = [n for n in ALL if n == key or n.startswith(key)]
        if not names:
            print("skip", key)
            continue
        for n in names:
            ALL[n]()
    print("done:", len(want))
