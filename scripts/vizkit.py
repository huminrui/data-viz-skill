# -*- coding: utf-8 -*-
"""
vizkit.py — 学术级统计图表工具箱（matplotlib only）
=====================================================

设计目标：让每一次绘图都自动满足"类别比较型"与"数据关系型"两类图表的作图红线，
并把复杂图型（桑基横/竖、网络、平行坐标、散点矩阵、Marey/连接散点、Marimekko、
树图、瀑布、漏斗、小倍数、雷达、仪表盘、词云、聚类树/聚类热图、LOESS、聚类散点、
极坐标堆积……）做成一行调用。时间序列专线另备：小多图折线、
迷你图、月份子序列图、经典/STL 分解、年×月与日度日历热力图、柱线组合、
两线间填充、多层扇形预测（见 references/time-series.md）。

快速开始
--------
    import sys; sys.path.insert(0, r"<skill>/scripts")
    import vizkit as vk

    vk.use_theme("academic", palette="teal")          # 字体 / 配色 / 线宽一次设定
    fig, ax = vk.figure(16, 9)                        # 16cm × 9cm
    vk.bar(ax, cats=["食品烟酒", "居住"], vals=[9957, 8008], orient="h")
    vk.finish(fig, title="城镇居民消费以食品烟酒、居住为主",
              subtitle="2024 年｜单位：元/人｜口径：全国城镇｜当年价",
              source="国家统计局《2024年居民收入和消费支出情况》，2025-01-17")
    vk.save(fig, "fig1.png")

约定
----
* 每个绘图函数第一个参数是 ``ax``（可用 :func:`figure` 得到），返回 ``ax``。
* ``sort=`` 默认对名义变量按数值排序；有序变量请显式传 ``sort=None``。
* 柱形/堆积/面积类自动锁定零基线；散点默认等比例绘图区；热力图默认固定发散刻度。
* 所有文字参数支持中文；数字与中文混排时默认 Times New Roman + 微软雅黑回退。
"""

from __future__ import annotations

import math
import os

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap, Normalize, to_rgb
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, Polygon, Rectangle, Wedge
from matplotlib.path import Path
from matplotlib.patches import PathPatch

__all__ = [
    "CM", "use_theme", "figure", "blank", "finish", "save", "palette", "series_colors",
    "seq_cmap", "div_cmap", "fmt_num", "fmt_pct", "pearson_r", "spearman_r",
    "rel_luminance", "contrast_ratio", "palette_report", "grayscale_check",
    "bar", "grouped_bar", "stacked_bar", "diverging_bar", "pareto", "lollipop",
    "dumbbell", "slope", "waterfall", "funnel", "marimekko", "treemap",
    "hier_treemap", "small_multiples_bar", "dot_strip", "bullet", "line", "multi_line",
    "indexed_lines", "fan_chart",
    "stacked_area", "streamgraph", "bump", "small_multiples_line", "sparkline",
    "month_plot", "decompose", "decompose_plot", "season_heatmap", "calendar_daily",
    "column_line", "band_area", "scatter", "bubble", "connected_scatter",
    "cluster_scatter", "hexbin", "heatmap_xy", "splom", "parallel_coords",
    "dendrogram", "clustermap", "sankey", "network",
    "hist", "box", "violin", "beeswarm", "raincloud", "box_strip", "grouped_box",
    "kde_overlay",
    "ridge", "ecdf", "qq", "lorenz", "population_pyramid", "scatter_marginal",
    "waffle", "radial_bar", "radial_stacked", "radar", "gauge",
    "pie", "sunburst", "mosaic", "composition_check", "wordcloud",
    "residual_sticks", "label_points", "title_block",
]

CM = 1 / 2.54
_MPL = mpl

# ---------------------------------------------------------------------------
# 1. 主题与字体
# ---------------------------------------------------------------------------
_FONT_STACK_TIMES = ["Times New Roman", "Microsoft YaHei", "SimHei", "SimSun"]
_FONT_STACK_SANS = ["Microsoft YaHei", "SimHei", "SimSun", "Times New Roman"]

STYLE_PRESETS = {
    # 学术论文 / 研究报告：数字用 Times，中文用雅黑，8pt 起
    "academic": dict(font=_FONT_STACK_TIMES, base=8.0, title=11.6, sub=8.2,
                     note=6.1, tick=7.0, label=7.8, value=7.2, lw=1.15,
                     axis_lw=0.55, grid_lw=0.42),
    # 汇报幻灯片：全雅黑，字号放大一档
    "deck": dict(font=_FONT_STACK_SANS, base=9.6, title=14.0, sub=10.0,
                 note=7.0, tick=8.4, label=9.2, value=8.6, lw=1.6,
                 axis_lw=0.6, grid_lw=0.5),
    # 期刊单栏 / 窄图：进一步缩小
    "paper": dict(font=_FONT_STACK_TIMES, base=7.2, title=9.6, sub=7.2,
                  note=5.6, tick=6.4, label=7.0, value=6.4, lw=1.0,
                  axis_lw=0.5, grid_lw=0.38),
}

PALETTES = {
    "teal": dict(
        cn="墨青·陶土", primary="#16514F", secondary="#4E8C8B", light="#B9CFCD",
        accent="#C0856C", sand="#E8D9C5", warn="#B23A2F", ink="#1B2B2A",
        muted="#6E7F7E", grid="#E4E9E9", bg="#FFFFFF",
        ramp=["#16514F", "#C0856C", "#4E8C8B", "#A9C6C4", "#8C6247", "#D8C3A5",
              "#2E6E68", "#B7A48F"],
    ),
    "ink": dict(
        cn="墨蓝·暖砂", primary="#1F3A5F", secondary="#5C7A99", light="#E9EEF3",
        accent="#A67C52", sand="#F2E8DA", warn="#B23A2F", ink="#2B2B2B",
        muted="#7A8394", grid="#E6E9EE", bg="#FFFFFF",
        ramp=["#1F3A5F", "#A67C52", "#5C7A99", "#B7C6D6", "#8C6A45", "#D9CBB6",
              "#33506F", "#C4B39A"],
    ),
    "forest": dict(
        cn="松绿·香槟", primary="#1F3D34", secondary="#6E8B7B", light="#E8EEE9",
        accent="#A67C52", sand="#F1E8D8", warn="#A63E30", ink="#2B2B2B",
        muted="#6F7F76", grid="#E5EAE6", bg="#FFFFFF",
        ramp=["#1F3D34", "#A67C52", "#6E8B7B", "#B9C9BC", "#8C6A45", "#E0D3BE",
              "#2F5548", "#C7B69C"],
    ),
    "burgundy": dict(
        cn="绛红·灰粉", primary="#4A2C2A", secondary="#A77B7B", light="#F0E9E4",
        accent="#B08D57", sand="#EFE3DA", warn="#8C3A2E", ink="#2B2B2B",
        muted="#8A7572", grid="#EBE4E1", bg="#FFFFFF",
        ramp=["#4A2C2A", "#B08D57", "#A77B7B", "#D8C3BF", "#7B4A45", "#E6D6CC",
              "#5E3A36", "#C9A98F"],
    ),
    "petrol": dict(
        cn="深青·陶土", primary="#1F4E5F", secondary="#5F8A8B", light="#E6EEEC",
        accent="#C0856C", sand="#F4E8DD", warn="#A8402F", ink="#22333A",
        muted="#6C8085", grid="#E4EAEA", bg="#FFFFFF",
        ramp=["#1F4E5F", "#C0856C", "#5F8A8B", "#AEC6C4", "#8E5F45", "#E5D5C6",
              "#2A6373", "#C2B09A"],
    ),
    "indigo": dict(
        cn="藏蓝·赭石", primary="#223A5E", secondary="#7A93AD", light="#E9EDF3",
        accent="#B07D4F", sand="#F2E9DA", warn="#A23B2E", ink="#2B2B2B",
        muted="#78869A", grid="#E6EAEF", bg="#FFFFFF",
        ramp=["#223A5E", "#B07D4F", "#7A93AD", "#C3CFDC", "#8A5C36", "#DFD2BF",
              "#35507A", "#C6B49B"],
    ),
    "plum": dict(
        cn="灰紫·鼠尾草", primary="#45364B", secondary="#8A9A7B", light="#ECE9EC",
        accent="#B08D57", sand="#F0E6E3", warn="#963D2E", ink="#2E2A30",
        muted="#7C7180", grid="#E8E3E7", bg="#FFFFFF",
        ramp=["#45364B", "#B08D57", "#8A9A7B", "#C9CFC0", "#6E5A62", "#E2D6CE",
              "#59465F", "#B9A18A"],
    ),
    "okabe": dict(
        cn="Okabe–Ito 色觉安全", primary="#0072B2", secondary="#56B4E9",
        light="#D5E9F5", accent="#E69F00", sand="#F7EFD9", warn="#D55E00",
        ink="#1A1A1A", muted="#6B6B6B", grid="#E6E6E6", bg="#FFFFFF",
        ramp=["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9",
              "#8C8C8C", "#000000"],
    ),
    "grey": dict(
        cn="单色灰阶", primary="#3D3D3D", secondary="#8A8A8A", light="#E8E8E8",
        accent="#B4765A", sand="#F1EDE8", warn="#9E3B2E", ink="#262626",
        muted="#7A7A7A", grid="#E6E6E6", bg="#FFFFFF",
        ramp=["#3D3D3D", "#B4765A", "#8A8A8A", "#C4C4C4", "#6E6E6E", "#DADADA",
              "#575757", "#A99080"],
    ),
}

_STATE = dict(style="academic", palette="teal", dpi=300, preset=STYLE_PRESETS["academic"])


def use_theme(style: str = "academic", palette: str = "teal", base=None,
              dpi: int = 300) -> None:
    """设定全局主题：字体、字号阶梯、线宽、配色、导出 DPI。

    style: ``academic`` | ``deck`` | ``paper``
    palette: 见 :data:`PALETTES` 的键（teal/ink/forest/burgundy/petrol/indigo/plum/okabe/grey）
    """
    if style not in STYLE_PRESETS:
        raise ValueError("style 需为 %s 之一" % list(STYLE_PRESETS))
    if palette not in PALETTES:
        raise ValueError("palette 需为 %s 之一" % list(PALETTES))
    preset = dict(STYLE_PRESETS[style])
    if base is not None:  # 等比缩放整套字号
        k = base / preset["base"]
        for key in ("base", "title", "sub", "note", "tick", "label", "value"):
            preset[key] = round(preset[key] * k, 2)
    _STATE.update(style=style, palette=palette, dpi=dpi, preset=preset)

    pal = PALETTES[palette]
    mpl.rcParams.update({
        "font.family": preset["font"],
        "font.size": preset["base"],
        "axes.unicode_minus": False,
        "figure.facecolor": pal["bg"],
        "axes.facecolor": pal["bg"],
        "savefig.facecolor": pal["bg"],
        "savefig.dpi": dpi,
        "figure.dpi": 120,
        "axes.edgecolor": pal["muted"],
        "axes.linewidth": preset["axis_lw"],
        "axes.labelcolor": pal["ink"],
        "axes.labelsize": preset["label"],
        "axes.titlesize": preset["title"],
        "axes.titleweight": "bold",
        "axes.titlecolor": pal["ink"],
        "axes.grid": False,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.prop_cycle": mpl.cycler(color=pal["ramp"]),
        "xtick.color": pal["muted"],
        "ytick.color": pal["muted"],
        "xtick.labelsize": preset["tick"],
        "ytick.labelsize": preset["tick"],
        "xtick.major.size": 0,
        "ytick.major.size": 0,
        "xtick.major.pad": 4,
        "ytick.major.pad": 4,
        "text.color": pal["ink"],
        "legend.frameon": False,
        "legend.fontsize": preset["tick"],
        "legend.handlelength": 1.1,
        "legend.handletextpad": 0.6,
        "legend.labelspacing": 0.45,
        "legend.borderpad": 0.2,
        "lines.linewidth": preset["lw"],
        "lines.solid_capstyle": "round",
        "patch.linewidth": 0.0,
        "grid.color": pal["grid"],
        "grid.linewidth": preset["grid_lw"],
        "axes.axisbelow": True,
    })


def palette(name: str | None = None) -> dict:
    """取配色字典（primary / secondary / accent / warn / ink / muted / grid / ramp）。"""
    return PALETTES[name or _STATE["palette"]]


def series_colors(n: int, name: str | None = None, ramp: bool = True,
                  grayscale_safe: bool = False) -> list:
    """取 n 个系列色；超过色板长度时自动在相邻色之间插值。

    ``grayscale_safe=True``：在色板里挑出**明度差最大**的 n 个颜色，
    用于会进黑白打印/投影/色弱场景的图（配色原则要求"灰度模式下测试配色"）。
    """
    pal = palette(name)
    base = list(pal["ramp"] if ramp else [pal["primary"], pal["secondary"], pal["accent"]])
    if grayscale_safe:
        uniq = sorted(dict.fromkeys(base), key=rel_luminance)
        # 先剔除"浅到不能当数据标记"的颜色（对比度 <3:1），再在剩下的里挑明度差最大的
        marks = [c for c in uniq if contrast_ratio(c, "#FFFFFF") >= 3.0]
        pool = marks if len(marks) >= n else uniq
        if n == 1:
            return [pool[-1]]
        if n <= len(pool):
            idx = [round(i * (len(pool) - 1) / (n - 1)) for i in range(n)]
            return [pool[i] for i in idx]
        base = pool
    if n <= len(base):
        return base[:n]
    out = list(base)
    while len(out) < n:
        i = len(out) % (len(base) - 1)
        c0, c1 = np.array(to_rgb(base[i])), np.array(to_rgb(base[i + 1]))
        out.append(tuple(0.5 * (c0 + c1)))
    return out[:n]


def seq_cmap(name: str | None = None, reverse: bool = False) -> LinearSegmentedColormap:
    """顺序色板：白 → 浅 → 中 → 主色（用于密度、量级）。"""
    pal = palette(name)
    stops = ["#FFFFFF", pal["light"], pal["secondary"], pal["primary"]]
    if reverse:
        stops = stops[::-1]
    return LinearSegmentedColormap.from_list("seq_%s" % (name or _STATE["palette"]), stops)


def div_cmap(name: str | None = None) -> LinearSegmentedColormap:
    """发散色板：负=陶土/赭石，0=近白，正=主青（相关系数、涨跌幅）。"""
    pal = palette(name)
    stops = ["#8C4A32", pal["accent"], "#F5EFE8", "#EAF0EF", pal["secondary"],
             pal["primary"]]
    return LinearSegmentedColormap.from_list("div_%s" % (name or _STATE["palette"]), stops)


# ---------------------------------------------------------------------------
# 1b. 配色体检：明度跨度、对比度、灰度可读性
# ---------------------------------------------------------------------------
def rel_luminance(color) -> float:
    """WCAG 相对亮度（0—1）；用于对比度计算。"""
    def lin(c):
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = to_rgb(color)
    return 0.2126 * lin(r) + 0.7152 * lin(g) + 0.0722 * lin(b)


def contrast_ratio(c1, c2) -> float:
    """两色的 WCAG 对比度（1—21）。文字 ≥4.5、图形 ≥3.0 才算合格。"""
    l1, l2 = rel_luminance(c1), rel_luminance(c2)
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def palette_report(colors=None, name: str | None = None, bg: str = "#FFFFFF",
                   n: int | None = None, verbose: bool = True) -> dict:
    """配色体检：明度跨度够不够？对比度过不过线？灰度下还能不能区分？

    * 明度跨度（max−min 相对亮度）过小时，读者在灰度或色弱条件下无法区分系列；
    * 每个颜色与背景的对比度应 ≥3.0（图形对象，WCAG 1.4.11），文字 ≥4.5；
    * 类目配色建议 ≤8 色，硬上限 12（人眼在不连续区域只能分辨约 6—12 种颜色）。
    """
    if colors is None:
        pal = palette(name)
        colors = series_colors(n or 8, name)
    cols = list(colors)
    lum = [rel_luminance(c) for c in cols]
    con = [contrast_ratio(c, bg) for c in cols]
    span = max(lum) - min(lum)
    ok_contrast = all(c >= 3.0 for c in con)
    report = dict(colors=cols, luminance=[round(x, 3) for x in lum],
                  contrast=[round(x, 2) for x in con],
                  span=round(span, 3), contrast_ok=ok_contrast,
                  count=len(cols), count_ok=len(cols) <= 12,
                  span_ok=span >= 0.25)
    if verbose:
        print("配色体检：%d 个颜色｜明度跨度 %.3f（建议 ≥0.25）｜最小对比度 %.2f"
              % (len(cols), span, min(con)))
        for c, l, k in zip(cols, lum, con):
            flag = "✓" if k >= 3.0 else "✗"
            print("  %-9s 亮度 %.3f  对比度 %5.2f %s" % (c, l, k, flag))
        if not report["span_ok"]:
            print("  ⚠ 明度跨度不足：灰度打印或色弱读者无法区分系列，请换更深的色或加大明度差")
        if not ok_contrast:
            print("  ⚠ 有颜色与背景对比度 <3:1：浅色只适合作背景块/区间填充，"
                  "不要用在小面积数据标记上")
        if len(cols) > 12:
            print("  ⚠ 颜色过多（>12）：人眼无法稳定区分，请合并类别或改用分面")
    return report


def grayscale_check(fig, path: str | None = None, dpi: int | None = None) -> str:
    """灰度自检：把图转成灰度另存，确认"去掉色相后仍能读懂"。

    配色原则要求"在灰度模式下测试配色方案"——若灰度下系列糊成一片，
    说明明度跨度不足，需换用明度差更大的颜色（或改用形状/直接标注区分）。
    """
    import os as _os

    from PIL import Image
    tmp = path or _os.path.join(_os.getcwd(), "_grayscale_check.png")
    dpi = dpi or _STATE["dpi"]
    fig.savefig(tmp, dpi=dpi, bbox_inches="tight", pad_inches=0.04,
                facecolor=fig.get_facecolor())
    Image.open(tmp).convert("L").save(tmp)
    return tmp


# ---------------------------------------------------------------------------
# 2. 画布、标题块、导出
# ---------------------------------------------------------------------------
def figure(w_cm: float = 16.0, h_cm: float = 9.0, nrows: int = 1, ncols: int = 1,
           **kw):
    """按厘米建立画布，返回 ``(fig, axes)``；``axes`` 永远是 1 维列表。

    推荐尺寸：单图 16×9 / 12×9；宽表 22×10；论文单栏 8.4×6.4。
    """
    fig, axes = plt.subplots(nrows, ncols, figsize=(w_cm * CM, h_cm * CM),
                             squeeze=False, **kw)
    return fig, list(axes.ravel())


def _ax_point_size(fig, pts):
    """把"点"换算成 figure 坐标（0—1），用于标题/页脚的固定行高排版。"""
    h_in = fig.get_size_inches()[1]
    return pts / (72.0 * h_in)


def _apply_margins(fig, top, bottom, left, right, wspace=None, hspace=None):
    """同时兼容 ``plt.subplots`` 与 ``add_gridspec`` 两种建轴方式的边距设置。"""
    roots = {}
    for ax in fig.axes:
        ss = ax.get_subplotspec() if hasattr(ax, "get_subplotspec") else None
        if ss is None:
            continue
        try:
            gs = ss.get_topmost_subplotspec().get_gridspec()
        except Exception:
            gs = None
        if gs is not None:
            roots[id(gs)] = gs
    if not roots:
        fig.subplots_adjust(top=top, bottom=bottom, left=left, right=right,
                            wspace=wspace, hspace=hspace)
        return
    for gs in roots.values():
        gs.update(top=top, bottom=bottom, left=left, right=right,
                  wspace=wspace, hspace=hspace)


def blank(w_cm: float = 22.0, h_cm: float = 10.0):
    """建一张**没有坐标轴**的画布，用于 ``add_gridspec`` 式的复杂组合图。

    与 :func:`figure` 的区别：``figure`` 会先放一个占满画布的 axes，组合图再用
    gridspec 加面板时会多出一层空坐标轴（默认刻度 0—1 会露出来）。
    """
    return plt.figure(figsize=(w_cm * CM, h_cm * CM))


def finish(fig, title: str | None = None, subtitle: str | None = None,
           source: str | None = None, note: str | None = None,
           left: float = 0.09, right: float = 0.98, top_pad_in: float = None,
           bottom_pad_in: float = None, wspace: float = None,
           hspace: float = None) -> None:
    """统一标题块与页脚：标题写结论、副标题写年/单位/口径、页脚写来源。

    ``title`` 只描述图上可见的事实，不写"导致/决定/拉动"等因果词。
    边距会自动为坐标轴标题、刻度标签与页脚预留空间——不要为了省版面把图压扁。
    """
    preset = _STATE["preset"]
    pal = palette()
    fig_h = fig.get_size_inches()[1]
    h_in = fig_h
    t_size = preset["title"]

    if top_pad_in is None:
        has_ax_title = any((a.get_title() or "").strip() for a in fig.axes)
        top_pad_in = 0.18 + (0.22 if has_ax_title else 0) \
            + (t_size / 72.0) * (2.05 if title else 0) \
            + (preset["sub"] / 72.0) * (1.9 if subtitle else 0)
    if title:
        fig.text(0.008, 1 - _ax_point_size(fig, 3.4), title, fontsize=t_size,
                 fontweight="bold", color=pal["ink"], ha="left", va="bottom")
    if subtitle:
        y = 1 - _ax_point_size(fig, 3.4 + t_size * 0.66)
        fig.text(0.008, y, subtitle, fontsize=preset["sub"],
                 color=pal["muted"], ha="left", va="top")

    if bottom_pad_in is None:
        has_xlabel = any((a.get_xlabel() or "").strip() for a in fig.axes)
        has_xtick = any(t.get_text().strip() for a in fig.axes
                        for t in a.get_xticklabels() if a.has_data())
        foot = (preset["note"] / 72.0) * ((2.4 if source else 0) + (2.0 if note else 0))
        bottom_pad_in = 0.10 + (0.26 if has_xlabel else (0.13 if has_xtick else 0)) + foot
    if source:
        y = _ax_point_size(fig, 4.0 + (preset["note"] * 1.55 if note else 0))
        fig.text(0.008, y, source, fontsize=preset["note"], color=pal["muted"],
                 ha="left", va="bottom", wrap=True)
    if note:
        fig.text(0.008, _ax_point_size(fig, 4.0), note, fontsize=preset["note"],
                 color=pal["muted"], ha="left", va="bottom")
    _apply_margins(fig, top=1 - top_pad_in / h_in,
                   bottom=bottom_pad_in / h_in,
                   left=left, right=right, wspace=wspace, hspace=hspace)


def save(fig, path: str, dpi: int | None = None, formats=("png",),
         also_pdf: bool = False) -> list:
    """导出图片；默认 PNG（300 dpi），``also_pdf=True`` 同时导出矢量 PDF。"""
    dpi = dpi or _STATE["dpi"]
    base, ext = os.path.splitext(path)
    outs = []
    fmts = list(formats) + (["pdf"] if also_pdf else [])
    for f in fmts:
        p = path if (f == ext.lstrip(".")) else "%s.%s" % (base or path, f)
        fig.savefig(p, dpi=dpi, bbox_inches="tight", pad_inches=0.04,
                    facecolor=fig.get_facecolor())
        outs.append(p)
    return outs


# ---------------------------------------------------------------------------
# 3. 通用小工具
# ---------------------------------------------------------------------------
def fmt_num(v, dec: int = 0, unit: str = "", space: bool = True,
            cn_unit: bool = False) -> str:
    """数字格式化：千分位用窄空格（``41 314``），可选万/亿换算。

    >>> fmt_num(41314); fmt_num(1234.5, 1); fmt_num(340000000, cn_unit=True)
    """
    if v is None or (isinstance(v, float) and math.isnan(v)):
        return "–"
    if cn_unit:
        a = abs(v)
        if a >= 1e8:
            return "%s亿%s" % (fmt_num(v / 1e8, 2, "", space), unit)
        if a >= 1e4:
            return "%s万%s" % (fmt_num(v / 1e4, 2 if a < 1e6 else 1, "", space), unit)
    sep = "\u2009" if space else ""
    s = ("{:,." + str(dec) + "f}").format(float(v)).replace(",", "\x00")
    s = s.replace("\x00", sep).replace("-", "\u2212")
    return s + ((" " + unit) if unit else "")


def fmt_pct(v, dec: int = 1, signed: bool = False) -> str:
    """百分比格式化；``signed=True`` 时正数带 + 号（发散图用）。"""
    s = ("{:." + str(dec) + "f}%").format(float(v)).replace("-", "\u2212")
    if signed and v > 0:
        s = "+" + s
    return s


def pearson_r(x, y) -> float:
    x = np.asarray(x, float); y = np.asarray(y, float)
    m = ~(np.isnan(x) | np.isnan(y))
    x, y = x[m], y[m]
    if len(x) < 3:
        return float("nan")
    return float(np.corrcoef(x, y)[0, 1])


def spearman_r(x, y) -> float:
    x = pd.Series(np.asarray(x, float)).rank()
    y = pd.Series(np.asarray(y, float)).rank()
    return pearson_r(x.values, y.values)


def _order(cats, vals, sort):
    """类别排序：名义变量默认按数值降序；有序变量传 ``sort=None`` 保持原序。"""
    cats, vals = list(cats), np.asarray(vals, float)
    if sort in (None, "none", False):
        return cats, vals
    if isinstance(sort, (list, tuple)):
        idx = [cats.index(c) for c in sort if c in cats]
        idx += [i for i in range(len(cats)) if i not in idx]
        return [cats[i] for i in idx], vals[idx]
    if sort in ("desc", "asc", True, False):
        asc = sort == "asc"
        idx = np.argsort(vals)
        if not asc:
            idx = idx[::-1]
        return [cats[i] for i in idx], vals[idx]
    return cats, vals


def _clean(ax, grid="y", spines=("left", "bottom"), tick_color=None):
    pal = palette()
    for s in ("top", "right", "left", "bottom"):
        ax.spines[s].set_visible(s in spines)
        ax.spines[s].set_color(pal["grid"])
        ax.spines[s].set_linewidth(_STATE["preset"]["axis_lw"])
    if grid in (None, "none", False):
        ax.grid(False)
    else:
        ax.grid(True, axis=grid, color=pal["grid"],
                linewidth=_STATE["preset"]["grid_lw"], zorder=0)
        ax.set_axisbelow(True)
    ax.tick_params(length=0, colors=tick_color or pal["muted"])


def _zero_line(ax, axis="x", lw=0.8):
    pal = palette()
    if axis in ("x", "both"):
        ax.axvline(0, color=pal["muted"], lw=lw, zorder=3)
    if axis in ("y", "both"):
        ax.axhline(0, color=pal["muted"], lw=lw, zorder=3)


def _date_axis(ax, x, max_ticks=6):
    """日期轴自动排版：按可用宽度选刻度密度，避免月度序列挤成一团。"""
    import matplotlib.dates as mdates
    if isinstance(x, pd.DatetimeIndex):
        idx = x
    else:
        try:
            arr = np.asarray(x)
        except Exception:
            return
        if getattr(arr, "dtype", None) is None:
            return
        # 整数型横轴（年份、期数、年龄）：不要出现 2000.0 / 2002.5 这种刻度
        if arr.dtype.kind in ("i", "u") or (
                arr.dtype.kind == "f" and np.all(np.isfinite(arr))
                and np.allclose(arr, np.round(arr))):
            finite = arr[np.isfinite(arr)]
            if len(finite) >= 2 and (finite.max() - finite.min()) >= 4:
                from matplotlib.ticker import MaxNLocator
                ax.xaxis.set_major_locator(
                    MaxNLocator(nbins=max_ticks, integer=True))
            return
        if arr.dtype.kind != "M":
            return
        idx = pd.DatetimeIndex(arr)
    if len(idx) < 2:
        return
    loc = mdates.AutoDateLocator(minticks=2, maxticks=max_ticks)
    ax.xaxis.set_major_locator(loc)
    ax.xaxis.set_major_formatter(mdates.ConciseDateFormatter(loc))


def title_block(ax, title=None, subtitle=None, x=-0.02, y=1.06, size=None):
    """给单个面板补一行"面板标题 + 补充说明"（多面板图组常用）。"""
    pal = palette()
    if title:
        ax.text(x, y, title, transform=ax.transAxes, ha="left", va="bottom",
                fontsize=size or _STATE["preset"]["label"], fontweight="bold",
                color=pal["ink"])
    if subtitle:
        ax.text(x, y - 0.055, subtitle, transform=ax.transAxes, ha="left",
                va="bottom", fontsize=_STATE["preset"]["note"], color=pal["muted"])
    return ax


# ---------------------------------------------------------------------------
# 4. 类别比较族
# ---------------------------------------------------------------------------
def bar(ax, cats, vals, orient: str = "h", sort="desc", zero: bool = True,
        labels: bool = True, label_fmt=None, unit: str = "", dec: int = 0,
        color=None, highlight=None, highlight_color=None, cmap_by_value=False,
        bar_h: float = 0.62, gap_to_label: float = 0.012, value_color=None,
        top_n=None, other_label="其他", other_color=None, ci=None):
    """柱形图 / 条形图（单一的"共尺度位置"编码，精度第 1 级）。

    * 纵向(``orient="v"``)：类别名短(2–4 字)且 ≤7–10 项时用。
    * 横向(``orient="h"``)：类别名长或 >10 项时用（不要旋转标签）。
    * 名义变量默认按数值降序；有序变量请传 ``sort=None``。
    * 柱形图零基线由 ``zero`` 强制（学术规范红线，勿关）。
    * ``highlight`` 指定要强调的一根/几根（其余转灰），颜色才真正承载信息。
    * ``top_n`` 触发 "Top N + 其他"，"其他"恒排最后且用灰色。
    """
    pal = palette()
    cats, vals = list(cats), np.asarray(vals, float)
    if top_n and len(cats) > top_n:
        cats, vals = _order(cats, vals, sort or "desc")
        rest = float(np.nansum(vals[top_n:]))
        cats = [str(c) for c in cats[:top_n]] + [other_label]
        vals = list(vals[:top_n]) + [rest]
        sort = None
    cats, vals = _order(cats, vals, sort)

    hl = set([highlight] if isinstance(highlight, str) else (highlight or []))
    if color is None:
        if cmap_by_value:
            cm = seq_cmap()
            norm = Normalize(np.nanmin(vals), np.nanmax(vals))
            colors = [cm(norm(v)) for v in vals]
        elif hl:
            colors = [highlight_color or pal["accent"] if c in hl else "#C9CFCE"
                      for c in cats]
        else:
            colors = [pal["primary"]] * len(cats)
    elif isinstance(color, str):
        colors = [color] * len(cats)
    else:
        colors = list(color)
    if other_label in cats and other_color:
        colors[cats.index(other_label)] = other_color

    fmt = label_fmt or (lambda v: fmt_num(v, dec, unit))
    if orient == "h":
        y = np.arange(len(cats))
        ax.barh(y, vals, height=bar_h, color=colors, zorder=3,
                edgecolor="none")
        ax.set_yticks(y)
        ax.set_yticklabels(cats, color=pal["ink"])
        ax.invert_yaxis()
        if zero:
            ax.set_xlim(left=min(0.0, np.nanmin(vals) * 1.02))
        span = (ax.get_xlim()[1] - ax.get_xlim()[0]) or 1.0
        if labels:
            for yi, v in zip(y, vals):
                ha = "left" if v >= 0 else "right"
                ax.text(v + (gap_to_label * span if v >= 0 else -gap_to_label * span),
                        yi, fmt(v), va="center", ha=ha,
                        fontsize=_STATE["preset"]["value"],
                        color=value_color or pal["ink"], zorder=4)
            ax.set_xlim(ax.get_xlim()[0],
                        ax.get_xlim()[1] + span * (0.10 if np.nanmax(vals) >= 0 else 0))
        _clean(ax, grid="x", spines=("bottom",))
        ax.set_ylim(len(cats) - 0.45, -0.55)
    else:
        x = np.arange(len(cats))
        ax.bar(x, vals, width=bar_h, color=colors, zorder=3, edgecolor="none")
        ax.set_xticks(x)
        ax.set_xticklabels(cats, color=pal["ink"])
        if zero:
            ax.set_ylim(bottom=min(0.0, np.nanmin(vals) * 1.05))
        top = ax.get_ylim()[1]
        if labels:
            for xi, v in zip(x, vals):
                ax.text(xi, v + top * 0.012, fmt(v), ha="center", va="bottom",
                        fontsize=_STATE["preset"]["value"],
                        color=value_color or pal["ink"], zorder=4)
            ax.set_ylim(ax.get_ylim()[0], top + abs(top) * 0.09)
        _clean(ax, grid="y", spines=("left",))
        ax.set_xlim(-0.6, len(cats) - 0.4)
    if ci is not None:
        err = np.asarray(ci, float)
        if orient == "h":
            ax.errorbar(vals, np.arange(len(cats)), xerr=err, fmt="none",
                        ecolor=pal["muted"], capsize=2, lw=0.9, zorder=4)
        else:
            ax.errorbar(np.arange(len(cats)), vals, yerr=err, fmt="none",
                        ecolor=pal["muted"], capsize=2, lw=0.9, zorder=4)
    return ax


def dot_strip(ax, cats, vals, sort="desc", unit="", dec=0, highlight=None,
              color=None, ref=None, label_ends=True):
    """带状点图：所有点画在同一行，类别多（20+）时看分布与排名最省墨。"""
    pal = palette()
    cats, vals = _order(list(cats), np.asarray(vals, float), sort)
    n = len(cats)
    y = np.full(n, 0.0)
    c = color or pal["primary"]
    hl = set([highlight] if isinstance(highlight, str) else (highlight or []))
    cols = [pal["accent"] if cat in hl else c for cat in cats]
    ax.scatter(vals, y, s=26, color=cols, alpha=0.85, zorder=3,
               edgecolor="white", linewidth=0.6)
    ax.set_yticks([])
    ax.set_ylim(-0.6, 0.6)
    if ref is not None:
        ax.axvline(ref, color=pal["muted"], lw=0.8, ls=(0, (3, 3)), zorder=2)
    if label_ends and n:
        top_i = int(np.nanargmax(vals)); bot_i = int(np.nanargmin(vals))
        for i, va in ((top_i, "bottom"), (bot_i, "bottom")):
            ax.annotate("%s %s" % (cats[i], fmt_num(vals[i], dec, unit)),
                        (vals[i], 0), xytext=(0, 8 if va == "bottom" else -10),
                        textcoords="offset points", ha="center", va=va,
                        fontsize=_STATE["preset"]["note"], color=pal["ink"])
    _clean(ax, grid="x", spines=("bottom",))
    return ax


def bullet(ax, cats, vals, targets=None, ranges=None, unit="", dec=0,
           color=None, band_h=0.78, bar_h=0.34, label_fmt=None):
    """子弹图（bullet chart）：一行一个指标 = 分档底纹 + 实心条 + 目标刻线。

    比仪表盘（gauge）好在：多个指标共用一把尺度，读的是长度不是角度，且必须零基线。
    ``ranges``：分档上界，传比例（如 ``[0.6, 0.85, 1.0]``）或绝对值；
    ``targets``：每个类目的目标/基准值，画成一条竖刻线。
    """
    pal = palette()
    cats = list(cats)
    vals = np.asarray(vals, float)
    n = len(cats)
    tg = None if targets is None else np.asarray(targets, float)
    top = float(np.nanmax(np.r_[vals, tg if tg is not None else vals]))
    if not top:
        top = 1.0
    if ranges is None:
        edges = [top * 0.6, top * 0.85, top * 1.0]
    else:
        edges = [float(e) for e in ranges]
        if max(edges) <= 1.5:
            edges = [e * top for e in edges]
    y = np.arange(n)
    shades = [pal["light"], "#E9EDEC", "#F6F7F7"]
    lo = 0.0
    for e, c in zip(edges, shades[:len(edges)]):
        ax.barh(y, max(e - lo, 0.0), left=lo, height=band_h, color=c,
                edgecolor="none", zorder=1)
        lo = e
    ax.barh(y, vals, height=bar_h, color=color or pal["primary"], zorder=3,
            edgecolor="none")
    if tg is not None:
        for yi, t in zip(y, tg):
            ax.plot([t, t], [yi - bar_h * 1.5, yi + bar_h * 1.5], color=pal["ink"],
                    lw=1.7, solid_capstyle="butt", zorder=5)
    fmt = label_fmt or (lambda v: fmt_num(v, dec, unit))
    span = top * 1.16
    for yi, v in zip(y, vals):
        base_x = v
        if tg is not None and float(tg[yi]) > v:
            base_x = float(tg[yi])
        ax.text(base_x + span * 0.012, yi, fmt(v), va="center", ha="left",
                fontsize=_STATE["preset"]["value"], color=pal["ink"], zorder=6)
    ax.set_yticks(y)
    ax.set_yticklabels(cats, color=pal["ink"])
    ax.invert_yaxis()
    ax.set_xlim(0, span)
    ax.set_ylim(n - 0.45, -0.55)
    _clean(ax, grid=None, spines=("bottom",))
    return ax


def grouped_bar(ax, cats, table, orient: str = "v", sort="desc",
                labels: bool = True, unit: str = "", dec: int = 0,
                rotate: int = 0, legend: bool = True, series_names=None):
    """分组柱形图：2 个系列最稳，最多 3 个；≥4 个请改小倍数图。

    ``table``: DataFrame（index=类别，columns=系列）或 dict{系列: 序列}。
    """
    df = _as_frame(table, cats, series_names)
    idx = list(df.index)
    if sort is not None:
        order = np.argsort(df.sum(axis=1).values)[::-1] if sort == "desc" \
            else np.argsort(df.sum(axis=1).values)
        df = df.iloc[order]
    pal = palette()
    cols = series_colors(len(df.columns))
    k = len(df.columns)
    vals2d = df.values.astype(float)
    if orient == "h":
        y = np.arange(len(df))
        h = 0.78 / k
        xmax = float(np.nanmax(vals2d))
        for i, c in enumerate(df.columns):
            off = (i - (k - 1) / 2) * h
            ax.barh(y + off, df[c].values, height=h * 0.92, color=cols[i],
                    label=str(c), zorder=3)
        if labels:
            for i, c in enumerate(df.columns):
                off = (i - (k - 1) / 2) * h
                for yi, v in zip(y, df[c].values):
                    # 组内最长的一根把数值放在条外，其余放在条内（白字），避免压到相邻条
                    if abs(v) >= np.nanmax(np.abs(vals2d[yi])) - 1e-9:
                        ax.text(v + xmax * 0.012, yi + off, fmt_num(v, dec, unit),
                                va="center", ha="left",
                                fontsize=_STATE["preset"]["note"] * 1.05,
                                color=pal["muted"])
                    else:
                        ax.text(v - xmax * 0.012, yi + off, fmt_num(v, dec, unit),
                                va="center", ha="right",
                                fontsize=_STATE["preset"]["note"] * 1.05,
                                color="white")
        ax.set_yticks(y); ax.set_yticklabels(df.index)
        ax.invert_yaxis()
        ax.set_xlim(0, xmax * 1.16)
        _clean(ax, grid="x", spines=("bottom",))
    else:
        x = np.arange(len(df))
        w = 0.78 / k
        for i, c in enumerate(df.columns):
            off = (i - (k - 1) / 2) * w
            ax.bar(x + off, df[c].values, width=w * 0.92, color=cols[i],
                   label=str(c), zorder=3)
            if labels:
                for xi, v in zip(x, df[c].values):
                    ax.text(xi + off, v, fmt_num(v, dec, unit), ha="center",
                            va="bottom", fontsize=_STATE["preset"]["note"] * 1.05,
                            color=pal["muted"], rotation=90)
        ax.set_xticks(x); ax.set_xticklabels(df.index, rotation=rotate,
                                             ha="right" if rotate else "center")
        ax.set_ylim(0, ax.get_ylim()[1] * 1.18)
        _clean(ax, grid="y", spines=("left",))
    if legend:
        ax.legend(loc="lower right" if orient == "h" else "upper right", ncol=1)
    return ax


def stacked_bar(ax, cats, table, percent: bool = False, sort="desc",
                labels: bool = True, unit: str = "", dec: int = 0,
                totals: bool = True, legend: bool = True, min_share=0.03,
                series_names=None, ref_line=None, label_mode="all",
                series_order=None):
    """堆积柱 / 百分比堆积柱。

    * 只有最底层有共同基线 —— 把最需要比较的成分放底层。
    * ``percent=True`` 会丢总量信息：请同时把总量标在柱顶（``totals``）。
    * 成分 >5 段请改小倍数图或 Marimekko。
    * ``percent=True`` 时 ``ref_line=50`` 加一条 50% 参考线，读者能立刻判断
      "哪一年某成分过半"；``label_mode="ends"`` 只标首尾两根柱，避免一片密密麻麻。
    * ``series_order`` 按成分重新排堆叠顺序：``"sum"`` 总和最大者贴底、
      ``"mean"`` 平均占比最大者贴底（百分比堆积的常用排法）、``"first"`` 按第一根柱
      的构成排；``None`` 保持输入顺序。堆叠顺序是信息，不是随手排。
    """
    df = _as_frame(table, cats, series_names)
    if series_order:
        if series_order == "sum":
            key = df.sum(axis=0)
        elif series_order == "mean":
            shares = df.div(df.sum(axis=1).replace(0, np.nan), axis=0)
            key = shares.mean(axis=0)
        elif series_order == "first":
            key = df.iloc[0]
        else:
            raise ValueError("stacked_bar: series_order 需为 sum/mean/first/None")
        df = df[key.sort_values(ascending=False).index]
    if sort is not None and not percent:
        order = np.argsort(df.sum(axis=1).values)[::-1] if sort == "desc" \
            else np.argsort(df.sum(axis=1).values)
        df = df.iloc[order]
    raw_sum = df.sum(axis=1).values
    data = df.div(df.sum(axis=1).replace(0, np.nan), axis=0) * 100 if percent \
        else df
    pal = palette()
    cols = series_colors(len(df.columns))
    x = np.arange(len(df))
    bottom = np.zeros(len(df))
    for i, c in enumerate(df.columns):
        v = data[c].values
        ax.bar(x, v, bottom=bottom, width=0.62, color=cols[i], label=str(c),
               zorder=3)
        if labels and label_mode != "none":
            for xi, (b, vv) in enumerate(zip(bottom, v)):
                if label_mode == "ends" and xi not in (0, len(v) - 1):
                    continue
                if (100 * vv / (data.values[xi].sum() or 1)) >= min_share * 100:
                    txt = ("%.1f%%" % vv) if percent else fmt_num(vv, dec, unit)
                    ax.text(xi, b + vv / 2, txt, ha="center", va="center",
                            fontsize=_STATE["preset"]["note"] * 1.05,
                            color="white")
        bottom = bottom + v
    ax.set_xticks(x)
    ax.set_xticklabels(df.index)
    if percent:
        ax.set_ylim(0, 108)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.set_yticklabels(["0", "25", "50", "75", "100%"])
        if ref_line is not None:
            ax.axhline(float(ref_line), color=pal["muted"], lw=0.85,
                       ls=(0, (4, 3)), zorder=2)
        if totals:
            for xi, s in enumerate(raw_sum):
                ax.text(xi, 102, "合计 " + fmt_num(s, dec, unit), ha="center",
                        va="bottom", fontsize=_STATE["preset"]["note"] * 1.05,
                        color=pal["ink"], fontweight="bold")
            ax.set_ylim(0, 116)
    elif totals:
        top = ax.get_ylim()[1]
        for xi, s in enumerate(raw_sum):
            ax.text(xi, s + top * 0.012, fmt_num(s, dec, unit), ha="center",
                    va="bottom", fontsize=_STATE["preset"]["note"] * 1.1,
                    color=pal["ink"], fontweight="bold")
        ax.set_ylim(0, top * 1.10)
    _clean(ax, grid="y", spines=("left",))
    if legend:
        ax.legend(loc="upper left", bbox_to_anchor=(1.01, 1.0))
    return ax


def diverging_bar(ax, cats, vals, sort="desc", unit: str = "", dec: int = 0,
                  pos_color=None, neg_color=None, labels: bool = True,
                  symmetric: bool = True, ref_label: str | None = None):
    """发散条形图：数据含正负值时必须以 0 为中轴向两侧发散、两侧同比例。

    涨跌幅 / 偏离基准 / 净值专用；禁止把负值取绝对值画成向上柱。
    """
    pal = palette()
    cats, vals = _order(list(cats), np.asarray(vals, float), sort)
    pos = pos_color or pal["primary"]
    neg = neg_color or pal["warn"]
    colors = [pos if v >= 0 else neg for v in vals]
    y = np.arange(len(cats))
    ax.barh(y, vals, height=0.62, color=colors, zorder=3)
    ax.set_yticks(y); ax.set_yticklabels(cats); ax.invert_yaxis()
    limit = np.nanmax(np.abs(vals)) * 1.42 if symmetric else None
    if limit:
        ax.set_xlim(-limit, limit)
    _zero_line(ax, "x")
    span = ax.get_xlim()[1] - ax.get_xlim()[0]
    if labels:
        for yi, v in zip(y, vals):
            txt = fmt_pct(v, dec, signed=True) if unit == "%" else fmt_num(v, dec, unit)
            ax.text(v + (span * 0.012 if v >= 0 else -span * 0.012), yi,
                    txt, va="center",
                    ha="left" if v >= 0 else "right",
                    fontsize=_STATE["preset"]["value"], color=pal["ink"])
    if ref_label:
        ax.set_xlabel(ref_label, labelpad=6)
    _clean(ax, grid="x", spines=("bottom",))
    return ax


def pareto(ax, cats, vals, unit="", dec=0, bar_color=None, line_color=None,
           threshold=80, label_bars=True, ylabel="", cum_label="累计占比（%，右轴）"):
    """帕累托图：降序条形 + 累计百分比折线（"关键的少数"）。

    唯一被允许的双轴场景：必须写清哪条线对应哪条轴，且类别互斥穷尽、
    数值可加（增长率 / 指数 / 平均数禁止做帕累托）。
    """
    pal = palette()
    cats, vals = _order(list(cats), np.asarray(vals, float), "desc")
    n = len(cats)
    x = np.arange(n)
    ax.bar(x, vals, width=0.62, color=bar_color or pal["secondary"], zorder=3)
    top = float(np.nanmax(vals))
    ax.set_ylim(0, top * 1.18)
    if label_bars:
        for xi, v in zip(x, vals):
            ax.text(xi, v + top * 0.02, fmt_num(v, dec, unit), ha="center",
                    va="bottom", fontsize=_STATE["preset"]["note"] * 1.05,
                    color=pal["ink"])
    ax.set_xticks(x)
    ax.set_xticklabels([_wrap(c, 4) for c in cats])
    if ylabel:
        ax.set_ylabel(ylabel)
    _clean(ax, grid="y", spines=("left",))

    cum = np.cumsum(vals) / np.nansum(vals) * 100
    ax2 = ax.twinx()
    ax2.plot(x, cum, color=line_color or pal["accent"], lw=1.2, marker="o",
             ms=3.2, markeredgecolor="white", markeredgewidth=0.6, zorder=5)
    ax2.set_ylim(0, 105)
    ax2.set_yticks([0, 20, 40, 60, 80, 100])
    ax2.set_yticklabels(["0", "20", "40", "60", "80", "100%"])
    ax2.spines["top"].set_visible(False)
    ax2.spines["left"].set_visible(False)
    ax2.spines["right"].set_color(line_color or pal["accent"])
    ax2.tick_params(length=0, colors=line_color or pal["accent"],
                    labelsize=_STATE["preset"]["tick"])
    ax2.set_ylabel(cum_label, color=line_color or pal["accent"],
                   fontsize=_STATE["preset"]["tick"], labelpad=8)
    for xi, c in zip(x, cum):
        ax2.annotate("%.1f%%" % c, (xi, c), xytext=(0, 7),
                     textcoords="offset points", ha="center",
                     fontsize=_STATE["preset"]["note"] * 0.95,
                     color=line_color or pal["accent"], zorder=7,
                     bbox=dict(boxstyle="round,pad=0.16", fc="white", ec="none",
                               alpha=0.72))
    if threshold:
        ax2.axhline(threshold, color=pal["muted"], lw=0.7, ls=(0, (3, 3)),
                    zorder=1)
    return ax


def lollipop(ax, cats, vals, orient="h", sort="desc", unit="", dec=0,
             color=None, highlight=None, labels=True):
    """棒棒糖图：精度同柱形图，墨水更少；20+ 类别仍清爽。"""
    pal = palette()
    cats, vals = _order(list(cats), np.asarray(vals, float), sort)
    c = color or pal["primary"]
    hl = set([highlight] if isinstance(highlight, str) else (highlight or []))
    if orient == "h":
        y = np.arange(len(cats))
        ax.hlines(y, 0, vals, color=pal["light"], lw=1.4, zorder=2)
        cs = [pal["accent"] if cc in hl else c for cc in cats]
        ax.scatter(vals, y, s=34, color=cs, zorder=3, edgecolor="white", lw=0.8)
        ax.set_yticks(y); ax.set_yticklabels(cats); ax.invert_yaxis()
        ax.set_xlim(0, np.nanmax(vals) * 1.16)
        if labels:
            for yi, v in zip(y, vals):
                ax.text(v + np.nanmax(vals) * 0.02, yi, fmt_num(v, dec, unit),
                        va="center", ha="left",
                        fontsize=_STATE["preset"]["value"], color=pal["ink"])
        _clean(ax, grid="x", spines=("bottom",))
    else:
        x = np.arange(len(cats))
        ax.vlines(x, 0, vals, color=pal["light"], lw=1.4, zorder=2)
        ax.scatter(x, vals, s=34, color=c, zorder=3, edgecolor="white", lw=0.8)
        ax.set_xticks(x); ax.set_xticklabels(cats)
        ax.set_ylim(0, np.nanmax(vals) * 1.16)
        if labels:
            for xi, v in zip(x, vals):
                ax.text(xi, v + np.nanmax(vals) * 0.02, fmt_num(v, dec, unit),
                        ha="center", va="bottom",
                        fontsize=_STATE["preset"]["value"], color=pal["ink"])
        _clean(ax, grid="y", spines=("left",))
    return ax


def dumbbell(ax, cats, left_vals, right_vals, left_name="A", right_name="B",
             sort="desc", unit="", dec=0, delta=True, left_color=None,
             right_color=None, connectors=True):
    """哑铃图：两个对象 × 多个类别，线长直接编码差距（"谁差最多"一眼可见）。"""
    pal = palette()
    lc = left_color or pal["secondary"]
    rc = right_color or pal["primary"]
    cats = list(cats)
    order = np.argsort(np.subtract(right_vals, left_vals))[::-1] if sort == "desc" \
        else np.arange(len(cats))
    cats = [cats[i] for i in order]
    lv = np.asarray(left_vals, float)[order]
    rv = np.asarray(right_vals, float)[order]
    y = np.arange(len(cats))
    if connectors:
        ax.hlines(y, np.minimum(lv, rv), np.maximum(lv, rv), color=pal["light"],
                  lw=2.2, zorder=2)
    ax.scatter(lv, y, s=40, color=lc, zorder=3, edgecolor="white", lw=0.9,
               label=left_name)
    ax.scatter(rv, y, s=40, color=rc, zorder=3, edgecolor="white", lw=0.9,
               label=right_name)
    for yi, a, b in zip(y, lv, rv):
        if delta:
            ax.text(max(a, b) + (np.nanmax(rv) - np.nanmin(lv)) * 0.03, yi,
                    fmt_num(b - a, dec, unit), va="center", ha="left",
                    fontsize=_STATE["preset"]["note"], color=pal["muted"])
    ax.set_yticks(y); ax.set_yticklabels(cats); ax.invert_yaxis()
    ax.set_xlim(np.nanmin(lv) - (np.nanmax(rv) - np.nanmin(lv)) * 0.06,
                np.nanmax(rv) + (np.nanmax(rv) - np.nanmin(lv)) * 0.30)
    _clean(ax, grid="x", spines=("bottom",))
    ax.legend(loc="lower right", ncol=2)
    return ax


def slope(ax, labels_left, labels_right, left_vals, right_vals, unit="",
          dec=1, color_up=None, color_down=None, label=True):
    """斜率图：两个时点 / 两个对象，线的倾斜方向就是结论。"""
    pal = palette()
    up = color_up or pal["primary"]
    down = color_down or pal["warn"]
    lv = np.asarray(left_vals, float)
    rv = np.asarray(right_vals, float)
    ymax = max(lv.max(), rv.max())
    ymin = min(lv.min(), rv.min())
    pad = (ymax - ymin) * 0.12
    for i in range(len(lv)):
        c = up if rv[i] >= lv[i] else down
        ax.plot([0, 1], [lv[i], rv[i]], color=c, lw=1.5, zorder=3,
                solid_capstyle="round")
        ax.scatter([0, 1], [lv[i], rv[i]], s=22, color=c, zorder=4,
                   edgecolor="white", lw=0.8)
        if label:
            ax.text(-0.045, lv[i], "%s %s" % (labels_left[i], fmt_num(lv[i], dec, unit)),
                    ha="right", va="center", fontsize=_STATE["preset"]["tick"],
                    color=pal["ink"])
            ax.text(1.045, rv[i], "%s %s" % (fmt_num(rv[i], dec, unit), labels_right[i]),
                    ha="left", va="center", fontsize=_STATE["preset"]["tick"],
                    color=pal["ink"])
    ax.set_xlim(-0.42, 1.42)
    ax.set_ylim(ymin - pad, ymax + pad)
    ax.set_xticks([0, 1])
    ax.set_xticklabels(["前期", "后期"] if isinstance(labels_left, list) else [])
    ax.set_yticks([])
    _clean(ax, grid=None, spines=("bottom",))
    return ax


def waterfall(ax, cats, deltas, unit="", dec=0, total_label="合计",
              pos_color=None, neg_color=None, labels=True):
    """瀑布图：把"起点 → 增减项 → 终点"拆开，回答"为什么变了"。"""
    pal = palette()
    pos = pos_color or pal["primary"]
    neg = neg_color or pal["warn"]
    d = np.asarray(deltas, float)
    cum = np.concatenate([[0.0], np.cumsum(d)])
    x = np.arange(len(d))
    for i, v in enumerate(d):
        bottom = cum[i] if v >= 0 else cum[i + 1]
        ax.bar(x[i], abs(v), bottom=bottom, width=0.62,
               color=pos if v >= 0 else neg, zorder=3)
        if labels:
            ax.text(x[i], max(cum[i], cum[i + 1]),
                    fmt_num(v, dec, unit), ha="center", va="bottom",
                    fontsize=_STATE["preset"]["note"], color=pal["ink"])
    ax.bar(len(d), cum[-1], width=0.62, color=pal["muted"], zorder=3)
    if labels:
        ax.text(len(d), cum[-1], fmt_num(cum[-1], dec, unit), ha="center",
                va="bottom", fontsize=_STATE["preset"]["note"],
                color=pal["ink"], fontweight="bold")
    ax.set_xticks(np.arange(len(d) + 1))
    ax.set_xticklabels(list(cats) + [total_label],
                       fontsize=_STATE["preset"]["tick"] * 0.92)
    top = max(0, max(cum)) * 1.16
    ax.set_ylim(min(0, min(cum)) * 1.1, top if top else None)
    _clean(ax, grid="y", spines=("left",))
    return ax


def funnel(ax, stages, vals, unit="", dec=0, colors=None, show_rate=True,
           show_drop=False, label_width=0.62):
    """漏斗图：转化 / 留存分析，宽度 ∝ 数值（上宽下窄，居中对称）。

    环节名与数值在左侧两行标注，环节转化率标在右侧——避免数字压在梯形上。
    """
    pal = palette()
    v = np.asarray(vals, float)
    n = len(v)
    cs = colors or series_colors(n)
    wmax = float(v.max()) or 1.0
    half = v / wmax * 0.46
    for i in range(n):
        w_top = half[i]
        w_bot = half[i + 1] if i + 1 < n else half[i]
        ax.add_patch(Polygon([(-w_top, i), (w_top, i), (w_bot, i + 1), (-w_bot, i + 1)],
                             closed=True, facecolor=cs[i % len(cs)], zorder=3))
        ax.text(-label_width, i + 0.5,
                "%s\n%s" % (stages[i], fmt_num(v[i], dec, unit)),
                ha="right", va="center", fontsize=_STATE["preset"]["label"] * 0.92,
                color=pal["ink"], fontweight="bold", linespacing=1.45)
        if show_rate and i + 1 < n:
            rate = v[i + 1] / v[i] * 100 if v[i] else np.nan
            ax.text(label_width, i + 0.5, "↓ %.1f%%" % rate, ha="left", va="center",
                    fontsize=_STATE["preset"]["note"] * 1.05, color=pal["muted"])
        if show_drop and i:
            ax.text(0, i, "−%s" % fmt_num(v[i - 1] - v[i], dec, unit), ha="center",
                    va="center", fontsize=_STATE["preset"]["note"] * 0.95,
                    color=pal["warn"],
                    bbox=dict(boxstyle="round,pad=0.18", fc="white", ec="none", alpha=0.85))
    ax.set_xlim(-1.35, 1.05)
    ax.set_ylim(n + 0.06, -0.06)
    ax.axis("off")
    return ax


def marimekko(ax, row_labels, row_sizes, comp_table, unit="", dec=0,
              gap=0.012, label_colors=None, row_label_y=-0.045):
    """Marimekko / 马赛克图：宽度=规模，高度=构成比例。

    当"总量"与"构成"必须同时出现（百分比堆积会丢掉总量）时用它。
    """
    df = _as_frame(comp_table, row_labels, None)
    sizes = np.asarray(row_sizes, float)
    order = np.argsort(sizes)[::-1]
    df = df.iloc[order]
    sizes = sizes[order]
    labels = [row_labels[i] for i in order]
    shares = df.div(df.sum(axis=1), axis=0)
    width = sizes / sizes.sum()
    pal = palette()
    cols = series_colors(len(df.columns))
    if isinstance(label_colors, dict):
        lcolors = [label_colors.get(lab, pal["ink"]) for lab in labels]
    elif isinstance(label_colors, (list, tuple)):
        lcolors = list(label_colors) + [pal["ink"]] * len(labels)
    else:
        lcolors = [label_colors or pal["ink"]] * len(labels)
    x = 0.0
    for i, lab in enumerate(labels):
        w = width[i] - gap
        bottom = 0.0
        for j, c in enumerate(df.columns):
            h = shares.iloc[i, j]
            ax.add_patch(Rectangle((x, bottom), w, h, facecolor=cols[j], zorder=3,
                                   edgecolor="white", lw=0.8))
            if h > 0.07 and w > 0.10:
                ax.text(x + w / 2, bottom + h / 2, "%.0f%%" % (h * 100),
                        ha="center", va="center", color="white",
                        fontsize=_STATE["preset"]["note"] * 1.05)
            bottom += h
        ax.text(x + w / 2, 1.015, "%.1f%%" % (width[i] * 100), ha="center",
                va="bottom", fontsize=_STATE["preset"]["note"], color=pal["muted"])
        ax.text(x + w / 2, row_label_y, "%s\n%s" % (lab, fmt_num(sizes[i], dec, unit)),
                ha="center", va="top", fontsize=_STATE["preset"]["tick"],
                color=lcolors[i], linespacing=1.35)
        x += width[i]
    ax.set_xlim(0, 1.0)
    ax.set_ylim(min(-0.20, row_label_y - 0.16), 1.10)
    ax.axis("off")
    ax.legend(handles=[Rectangle((0, 0), 1, 1, facecolor=cols[j])
                       for j in range(len(df.columns))],
              labels=[str(c) for c in df.columns], loc="upper left",
              bbox_to_anchor=(1.01, 1.0), ncol=1)
    return ax


def treemap(ax, labels, vals, groups=None, unit="", dec=0, color_by_group=True,
            pad=0.004, labelsize=None, algorithm="squarified", legend=True):
    """树图：层级结构的概览，只回答"哪块大"，不回答"大多少"。

    ``algorithm="squarified"``（默认，Bruls 2000）把矩形压成接近正方形，好比较、
    好放字，但会打乱输入顺序；``algorithm="slice_dice"`` 保留顺序、实现简单，
    却容易产生细长条——面积相同而形状差异大时，人眼判断会失准。
    多面板里组图例容易压到相邻面板时传 ``legend=False``。
    """
    pal = palette()
    labels = list(labels)
    v = np.asarray(vals, float)
    if str(algorithm).lower().replace("-", "_") in ("slice_dice", "slice_and_dice",
                                                   "slice"):
        rects = _slice_dice(v, 0.0, 0.0, 1.0, 1.0)
    else:
        rects = _squarify(v, 0.0, 0.0, 1.0, 1.0)
    if groups is None or not color_by_group:
        cm = seq_cmap()
        norm = Normalize(v.min(), v.max())
        colors = [cm(0.35 + 0.55 * norm(x)) for x in v]
    else:
        gs = list(dict.fromkeys(groups))
        gcols = series_colors(len(gs))
        colors = [gcols[gs.index(g)] for g in groups]
    for (x, y, w, h), lab, val, col in zip(rects, labels, v, colors):
        ax.add_patch(Rectangle((x + pad, y + pad), max(w - 2 * pad, 0),
                               max(h - 2 * pad, 0), facecolor=col, zorder=3,
                               edgecolor="white", lw=0.6))
        if w * h > 0.020 and w > 0.10 and h > 0.065:
            fs = (labelsize or _STATE["preset"]["note"]) * min(
                1.05, max(0.55, math.sqrt(w * h) / 0.26))
            ax.text(x + w / 2, y + h / 2,
                    "%s\n%s" % (lab, fmt_num(val, dec, unit)), ha="center",
                    va="center", color="white" if w * h > 0.05 else pal["ink"],
                    fontsize=fs, linespacing=1.35)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.set_axis_off()
    if groups is not None and color_by_group and legend:
        gs = list(dict.fromkeys(groups))
        gcols = series_colors(len(gs))
        ax.legend(handles=[Rectangle((0, 0), 1, 1, facecolor=gcols[i])
                           for i in range(len(gs))],
                  labels=[str(g) for g in gs], loc="upper left",
                  bbox_to_anchor=(1.01, 1.0))
    return ax


def hier_treemap(ax, labels, parents, values=None, unit="", dec=0,
                 algorithm="squarified", pad=0.003, labelsize=None,
                 legend=True, colors=None):
    """多层级树图（TreeMap 三级：大类 → 子类 → 细类）。

    ``labels`` / ``parents`` 与 :func:`sunburst` 同构（顶层父节点写 ``""``，
    ``values`` 只给叶节点，父层自动汇总）；矩形按层级递归切分，
    组内再按子节点面积切分。读法同普通树图：**只看结构，不读数**。
    组名过长会压到相邻组，请用短名（全称写在副标题/图注）；层级多于 3 级时优先用旭日图；
    树叶太小会自动隐藏文字。
    """
    pal = palette()
    labels = [str(x) for x in labels]
    parents = ["" if p is None or (isinstance(p, float) and np.isnan(p)) else str(p)
               for p in parents]
    n = len(labels)
    if len(set(labels)) != n:
        raise ValueError("hier_treemap: labels 必须唯一")
    idx = {lab: i for i, lab in enumerate(labels)}
    children = [[] for _ in range(n)]
    roots = []
    for i, p in enumerate(parents):
        if p in ("", "None", "nan"):
            roots.append(i)
        elif p in idx:
            children[idx[p]].append(i)
        else:
            raise ValueError("hier_treemap: 父节点 %r 不在 labels 中" % p)
    if values is None:
        values = np.ones(n)
    values = np.asarray(values, float)
    memo = {}

    def total(i):
        if i in memo:
            return memo[i]
        if not children[i]:
            v = float(values[i])
            if not np.isfinite(v) or v < 0:
                raise ValueError("hier_treemap: 叶节点数值需为非负有限值")
            memo[i] = v
            return v
        s = float(sum(total(j) for j in children[i]))
        memo[i] = s
        return s

    for r in roots:
        total(r)
    top = children[roots[0]] if len(roots) == 1 and children[roots[0]] else roots
    top_vals = [total(i) for i in top]
    if sum(top_vals) <= 0:
        raise ValueError("hier_treemap: 总和为 0，无法布局")
    if str(algorithm).lower().replace("-", "_") in ("slice_dice", "slice_and_dice",
                                                   "slice"):
        rects = _slice_dice(top_vals, 0.0, 0.0, 1.0, 1.0)
    else:
        rects = _squarify(top_vals, 0.0, 0.0, 1.0, 1.0)
    cols = colors or series_colors(len(top))
    if isinstance(cols, dict):
        cols = [cols.get(str(t), pal["secondary"]) for t in top]

    def draw(i, rect, color, depth):
        x, y, w, h = rect
        if w <= 0 or h <= 0:
            return
        if not children[i]:
            ax.add_patch(Rectangle((x + pad, y + pad),
                                   max(w - 2 * pad, 0), max(h - 2 * pad, 0),
                                   facecolor=color, edgecolor="white",
                                   lw=0.55, zorder=3 + depth))
            if w * h > 0.010 and w > 0.070 and h > 0.042:
                fs = (labelsize or _STATE["preset"]["note"]) * min(
                    1.12, max(0.52, math.sqrt(w * h) / 0.22))
                txt = labels[i]
                if w * h > 0.030:
                    txt += "\n" + fmt_num(values[i], dec, unit)
                lum = rel_luminance(color)
                ax.text(x + w / 2, y + h / 2, txt, ha="center", va="center",
                        color="white" if lum < 0.45 else pal["ink"],
                        fontsize=fs, linespacing=1.2, zorder=12)
            return
        # 组背景与组名
        ax.add_patch(Rectangle((x + pad, y + pad),
                               max(w - 2 * pad, 0), max(h - 2 * pad, 0),
                               facecolor=_lighten(color, 0.76),
                               edgecolor=_lighten(color, 0.30),
                               lw=0.9, zorder=2 + depth))
        band = 0.0
        if w > 0.10 and h > 0.075:
            band = 0.036
            ax.text(x + 2.2 * pad, y + h - 1.5 * pad,
                    "%s  %s" % (labels[i], fmt_num(total(i), dec, unit)),
                    ha="left", va="top",
                    fontsize=(_STATE["preset"]["label"] if depth == 0
                              else _STATE["preset"]["tick"]),
                    color=pal["ink"], fontweight="bold", zorder=12)
        inner_x = x + 2.2 * pad
        inner_y = y + 2.2 * pad
        inner_w = max(w - 4.4 * pad, 0)
        inner_h = max(h - band - 4.0 * pad, 0)
        ch = children[i]
        if not ch or inner_w <= 0 or inner_h <= 0:
            return
        sizes = [total(j) for j in ch]
        if str(algorithm).lower().replace("-", "_") in ("slice_dice",
                                                       "slice_and_dice", "slice"):
            sub = _slice_dice(sizes, inner_x, inner_y, inner_w, inner_h)
        else:
            sub = _squarify(sizes, inner_x, inner_y, inner_w, inner_h)
        for k, (j, r2) in enumerate(zip(ch, sub)):
            shade = 0.06 + 0.09 * (k % 4)
            draw(j, r2, _lighten(color, shade), depth + 1)

    for i, r, c in zip(top, rects, cols):
        draw(i, r, c, 0)
    ax.set_xlim(0, 1); ax.set_ylim(0, 1)
    ax.set_axis_off()
    if legend:
        ax.legend(handles=[Rectangle((0, 0), 1, 1, facecolor=cols[i])
                           for i in range(len(top))],
                  labels=[labels[i] for i in top], loc="upper left",
                  bbox_to_anchor=(1.01, 1.0),
                  fontsize=_STATE["preset"]["tick"])
    return ax


def small_multiples_bar(fig, axes, cats, table, unit="", dec=0, sort="desc",
                        color=None, title_prefix="", ncols=None):
    """小倍数柱形图：系列 ≥4 时的正解；各面板刻度必须完全一致。

    ``table``: DataFrame（index=类别，columns=面板名）。``axes``: 与面板数等长的
    axes 列表（可来自 :func:`figure`）。排序按第一个面板的数值，所有面板共用同一类别
    顺序与同一横轴范围——否则城乡/区域差距会被"自适应刻度"抹平。
    """
    pal = palette()
    df = _as_frame(table, cats, None)
    panels = list(df.columns)
    if sort is not None:
        base = df.iloc[:, 0].values
        order = np.argsort(base)[::-1] if sort == "desc" else np.argsort(base)
        df = df.iloc[order]
    vmax = float(np.nanmax(df.values))
    for i, (ax, p) in enumerate(zip(axes, panels)):
        vals = df[p].values.astype(float)
        bar(ax, list(df.index), vals, orient="h", sort=None, unit=unit, dec=dec,
            color=color or pal["secondary"], labels=True)
        ax.set_xlim(0, vmax * 1.22)
        ax.set_title(("%s%s" % (title_prefix, p)).strip(), loc="left",
                     fontsize=_STATE["preset"]["label"], fontweight="bold",
                     pad=6, color=pal["ink"])
    return axes


# ---------------------------------------------------------------------------
# 5. 趋势与时间
# ---------------------------------------------------------------------------
def line(ax, x, y, labels=None, annotate="ends", marker=False, color=None,
         unit="", dec=0, fill=False, end_label=True):
    """折线图：位置 + 斜率编码，可不从 0 起（必须标出起点）。

    横轴必须是连续量（时间、年龄）；名义类别绝不能连线。
    """
    pal = palette()
    c = color or pal["primary"]
    y = np.asarray(y, float)
    ax.plot(x, y, color=c, lw=_STATE["preset"]["lw"] * 1.25, zorder=3,
            marker="o" if marker else None, ms=3.2,
            markeredgecolor="white", markeredgewidth=0.6)
    if fill:
        ax.fill_between(x, y, y.min() - (y.max() - y.min()) * 0.1, color=c,
                        alpha=0.10, zorder=2, lw=0)
    if annotate == "ends" and len(y) and end_label:
        for idx in (0, len(y) - 1):
            ax.annotate(fmt_num(y[idx], dec, unit), (x[idx], y[idx]),
                        xytext=(0, 7), textcoords="offset points",
                        ha="center", va="bottom",
                        fontsize=_STATE["preset"]["note"], color=pal["ink"])
    if annotate not in (None, "ends") and labels is not None:
        for xi, yi, lb in zip(x, y, labels):
            ax.annotate(str(lb), (xi, yi), xytext=(0, 6),
                        textcoords="offset points", ha="center",
                        fontsize=_STATE["preset"]["note"], color=pal["muted"])
    _date_axis(ax, x)
    _clean(ax, grid="y", spines=("left",))
    return ax


def multi_line(ax, x, table, markers=None, colors=None, unit="",
               dec=1, label_ends=True, marker_every=1, highlight=None,
               legend=False, lw=None, alpha=0.95):
    """多系列折线：颜色 + 点形双通道（多数据系列图的灰度安全版）。

    2–4 条线时首选；≥5 条请改 ``small_multiples_line``。颜色之外再用点形编码
    系列，黑白打印或色觉障碍读者仍能区分；线尾直接标"系列名 数值"，省掉图例
    来回查找。``table`` 的 index 是横轴（日期会自动排刻度），一列一条线。
    """
    pal = palette()
    df = _as_frame(table, x, None)
    cols = colors or series_colors(len(df.columns))
    ms = list(markers or ["o", "s", "D", "^", "v", "P", "X", "*"])
    hl = set([highlight] if isinstance(highlight, str) else (highlight or []))
    lw = lw or _STATE["preset"]["lw"] * 1.15
    for i, c in enumerate(df.columns):
        is_hl = (not hl) or (str(c) in hl)
        col = cols[i % len(cols)] if is_hl else pal["light"]
        ax.plot(df.index, df[c].values, color=col, lw=lw,
                marker=ms[i % len(ms)], markevery=max(1, int(marker_every)),
                ms=3.4, markeredgecolor="white", markeredgewidth=0.5,
                alpha=alpha if is_hl else min(alpha, 0.75), zorder=3 if is_hl else 2)
        if label_ends:
            v = df[c].values[-1]
            ax.annotate("%s %s" % (c, fmt_num(v, dec, unit)),
                        (df.index[-1], v), xytext=(6, 0),
                        textcoords="offset points", va="center", ha="left",
                        fontsize=_STATE["preset"]["tick"],
                        color=col if is_hl else pal["muted"])
    if legend:
        ax.legend(loc="upper left", ncol=min(len(df.columns), 2))
    if unit:
        ax.set_ylabel(unit)
    _date_axis(ax, df.index)
    _clean(ax, grid="y", spines=("left",))
    return ax


def indexed_lines(ax, x, table, base=0, unit="", dec=0, label_ends=True):
    """指数化折线：把多个量纲不同的序列换算到同一把尺子上（双轴图的替代方案）。

    ``table``: DataFrame（index=时间或位置，columns=序列）。
    """
    df = _as_frame(table, x, None)
    idx = df / df.iloc[base] * 100
    pal = palette()
    cols = series_colors(len(idx.columns))
    for i, c in enumerate(idx.columns):
        ax.plot(idx.index, idx[c].values, color=cols[i], lw=_STATE["preset"]["lw"] * 1.2,
                zorder=3)
        ax.scatter([idx.index[0], idx.index[-1]],
                   [idx[c].values[0], idx[c].values[-1]], s=14, color=cols[i],
                   zorder=4, edgecolor="white", lw=0.6)
        if label_ends:
            ax.annotate("%s %s" % (c, fmt_num(idx[c].values[-1], dec)),
                        (idx.index[-1], idx[c].values[-1]), xytext=(6, 0),
                        textcoords="offset points", va="center", ha="left",
                        fontsize=_STATE["preset"]["tick"], color=cols[i])
    ax.axhline(100, color=pal["muted"], lw=0.7, ls=(0, (3, 3)), zorder=2)
    ax.set_ylabel("指数（%d = 100）%s" % (x[base] if not np.isscalar(x) else x,
                                          ("，%s" % unit) if unit else ""))
    _date_axis(ax, idx.index)
    _clean(ax, grid="y", spines=("left",))
    return ax


def fan_chart(ax, x, mid, lo, hi, color=None, label=None, unit="", dec=0,
              actual=None, actual_x=None):
    """扇形图（fan chart）：预测不是一条线，而是一片区域，越往后扇面越宽。

    ``lo`` / ``hi`` 可以是单个数组（一层区间），也可以是**由窄到宽**的数组列表
    （如 50%、80%、95% 三层），自动画成多层扇面。``actual`` 可把已观测值画在
    预测起点之前（深色实线），让"预测从哪里接上历史"一眼可见。
    """
    pal = palette()
    c = color or pal["primary"]
    def _is_bands(a):
        return (isinstance(a, (list, tuple)) and len(a) > 0
                and all(np.ndim(v) >= 1 for v in a))
    lo_list = list(lo) if _is_bands(lo) else [lo]
    hi_list = list(hi) if _is_bands(hi) else [hi]
    if len(lo_list) != len(hi_list):
        raise ValueError("fan_chart: lo 与 hi 的层数不一致")
    n = len(lo_list)
    # 由窄到宽排列；窄层（内圈）颜色最深，宽层（外圈）最浅
    alphas = np.linspace(0.30, 0.10, n) if n > 1 else [0.16]
    for k in range(n - 1, -1, -1):
        ax.fill_between(x, lo_list[k], hi_list[k], color=c,
                        alpha=float(alphas[k]), lw=0, zorder=2 + (n - k) * 0.01)
    ax.plot(x, mid, color=c, lw=_STATE["preset"]["lw"] * 1.25, zorder=4,
            label=label)
    if actual is not None:
        ax.plot(actual_x if actual_x is not None else x[:len(actual)],
                np.asarray(actual, float), color=pal["ink"],
                lw=_STATE["preset"]["lw"] * 1.1, zorder=5)
    if unit:
        ax.set_ylabel(unit)
    _date_axis(ax, x)
    _clean(ax, grid="y", spines=("left",))
    return ax


def stacked_area(ax, x, table, labels=True, unit="", dec=0, alpha=0.9,
                 percent=False, sort=None):
    """堆积面积图：总量 + 构成的连续变化；只有最底层有共同基线。

    ``percent=True`` 画百分比堆积面积（只看构成占比，总量信息丢失）；
    ``sort="sum"`` 按成分总和降序排列，最大的紧贴基线——中层面积最难读，
    重要成分放底层或顶层。
    """
    df = _as_frame(table, x, None)
    if sort == "sum":
        df = df[df.sum(axis=0).sort_values(ascending=False).index]
    cols = series_colors(len(df.columns))
    labels_ = [str(c) for c in df.columns]
    if percent:
        data = df.div(df.sum(axis=1).replace(0, np.nan), axis=0) * 100
        ax.stackplot(df.index, [data[c].values for c in df.columns], colors=cols,
                     labels=labels_, alpha=alpha, lw=0.6, edgecolor="white")
        ax.set_ylim(0, 100)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.set_yticklabels(["0", "25", "50", "75", "100%"])
    else:
        ax.stackplot(df.index, [df[c].values for c in df.columns], colors=cols,
                     labels=labels_, alpha=alpha, lw=0.6, edgecolor="white")
    if unit:
        ax.set_ylabel(unit)
    _clean(ax, grid="y", spines=("left",))
    ax.set_xlim(df.index[0], df.index[-1])
    if labels:
        ax.legend(loc="upper left", ncol=min(len(df.columns), 4))
    return ax


def streamgraph(ax, x, table, labels=True, unit="", dec=0, alpha=0.92,
                order=None):
    """河流图（streamgraph / ThemeRiver）：以中心线为基线的堆积面积。

    **基线不是 0**，只能比较各带的"厚度"及其随时间的变化，读不出总量；
    要总量就在副标题里给出首末年数值，或改画堆积面积图。
    适合"构成比的此消彼长"，不适合"谁排第一"。
    ``order="interleave"`` 交错排法：按各带峰值升序，再奇偶交错
    （小的在外、大的居中），减少流带交叉；``order="sum"`` 按总和升序。
    """
    df = _as_frame(table, x, None)
    if order == "sum":
        df = df[df.sum(axis=0).sort_values(ascending=True).index]
    elif order == "interleave":
        s = df.max(axis=0).sort_values(ascending=True)
        n = len(s)
        idx = list(range(0, n, 2)) + list(range(1, n, 2))[::-1]
        df = df[s.index[idx]]
    elif order is not None:
        raise ValueError("streamgraph: order 需为 None/'sum'/'interleave'")
    pal = palette()
    vals = df.values.astype(float)
    total = vals.sum(axis=1)
    base = -total / 2.0
    colors = series_colors(len(df.columns))
    cur = base.copy()
    for i, c in enumerate(df.columns):
        lo = cur.copy()
        hi = cur + vals[:, i]
        ax.fill_between(df.index, lo, hi, color=colors[i], alpha=alpha,
                        lw=0.6, edgecolor="white", zorder=3)
        if labels and float(np.nanmax(vals[:, i])) > 0:
            m = len(df.index)
            lo_i, hi_i = int(m * 0.12), max(int(m * 0.88), int(m * 0.12) + 1)
            j = lo_i + int(np.nanargmax(vals[lo_i:hi_i, i]))
            if (hi[j] - lo[j]) >= 0.035 * float(np.nanmax(total)):
                ax.text(df.index[j], (lo[j] + hi[j]) / 2.0, str(c), ha="center",
                        va="center", fontsize=_STATE["preset"]["tick"], color="white",
                        zorder=6)
        cur = hi
    ax.set_xlim(df.index[0], df.index[-1])
    lim = float(np.nanmax(np.abs(np.r_[cur, base]))) * 1.08
    ax.set_ylim(-lim, lim)
    ax.set_yticks([])
    _clean(ax, grid="x", spines=("bottom",))
    ax.spines["left"].set_visible(False)
    return ax


def bump(ax, x, table, unit="", dec=0, highlight=None, top_n=3, label_ends=True,
         descending=True):
    """交替图（bump chart）：名次随时间怎么换位，纵轴是**名次**（1 在顶部）。

    名次是派生量，绝对值请另配折线图；对象 ≤8 个、且"换位"本身就是结论时才用。
    ``highlight`` 不传时自动高亮名次变化最大的 ``top_n`` 个，其余转灰。
    """
    df = _as_frame(table, x, None)
    ranks = df.rank(axis=1, ascending=not descending)
    cols = list(df.columns)
    if highlight is None:
        move = (ranks.iloc[0] - ranks.iloc[-1]).abs().sort_values(ascending=False)
        highlight = list(move.index[:top_n])
    hl = set([highlight] if isinstance(highlight, str) else (highlight or []))
    pal = palette()
    ramp = series_colors(max(1, len(hl)))
    cmap = {c: ramp[i % len(ramp)] for i, c in enumerate([c for c in cols if c in hl])}
    x0, x1 = df.index[0], df.index[-1]
    span = (x1 - x0) if (x1 - x0) else 1.0
    for c in cols:
        y = ranks[c].values
        col = cmap.get(c, "#C9CFCE")
        on = c in hl
        ax.plot(df.index, y, color=col,
                lw=_STATE["preset"]["lw"] * (1.7 if on else 0.9),
                marker="o", ms=3.4, markeredgecolor="white", markeredgewidth=0.6,
                zorder=5 if on else 2, alpha=1.0 if on else 0.9)
        if label_ends:
            ax.annotate("%s  %s" % (c, fmt_num(round(float(y[-1])), 0)), (x1, y[-1]),
                        xytext=(7, 0), textcoords="offset points", ha="left",
                        va="center", fontsize=_STATE["preset"]["tick"], color=col,
                        zorder=6, fontweight="bold" if on else "normal")
    ax.set_xlim(x0 - span * 0.04, x1 + span * 0.20)
    ax.set_ylim(len(cols) + 0.6, 0.4)
    ax.set_yticks(range(1, len(cols) + 1))
    ax.set_yticklabels(["第%s" % fmt_num(i, 0) for i in range(1, len(cols) + 1)])
    _clean(ax, grid="y", spines=("left",))
    if unit:
        ax.set_ylabel(unit)
    return ax


def small_multiples_line(fig, axes, x, table, unit="", dec=1, marker=False,
                         highlight=None, title_prefix="", share_y=True,
                         annotate_ends=True):
    """小倍数折线图：线 ≥5 条时的正解——一张图拆成多张小图，共用同一把 y 尺。

    ``table``: DataFrame（index=时间，columns=面板名，一列一条线）。
    ``axes``: 与面板数等长的 axes 列表（来自 :func:`figure`）。
    所有面板共用同一 y 范围——否则各面板"自适应刻度"，会把涨跌幅度抹平。
    """
    df = _as_frame(table, x, None)
    panels = list(df.columns)
    if len(axes) < len(panels):
        raise ValueError("axes 数量少于面板数：%d < %d" % (len(axes), len(panels)))
    pal = palette()
    cols = series_colors(len(panels))
    hl = set([highlight] if isinstance(highlight, str) else (highlight or []))
    for i, (ax, p) in enumerate(zip(axes, panels)):
        v = df[p].values.astype(float)
        c = cols[i % len(cols)]
        if hl and p not in hl:
            c = pal["light"]
        ax.plot(df.index, v, color=c,
                lw=_STATE["preset"]["lw"] * (1.35 if (not hl or p in hl) else 0.9),
                marker="o" if marker else None, ms=2.8,
                markeredgecolor="white", markeredgewidth=0.5, zorder=3)
        if annotate_ends and len(v) and np.isfinite(v[-1]):
            ax.annotate(fmt_num(v[-1], dec), (df.index[-1], v[-1]),
                        xytext=(4, 0), textcoords="offset points",
                        ha="left", va="center",
                        fontsize=_STATE["preset"]["note"], color=pal["ink"])
        ax.set_title(("%s%s" % (title_prefix, p)).strip(), loc="left",
                     fontsize=_STATE["preset"]["label"], fontweight="bold",
                     pad=5, color=pal["ink"])
        _date_axis(ax, df.index, max_ticks=4)
        _clean(ax, grid="y", spines=("left",))
    if share_y:
        vals = df.values.astype(float)
        lo, hi = float(np.nanmin(vals)), float(np.nanmax(vals))
        span = hi - lo if hi > lo else 1.0
        for ax in axes[:len(panels)]:
            ax.set_ylim(lo - span * 0.08, hi + span * 0.12)
    if unit and len(axes):
        axes[0].set_ylabel(unit)
    return axes


def sparkline(ax, y, x=None, unit="", dec=1, color=None, fill=True,
              marks=("last", "high", "low"), value=True, label=None):
    """迷你图（sparkline）：没有坐标轴，只保留形状＋最新值＋高低点。

    一行一个指标，适合仪表盘/经济简报表格（Tufte 2006）。每行时间跨度不同时，
    **只比较形状，不比较高度**——迷你图不是共尺度小图。
    默认三个点：红=最新值、金=最高、青=最低。
    """
    pal = palette()
    y = np.asarray(y, float)
    x = np.arange(len(y)) if x is None else np.asarray(x)
    c = color or pal["secondary"]
    if len(y):
        ax.plot(x, y, color=c, lw=_STATE["preset"]["lw"] * 1.15, zorder=3)
        if fill:
            lo = float(np.nanmin(y))
            hi = float(np.nanmax(y))
            span = (hi - lo) if hi > lo else 1.0
            ax.fill_between(x, y, lo - span * 0.18, color=c, alpha=0.13,
                            lw=0, zorder=2)
        pts = {}
        if np.isfinite(y).any():
            pts["last"] = (x[-1], y[-1], pal["warn"])
            pts["high"] = (x[int(np.nanargmax(y))], float(np.nanmax(y)),
                           pal["accent"])
            pts["low"] = (x[int(np.nanargmin(y))], float(np.nanmin(y)),
                          pal["primary"])
        for k in marks:
            if k in pts:
                xi, yi, pc = pts[k]
                ax.scatter([xi], [yi], s=13, color=pc, zorder=4,
                           edgecolor="white", linewidth=0.5)
        if value and np.isfinite(y[-1]):
            ax.annotate(fmt_num(y[-1], dec, unit), (x[-1], y[-1]),
                        xytext=(6, 0), textcoords="offset points",
                        ha="left", va="center",
                        fontsize=_STATE["preset"]["note"], color=pal["ink"])
        span = float(np.nanmax(y)) - float(np.nanmin(y))
        span = span if span > 0 else 1.0
        ax.set_ylim(float(np.nanmin(y)) - span * 0.18,
                    float(np.nanmax(y)) + span * 0.10)
        ax.set_xlim(x[0] - 0.5, x[-1] + 1.4)
    if label:
        ax.text(-0.04, 0.5, label, transform=ax.transAxes, ha="right",
                va="center", fontsize=_STATE["preset"]["note"], color=pal["ink"])
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.grid(False)
    return ax


def month_plot(ax, series, unit="", dec=1, color=None, mean_color=None,
               width=0.36):
    """月份子序列图（seasonal subseries / cycle plot）：先确认季节真的存在。

    每个月的历年在同一列内按年份顺序连线；横线=该月多年平均。
    列内斜率=该月自身的趋势（12 列都向上→每个月都在增长）；
    横线高低=季节模式（7—8 月高、11 月低）。季节分解前先用它检查
    "每年的季节形状差不多"这个假设是否成立。
    """
    s = pd.Series(series).astype(float).dropna()
    if s.empty:
        raise ValueError("month_plot: 序列为空")
    idx = pd.DatetimeIndex(pd.to_datetime(s.index))
    df = pd.DataFrame({"v": s.values, "year": idx.year, "month": idx.month})
    pal = palette()
    c = color or pal["secondary"]
    mc = mean_color or pal["warn"]
    for m in range(1, 13):
        sub = df[df["month"] == m].sort_values("year")
        if sub.empty:
            continue
        v = sub["v"].values
        xs = np.full(len(v), float(m)) if len(v) == 1 else \
            np.linspace(m - width, m + width, len(v))
        ax.plot(xs, v, color=c, lw=_STATE["preset"]["lw"] * 1.05,
                marker="o", ms=2.6, markeredgecolor="white",
                markeredgewidth=0.5, zorder=3)
        ax.hlines(float(np.mean(v)), m - width - 0.10, m + width + 0.10,
                  color=mc, lw=1.0, zorder=4)
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(["%d月" % m for m in range(1, 13)])
    ax.set_xlim(0.35, 12.65)
    if unit:
        ax.set_ylabel(unit)
    _clean(ax, grid="y", spines=("left",))
    return ax


def decompose(series, model="additive", period=12, method="classic",
              robust=True):
    """把一条时间序列拆成 观测 = 趋势 + 季节 + 残差（加法），或乘法形式。

    返回 DataFrame，列：``observed`` / ``trend`` / ``seasonal`` / ``resid``，
    与输入同索引。

    * ``method="classic"``：中心移动平均＋按月平均季节因子，纯 numpy/pandas
      实现。两端各 ``period/2`` 期的趋势算不出来（NaN），对异常值敏感；
      乘法模型就是 观测 = 趋势 × 季节 × 残差。
    * ``method="stl"``：调用 statsmodels 的 STL（LOESS），对异常值更稳健、
      季节形状允许逐年缓慢变化、两端也有趋势值。乘法模型先取对数再还原。

    输入必须是等间隔、无缺失的序列（先 ``asfreq("MS")`` 补齐日历）。
    """
    s = pd.Series(series).astype(float).dropna().sort_index()
    if not isinstance(s.index, pd.DatetimeIndex):
        try:
            s.index = pd.DatetimeIndex(pd.to_datetime(s.index))
        except Exception as exc:
            raise TypeError("decompose: 索引必须可解析为日期（建议 DatetimeIndex）") from exc
    if s.empty:
        raise ValueError("decompose: 序列为空")
    y = s.values.astype(float)
    if method == "stl":
        try:
            from statsmodels.tsa.seasonal import STL
        except ImportError as exc:
            raise RuntimeError(
                "method='stl' 需要 statsmodels：pip install statsmodels") from exc
        if model == "multiplicative":
            res = STL(np.log(y), period=period, robust=robust).fit()
            trend, seasonal, resid = np.exp(res.trend), np.exp(res.seasonal), np.exp(res.resid)
        else:
            res = STL(y, period=period, robust=robust).fit()
            trend, seasonal, resid = res.trend, res.seasonal, res.resid
    else:
        n = len(y)
        if period % 2 == 0:
            w = np.r_[0.5, np.ones(period - 1), 0.5] / period
            conv = np.convolve(y, w, mode="valid")
            off = period // 2
        else:
            w = np.ones(period) / period
            conv = np.convolve(y, w, mode="valid")
            off = (period - 1) // 2
        trend = np.full(n, np.nan)
        trend[off:off + len(conv)] = conv
        month = s.index.month
        if model == "multiplicative":
            detrended = y / trend
            seas = pd.Series(detrended).groupby(month).mean()
            seas = seas / seas.mean()
        else:
            detrended = y - trend
            seas = pd.Series(detrended).groupby(month).mean()
            seas = seas - seas.mean()
        seasonal = seas.reindex(month).values
        if model == "multiplicative":
            resid = y / (trend * seasonal)
        else:
            resid = y - trend - seasonal
    return pd.DataFrame({"observed": y, "trend": trend, "seasonal": seasonal,
                         "resid": resid}, index=s.index)


def decompose_plot(fig, axes, series, model="additive", period=12,
                   method="classic", robust=True, unit="", dec=1,
                   titles=("原始值", "趋势 T", "季节 S", "残差 e")):
    """分解四联图：原始 / 趋势 / 季节 / 残差，四条共用时间轴。

    经典分解的读法：第一格看整体走向，第二格看长期趋势，第三格看固定节律，
    第四格找"不寻常的点"——那往往才是新闻。
    """
    res = decompose(series, model=model, period=period, method=method,
                    robust=robust)
    if len(axes) < 4:
        raise ValueError("decompose_plot 需要 4 个 axes")
    pal = palette()
    ax0, ax1, ax2, ax3 = axes[:4]
    ax0.plot(res.index, res["observed"].values, color=pal["secondary"],
             lw=_STATE["preset"]["lw"] * 1.1, zorder=3)
    ax0.plot(res.index, res["trend"].values, color=pal["primary"],
             lw=_STATE["preset"]["lw"] * 1.5, zorder=4)
    ax1.plot(res.index, res["trend"].values, color=pal["primary"],
             lw=_STATE["preset"]["lw"] * 1.4, zorder=3)
    ax2.plot(res.index, res["seasonal"].values, color=pal["accent"],
             lw=_STATE["preset"]["lw"] * 1.2, zorder=3)
    ax3.plot(res.index, res["resid"].values, color=pal["muted"],
             lw=_STATE["preset"]["lw"] * 0.95, zorder=3)
    ref = 1.0 if model == "multiplicative" else 0.0
    ax3.axhline(ref, color=pal["muted"], lw=0.7, ls=(0, (3, 3)), zorder=2)
    if model == "multiplicative":
        titles = list(titles)
        titles[3] = "残差 e（基准 1.0）"
    for ax, t in zip((ax0, ax1, ax2, ax3), titles):
        ax.set_title(t, loc="left", fontsize=_STATE["preset"]["label"],
                     fontweight="bold", pad=4, color=pal["ink"])
        _date_axis(ax, res.index, max_ticks=5)
        _clean(ax, grid="y", spines=("left",))
    for ax in (ax0, ax1, ax2):
        ax.tick_params(labelbottom=False)   # 四联图共用时间轴，只留最底一层刻度
    if unit:
        ax0.set_ylabel(unit)
    return res


def season_heatmap(ax, table, unit="", cmap=None, annot=False, fmt="{:.0f}",
                   cbar=True, vmin=None, vmax=None, label_fontsize=None):
    """年×月热力图：把一条长线折成"年 × 月"的格子。

    行=年（按给定顺序，自上而下），列=月；竖读是趋势，横读是季节。
    FT 的提醒：日历热力图"以牺牲数量精度为代价"展示时间模式——颜色只能
    读大概，需要精确值时开 ``annot`` 或另配表。
    """
    df = pd.DataFrame(table)
    data = df.values.astype(float)
    im = ax.imshow(data, aspect="auto", cmap=cmap or seq_cmap(),
                   vmin=vmin, vmax=vmax)
    ax.set_xticks(range(df.shape[1]))
    ax.set_yticks(range(df.shape[0]))
    labels = []
    for c in df.columns:
        cs = str(c).strip()
        if isinstance(c, (int, np.integer)) or cs.isdigit():
            labels.append("%d月" % int(float(cs)))
        else:
            labels.append(str(c))
    ax.set_xticklabels(labels)
    ax.set_yticklabels([str(i) for i in df.index])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks(np.arange(-0.5, df.shape[1], 1), minor=True)
    ax.set_yticks(np.arange(-0.5, df.shape[0], 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.2)
    ax.tick_params(which="minor", length=0)
    pal = palette()
    if annot:
        mx = np.nanmax(np.abs(data))
        for i in range(df.shape[0]):
            for j in range(df.shape[1]):
                v = data[i, j]
                if not np.isfinite(v):
                    continue
                light = abs(v) > mx * 0.62
                ax.text(j, i, fmt.format(v), ha="center", va="center",
                        fontsize=label_fontsize or _STATE["preset"]["note"] * 1.02,
                        color="white" if light else pal["ink"])
    if cbar:
        cb = plt.colorbar(im, ax=ax, pad=0.02, fraction=0.045)
        cb.outline.set_visible(False)
        cb.ax.tick_params(labelsize=_STATE["preset"]["note"], length=0,
                          colors=pal["muted"])
        if unit:
            cb.set_label(unit, fontsize=_STATE["preset"]["note"],
                         color=pal["muted"])
    return ax


def calendar_daily(ax, series, unit="", cmap=None, cbar=True, vmin=None,
                   vmax=None, week_start="Mon"):
    """日度日历热力图（GitHub 贡献图式）：行=星期，列=周，颜色=当天数值。

    适合每日客流、每日用电量、降雨等日度数据；月份标在顶部。
    缺测日留灰——**不要补 0**，否则"没有记录"会被读成"数值为零"。
    """
    s = pd.Series(series).astype(float).dropna()
    if s.empty:
        raise ValueError("calendar_daily: 序列为空")
    s.index = pd.DatetimeIndex(pd.to_datetime(s.index)).normalize()
    s = s.sort_index()
    full = pd.date_range(s.index.min(), s.index.max(), freq="D")
    s = s.reindex(full)
    offset = 0 if week_start == "Mon" else 6
    start = full[0] - pd.Timedelta(days=(full[0].weekday() - offset) % 7)
    n_weeks = ((full[-1] - start).days // 7) + 1
    mat = np.full((7, n_weeks), np.nan)
    for d, v in s.items():
        col = (d - start).days // 7
        row = (d.weekday() - offset) % 7
        mat[row, col] = v
    cm = (cmap or seq_cmap()).copy()
    cm.set_bad("#EFEFEF")
    im = ax.imshow(np.ma.masked_invalid(mat), aspect="auto", cmap=cm,
                   vmin=vmin, vmax=vmax, interpolation="nearest")
    names = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    if week_start != "Mon":
        names = names[6:] + names[:6]
    ax.set_yticks(range(7))
    ax.set_yticklabels(names)
    ax.set_xticks([])
    ax.tick_params(length=0)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.set_xticks(np.arange(-0.5, n_weeks, 1), minor=True)
    ax.set_yticks(np.arange(-0.5, 7, 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=0.8)
    ax.tick_params(which="minor", length=0)
    pal = palette()
    month_starts = pd.date_range(full[0].replace(day=1), full[-1], freq="MS")
    for d in month_starts:
        col = max(0, (d - start).days // 7)
        label = "%d年%d月" % (d.year, d.month) if d.month == 1 else "%d月" % d.month
        ax.text(col + 0.1, -0.85, label, ha="left", va="bottom",
                fontsize=_STATE["preset"]["note"], color=pal["muted"])
    ax.set_ylim(6.5, -1.1)
    if cbar:
        cb = plt.colorbar(im, ax=ax, pad=0.015, fraction=0.030)
        cb.outline.set_visible(False)
        cb.ax.tick_params(labelsize=_STATE["preset"]["note"], length=0,
                          colors=pal["muted"])
        if unit:
            cb.set_label(unit, fontsize=_STATE["preset"]["note"],
                         color=pal["muted"])
    return ax


def column_line(ax, x, amount, rate, unit_amount="", unit_rate="%",
                dec_amount=0, dec_rate=1, amount_label="总量",
                rate_label="增长率", amount_color=None, line_color=None,
                rate_zero=True, annotate_rate=True, width=0.62):
    """柱线组合：柱=总量（从 0 起），线=增长率（另一根轴），量与率各归各轴。

    **这是双轴图唯一相对安全的用法**：读者一眼看得出柱和线
    是不同的东西。三条纪律：两轴颜色必须与对应系列一致；柱轴从 0 开始，
    线轴覆盖正常波动；不要暗示"柱越高、线越高"（两轴交叉位置没有含义）。
    同一量纲的两个系列请改用 ``indexed_lines`` 或上下分面，不要用双轴。
    返回 ``(ax, ax2)``。
    """
    pal = palette()
    ac = amount_color or pal["secondary"]
    lc = line_color or pal["warn"]
    ax.bar(x, amount, width=width, color=ac, zorder=3)
    ax.set_ylabel(unit_amount or amount_label, color=ac)
    ax.tick_params(axis="y", colors=ac)
    ax2 = ax.twinx()
    ax2.plot(x, rate, color=lc, lw=_STATE["preset"]["lw"] * 1.45,
             marker="o", ms=3.0, markeredgecolor="white",
             markeredgewidth=0.5, zorder=4)
    rate_title = ("%s（%s）" % (rate_label, unit_rate)) if unit_rate else rate_label
    ax2.set_ylabel(rate_title, color=lc)
    ax2.tick_params(axis="y", colors=lc)
    ax2.spines["right"].set_color(lc)
    ax2.spines["top"].set_visible(False)
    ax2.spines["left"].set_visible(False)
    if rate_zero:
        ax2.axhline(0, color=lc, lw=0.6, ls=(0, (3, 3)), alpha=0.55, zorder=2)
    if annotate_rate and len(rate):
        ax2.annotate(fmt_num(rate[-1], dec_rate, unit_rate), (x[-1], rate[-1]),
                     xytext=(4, 4), textcoords="offset points", color=lc,
                     fontsize=_STATE["preset"]["note"], ha="left")
    _date_axis(ax, x)
    _clean(ax, grid="y", spines=("left", "bottom"))
    return ax, ax2


def band_area(ax, x, upper, lower, mid=None, color_hi=None, color_lo=None,
              segmented=False, alpha=0.28, unit="", dec=1):
    """两线间填充面积图：直接读两个系列的差怎么变。

    ``segmented=True`` 时，上>下用主色、上<下用强调色——正负区间一目了然
    。只适用于**两条线**的差异比较；多系列请用
    堆积面积或折线。
    """
    pal = palette()
    ch = color_hi or pal["primary"]
    cl = color_lo or pal["accent"]
    u = np.asarray(upper, float)
    l = np.asarray(lower, float)
    if segmented:
        ax.fill_between(x, l, u, where=u >= l, interpolate=True, color=ch,
                        alpha=alpha, lw=0, zorder=2)
        ax.fill_between(x, l, u, where=u < l, interpolate=True, color=cl,
                        alpha=alpha, lw=0, zorder=2)
    else:
        ax.fill_between(x, l, u, color=ch, alpha=alpha, lw=0, zorder=2)
    ax.plot(x, u, color=ch, lw=_STATE["preset"]["lw"] * 1.0, zorder=3)
    ax.plot(x, l, color=cl if segmented else ch,
            lw=_STATE["preset"]["lw"] * 1.0, zorder=3)
    if mid is not None:
        ax.plot(x, mid, color=pal["ink"], lw=_STATE["preset"]["lw"] * 1.2,
                zorder=4)
    if unit:
        ax.set_ylabel(unit)
    _clean(ax, grid="y", spines=("left",))
    return ax


# ---------------------------------------------------------------------------
# 6. 关系族（散点 / 气泡 / 连接散点 / 热力 / 矩阵 / 平行坐标）
# ---------------------------------------------------------------------------
def _r2(y, yhat) -> float:
    """拟合优度 R²（只用有限值）。"""
    y = np.asarray(y, float); yhat = np.asarray(yhat, float)
    m = np.isfinite(y) & np.isfinite(yhat)
    if m.sum() < 2:
        return float("nan")
    ss_res = float(np.nansum((y[m] - yhat[m]) ** 2))
    ss_tot = float(np.nansum((y[m] - np.nanmean(y[m])) ** 2))
    return 1.0 - ss_res / ss_tot if ss_tot > 0 else float("nan")


def _lowess_curve(x, y, span=0.6, degree=1, grid=None, iterations=2):
    """局部加权回归（LOESS/LOWESS）的轻量实现，不依赖 statsmodels。

    ``span`` 是参与局部拟合的样本比例（示例常用 ``span=0.4`` 偏灵活，
    默认 0.6 更平滑）；``degree`` 取 1（局部直线）或 2（局部二次）。
    返回 ``(grid, yhat)``；样本不足时返回 ``(None, None)``。
    """
    x = np.asarray(x, float); y = np.asarray(y, float)
    m = np.isfinite(x) & np.isfinite(y)
    x, y = x[m], y[m]
    if len(x) < max(5, degree + 3):
        return None, None
    order = np.argsort(x)
    x, y = x[order], y[order]
    n = len(x)
    if grid is None:
        grid = np.linspace(x.min(), x.max(), 200)
    grid = np.asarray(grid, float)
    k = min(n, max(degree + 2, int(math.ceil(float(span) * n))))
    yhat = np.full_like(grid, np.nan, dtype=float)
    for j, g in enumerate(grid):
        d = np.abs(x - g)
        idx = np.argsort(d)[:k]
        dk = d[idx]
        h = float(dk.max()) or 1.0
        w = (1.0 - np.clip(dk / h, 0.0, 1.0) ** 3) ** 3
        X = np.vander(x[idx] - g, degree + 1, increasing=True)
        sw = np.sqrt(w)
        try:
            beta = np.linalg.lstsq(X * sw[:, None], y[idx] * sw, rcond=None)[0]
        except np.linalg.LinAlgError:
            continue
        yhat[j] = beta[0]
        # 稳健二轮：用双平方权重压低离群点对局部拟合的影响
        for _ in range(max(0, int(iterations) - 1)):
            resid = y[idx] - X @ beta
            s = 1.4826 * float(np.median(np.abs(resid - np.median(resid)))) or 1.0
            u = np.clip(resid / (6.0 * s), -1.0, 1.0)
            w2 = w * (1.0 - u ** 2) ** 2
            sw2 = np.sqrt(np.maximum(w2, 0))
            try:
                beta = np.linalg.lstsq(X * sw2[:, None], y[idx] * sw2, rcond=None)[0]
            except np.linalg.LinAlgError:
                break
            yhat[j] = beta[0]
    return grid, yhat


def _bootstrap_band(x, y, fit_fn, grid, level=0.95, n_boot=120, seed=7):
    """对任意平滑器做 bootstrap 置信带（返回到 grid 上的 lo/hi）。"""
    x = np.asarray(x, float); y = np.asarray(y, float)
    m = np.isfinite(x) & np.isfinite(y)
    x, y = x[m], y[m]
    n = len(x)
    if n < 8:
        return None, None
    if n > 3000:                       # 大样本只抽样，避免绘图时卡死
        rng = np.random.default_rng(seed)
        take = rng.choice(n, 3000, replace=False)
        x, y = x[take], y[take]
        n = len(x)
        n_boot = min(n_boot, 80)
    rng = np.random.default_rng(seed)
    curves = []
    for _ in range(max(20, int(n_boot))):
        idx = rng.integers(0, n, n)
        try:
            yy = fit_fn(x[idx], y[idx], grid)
        except Exception:
            continue
        if yy is not None and np.isfinite(yy).sum() > 2:
            curves.append(np.asarray(yy, float))
    if len(curves) < 10:
        return None, None
    arr = np.vstack(curves)
    a = (1.0 - float(level)) / 2.0
    return (np.nanpercentile(arr, a * 100, axis=0),
            np.nanpercentile(arr, (1 - a) * 100, axis=0))


def scatter(ax, x, y, labels=None, regline: bool = True, band: bool = True,
            annotate_r: bool = True, equal: bool = True, pad: float = 0.07,
            color=None, label_all: bool = None, highlight=None, size=32,
            unit_x="", unit_y="", dec=0, residual: bool = False,
            alpha=0.9, logx=False, logy=False, fit: str = "lm", degree: int = 2,
            lowess_span: float = 0.6, n_boot: int = 120):
    """散点图 + 趋势线 + r/n 标注（关系型图表的最小合规组合）。

    * 轴范围 = 数据两端各留 5%–10%，不截掉离群点；
    * 绘图区默认正方形（等比例），压扁坐标轴会伪造"关系更强"；
    * r 由本函数计算后写在图上，读图的人不必靠眼睛估计强度；
    * ``fit="poly"`` 时左上角改标拟合 R²，``fit="loess"`` 时标「线性 r」——
      非线性关系下 Pearson r 会低估关系，不能拿它当平滑器的好坏。

    ``fit``: ``"lm"`` 直线（默认）｜``"poly"`` 多项式（``degree`` 定阶，
    代码里的二次回归）｜``"loess"`` 局部加权平滑（``lowess_span`` 定带宽，
    代码 ``span=0.4``）｜``"none"`` 不拟合。拟合在 log 轴上按对数坐标
    进行，避免在对数图上画一条"直线的直线"。LOESS 的置信带用 bootstrap。
    """
    pal = palette()
    x = np.asarray(x, float); y = np.asarray(y, float)
    c = color or pal["primary"]
    if logx:
        ax.set_xscale("log")
    if logy:
        ax.set_yscale("log")
    ax.scatter(x, y, s=size, color=c, alpha=alpha, zorder=3,
               edgecolor="white", linewidth=0.7)

    fit = None if fit is None else str(fit).lower()
    yhat_t = None
    fit_r2 = None
    if fit not in (None, "none") and (regline or band or residual):
        tx = np.log10(x) if logx else x.astype(float)
        ty = np.log10(y) if logy else y.astype(float)
        grid_t = np.linspace(np.nanmin(tx), np.nanmax(tx), 200)
        yhat_t = None
        label_txt = None
        lo_t = hi_t = None

        if fit == "lm":
            k, b = np.polyfit(tx, ty, 1)
            yhat_t = k * tx + b
            fit_r2 = _r2(ty, yhat_t)
            label_txt = ("log10 拟合：斜率 %.3g" % k) if (logx or logy) \
                else ("y = %.4g + %.4g x" % (b, k))
            if band:
                resid_t = ty - yhat_t
                resid_std = np.sqrt(np.nansum(resid_t ** 2) / max(len(tx) - 2, 1))
                xbar = tx.mean()
                sxx = np.sum((tx - xbar) ** 2) or 1e-9
                se = resid_std * np.sqrt(1.0 / len(tx) + (grid_t - xbar) ** 2 / sxx)
                lo_t, hi_t = k * grid_t + b - 2 * se, k * grid_t + b + 2 * se
            yy_t = k * grid_t + b
        elif fit == "poly":
            deg = max(2, int(degree))
            coef = np.polyfit(tx, ty, deg)
            yhat_t = np.polyval(coef, tx)
            yy_t = np.polyval(coef, grid_t)
            fit_r2 = _r2(ty, yhat_t)
            label_txt = "%d 次拟合，R² = %.2f" % (deg, fit_r2)
            if band:
                lo_t, hi_t = _bootstrap_band(
                    tx, ty, lambda a, b_, g: np.polyval(np.polyfit(a, b_, deg), g),
                    grid_t, n_boot=n_boot)
        elif fit == "loess":
            gx, gy = _lowess_curve(tx, ty, span=lowess_span, grid=grid_t)
            if gx is None:
                yhat_t = None
            else:
                yhat_t = np.interp(tx, gx, gy)
                yy_t = gy
                label_txt = "LOESS 平滑（span=%.2f）" % lowess_span
                if band:
                    lo_t, hi_t = _bootstrap_band(
                        tx, ty,
                        lambda a, b_, g: _lowess_curve(a, b_, span=lowess_span,
                                                       grid=g)[1],
                        grid_t, n_boot=n_boot)
        else:
            raise ValueError("scatter: fit 需为 'lm' / 'poly' / 'loess' / 'none'")

        xx = 10 ** grid_t if logx else grid_t
        if yhat_t is not None and yy_t is not None and regline:
            yy = 10 ** yy_t if logy else yy_t
            ax.plot(xx, yy, color=pal["warn"], lw=_STATE["preset"]["lw"],
                    zorder=4, ls="-")
            if label_txt:
                if fit == "lm":
                    label_txt += "，R² = %.2f" % fit_r2
                ax.text(0.97, 0.05, label_txt, transform=ax.transAxes,
                        ha="right", va="bottom",
                        fontsize=_STATE["preset"]["note"], color=pal["warn"])
        if band and lo_t is not None and hi_t is not None:
            lo = 10 ** lo_t if logy else lo_t
            hi = 10 ** hi_t if logy else hi_t
            ax.fill_between(xx, lo, hi, color=c, alpha=0.12, lw=0, zorder=2)
        if residual and yhat_t is not None:
            y_pred = 10 ** yhat_t if logy else yhat_t
            resid = y - y_pred
            cols = [pal["secondary"] if r >= 0 else pal["accent"] for r in resid]
            for xi, yi, yh, cc in zip(x, y, y_pred, cols):
                ax.plot([xi, xi], [yi, yh], color=cc, lw=0.8, zorder=2,
                        alpha=0.9)

    r = pearson_r(x, y)
    if annotate_r:
        if fit == "poly" and fit_r2 is not None and np.isfinite(fit_r2):
            ann = "R² = %.2f，n = %d" % (fit_r2, len(x))
        elif fit == "loess":
            ann = "线性 r = %.2f，n = %d" % (r, len(x))
        else:
            ann = "r = %.2f，n = %d" % (r, len(x))
        ax.text(0.03, 0.96, ann,
                transform=ax.transAxes, ha="left", va="top",
                fontsize=_STATE["preset"]["tick"], color=pal["ink"],
                fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="none", alpha=0.75))

    dx = (np.nanmax(x) - np.nanmin(x)) or 1
    dy = (np.nanmax(y) - np.nanmin(y)) or 1
    if logx:
        ax.set_xlim(np.nanmin(x) / (1.0 + pad), np.nanmax(x) * (1.0 + pad))
    else:
        ax.set_xlim(np.nanmin(x) - dx * pad, np.nanmax(x) + dx * pad)
    if logy:
        ax.set_ylim(np.nanmin(y) / (1.0 + pad), np.nanmax(y) * (1.0 + pad))
    else:
        ax.set_ylim(np.nanmin(y) - dy * pad, np.nanmax(y) + dy * pad)
    if unit_x:
        ax.set_xlabel(unit_x)
    if unit_y:
        ax.set_ylabel(unit_y)
    _clean(ax, grid="both", spines=("left", "bottom"))
    if equal and not (logx or logy):
        ax.set_aspect("equal", adjustable="box")

    if labels is not None:
        do_all = (len(x) <= 24) if label_all is None else label_all
        hl = set([highlight] if isinstance(highlight, str) else (highlight or []))
        keep = [(bool(lb) and (do_all or lb in hl)) for lb in labels]
        lab = [lb if keep[i] and lb else "" for i, lb in enumerate(labels)]
        # 先放强调点，再放其余；放不下的自动跳过，避免压字
        prio = [i for i in range(len(labels)) if lab[i] and str(labels[i]) in hl] + \
               [i for i in range(len(labels)) if lab[i] and str(labels[i]) not in hl]
        cols = [pal["accent"] if str(lb) in hl else pal["muted"] for lb in labels]
        _place_labels(ax, x, y, lab, priority=prio, color=cols,
                      min_dx=0.060, min_dy=0.043)
    return ax


def _kmeans_xy(x, y, k=2, seed=7, iters=120):
    """极简 KMeans（numpy 实现，避免强制依赖 sklearn）。"""
    pts = np.column_stack([x, y]).astype(float)
    rng = np.random.default_rng(seed)
    n = len(pts)
    k = max(1, min(int(k), n))
    centers = pts[rng.choice(n, k, replace=False)]
    lab = np.zeros(n, dtype=int)
    for it in range(int(iters)):
        d2 = ((pts[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2)
        new = np.argmin(d2, axis=1)
        if np.array_equal(new, lab) and it > 0:
            break
        lab = new
        for j in range(k):
            m = lab == j
            if m.any():
                centers[j] = pts[m].mean(axis=0)
    return lab, centers


def cluster_scatter(ax, x, y, n_clusters: int = 2, level: float = 0.95,
                    labels=None, standardize: bool = False, colors=None,
                    alpha: float = 0.55, size=34, annotate_n: bool = True,
                    seed: int = 7, unit_x="", unit_y=""):
    """聚类散点：KMeans 分组 + 每组 95% 置信椭圆（带椭圆标定的聚类散点图）。

    * ``level`` 取 0.90/0.95/0.99，按二维正态的 χ² 分位数画等概率椭圆；
    * 轴的单位不同（元 vs %）时先 ``standardize=True`` 再聚类，否则距离由大单位主导；
    * k 是研究者选的，不是数据自己长出来的：图注必须写明 k、是否标准化；
    * 椭圆只是"该组数据的大致范围"，不是显著性检验，也不代表总体边界。
    """
    pal = palette()
    x = np.asarray(x, float); y = np.asarray(y, float)
    m = np.isfinite(x) & np.isfinite(y)
    x, y = x[m], y[m]
    if len(x) < 3:
        return np.zeros(len(x), dtype=int)
    if standardize:
        sd = np.where(np.std(np.column_stack([x, y]), axis=0, ddof=0) > 0,
                      np.std(np.column_stack([x, y]), axis=0, ddof=0), 1.0)
        z = (np.column_stack([x, y]) - np.mean(np.column_stack([x, y]), axis=0)) / sd
        lab, _ = _kmeans_xy(z[:, 0], z[:, 1], n_clusters, seed=seed)
    else:
        lab, _ = _kmeans_xy(x, y, n_clusters, seed=seed)
    k = int(lab.max()) + 1
    cols = colors or series_colors(k)
    chi2 = {0.90: 4.605, 0.95: 5.991, 0.99: 9.210}.get(round(float(level), 2),
                                                        5.991)
    handles = []
    for j in range(k):
        mj = lab == j
        if not mj.any():
            continue
        c = cols[j % len(cols)]
        ax.scatter(x[mj], y[mj], s=size, color=c, alpha=alpha,
                   edgecolor="white", linewidth=0.6, zorder=3)
        if mj.sum() >= 4:
            pts = np.column_stack([x[mj], y[mj]])
            cov = np.cov(pts.T)
            vals, vecs = np.linalg.eigh(cov)
            order = np.argsort(vals)[::-1]
            vals, vecs = vals[order], vecs[:, order]
            if np.all(np.isfinite(vals)) and vals[0] > 0:
                ang = math.degrees(math.atan2(vecs[1, 0], vecs[0, 0]))
                w, h = 2 * np.sqrt(np.maximum(vals, 0) * chi2)
                from matplotlib.patches import Ellipse
                ax.add_patch(Ellipse(pts.mean(axis=0), w, h, angle=ang,
                                     facecolor=c, edgecolor=c, alpha=0.10,
                                     lw=1.0, zorder=2))
                ax.add_patch(Ellipse(pts.mean(axis=0), w, h, angle=ang,
                                     facecolor="none", edgecolor=c, lw=1.0,
                                     ls=(0, (4, 3)), zorder=2))
        cen = np.array([x[mj].mean(), y[mj].mean()])
        ax.scatter([cen[0]], [cen[1]], marker="X", s=90, color=c,
                   edgecolor="white", linewidth=1.0, zorder=5)
        name = "簇 %d" % (j + 1)
        if annotate_n:
            name += "（n=%d）" % int(mj.sum())
        handles.append(Line2D([0], [0], marker="o", ls="", color=c,
                              markeredgecolor="white", label=name))
    ax.legend(handles=handles, loc="best", fontsize=_STATE["preset"]["note"])
    if unit_x:
        ax.set_xlabel(unit_x)
    if unit_y:
        ax.set_ylabel(unit_y)
    _clean(ax, grid="both", spines=("left", "bottom"))
    if labels is not None:
        do_all = len(x) <= 24
        _place_labels(ax, x, y, [str(lb) if do_all else "" for lb in labels])
    return lab


def bubble(ax, x, y, size, labels=None, size_ref=None, size_label="", unit_x="",
           unit_y="", color=None, alpha=0.55, scale_max=520, dec=0,
           legend_size=4):
    """气泡图：第三个变量放进面积（必须按面积缩放，半径编码会放大差异）。

    读者只能读"哪个明显大"，要精确值就在气泡旁标数字。
    """
    pal = palette()
    s = np.asarray(size, float)
    smin, smax = np.nanmin(s), np.nanmax(s)
    span = (smax - smin) or 1
    area = 40 + (s - smin) / span * (scale_max - 40)
    c = color or pal["secondary"]
    ax.scatter(x, y, s=area, color=c, alpha=alpha, edgecolor=pal["primary"],
               linewidth=0.8, zorder=3)
    if labels is not None:
        for xi, yi, lb in zip(x, y, labels):
            ax.annotate(str(lb), (xi, yi), xytext=(0, 0), textcoords="offset points",
                        ha="center", va="center",
                        fontsize=_STATE["preset"]["note"], color=pal["ink"])
    ref = size_ref if size_ref is not None else [smax]
    handles = []
    for rv in ref:
        a = 40 + (rv - smin) / span * (scale_max - 40)
        handles.append(Line2D([0], [0], marker="o", linestyle="",
                              markersize=math.sqrt(a) * 0.62 *
                              max(0.2, float(legend_size) / 4.0),
                              markerfacecolor=c, markeredgecolor=pal["primary"],
                              alpha=alpha, label=fmt_num(rv, dec)))
    leg = ax.legend(handles=handles, title=size_label, loc="lower right",
                    labelspacing=0.9, borderpad=0.8, handletextpad=1.2,
                    title_fontsize=_STATE["preset"]["note"])
    if leg.get_title():
        leg.get_title().set_color(pal["muted"])
    if unit_x:
        ax.set_xlabel(unit_x)
    if unit_y:
        ax.set_ylabel(unit_y)
    _clean(ax, grid="both", spines=("left", "bottom"))
    return ax


def connected_scatter(ax, x, y, labels=None, unit_x="", unit_y="", arrow=True,
                      dec=0, color=None, label_first=True):
    """连接散点图：两个变量的关系随时间移动，每个点标年份、用箭头示方向。"""
    pal = palette()
    c = color or pal["primary"]
    x = np.asarray(x, float); y = np.asarray(y, float)
    ax.plot(x, y, color=c, lw=1.0, alpha=0.85, zorder=3)
    ax.scatter(x, y, s=24, color=c, zorder=4, edgecolor="white", lw=0.8)
    if arrow and len(x) > 2:
        for i in range(len(x) - 2):
            ax.annotate("", xy=(x[i + 1], y[i + 1]),
                        xytext=(x[i] + 1e-9, y[i] + 1e-9),
                        arrowprops=dict(arrowstyle="-|>", color=pal["muted"],
                                        lw=0, mutation_scale=8, alpha=0.55),
                        zorder=5)
    dx = (np.nanmax(x) - np.nanmin(x)) or 1
    dy = (np.nanmax(y) - np.nanmin(y)) or 1
    ax.set_xlim(np.nanmin(x) - dx * 0.10, np.nanmax(x) + dx * 0.10)
    ax.set_ylim(np.nanmin(y) - dy * 0.12, np.nanmax(y) + dy * 0.12)
    if unit_x:
        ax.set_xlabel(unit_x)
    if unit_y:
        ax.set_ylabel(unit_y)
    _clean(ax, grid="both", spines=("left", "bottom"))
    if labels is not None:
        lab = [str(lb) if i % (1 if len(labels) <= 14 else 2) == 0 or i == len(labels) - 1
               else "" for i, lb in enumerate(labels)]
        if not label_first and lab:
            lab[0] = ""
        offs = [(6, 5) if i % 2 == 0 else (6, -10) for i in range(len(labels))]
        _place_labels(ax, x, y, lab, min_dx=0.075, min_dy=0.055, offsets=offs)
    return ax


def hexbin(ax, x, y, unit_x="", unit_y="", gridsize=28, mincnt=1, cmap=None):
    """二维分箱（hexbin）：上万个点时替代散点，用颜色深浅表示密度。"""
    pal = palette()
    cm = cmap or seq_cmap()
    hb = ax.hexbin(x, y, gridsize=gridsize, cmap=cm, mincnt=mincnt,
                   linewidths=0.15, edgecolors="white")
    cb = plt.colorbar(hb, ax=ax, pad=0.02, fraction=0.045)
    cb.set_label("观测数", fontsize=_STATE["preset"]["note"],
                 color=pal["muted"])
    cb.ax.tick_params(labelsize=_STATE["preset"]["note"], length=0)
    cb.outline.set_visible(False)
    if unit_x:
        ax.set_xlabel(unit_x)
    if unit_y:
        ax.set_ylabel(unit_y)
    _clean(ax, grid=None, spines=("left", "bottom"))
    return ax


def heatmap_xy(ax, matrix, xlabel="", ylabel="", fmt="{:.2f}", vmin=None,
               vmax=None, diverging=True, annot=True, cbar=True, square=True,
               mask_upper=False, label_fontsize=None):
    """XY 热力图（相关系数矩阵）：发散色板、刻度固定、必须标数字。

    相关系数矩阵请固定 ``vmin=-1, vmax=1``——不要跟着数据最大最小值拉伸。
    """
    pal = palette()
    df = pd.DataFrame(matrix)
    data = df.values.astype(float)
    if diverging:
        cmap = div_cmap()
        vmin = -1.0 if vmin is None else vmin
        vmax = 1.0 if vmax is None else vmax
    else:
        cmap = seq_cmap()
    if mask_upper:
        data = np.ma.array(data, mask=np.triu(np.ones_like(data, dtype=bool), k=1))
    im = ax.imshow(data, cmap=cmap, vmin=vmin, vmax=vmax)
    ax.set_xticks(range(df.shape[1]))
    ax.set_yticks(range(df.shape[0]))
    ax.set_xticklabels([str(c) for c in df.columns], rotation=0)
    ax.set_yticklabels([str(i) for i in df.index])
    ax.tick_params(length=0)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks(np.arange(-0.5, df.shape[1], 1), minor=True)
    ax.set_yticks(np.arange(-0.5, df.shape[0], 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=1.4)
    ax.tick_params(which="minor", length=0)
    if annot:
        mx = np.nanmax(np.abs(data))
        for i in range(df.shape[0]):
            for j in range(df.shape[1]):
                if isinstance(data, np.ma.MaskedArray) and data.mask[i, j]:
                    continue
                v = df.values[i, j]
                if v is None or (isinstance(v, float) and np.isnan(v)):
                    continue
                light = abs(v) > (mx * 0.62)
                ax.text(j, i, fmt.format(v), ha="center", va="center",
                        fontsize=label_fontsize or _STATE["preset"]["note"] * 1.1,
                        color="white" if light else pal["ink"])
    if square:
        ax.set_aspect("equal")
    if xlabel:
        ax.set_xlabel(xlabel)
    if ylabel:
        ax.set_ylabel(ylabel)
    if cbar:
        cb = plt.colorbar(im, ax=ax, pad=0.02, fraction=0.045)
        cb.outline.set_visible(False)
        cb.ax.tick_params(labelsize=_STATE["preset"]["note"], length=0,
                          colors=pal["muted"])
    return ax


def splom(fig, axes, df, diag="hist", upper="r", color=None, bins=16,
          point_size=8, label_fontsize=None):
    """散点图矩阵（SPLOM）：对角线放分布，下三角放散点，上三角放 r。

    ``axes`` 必须传入长度为 k*k 的 axes 列表（:func:`figure` 的返回）。
    """
    pal = palette()
    cols = list(df.columns)
    k = len(cols)
    data = df[cols].values.astype(float)
    c = color or pal["primary"]
    for i in range(k):
        for j in range(k):
            ax = axes[i * k + j]
            ax.tick_params(length=0, labelsize=(label_fontsize
                                                or _STATE["preset"]["note"] * 0.9))
            for s in ("top", "right"):
                ax.spines[s].set_visible(False)
            for s in ("left", "bottom"):
                ax.spines[s].set_color(pal["grid"])
            if i == j:
                if diag == "hist":
                    ax.hist(data[:, i], bins=bins, color=pal["light"],
                            edgecolor="white", linewidth=0.5)
                    ax.set_yticks([])
                else:
                    ax.axis("off")
            elif i > j:
                ax.scatter(data[:, j], data[:, i], s=point_size, color=c,
                           alpha=0.75, edgecolor="none")
                ax.grid(True, color=pal["grid"],
                        linewidth=_STATE["preset"]["grid_lw"] * 0.8)
            else:
                r = pearson_r(data[:, j], data[:, i])
                ax.axis("off")
                if upper == "r":
                    ax.text(0.5, 0.5, "r=%.2f" % r, ha="center", va="center",
                            fontsize=_STATE["preset"]["note"] * 1.3,
                            color=pal["accent"] if abs(r) > 0.6 else pal["muted"],
                            transform=ax.transAxes)
            if i == k - 1:
                ax.set_xlabel(str(cols[j]), fontsize=_STATE["preset"]["tick"])
            else:
                ax.set_xticklabels([])
            if j == 0 and i != j:
                ax.set_ylabel(str(cols[i]), fontsize=_STATE["preset"]["tick"])
            elif i != j:
                ax.set_yticklabels([])
    return axes


def parallel_coords(ax, df, color_by=None, highlight=None, alpha=0.35,
                    lw=1.0, sort_cols=None, normalize=True):
    """平行坐标图：多列数值看对象"轮廓相似性"；高亮 1–2 条才看得清。"""
    pal = palette()
    cols = list(df.columns)
    if sort_cols:
        cols = [c for c in sort_cols if c in cols] + [c for c in cols if c not in sort_cols]
    vals = df[cols].values.astype(float)
    if normalize:
        mn, mx = np.nanmin(vals, axis=0), np.nanmax(vals, axis=0)
        span = np.where((mx - mn) == 0, 1, mx - mn)
        vals = (vals - mn) / span
    x = np.arange(len(cols))
    hl = set([highlight] if isinstance(highlight, str) else (highlight or []))
    if color_by is not None:
        groups = _groups(df, color_by)
        gs = list(dict.fromkeys(groups))
        gcols = series_colors(len(gs))
        colors = [gcols[gs.index(g)] for g in groups]
    else:
        colors = [pal["light"]] * len(df)
    for i, row in enumerate(vals):
        name = str(df.index[i])
        emphasized = name in hl
        ax.plot(x, row, color=pal["accent"] if emphasized else colors[i],
                alpha=1.0 if emphasized else alpha,
                lw=lw * (2.0 if emphasized else 1.0), zorder=4 if emphasized else 3)
        if emphasized:
            ax.annotate(name, (x[-1], row[-1]), xytext=(6, 0),
                        textcoords="offset points", va="center", ha="left",
                        fontsize=_STATE["preset"]["tick"], color=pal["accent"])
    for xi in x:
        ax.axvline(xi, color=pal["grid"], lw=0.8, zorder=1)
    ax.set_xticks(x)
    ax.set_xticklabels(cols)
    ax.set_ylim(-0.06, 1.06)
    ax.set_yticks([])
    ax.set_xlim(-0.25, len(cols) - 0.6)
    _clean(ax, grid=None, spines=("bottom",))
    if color_by is not None:
        gs = list(dict.fromkeys(groups))
        gcols = series_colors(len(gs))
        ax.legend(handles=[Line2D([0], [0], color=gcols[i], lw=2) for i in range(len(gs))],
                  labels=gs, loc="upper center", bbox_to_anchor=(0.5, -0.09),
                  ncol=len(gs))
    return ax


# ---------------------------------------------------------------------------
# 6b. 聚类结构：树状图 / 聚类热图
# ---------------------------------------------------------------------------
def dendrogram(ax, matrix, labels=None, method="ward", metric="euclidean",
               orientation="left", color_threshold=None, leaf_font_size=None,
               line_width=None):
    """层次聚类树状图：谁和谁更像、在什么距离上合并。

    ``matrix`` 每行一个对象、每列一个变量；**变量量纲不同时先标准化**，
    否则距离由大单位变量主导。``method`` 是链接方式（ward/average/complete/
    single），换一种链接，树就可能换一个形状——方法必须写进图注。
    树只说明"相似性结构"，不是显著性检验；叶子多时标签会挤，可只标关键对象。
    """
    from scipy.cluster.hierarchy import linkage, dendrogram as _dend
    pal = palette()
    arr = np.asarray(matrix, float)
    Z = linkage(arr, method=method, metric=metric)
    if color_threshold is None:
        color_threshold = 0.7 * float(np.max(Z[:, 2])) if len(Z) else 0.0
    cycle = [pal["primary"], pal["accent"], pal["secondary"], pal["sand"]]
    lw = line_width or (_STATE["preset"]["lw"] * 0.9)

    def _link_color(k):
        return cycle[int(k) % len(cycle)]

    d = _dend(Z, labels=labels, orientation=orientation,
              color_threshold=float(color_threshold),
              link_color_func=_link_color, ax=ax,
              leaf_font_size=leaf_font_size or _STATE["preset"]["tick"] * 0.95)
    for coll in ax.collections:
        try:
            coll.set_linewidth(lw)
        except Exception:
            pass
    ax.tick_params(length=0, colors=pal["ink"])
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(pal["grid"])
    ax.spines["bottom"].set_color(pal["grid"])
    ax.grid(False)
    if orientation in ("left", "right"):
        ax.set_xlabel("聚类距离（%s）" % method)
    else:
        ax.set_ylabel("聚类距离（%s）" % method)
    return d


def clustermap(fig, matrix, row_labels=None, col_labels=None, method="ward",
               metric="euclidean", cmap=None, vmin=None, vmax=None,
               annot=False, fmt="{:.2f}", cbar=True, label_fontsize=None):
    """聚类热图：先按层次聚类重排行列，再画热力图（``sns.clustermap`` 的静态实现）。

    调用前用 ``vk.blank()`` 起画布；返回 ``dict(heatmap, row_dendrogram,
    col_dendrogram, row_order, col_order, image)``。
    行＝对象、列＝变量；含负值时默认发散色板并对称固定刻度，否则用单色顺序板。
    **聚类只重排、不改变数值**；不同链接方法/是否标准化会改变分组，必须在图注说明。
    本函数未封装 ``row_colors/col_colors`` 分类色条；需要时可在行/列树状图与热图之间
    再加一条窄 ``imshow`` 轴放分类颜色。
    """
    from scipy.cluster.hierarchy import linkage, leaves_list, dendrogram as _dend
    pal = palette()
    arr = np.asarray(matrix, float)
    n_rows, n_cols = arr.shape
    if row_labels is None:
        row_labels = ["行%d" % (i + 1) for i in range(n_rows)]
    if col_labels is None:
        col_labels = ["列%d" % (j + 1) for j in range(n_cols)]
    row_labels = [str(x) for x in row_labels]
    col_labels = [str(x) for x in col_labels]
    Zr = linkage(arr, method=method, metric=metric) if n_rows > 1 else None
    Zc = linkage(arr.T, method=method, metric=metric) if n_cols > 1 else None
    ro = leaves_list(Zr) if Zr is not None else np.arange(n_rows)
    co = leaves_list(Zc) if Zc is not None else np.arange(n_cols)
    gs = fig.add_gridspec(2, 2, width_ratios=[0.20, 1.0],
                          height_ratios=[0.18, 1.0], wspace=0.03, hspace=0.03)
    ax_col = fig.add_subplot(gs[0, 1])
    ax_row = fig.add_subplot(gs[1, 0])
    ax_heat = fig.add_subplot(gs[1, 1])

    def _color(k):
        return [pal["primary"], pal["accent"], pal["secondary"]][int(k) % 3]

    if Zc is not None:
        _dend(Zc, orientation="top", no_labels=True,
              link_color_func=_color, ax=ax_col,
              color_threshold=0.7 * float(np.max(Zc[:, 2])))
    ax_col.axis("off")
    if Zr is not None:
        _dend(Zr, orientation="left", no_labels=True,
              link_color_func=_color, ax=ax_row,
              color_threshold=0.7 * float(np.max(Zr[:, 2])))
    ax_row.axis("off")

    sub = arr[np.ix_(ro, co)]
    if vmin is None and vmax is None and np.nanmin(sub) < 0:
        vmax = float(np.nanmax(np.abs(sub)))
        vmin = -vmax
        cmap = cmap or div_cmap()
    else:
        cmap = cmap or (div_cmap() if np.nanmin(sub) < 0 else seq_cmap())
    im = ax_heat.imshow(sub, aspect="auto", cmap=cmap, vmin=vmin, vmax=vmax,
                        interpolation="nearest")
    ax_heat.set_xticks(np.arange(n_cols))
    ax_heat.set_xticklabels([col_labels[j] for j in co],
                            rotation=90 if n_cols > 8 else 45,
                            ha="center", fontsize=label_fontsize or
                            _STATE["preset"]["note"])
    ax_heat.set_yticks(np.arange(n_rows))
    ax_heat.set_yticklabels([row_labels[i] for i in ro],
                            fontsize=label_fontsize or _STATE["preset"]["note"])
    ax_heat.tick_params(length=0)
    for s in ax_heat.spines.values():
        s.set_visible(False)
    if annot and n_rows * n_cols <= 144:
        for i in range(n_rows):
            for j in range(n_cols):
                v = sub[i, j]
                ax_heat.text(j, i, fmt.format(v), ha="center", va="center",
                             fontsize=_STATE["preset"]["note"] * 0.9,
                             color="white" if rel_luminance(
                                 im.cmap(im.norm(v))) < 0.45 else pal["ink"])
    if cbar:
        cb = fig.colorbar(im, ax=ax_heat, fraction=0.046, pad=0.02)
        cb.outline.set_visible(False)
        cb.ax.tick_params(labelsize=_STATE["preset"]["note"], length=0)
    return {"heatmap": ax_heat, "row_dendrogram": ax_row,
            "col_dendrogram": ax_col, "row_order": ro, "col_order": co,
            "image": im}


# ---------------------------------------------------------------------------
# 7. 流向与网络
# ---------------------------------------------------------------------------
def sankey(ax, links, node_colors=None, node_width=0.055, pad=0.02, unit="",
           dec=0, value_fmt=None, label_gap=0.012, title_nodes=None,
           orient: str = "h"):
    """桑基图：边宽 = 流量，节点守恒（起点总宽总和 = 终点总宽总和）。

    ``links``: [(来源, 去向, 数值), ...]；自动分层（无入边者为第 0 层）。
    ``orient="v"`` 画竖向桑基（竖向桑基图）：层从上往下、节点左右排。
    ``title_nodes`` 可把节点名替换成显示名；``value_fmt`` 可传格式串（如 ``"{:.0f}"``）
    或函数，控制节点数值的写法。
    """
    pal = palette()
    orient = str(orient).lower()
    if orient in ("v", "vertical", "竖", "竖向"):
        vertical = True
    elif orient in ("h", "horizontal", "横", "横向"):
        vertical = False
    else:
        raise ValueError("sankey: orient 需为 'h' 或 'v'")
    links = [(str(a), str(b), float(v)) for a, b, v in links if float(v) > 0]
    nodes = list(dict.fromkeys([l[0] for l in links] + [l[1] for l in links]))
    names = {n: str((title_nodes or {}).get(n, n)) for n in nodes}

    def _vfmt(x):
        if value_fmt is None:
            return fmt_num(x, dec, unit)
        if callable(value_fmt):
            return str(value_fmt(x))
        try:
            return str(value_fmt).format(x)
        except Exception:
            return fmt_num(x, dec, unit)
    # ---- 分层：最长路径（有环时退化为按出现顺序）
    level = {n: 0 for n in nodes}
    for _ in range(len(nodes) + 1):
        changed = False
        for a, b, _v in links:
            if level[b] < level[a] + 1 and level[a] + 1 <= len(nodes):
                level[b] = level[a] + 1
                changed = True
        if not changed:
            break
    levels = sorted(set(level.values()))
    layers = {L: [n for n in nodes if level[n] == L] for L in levels}
    max_layer = max(levels) or 1
    # ---- 每个节点的流量 = max(in, out)
    inflow = {n: 0.0 for n in nodes}
    outflow = {n: 0.0 for n in nodes}
    for a, b, v in links:
        outflow[a] += v
        inflow[b] += v
    flow = {n: max(inflow[n], outflow[n]) for n in nodes}
    # 归一化基准：任一层的流量总和（保证每层都填满 0—1，节点守恒）
    total = max(sum(flow[n] for n in layers[L]) for L in levels) or 1.0
    # ---- 层内布局：按流量降序，减少流带交叉
    ypos = {}
    for L in levels:
        ns = sorted(layers[L], key=lambda n: -flow[n])
        layers[L] = ns
        gap_total = pad * (len(ns) - 1) if len(ns) > 1 else 0
        usable = 1.0 - gap_total
        y = 0.0
        for n in ns:
            h = flow[n] / total * usable
            ypos[n] = (y, h)
            y += h + pad
    xpos = {L: (L / max_layer if max_layer else 0) for L in levels}
    cols = node_colors or series_colors(len(nodes))
    # ---- 节点块
    if vertical:
        for i, n in enumerate(nodes):
            f0, h = ypos[n]
            L = level[n]
            yc = 1.0 - xpos[L]
            ax.add_patch(Rectangle((f0, yc - node_width / 2), h, node_width,
                                   facecolor=cols[i % len(cols)], zorder=5,
                                   edgecolor="white", lw=0.6))
            xc = f0 + h / 2
            many = len(layers[L]) > 4 and L in (0, max_layer)
            if L == 0:
                ty, va = yc + node_width / 2 + label_gap, "bottom"
            elif L == max_layer:
                ty, va = yc - node_width / 2 - label_gap, "top"
            else:
                ty, va = yc + node_width / 2 + label_gap, "bottom"
            common = dict(fontsize=_STATE["preset"]["note"] * (0.92 if many else 1.02),
                          color=pal["ink"], linespacing=1.2, zorder=6,
                          bbox=dict(boxstyle="round,pad=0.16", fc=pal["bg"],
                                    ec="none", alpha=0.80))
            label = "%s\n%s" % (names[n], _vfmt(flow[n]))
            if many:
                # 节点很窄时把标签竖排，避免相邻节点文字叠成一片
                if L == 0:
                    ax.text(xc, ty, label, rotation=90, ha="left", va="center",
                            rotation_mode="anchor", **common)
                else:
                    ax.text(xc, ty, label, rotation=90, ha="right", va="center",
                            rotation_mode="anchor", **common)
            else:
                ax.text(xc, ty, label, ha="center", va=va, **common)
        # 流带：沿 y 方向的 S 曲线
        out_off = {n: ypos[n][0] for n in nodes}
        in_off = {n: ypos[n][0] for n in nodes}
        links_draw = sorted(links, key=lambda t: (nodes.index(t[0]), ypos[t[1]][0]))
        for a, b, v in links_draw:
            ya = 1.0 - xpos[level[a]] + node_width / 2
            yb = 1.0 - xpos[level[b]] - node_width / 2
            thick = v / total
            fa0 = out_off[a]
            out_off[a] += thick
            fb0 = in_off[b]
            in_off[b] += thick
            ym = (ya + yb) / 2
            verts = [(fa0, ya), (fa0, ym), (fb0, ym), (fb0, yb),
                     (fb0 + thick, yb),
                     (fb0 + thick, ym), (fa0 + thick, ym), (fa0 + thick, ya),
                     (fa0, ya)]
            codes = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4,
                     Path.LINETO,
                     Path.CURVE4, Path.CURVE4, Path.CURVE4,
                     Path.CLOSEPOLY]
            c = cols[nodes.index(a) % len(cols)]
            ax.add_patch(PathPatch(Path(verts, codes), fc=c, ec="none",
                                   alpha=0.42, zorder=2))
        ax.set_xlim(-0.04, 1.04)
        ax.set_ylim(-0.32, 1.30)
    else:
        # ---- 节点块（首层标签在左、末层在右、中间层在左，避免压住流带）
        label_ys = {}
        for L in levels:  # 先算标签纵坐标，再做同侧防重叠
            placed = []
            for n in sorted(layers[L], key=lambda m: ypos[m][0]):
                y0, h = ypos[n]
                y = y0 + h / 2
                for py in placed:
                    if abs(y - py) < 0.078:
                        y = py + 0.078
                placed.append(y)
                label_ys[n] = y
        for i, n in enumerate(nodes):
            y0, h = ypos[n]
            ax.add_patch(Rectangle((xpos[level[n]] - node_width / 2, y0),
                                   node_width, h,
                                   facecolor=cols[i % len(cols)], zorder=5,
                                   edgecolor="white", lw=0.6))
            side = "right" if level[n] == max_layer else "left"
            tx = xpos[level[n]] + (node_width / 2 + label_gap if side == "right"
                                   else -node_width / 2 - label_gap)
            ax.text(tx, label_ys[n], "%s\n%s" % (names[n], _vfmt(flow[n])),
                    ha="left" if side == "right" else "right", va="center",
                    fontsize=_STATE["preset"]["note"] * 1.05, color=pal["ink"],
                    linespacing=1.3)
        # ---- 流带（上边界正向贝塞尔 + 下边界反向贝塞尔，闭合成带）
        out_off = {n: ypos[n][0] for n in nodes}
        in_off = {n: ypos[n][0] for n in nodes}
        links_draw = sorted(links, key=lambda t: (nodes.index(t[0]), ypos[t[1]][0]))
        for a, b, v in links_draw:
            x0 = xpos[level[a]] + node_width / 2
            x1 = xpos[level[b]] - node_width / 2
            thick = v / total
            ya0 = out_off[a]
            out_off[a] += thick
            yb0 = in_off[b]
            in_off[b] += thick
            xm = (x0 + x1) / 2
            verts = [(x0, ya0), (xm, ya0), (xm, yb0), (x1, yb0),
                     (x1, yb0 + thick),
                     (xm, yb0 + thick), (xm, ya0 + thick), (x0, ya0 + thick),
                     (x0, ya0)]
            codes = [Path.MOVETO, Path.CURVE4, Path.CURVE4, Path.CURVE4,
                     Path.LINETO,
                     Path.CURVE4, Path.CURVE4, Path.CURVE4,
                     Path.CLOSEPOLY]
            c = cols[nodes.index(a) % len(cols)]
            ax.add_patch(PathPatch(Path(verts, codes), fc=c, ec="none",
                                   alpha=0.42, zorder=2))
        ax.set_xlim(-0.16, 1.16)
        ax.set_ylim(-0.04, 1.04)
    ax.axis("off")
    return ax


def network(ax, nodes, edges, pos=None, label_offset=0.02, node_size=120,
            color_by=None, edge_width_by=None, directed=False, seed=7,
            show_labels=None, node_scale=True, cmap_nodes=None):
    """网络图：谁和谁相连、关系有多强（``edges``: [(a, b, weight)]）。

    ``directed=True`` 画箭头；``edge_width_by`` 可传固定线宽或 ``f(weight)``；
    ``cmap_nodes`` 按节点强度着色；``label_offset`` 控制标签离节点的高度。
    """
    pal = palette()
    nodes = list(dict.fromkeys(nodes))
    idx = {n: i for i, n in enumerate(nodes)}
    w = np.array([e[2] if len(e) > 2 else 1.0 for e in edges], float).reshape(-1, 1)
    if pos is None:
        pos = _spring_layout(nodes, edges, seed=seed)
    weights = np.array([e[2] if len(e) > 2 else 1.0 for e in edges], float)
    wmax = weights.max() if len(weights) else 1.0
    for (a, b, *rest), wv in zip(edges, weights):
        if a not in idx or b not in idx:
            continue
        (x0, y0), (x1, y1) = pos[a], pos[b]
        alpha = 0.35 + 0.5 * (wv / wmax) if wmax else 0.5
        if edge_width_by is None:
            lw = 0.4 + 3.2 * (wv / wmax if wmax else 0.5)
        elif callable(edge_width_by):
            lw = float(edge_width_by(wv))
        else:
            lw = float(edge_width_by)
        if directed:
            ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                        arrowprops=dict(arrowstyle="-|>", color=pal["secondary"],
                                        lw=lw, alpha=alpha, mutation_scale=8,
                                        shrinkA=4, shrinkB=4), zorder=2)
        else:
            ax.plot([x0, x1], [y0, y1], color=pal["secondary"], alpha=alpha,
                    lw=lw, zorder=2, solid_capstyle="round")
    if color_by is not None:
        groups = list(color_by.values()) if isinstance(color_by, dict) else list(color_by)
        gs = list(dict.fromkeys(groups))
        gcols = series_colors(len(gs))
        cols = [gcols[gs.index(g)] for g in groups]
    elif cmap_nodes is not None:
        strengths = {n: 0.0 for n in nodes}
        for e, wv in zip(edges, weights):
            strengths[e[0]] = strengths.get(e[0], 0) + wv
            if len(e) > 1:
                strengths[e[1]] = strengths.get(e[1], 0) + wv
        smax = max(strengths.values()) or 1.0
        cols = [cmap_nodes(0.15 + 0.75 * strengths.get(n, 0) / smax)
                for n in nodes]
    else:
        cols = [pal["primary"]] * len(nodes)
    if node_scale:
        strengths = {n: 0.0 for n in nodes}
        for e, wv in zip(edges, weights):
            strengths[e[0]] = strengths.get(e[0], 0) + wv
            if len(e) > 1:
                strengths[e[1]] = strengths.get(e[1], 0) + wv
        smax = max(strengths.values()) or 1
        sizes = [node_size * (0.45 + 0.75 * strengths.get(n, 0) / smax) for n in nodes]
    else:
        sizes = [node_size] * len(nodes)
    ax.scatter([pos[n][0] for n in nodes], [pos[n][1] for n in nodes], s=sizes,
               color=cols, zorder=4, edgecolor="white", linewidth=0.9)
    sl = show_labels if show_labels is not None else nodes
    lab_dy = max(4.0, float(label_offset) * 500.0)
    for n in nodes:
        if n in sl:
            ax.annotate(str(n), pos[n], xytext=(0, lab_dy),
                        textcoords="offset points", ha="center", va="bottom",
                        fontsize=_STATE["preset"]["note"] * 1.05, color=pal["ink"])
    ax.set_aspect("equal")
    ax.set_xlim(-0.10, 1.10)
    ax.set_ylim(-0.12, 1.12)
    ax.axis("off")
    return ax


def residual_sticks(ax, x, y, yhat):
    """残差竖线：把每个点连到回归线，上下用两色区分（故事往往在偏离处）。"""
    pal = palette()
    for xi, yi, yh in zip(x, y, yhat):
        ax.plot([xi, xi], [yi, yh], color=pal["secondary"] if yi >= yh else pal["accent"],
                lw=0.9, zorder=2)
    return ax


def label_points(ax, x, y, labels, fontsize=None, color=None, offsets=None):
    """给少数关键点贴标签（点多时只标值得讲的点）。"""
    pal = palette()
    for i, (xi, yi, lb) in enumerate(zip(x, y, labels)):
        off = offsets[i] if offsets else (4, 4)
        ax.annotate(str(lb), (xi, yi), xytext=off, textcoords="offset points",
                    fontsize=fontsize or _STATE["preset"]["note"],
                    color=color or pal["muted"], ha="left", va="bottom")
    return ax


# ---------------------------------------------------------------------------
# 8. 分布族（直方 / 箱线 / 小提琴 / 蜂群）
# ---------------------------------------------------------------------------
def _kde(v, n: int = 200, bw_adjust: float = 1.0, clip: bool = False, grid=None):
    """高斯核密度（Silverman 稳健带宽），不依赖 scipy。

    ``bw_adjust``: 带宽乘数（>1 更平滑、<1 更细，等同 seaborn 的 ``bw_adjust``）；
    ``clip=True``: 截断到数据范围（等同 ``cut=0``）——收入/时间这类有下界的数据必须截断，
    否则密度曲线会"溢出"到负数。
    """
    v = np.asarray(v, float)
    v = v[~np.isnan(v)]
    if len(v) < 4:
        return None, None
    sd = float(np.std(v, ddof=1))
    q1, q3 = np.percentile(v, [25, 75])
    iqr = float(q3 - q1)
    sigma = min(sd, iqr / 1.349) if iqr > 0 else sd
    if not np.isfinite(sigma) or sigma <= 0:
        return None, None
    bw = 0.9 * sigma * len(v) ** (-0.2) * float(bw_adjust)
    if grid is None:
        xs = np.linspace(v.min() - 3 * bw, v.max() + 3 * bw, n)
    else:
        xs = np.asarray(grid, float)
    z = (xs[:, None] - v[None, :]) / bw
    dens = np.exp(-0.5 * z ** 2).sum(axis=1) / (len(v) * bw * np.sqrt(2 * np.pi))
    if clip:
        keep = (xs >= v.min()) & (xs <= v.max())
        if keep.sum() >= 2:
            xs, dens = xs[keep], dens[keep]
    return xs, dens


def hist(ax, vals, bins=12, kde=True, color=None, unit="", dec=0, mean_line=True,
         median_line=False, xlabel=None, ylabel=None, density=False, rug=False,
         bw_adjust=1.0, cut=False):
    """直方图（＋核密度曲线）：回答"分布长什么样"——单峰还是双峰、偏哪边、有没有离群。

    ``bins`` 可传整数，也可传规则名 ``"sturges" | "scott" | "fd" | "auto"``
    （FD 用 IQR，最不怕离群点，偏态数据首选；auto 取 Sturges 与 FD 中箱宽较小者）。
    柱宽（分箱）会改变结论，所以要在副标题里写明箱宽或规则；``rug=True`` 在底部
    叠上每个观测的短竖线（样本不大时让原始点露出来）。

    纵轴默认是频数；``density=True`` 时柱子与曲线都换成密度（可比较不同样本量），
    此时 ``ylabel`` 默认"密度"。
    """
    pal = palette()
    v = np.asarray(vals, float)
    v = v[~np.isnan(v)]
    if isinstance(bins, str):
        bins = np.histogram_bin_edges(v, bins=bins)
    counts, edges = np.histogram(v, bins=bins, density=density)
    ax.hist(v, bins=edges, color=color or pal["primary"], density=density,
            alpha=0.88, edgecolor="white", linewidth=0.6, zorder=3)
    bw = float(edges[1] - edges[0]) if len(edges) > 1 else 1.0
    top = float(np.nanmax(counts)) if len(counts) else 1.0
    if kde:
        xs, dens = _kde(v, bw_adjust=bw_adjust, clip=cut)
        if xs is not None:
            scale = 1.0 if density else len(v) * bw
            ax.plot(xs, dens * scale, color=pal["accent"],
                    lw=_STATE["preset"]["lw"] * 1.3, zorder=4)
            top = max(top, float(np.nanmax(dens * scale)))
    top *= 1.18
    ax.set_ylim(0, top)
    if rug:
        ax.plot(v, np.full(len(v), top * 0.012), marker="|", linestyle="none",
                markersize=5, color=pal["muted"], alpha=0.5, zorder=5)
    lo, hi = ax.get_xlim()
    mid = lo + (hi - lo) / 2
    lines = [(float(np.mean(v)), "均值", pal["muted"])] if mean_line else []
    if median_line:
        lines.append((float(np.median(v)), "中位数", pal["ink"]))
    for k, (xv, tag, col) in enumerate(lines):
        ax.axvline(xv, color=col, lw=0.85, ls=(0, (3, 3)), zorder=2)
        ax.annotate("%s %s" % (tag, fmt_num(xv, dec, unit)), (xv, top * (0.95 - 0.10 * k)),
                    xytext=(4 if xv <= mid else -4, 0), textcoords="offset points",
                    ha="left" if xv <= mid else "right", va="center",
                    fontsize=_STATE["preset"]["note"], color=col, zorder=6)
    _clean(ax, grid="y", spines=("left", "bottom"))
    if xlabel:
        ax.set_xlabel(xlabel)
    ylabel = ylabel or ("密度" if density else "频数")
    if ylabel:
        ax.set_ylabel(ylabel)
    return ax


def box(ax, groups, unit="", dec=1, color=None, width=0.5, show_fliers=True,
        labels=True):
    """箱线图：五数概括（Q1/中位数/Q3/上下须）+ 离群点，一组一箱。

    ``groups``: dict（名称 → 数值序列）或 DataFrame。比直方图省墨、便于并列比较，
    但**看不出双峰**——怀疑多峰时补一张直方图或小提琴图。
    """
    pal = palette()
    if isinstance(groups, pd.DataFrame):
        names, data = [str(c) for c in groups.columns], [groups[c].values for c in groups.columns]
    else:
        names, data = [str(k) for k in groups.keys()], [np.asarray(v, float) for v in groups.values()]
    ax.boxplot(data, patch_artist=True, widths=width, showfliers=show_fliers,
               medianprops=dict(color=pal["accent"], lw=1.3),
               whiskerprops=dict(color=pal["muted"], lw=0.85),
               capprops=dict(color=pal["muted"], lw=0.85),
               boxprops=dict(facecolor=color or pal["light"],
                             edgecolor=pal["primary"], lw=0.8),
               flierprops=dict(marker="o", markersize=2.2, markeredgewidth=0,
                               markerfacecolor=pal["muted"], alpha=0.75))
    ax.set_xticks(range(1, len(data) + 1))
    ax.set_xticklabels(names)
    if labels:
        for i, arr in enumerate(data, start=1):
            a = np.asarray(arr, float)
            a = a[~np.isnan(a)]
            if not len(a):
                continue
            med = float(np.median(a))
            ax.annotate(fmt_num(med, dec, unit), (i + width / 2.0 + 0.04, med),
                        xytext=(0, 0), textcoords="offset points", ha="left",
                        va="center", fontsize=_STATE["preset"]["note"], color=pal["ink"])
    _clean(ax, grid="y", spines=("left",))
    ax.set_xlim(0.4, len(data) + 0.95)
    return ax


def violin(ax, groups, unit="", dec=1, width=0.78, alpha=0.78, show_box=True):
    """小提琴图：核密度轮廓 + 内嵌四分位，既能看偏度也能看双峰。

    轮廓是按组各自缩放的**密度估计**，不要把两组的"胖瘦"直接读成样本量；
    比较样本量请用蜂群图或在标题里写出 n。
    """
    pal = palette()
    if isinstance(groups, pd.DataFrame):
        names, data = [str(c) for c in groups.columns], [groups[c].values for c in groups.columns]
    else:
        names, data = [str(k) for k in groups.keys()], [np.asarray(v, float) for v in groups.values()]
    parts = ax.violinplot(data, showextrema=False, widths=width)
    cols = series_colors(len(data)) if len(data) > 1 else [pal["primary"]]
    for body, c in zip(parts["bodies"], cols):
        body.set_facecolor(c)
        body.set_edgecolor("white")
        body.set_linewidth(0.8)
        body.set_alpha(alpha)
    if show_box:
        for i, arr in enumerate(data, start=1):
            a = np.asarray(arr, float)
            a = a[~np.isnan(a)]
            if not len(a):
                continue
            q1, med, q3 = np.percentile(a, [25, 50, 75])
            ax.plot([i, i], [q1, q3], color=pal["ink"], lw=1.0, zorder=5)
            ax.plot([i - width * 0.10, i + width * 0.10], [med, med],
                    color="white", lw=1.8, zorder=6, solid_capstyle="butt")
            ax.scatter([i], [med], s=10, color=pal["ink"], zorder=7, edgecolor="none")
    ax.set_xticks(range(1, len(data) + 1))
    ax.set_xticklabels(names)
    if unit:
        ax.set_ylabel(unit)
    _clean(ax, grid="y", spines=("left",))
    ax.set_xlim(0.4, len(data) + 0.6)
    return ax


def beeswarm(ax, groups, unit="", dec=1, step=0.045, size=16, alpha=0.85,
             show_median=True):
    """蜂群图（binned dot strip）：每个观测一个点，重叠处左右让开。

    点少（每组 ≤ 300）时它比箱线图诚实——样本量、离群、多峰全部可见；
    点太多会糊，改用箱线图或密度图。同一纵轴 = 同一尺度，特别注意别把不同量纲并排。
    """
    pal = palette()
    if isinstance(groups, pd.DataFrame):
        names, data = [str(c) for c in groups.columns], [groups[c].values for c in groups.columns]
    else:
        names, data = [str(k) for k in groups.keys()], [np.asarray(v, float) for v in groups.values()]
    cols = series_colors(len(data)) if len(data) > 1 else [pal["primary"]]
    for i, (arr, c) in enumerate(zip(data, cols), start=1):
        a = np.asarray(arr, float)
        a = np.sort(a[~np.isnan(a)])
        if not len(a):
            continue
        nb = int(max(3, min(14, round(len(a) ** 0.5 * 1.6))))
        edges = np.linspace(a[0], a[-1] + 1e-9, nb + 1)
        which = np.clip(np.digitize(a, edges) - 1, 0, nb - 1)
        for b in range(nb):
            idx = np.where(which == b)[0]
            m = len(idx)
            if not m:
                continue
            off = (np.arange(m) - (m - 1) / 2.0) * step
            ax.scatter(i + off, a[idx], s=size, color=c, alpha=alpha,
                       edgecolor="white", linewidth=0.4, zorder=3)
        if show_median:
            med = float(np.median(a))
            ax.plot([i - 0.26, i + 0.26], [med, med], color=pal["ink"], lw=1.5, zorder=5)
    ax.set_xticks(range(1, len(data) + 1))
    ax.set_xticklabels(["%s\nn=%d" % (nm, int(np.sum(~np.isnan(np.asarray(d, float)))))
                        for nm, d in zip(names, data)])
    if unit:
        ax.set_ylabel(unit)
    _clean(ax, grid="y", spines=("left",))
    ax.set_xlim(0.5, len(data) + 0.7)
    return ax


# ---------------------------------------------------------------------------
# 8b. 叠加与复合分布（2–3 张图叠成一张：每层回答不同问题）
# ---------------------------------------------------------------------------
def _split_groups(groups):
    """dict / DataFrame / Series / 数组 → ``(names, [arrays])``，分布族共用。"""
    if isinstance(groups, pd.DataFrame):
        return ([str(c) for c in groups.columns],
                [np.asarray(groups[c].values, float) for c in groups.columns])
    if isinstance(groups, pd.Series):
        return [str(groups.name if groups.name is not None else "样本")], \
               [np.asarray(groups.values, float)]
    if isinstance(groups, dict):
        return ([str(k) for k in groups.keys()],
                [np.asarray(v, float) for v in groups.values()])
    arr = np.asarray(groups, float)
    if arr.ndim == 2:
        return (["系列%d" % (j + 1) for j in range(arr.shape[1])],
                [arr[:, j] for j in range(arr.shape[1])])
    return ["样本"], [arr.ravel()]


def raincloud(ax, groups, unit="", dec=1, width=0.34, side="left", alpha=0.72,
              bw_adjust=1.0, cut=0.0, max_points=400, size=9, show_box=True,
              show_mean=False):
    """雨云图：半小提琴（云）＋ 窄箱线（伞）＋ 抖动原始点（雨）——三张图叠成一张。

    * 云：半边核密度，看形状（双峰、偏态）；
    * 伞：窄箱线，读中位数与四分位距；
    * 雨：每个观测一个点，看样本量与离群。
    回应 Weissgerber et al. (2015)：摘要与原始数据必须同时出现。每组几十到几百个
    观测最合适；组数 >6 改用 :func:`ridge`，点太多改用 :func:`violin`。
    ``cut=0`` 表示密度不超出数据范围（有界数据必须如此）；``bw_adjust`` 同 seaborn。
    """
    pal = palette()
    names, data = _split_groups(groups)
    cols = series_colors(len(data)) if len(data) > 1 else [pal["primary"]]
    n = len(data)
    rng = np.random.default_rng(11)
    for i, (arr, c) in enumerate(zip(data, cols), start=1):
        a = np.asarray(arr, float)
        a = a[np.isfinite(a)]
        if not len(a):
            continue
        cloud_x = i - 0.10 if side == "left" else i + 0.10
        direction = -1 if side == "left" else 1
        if len(a) >= 8:
            xs, dens = _kde(a, bw_adjust=bw_adjust, clip=(cut <= 0))
            if xs is not None and dens is not None and dens.max() > 0:
                s = width / float(dens.max())
                ax.fill_betweenx(xs, cloud_x + direction * dens * s, cloud_x,
                                 color=c, alpha=alpha, lw=0, zorder=2)
                ax.plot(cloud_x + direction * dens * s, xs, color="white",
                        lw=0.8, zorder=3)
        if show_box:
            ax.boxplot([a], positions=[i + 0.12], widths=0.11, vert=True,
                       patch_artist=True, showfliers=False,
                       medianprops=dict(color=pal["ink"], lw=1.2),
                       whiskerprops=dict(color=pal["muted"], lw=0.8),
                       capprops=dict(color=pal["muted"], lw=0.8),
                       boxprops=dict(facecolor=pal["light"], edgecolor=c, lw=0.9))
        rain_x = i + 0.30
        plot_vals = a
        if len(a) > max_points:
            plot_vals = rng.choice(a, max_points, replace=False)
        jit = rng.uniform(-0.055, 0.055, len(plot_vals))
        ax.scatter(rain_x + jit, plot_vals, s=size, color=c, alpha=0.55,
                   edgecolor="white", linewidth=0.3, zorder=4)
        if show_mean:
            ax.scatter([i + 0.12], [float(np.mean(a))], marker="D", s=12,
                       color=pal["ink"], zorder=6)
    ax.set_xticks(range(1, n + 1))
    ax.set_xticklabels(["%s\nn=%d" % (nm, int(np.isfinite(np.asarray(d, float)).sum()))
                        for nm, d in zip(names, data)])
    if unit:
        ax.set_ylabel(unit)
    _clean(ax, grid="y", spines=("left",))
    ax.set_xlim(0.35, n + 0.72)
    return ax


def box_strip(ax, groups, unit="", dec=1, width=0.44, jitter=0.11, size=9,
              alpha=0.45, show_mean=False):
    """箱线图 ＋ 原始点：箱看五数，点看样本量与离群——比只画箱线图诚实。

    Weissgerber et al. (2015)：小样本必须让每个观测可见。每组 ≤300 点时最好用；
    点再多改用 :func:`raincloud` 或 :func:`violin`。
    """
    pal = palette()
    names, data = _split_groups(groups)
    clean = [np.asarray(a, float)[np.isfinite(a)] for a in data]
    cols = series_colors(len(data)) if len(data) > 1 else [pal["primary"]]
    bp = ax.boxplot(clean, positions=range(1, len(clean) + 1), widths=width,
                    patch_artist=True, showfliers=False,
                    medianprops=dict(color=pal["ink"], lw=1.2),
                    whiskerprops=dict(color=pal["muted"], lw=0.8),
                    capprops=dict(color=pal["muted"], lw=0.8))
    for patch, c in zip(bp["boxes"], cols):
        patch.set_facecolor(pal["light"])
        patch.set_edgecolor(c)
        patch.set_linewidth(0.9)
    rng = np.random.default_rng(5)
    for i, (a, c) in enumerate(zip(clean, cols), start=1):
        if not len(a):
            continue
        jit = rng.uniform(-jitter, jitter, len(a))
        ax.scatter(i + jit, a, s=size, color=c, alpha=alpha,
                   edgecolor="white", linewidth=0.3, zorder=4)
        if show_mean:
            ax.scatter([i], [float(np.mean(a))], marker="D", s=12,
                       color=pal["ink"], zorder=6)
    ax.set_xticks(range(1, len(clean) + 1))
    ax.set_xticklabels(["%s\nn=%d" % (nm, len(a))
                        for nm, a in zip(names, clean)])
    if unit:
        ax.set_ylabel(unit)
    _clean(ax, grid="y", spines=("left",))
    ax.set_xlim(0.5, len(clean) + 0.6)
    return ax


def grouped_box(ax, groups, unit="", box_width=0.30, gap=0.10,
                show_points=True, point_size=8, alpha=0.55, colors=None,
                legend=True, annotate_n=True, seed=7):
    """分组箱线＋抖动原始点（对应 position_jitterdodge 的位置对齐）。

    ``groups`` 是两层 dict：``{类别: {子组: 一维数组}}``，例如
    ``{"A": {"组1": [...], "组2": [...]}, "B": {...}}``。
    箱体与散点必须共用同一组 dodge 位置——否则点会落到相邻箱体上，
    读成"分布跨组"。组数 ≤3、每组 ≥10 点；更多组改小倍数图。
    """
    pal = palette()
    cats = [str(c) for c in groups.keys()]
    subs = []
    for c in cats:
        for s in groups[c].keys():
            if str(s) not in subs:
                subs.append(str(s))
    cols = colors or series_colors(len(subs))
    if isinstance(cols, dict):
        cols = [cols[s] for s in subs]
    total_w = len(subs) * box_width + max(0, len(subs) - 1) * gap
    data, positions, box_subs = [], [], []
    rng = np.random.default_rng(seed)
    handles = []
    for i, c in enumerate(cats):
        for j, s in enumerate(subs):
            arr = np.asarray(groups[c].get(s, []), float)
            arr = arr[np.isfinite(arr)]
            if len(arr) == 0:
                continue
            off = -total_w / 2 + box_width / 2 + j * (box_width + gap)
            pos = i + off
            data.append(arr)
            positions.append(pos)
            box_subs.append(j)
            if show_points:
                jitter = rng.uniform(-box_width * 0.30, box_width * 0.30,
                                     len(arr))
                ax.scatter(np.full(len(arr), pos) + jitter, arr,
                           s=point_size, color=cols[j], alpha=alpha,
                           edgecolor="white", linewidth=0.35, zorder=4)
    if data:
        bp = ax.boxplot(data, positions=positions, widths=box_width,
                        patch_artist=True, showfliers=False,
                        manage_ticks=False, zorder=3,
                        whiskerprops=dict(color=pal["muted"], lw=0.8),
                        capprops=dict(color=pal["muted"], lw=0.8),
                        boxprops=dict(lw=0.5))
        for patch, j in zip(bp["boxes"], box_subs):
            patch.set_facecolor(cols[j])
            patch.set_alpha(0.72)
            patch.set_edgecolor(cols[j])
        for med, j in zip(bp["medians"], box_subs):
            med.set_color("white" if rel_luminance(cols[j]) < 0.45
                          else pal["ink"])
            med.set_linewidth(1.2)
    ax.set_xticks(range(len(cats)))
    ax.set_xticklabels(cats)
    ax.set_xlim(-0.6, len(cats) - 0.4)
    if unit:
        ax.set_ylabel(unit)
    _clean(ax, grid="y", spines=("left",))
    if legend:
        for j, s in enumerate(subs):
            lab = str(s)
            if annotate_n:
                counts = [len(np.asarray(groups[c].get(s, []), float))
                          for c in cats]
                if len(set(counts)) == 1:
                    lab += "（每类 n=%d）" % counts[0]
                else:
                    lab += "（合计 n=%d）" % sum(counts)
            handles.append(Rectangle((0, 0), 1, 1, facecolor=cols[j],
                                     alpha=0.72, label=lab))
        ax.legend(handles=handles, loc="upper right",
                  fontsize=_STATE["preset"]["tick"])
    return ax


def kde_overlay(ax, groups, unit="", dec=1, bw_adjust=1.0, cut=0.0, fill=True,
                labels=True, colors=None):
    """多组核密度曲线叠在同一坐标轴：比较形状、峰位与偏度。

    与直方图相比不受分箱起点影响，但**带宽同样会改变形状**，副标题要写 ``bw_adjust``。
    曲线高度是密度，不同样本量的组不能比"谁高"；要读样本量请用 :func:`raincloud`。
    """
    pal = palette()
    names, data = _split_groups(groups)
    pairs = [(nm, np.asarray(a, float)[np.isfinite(np.asarray(a, float))])
             for nm, a in zip(names, data)]
    pairs = [(nm, a) for nm, a in pairs if len(a)]
    if not pairs:
        return ax
    cols = colors or (series_colors(len(pairs)) if len(pairs) > 1 else [pal["primary"]])
    lo = min(float(a.min()) for _, a in pairs)
    hi = max(float(a.max()) for _, a in pairs)
    grid = np.linspace(lo, hi, 320)
    peaks = []
    for (nm, a), c in zip(pairs, cols):
        xs, dens = _kde(a, bw_adjust=bw_adjust, clip=(cut <= 0), grid=grid)
        if xs is None or dens is None:
            continue
        if fill:
            ax.fill_between(xs, 0, dens, color=c, alpha=0.12, lw=0, zorder=2)
        ax.plot(xs, dens, color=c, lw=_STATE["preset"]["lw"] * 1.2, zorder=3)
        peaks.append((nm, float(xs[int(np.argmax(dens))]), float(dens.max()), c))
    if labels:
        y_top = max(d for _, _, d, _ in peaks) if peaks else 1.0
        for nm, xs_peak, d_peak, c in peaks:
            ax.annotate(nm, (xs_peak, d_peak), xytext=(3, 2),
                        textcoords="offset points", ha="left", va="bottom",
                        fontsize=_STATE["preset"]["note"], color=c, zorder=6)
        ax.set_ylim(0, y_top * 1.18)
    _clean(ax, grid="y", spines=("left", "bottom"))
    if unit:
        ax.set_xlabel(unit)
    return ax


def ridge(ax, groups, unit="", dec=1, overlap=1.5, bw_adjust=1.0, alpha=0.88,
          sort=None, colors=None, labels=True):
    """山脊图：多组密度曲线上下错开叠放——组数 5–30 时看"整体在移动"。

    * 组顺序必须有意义（年份、月份、年龄段）；``sort="median"`` 可按中位数重排；
    * 上层会遮住下层曲线的低处——精确读数请配箱线图或表格；
    * 与瀑布图的关系：把多期分布按时间叠放，就是分布版的"瀑布"。
    """
    pal = palette()
    names, data = _split_groups(groups)
    pairs = [(nm, np.asarray(a, float)[np.isfinite(np.asarray(a, float))])
             for nm, a in zip(names, data)]
    pairs = [(nm, a) for nm, a in pairs if len(a)]
    if sort == "median":
        pairs = sorted(pairs, key=lambda p: float(np.median(p[1])))
    if not pairs:
        return ax
    names = [p[0] for p in pairs]
    vals = [p[1] for p in pairs]
    cols = colors or series_colors(len(vals))
    lo = min(float(a.min()) for a in vals)
    hi = max(float(a.max()) for a in vals)
    grid = np.linspace(lo, hi, 360)
    curves = []
    for a in vals:
        xs, dens = _kde(a, bw_adjust=bw_adjust, clip=True, grid=grid)
        if xs is None or dens is None or dens.max() <= 0:
            curves.append(None)
            continue
        curves.append((xs, dens / float(dens.max()) * overlap))
    n = len(vals)
    for k, curve in enumerate(curves):
        if curve is None:
            continue
        xs, dens = curve
        y0 = float(k)
        c = cols[k % len(cols)]
        ax.fill_between(xs, y0, y0 + dens, color=c, alpha=alpha, lw=0,
                        zorder=2 + k)
        ax.plot(xs, y0 + dens, color="white", lw=0.8, zorder=2 + k + 0.1)
    ax.set_yticks(range(n))
    if labels:
        ax.set_yticklabels(names)
    else:
        ax.set_yticklabels([])
    ax.set_ylim(-0.15, n - 1 + overlap + 0.15)
    ax.set_xlim(lo, hi)
    _clean(ax, grid="x", spines=("bottom",))
    ax.tick_params(axis="y", length=0)
    if unit:
        ax.set_xlabel(unit)
    return ax


def ecdf(ax, groups, unit="", dec=1, complementary=False, quantile_line=0.5,
         colors=None, labels=True, annotate_n=False):
    """经验累积分布（ECDF）：不用分箱、没有带宽，直接读分位数与比例。

    读法：横着读 y=0.5 → 中位数；竖着读 x=某值 → 该值以下占多少；曲线越靠右整体越大，
    越陡数据越集中。大众读者不熟悉，第一次使用要在图注里解释。
    """
    pal = palette()
    names, data = _split_groups(groups)
    pairs = [(nm, np.sort(np.asarray(a, float)[np.isfinite(np.asarray(a, float))]))
             for nm, a in zip(names, data)]
    pairs = [(nm, a) for nm, a in pairs if len(a)]
    if not pairs:
        return ax
    cols = colors or (series_colors(len(pairs)) if len(pairs) > 1 else [pal["primary"]])
    handles = []
    for (nm, a), c in zip(pairs, cols):
        n = len(a)
        y = np.arange(1, n + 1) / n
        if complementary:
            ax.step(a, 1.0 - y, where="post", color=c,
                    lw=_STATE["preset"]["lw"] * 1.2, zorder=3)
        else:
            ax.step(np.r_[a[0], a], np.r_[0, y], where="post", color=c,
                    lw=_STATE["preset"]["lw"] * 1.2, zorder=3)
        label = "%s（n=%d）" % (nm, n) if annotate_n else nm
        handles.append(Line2D([0], [0], color=c,
                              lw=_STATE["preset"]["lw"] * 1.2, label=label))
    if labels and len(pairs) > 1:
        ax.legend(handles=handles, loc="lower right",
                  fontsize=_STATE["preset"]["note"])
    if quantile_line not in (None, False):
        yq = quantile_line
        ax.axhline(yq, color=pal["muted"], lw=0.8, ls=(0, (3, 3)), zorder=2)
        for (nm, a), c in zip(pairs, cols):
            med = float(np.median(a))
            ax.scatter([med], [yq], s=16, color=c, edgecolor="white",
                       linewidth=0.5, zorder=5)
            if len(pairs) == 1:
                ax.annotate("中位数 %s" % fmt_num(med, dec, unit), (med, yq),
                            xytext=(4, 4), textcoords="offset points", ha="left",
                            va="bottom", fontsize=_STATE["preset"]["note"],
                            color=pal["ink"], zorder=6)
    ax.set_ylim(0, 1.02)
    ax.set_yticks([0, 0.25, 0.5, 0.75, 1.0])
    ax.set_yticklabels(["0", "25%", "50%", "75%", "100%"])
    if unit:
        ax.set_xlabel(unit)
    ax.set_ylabel("累积占比" if not complementary else "超过 x 的占比")
    _clean(ax, grid="y", spines=("left", "bottom"))
    return ax


def qq(ax, vals, unit="", color=None, line=True, annotate_n=True):
    """Q-Q 图：样本分位数 vs 标准正态理论分位数——检验"像不像正态"。

    点贴直线 ≈ 正态；右上翘 = 右偏（收入/工资最常见）；S 形 = 尾部过重或双峰。
    直方图受分箱影响，尾部的偏离在 Q-Q 图上更明显。
    """
    from statistics import NormalDist
    pal = palette()
    v = np.asarray(vals, float)
    v = np.sort(v[np.isfinite(v)])
    n = len(v)
    if n < 5:
        return ax
    p = (np.arange(1, n + 1) - 0.5) / n
    z = np.array([NormalDist().inv_cdf(float(q)) for q in p])
    sd = float(np.std(v, ddof=1))
    if sd <= 0:
        return ax
    y = (v - float(np.mean(v))) / sd
    ax.scatter(z, y, s=14, color=color or pal["primary"], alpha=0.75,
               edgecolor="white", linewidth=0.3, zorder=3)
    if line:
        lo = float(min(z.min(), y.min()))
        hi = float(max(z.max(), y.max()))
        ax.plot([lo, hi], [lo, hi], color=pal["accent"], lw=0.9,
                ls=(0, (4, 3)), zorder=2)
    if annotate_n:
        ax.text(0.03, 0.96, "n = %d" % n, transform=ax.transAxes, ha="left",
                va="top", fontsize=_STATE["preset"]["note"], color=pal["muted"])
    ax.set_xlabel("理论分位数（标准正态）")
    ax.set_ylabel("样本分位数（标准化%s）" % ("，%s" % unit if unit else ""))
    ax.set_aspect("equal", adjustable="box")
    _clean(ax, grid="both", spines=("left", "bottom"))
    return ax


def lorenz(ax, vals, weights=None, unit="", dec=1, annotate_gini=True,
           annotate_60=True, color=None):
    """洛伦兹曲线：x=人口累积占比，y=收入/财富累积占比——一眼看出分配有多不平均。

    对角线 = 完全平均；曲线越弯，分配越不平均。只有五等份组均值时曲线会**低估**
    不平等（组内差距被忽略），图注必须说明；要算准确基尼系数请用微观每户数据。
    """
    pal = palette()
    v = np.asarray(vals, float)
    mask = np.isfinite(v)
    v = np.clip(v[mask], 0, None)
    if len(v) < 2 or v.sum() <= 0:
        return ax
    w = np.ones_like(v) if weights is None else np.clip(np.asarray(weights, float)[mask], 0, None)
    idx = np.argsort(v)
    v, w = v[idx], w[idx]
    if w.sum() <= 0:
        return ax
    x = np.r_[0.0, np.cumsum(w) / w.sum()]
    y = np.r_[0.0, np.cumsum(v * w) / float((v * w).sum())]
    c = color or pal["primary"]
    ax.plot([0, 1], [0, 1], color=pal["muted"], lw=0.9, ls=(0, (4, 3)), zorder=2)
    ax.fill_between(x, y, x, color=c, alpha=0.12, lw=0, zorder=2)
    ax.plot(x, y, color=c, lw=_STATE["preset"]["lw"] * 1.4, zorder=3)
    gini = 1.0 - float(np.sum((x[1:] - x[:-1]) * (y[1:] + y[:-1])))
    if annotate_gini:
        ax.text(0.97, 0.06, "基尼系数 G = %.3f" % gini, transform=ax.transAxes,
                ha="right", va="bottom", fontsize=_STATE["preset"]["note"],
                color=pal["ink"])
    if annotate_60:
        y60 = float(np.interp(0.6, x, y))
        ax.annotate("最低 60%% 占 %.1f%%" % (y60 * 100), (0.6, y60),
                    xytext=(6, -12), textcoords="offset points", ha="left",
                    va="top", fontsize=_STATE["preset"]["note"], color=pal["muted"])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.set_xticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_xticklabels(["0", "20%", "40%", "60%", "80%", "100%"])
    ax.set_yticklabels(["0", "20%", "40%", "60%", "80%", "100%"])
    ax.set_xlabel("人口累积占比（按收入从低到高）")
    ax.set_ylabel("收入累积占比")
    ax.set_aspect("equal", adjustable="box")
    _clean(ax, grid="both", spines=("left", "bottom"))
    if unit:
        ax.set_xlabel("人口累积占比（按%s从低到高）" % unit)
    return ax


def population_pyramid(ax, age_groups, male, female, male_old=None, female_old=None,
                       unit="万人", dec=0, as_share=False, new_label="本期",
                       old_label="上期", colors=None):
    """人口金字塔：背靠背的两张直方图（男左女右），可按年份叠加对比。

    叠加两年的做法：一组实心、一组只描边——**不要两组都半透明**，
    颜色混在一起读不出来。两年总人口不同时必须先换算成"占总人口百分比"
    （``as_share=True``），否则宽窄不可比。
    """
    from matplotlib.ticker import FuncFormatter
    from matplotlib.patches import Patch
    pal = palette()
    age = [str(a) for a in age_groups]
    m = np.asarray(male, float)
    f = np.asarray(female, float)
    has_old = male_old is not None and female_old is not None
    m_old = np.asarray(male_old, float) if has_old else None
    f_old = np.asarray(female_old, float) if has_old else None
    if as_share:
        tot = float(np.nansum(m) + np.nansum(f))
        m, f = m / tot * 100, f / tot * 100
        if has_old:
            tot_old = float(np.nansum(m_old) + np.nansum(f_old))
            m_old, f_old = m_old / tot_old * 100, f_old / tot_old * 100
        unit = "%"
    cm = (colors or {}).get("male", pal["primary"]) if isinstance(colors, dict) else pal["primary"]
    cf = (colors or {}).get("female", pal["secondary"]) if isinstance(colors, dict) else pal["secondary"]
    y = np.arange(len(age))
    lab_m = ("%s 男" % new_label) if new_label else "男"
    lab_f = ("%s 女" % new_label) if new_label else "女"
    ax.barh(y, -m, height=0.72, color=cm, label=lab_m, zorder=3)
    ax.barh(y, f, height=0.72, color=cf, label=lab_f, zorder=3)
    if has_old:
        ax.barh(y, -m_old, height=0.72, facecolor="none", edgecolor=pal["warn"],
                linewidth=0.9, label=old_label, zorder=4)
        ax.barh(y, f_old, height=0.72, facecolor="none", edgecolor=pal["warn"],
                linewidth=0.9, zorder=4)
    ax.axvline(0, color=pal["muted"], lw=0.8, zorder=3)
    ax.set_yticks(y)
    ax.set_yticklabels(age)
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: fmt_num(abs(v), dec)))
    ax.set_xlabel("占总人口（%）" if as_share else unit)
    handles = [Patch(facecolor=cm, label=lab_m), Patch(facecolor=cf, label=lab_f)]
    if has_old:
        handles.append(Patch(facecolor="none", edgecolor=pal["warn"], label=old_label))
    ax.legend(handles=handles, loc="upper right", fontsize=_STATE["preset"]["tick"])
    _clean(ax, grid="x", spines=("bottom",))
    ax.tick_params(axis="y", length=0)
    return ax


def scatter_marginal(fig, x, y, labels=None, highlight=None, regline=True,
                     annotate_r=True, marginal="hist", bins=18, unit_x="",
                     unit_y="", dec=0, color=None, ratio=4.0, label_all=None):
    """边际散点图：主散点 ＋ 上/右边际分布，一张图同时看关系与两个变量的分布。

    ``fig`` 请用 :func:`blank` 建（避免多一层空坐标轴）；返回 ``(ax, ax_top, ax_right)``。
    ``marginal`` 可选 ``"hist"``（默认）或 ``"box"``。上/右分布与主图共享坐标轴，
    不能各自缩放——这正是"同一把尺子"的要求。``label_all=False`` 只标 ``highlight``。
    """
    pal = palette()
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    gs = fig.add_gridspec(2, 2, width_ratios=[ratio, 1.15],
                          height_ratios=[1.15, ratio], wspace=0.04, hspace=0.03)
    ax = fig.add_subplot(gs[1, 0])
    ax_top = fig.add_subplot(gs[0, 0], sharex=ax)
    ax_right = fig.add_subplot(gs[1, 1], sharey=ax)
    scatter(ax, x, y, labels=labels, regline=regline, band=regline,
            annotate_r=annotate_r, equal=False, highlight=highlight,
            unit_x=unit_x, unit_y=unit_y, dec=dec, color=color,
            label_all=label_all)
    if marginal == "box":
        ax_top.boxplot([x], positions=[0.5], widths=0.5, vert=False,
                       patch_artist=True, showfliers=False,
                       boxprops=dict(facecolor=pal["light"], edgecolor=pal["primary"]),
                       medianprops=dict(color=pal["ink"], lw=1.0))
        ax_top.set_ylim(0, 1)
        ax_right.boxplot([y], positions=[0.5], widths=0.5, vert=True,
                         patch_artist=True, showfliers=False,
                         boxprops=dict(facecolor=pal["light"], edgecolor=pal["primary"]),
                         medianprops=dict(color=pal["ink"], lw=1.0))
        ax_right.set_xlim(0, 1)
    else:
        ax_top.hist(x, bins=bins, color=pal["light"], edgecolor="white",
                    linewidth=0.5)
        ax_right.hist(y, bins=bins, orientation="horizontal", color=pal["light"],
                      edgecolor="white", linewidth=0.5)
    ax_top.axis("off")
    ax_right.axis("off")
    return ax, ax_top, ax_right


# ---------------------------------------------------------------------------
# 9. 局部整体与极坐标（华夫饼 / 径向柱）
# ---------------------------------------------------------------------------
def waffle(ax, parts, total=None, cols=10, gap=0.09, unit="", dec=0, show_pct=True,
           legend=True, label_fmt=None):
    """华夫饼图（waffle / unit chart）：100 个格子 = 100%，一类占几个格子就涂几个。

    比饼图好读——格子可以数；但超过 6–8 类仍然读不准，改用百分比堆积条形图。
    ``total``: 格子总数，默认 ``cols``²（即 100）；表示"每格代表 N 人"时传别的总数。
    """
    pal = palette()
    if isinstance(parts, dict):
        names = [str(k) for k in parts.keys()]
        vals = np.asarray([float(v) for v in parts.values()])
    else:
        names = [str(a) for a, _ in parts]
        vals = np.asarray([float(b) for _, b in parts])
    s = float(vals.sum())
    n_cells = int(total or cols * cols)
    raw = vals / s * n_cells
    cells = np.floor(raw).astype(int)
    rem = n_cells - int(cells.sum())
    if rem > 0:
        for k in np.argsort(-(raw - cells))[:rem]:
            cells[k] += 1
    colors = series_colors(len(names), grayscale_safe=True)
    rows = int(math.ceil(n_cells / float(cols)))
    i = 0
    for j in range(len(names)):
        for _ in range(int(cells[j])):
            r, c = divmod(i, cols)
            ax.add_patch(Rectangle((c + gap / 2.0, rows - 1 - r + gap / 2.0),
                                   1 - gap, 1 - gap, facecolor=colors[j],
                                   edgecolor="none", zorder=3))
            i += 1
    ax.set_xlim(-0.25, cols + (4.6 if legend else 0.25))
    ax.set_ylim(-0.25, rows + 0.25)
    ax.set_aspect("equal")
    ax.axis("off")
    if legend:
        step = min(1.0, rows / float(max(1, len(names)) + 0.6))
        for j, nm in enumerate(names):
            yy = rows - 0.55 - j * step
            ax.add_patch(Rectangle((cols + 0.15, yy - 0.24), 0.52, 0.52,
                                   facecolor=colors[j], edgecolor="none", zorder=3))
            txt = (label_fmt(vals[j]) if label_fmt else fmt_num(vals[j], dec, unit))
            if show_pct:
                txt += "  " + fmt_pct(vals[j] / s * 100, 1)
            ax.text(cols + 0.85, yy + 0.03, "%s  %s" % (nm, txt), va="center",
                    ha="left", fontsize=_STATE["preset"]["tick"], color=pal["ink"])
    return ax


def radial_bar(ax, cats, vals, sort="desc", unit="", dec=0, gap_deg=1.2, hole=0.0,
               area=False, value_labels=True, ring_ticks=4, ring_labels=False):
    """径向柱形图 / 玫瑰图：角度放类别、半径放数值（``ax`` 必须是极坐标投影）。

    ``area=True`` 时半径取 √数值，让**面积**∝数值（南丁格尔玫瑰图的正确画法）；
    默认按半径线性编码，但半径编码会被读者高估，所以类目要 ≤12 且最好同时标数值。
    ``hole`` 是**中心孔占最大半径的比例**（0–0.95，做甜甜圈用），不是绝对半径。
    要排名、要读数，永远优先用横向条形图。
    """
    pal = palette()
    cats, vals = _order(list(cats), np.asarray(vals, float), sort)
    n = len(cats)
    theta = np.arange(n) * 2 * np.pi / n
    width = (2 * np.pi / n) - np.deg2rad(gap_deg)
    r = np.sqrt(vals) if area else vals
    rmax = float(np.nanmax(r))
    bottom = max(0.0, min(0.95, float(hole))) * rmax if hole else 0.0
    ax.bar(theta, r - bottom, width=width, bottom=bottom, color=pal["primary"],
           edgecolor="white", linewidth=0.6, zorder=3,
           alpha=0.92, label=None)
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_xticks(theta)
    ax.set_xticklabels(cats)
    ax.set_rlabel_position(180.0 / max(1, n))
    ax.xaxis.grid(False)
    ax.xaxis.set_tick_params(length=0)
    step = (rmax - bottom) / float(max(1, ring_ticks))

    def _back(v):
        """半径 → 原始数值（area 模式下反变换回 r²）。"""
        return (v ** 2) if area else v

    ticks = [bottom + step * k for k in range(1, ring_ticks + 1)]
    if ring_ticks and (not ticks or abs(ticks[-1] - rmax) > step * 0.02):
        ticks.append(rmax)
    ax.set_yticks(ticks)
    ax.set_yticklabels([fmt_num(_back(v), 0) for v in ticks])
    ax.yaxis.grid(True, color=pal["grid"], linewidth=_STATE["preset"]["grid_lw"])
    ax.spines["polar"].set_color(pal["grid"])
    ax.spines["polar"].set_linewidth(_STATE["preset"]["axis_lw"])
    for lab in ax.get_yticklabels():
        lab.set_visible(False)
    if ring_labels and ticks:
        # 扇形之间的缝只有一两度，环线数字放不进缝里；统一挪到圆下方做一行刻度说明
        ax.text(0.5, -0.115, "环线刻度：" + " · ".join(fmt_num(_back(v), 0) for v in ticks),
                transform=ax.transAxes, ha="center", va="top",
                fontsize=_STATE["preset"]["note"], color=pal["muted"])
    ax.set_rmax(rmax * (1.20 if value_labels else 1.04))
    if value_labels:
        for t, v in zip(theta, vals):
            ax.annotate(fmt_num(v, dec, unit), (t, rmax * 1.07),
                        ha="center", va="center", textcoords="offset points",
                        xytext=(0, 0), fontsize=_STATE["preset"]["note"],
                        color=pal["ink"])
    return ax


# ---------------------------------------------------------------------------
# 9b. 局部整体：饼/圆环、旭日、马赛克、构成自检
# ---------------------------------------------------------------------------
def radar(ax, cats, table, normalize: bool = False, unit: str = "", dec: int = 0,
          fill: bool = True, markers: bool = True, colors=None, legend: bool = True,
          rmax=None, ring_ticks: int = 4, label_fontsize=None):
    """雷达图：多条"轮廓"在同一组轴上的对比。

    适用：≤6 个维度、2—3 条轮廓、只判断"形状像不像/哪边更外突"。
    **不适用**：精确比较、维度顺序有争议、轴之间量纲不同却直接叠。
    * ``normalize=True`` 时按每个轴的 min–max 缩到 0—100，量纲不同的指标
      才能同图；此时图上只剩"相对位置"，刻度不能读回原值，副标题必须写明；
    * 轴序会改变多边形形状与面积，类别顺序要有业务含义，不能随手排；
    * 要排"谁强"请用条形图/平行坐标；要比较具体差值请直接标数值。
    ``ax`` 必须是 ``projection="polar"``。
    """
    pal = palette()
    if not hasattr(ax, "set_theta_offset"):
        raise ValueError("radar: ax 必须是 projection='polar' 的坐标轴")
    df = _as_frame(table, cats, None)
    cats = [str(c) for c in df.index]
    n = len(cats)
    if n < 3:
        raise ValueError("radar 至少需要 3 个维度")
    vals = df.values.astype(float)
    if np.nanmin(vals) < 0:
        raise ValueError("radar: 雷达图的半径不能为负；有负值请先平移，"
                         "或改用发散条形图/平行坐标")
    if normalize:
        mn = np.nanmin(vals, axis=0)
        mx = np.nanmax(vals, axis=0)
        span = np.where((mx - mn) > 0, mx - mn, 1.0)
        vals = (vals - mn) / span * 100.0
        rmax_ = 100.0
        print("radar [note] 已按轴做 min–max 归一化（0—100）；图上刻度不代表原值，"
              "副标题请写明「各指标归一化」")
    else:
        rmax_ = float(np.nanmax(vals)) * 1.12 if rmax is None else float(rmax)
    theta = np.linspace(0, 2 * np.pi, n, endpoint=False)
    theta_c = np.r_[theta, theta[0]]
    cols = colors or series_colors(len(df.columns))
    lw = _STATE["preset"]["lw"] * 1.05
    for i, c in enumerate(df.columns):
        v = vals[:, i]
        vc = np.r_[v, v[0]]
        col = cols[i % len(cols)]
        if fill:
            ax.fill(theta_c, vc, color=col, alpha=0.16, lw=0, zorder=2)
        ax.plot(theta_c, vc, color=col, lw=lw, zorder=3,
                marker="o" if markers else None, ms=3.2,
                markeredgecolor="white", markeredgewidth=0.5,
                label=str(c))
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_xticks(theta)
    ax.set_xticklabels(cats, fontsize=label_fontsize or _STATE["preset"]["tick"])
    ax.set_ylim(0, rmax_)
    ticks = [rmax_ * k / float(max(1, ring_ticks)) for k in range(1, ring_ticks + 1)]
    ax.set_yticks(ticks)
    ax.set_yticklabels([fmt_num(t, dec, unit) for t in ticks],
                       fontsize=_STATE["preset"]["note"] * 0.92,
                       color=pal["muted"])
    ax.set_rlabel_position(90.0 - 180.0 / n)
    ax.xaxis.grid(True, color=pal["grid"], lw=_STATE["preset"]["grid_lw"])
    ax.yaxis.grid(True, color=pal["grid"], lw=_STATE["preset"]["grid_lw"])
    ax.spines["polar"].set_color(pal["grid"])
    ax.spines["polar"].set_linewidth(_STATE["preset"]["axis_lw"])
    ax.tick_params(axis="x", pad=7)
    if legend and len(df.columns) > 1:
        ax.legend(loc="upper right", bbox_to_anchor=(1.28, 1.10),
                  fontsize=_STATE["preset"]["tick"])
    return ax


def radial_stacked(ax, cats, table, sort=None, unit: str = "", dec: int = 0,
                   gap_deg: float = 1.2, value_labels: bool = False,
                   legend: bool = True, colors=None, series_names=None,
                   ring_ticks: int = 4, ring_labels: bool = False):
    """多系列极坐标堆积柱（多数据系列极坐标图）。

    每一扇区是一根"从圆心往外堆"的柱：外半径＝合计，段长＝分量。
    只适合"同一扇区内看构成变化"；跨扇区比较总量会被弧长与角度放大，
    精确读数请改直角坐标的 ``stacked_bar``。类目多于 12 个时标签会挤在一起。
    ``sort=None``（默认）保持输入顺序——星期/月份等有序类别必须保持自然序；
    只有名义类别才传 ``sort="desc"``。
    ``ring_labels=False``（默认）只保留环线、不标半径刻度——环线数字会与
    数据标签抢位置，需要精确读数时再打开。``ax`` 必须是 ``projection="polar"``。
    """
    pal = palette()
    if not hasattr(ax, "set_theta_offset"):
        raise ValueError("radial_stacked: ax 必须是 projection='polar' 的坐标轴")
    df = _as_frame(table, cats, series_names)
    if np.nanmin(df.values.astype(float)) < 0:
        raise ValueError("radial_stacked: 极坐标堆积不能有负值；有负分量请用 waterfall")
    if sort is not None:
        order = np.argsort(df.sum(axis=1).values)
        if sort == "desc":
            order = order[::-1]
        df = df.iloc[order]
    n = len(df)
    theta = np.arange(n) * 2 * np.pi / n
    width = 2 * np.pi / n - np.deg2rad(gap_deg)
    cols = colors or series_colors(len(df.columns))
    bottom = np.zeros(n)
    for i, c in enumerate(df.columns):
        v = df[c].values.astype(float)
        ax.bar(theta, v, width=width, bottom=bottom, color=cols[i % len(cols)],
               edgecolor="white", linewidth=0.6, alpha=0.94,
               label=str(c), zorder=3)
        bottom = bottom + v
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_xticks(theta)
    ax.set_xticklabels(df.index)
    ax.set_rlabel_position(180.0 / max(1, n))
    ax.set_ylim(0, float(bottom.max()) * 1.06)
    ticks = ax.get_ylim()[1] * np.arange(1, ring_ticks + 1) / (ring_ticks + 1)
    ax.set_yticks(ticks)
    if ring_labels:
        ax.set_yticklabels([fmt_num(t, 0) for t in ticks],
                           fontsize=_STATE["preset"]["note"] * 0.92,
                           color=pal["muted"])
    else:
        ax.set_yticklabels([])
    ax.xaxis.grid(False)
    ax.yaxis.grid(True, color=pal["grid"], lw=_STATE["preset"]["grid_lw"])
    ax.spines["polar"].set_color(pal["grid"])
    ax.spines["polar"].set_linewidth(_STATE["preset"]["axis_lw"])
    ax.tick_params(axis="x", pad=6)
    if value_labels:
        for t, total in zip(theta, bottom):
            ax.annotate(fmt_num(total, dec, unit), (t, total),
                        xytext=(0, 6), textcoords="offset points",
                        ha="center", va="bottom",
                        fontsize=_STATE["preset"]["note"], color=pal["ink"])
    if legend:
        ax.legend(loc="upper right", bbox_to_anchor=(1.30, 1.08),
                  fontsize=_STATE["preset"]["tick"])
    return ax


def gauge(ax, value: float, vmax: float = 100.0, vmin: float = 0.0,
          bands=None, unit: str = "", dec: int = 1, label: str = "",
          needle: bool | None = None, ring_width: float = 0.17,
          start_deg: float = -30.0, sweep_deg: float = 240.0, colors=None):
    """仪表盘（gauge）：一个数值、一根指针——只适合"单指标快照"。

    * 这是**汇报/看板**图型，不进论文：指针角度编码，读数精度低于长度；
    * 多指标比较请改用 ``bullet``（同尺度、可并排）；要展示趋势请用折线/迷你图；
    * ``bands`` 给 ``[(终点比例, 颜色或颜色键), ...]``（如
      ``[(0.6, "light"), (0.85, "sand"), (1.0, "warn")]``）时按区间着色并画指针；
      不给 ``bands`` 时画"底环 + 已达成环"的进度式仪表盘。
    """
    pal = palette()
    vmin = float(vmin); vmax = float(vmax)
    if vmax <= vmin:
        raise ValueError("gauge: vmax 必须大于 vmin")
    v = float(np.clip(value, vmin, vmax))
    if value < vmin or value > vmax:
        print("gauge [warn] 数值 %.3g 超出 [%.3g, %.3g]，已截断显示" %
              (value, vmin, vmax))
    frac = (v - vmin) / (vmax - vmin)
    ang0, sweep = float(start_deg), float(sweep_deg)
    # 仪表盘从左侧最小值顺时针扫到右侧最大值
    ang_v = ang0 + sweep - frac * sweep
    # 底环
    ax.add_patch(Wedge((0, 0), 1.0, ang0, ang0 + sweep, width=ring_width,
                       facecolor=pal["light"], edgecolor="white", lw=0.8,
                       zorder=2))
    use_needle = (bands is not None) if needle is None else bool(needle)
    if bands:
        prev = 0.0
        for item in bands:
            if isinstance(item, (tuple, list)):
                end, c = float(item[0]), item[1]
            else:
                end, c = float(item), pal["secondary"]
            if isinstance(c, str) and c in pal and c != "cn":
                c = pal[c]
            a1 = ang0 + sweep * (1.0 - min(1.0, end))
            a2 = ang0 + sweep * (1.0 - prev)
            ax.add_patch(Wedge((0, 0), 1.0, a1, a2, width=ring_width,
                               facecolor=c, edgecolor="white", lw=0.8,
                               zorder=3))
            prev = float(end)
    else:
        ax.add_patch(Wedge((0, 0), 1.0, ang_v, ang0 + sweep, width=ring_width,
                           facecolor=(colors[0] if colors else pal["primary"]),
                           edgecolor="white", lw=0.8, zorder=3))
    if use_needle:
        rad = math.radians(ang_v)
        ax.plot([0, 0.78 * math.cos(rad)], [0, 0.78 * math.sin(rad)],
                color=pal["ink"], lw=2.2, solid_capstyle="round", zorder=5)
        ax.scatter([0], [0], s=42, color=pal["ink"], edgecolor="white",
                   linewidth=1.2, zorder=6)
    # 数值、标签、两端刻度
    ax.text(0, 0.20, fmt_num(v, dec, unit), ha="center", va="center",
            fontsize=_STATE["preset"]["title"] * 1.55, color=pal["ink"],
            fontweight="bold", zorder=7,
            bbox=dict(boxstyle="round,pad=0.28", fc=pal["bg"], ec="none",
                      alpha=0.88))
    if label:
        ax.text(0, 0.02, label, ha="center", va="center",
                fontsize=_STATE["preset"]["tick"], color=pal["muted"], zorder=7,
                bbox=dict(boxstyle="round,pad=0.18", fc=pal["bg"], ec="none",
                          alpha=0.88))
    for a, txt, ha in [(ang0 + sweep, fmt_num(vmin, 0), "right"),
                       (ang0, fmt_num(vmax, 0), "left")]:
        r = math.radians(a)
        ax.text(1.07 * math.cos(r), 1.07 * math.sin(r), txt, ha=ha,
                va="center", fontsize=_STATE["preset"]["note"],
                color=pal["muted"], zorder=6)
    ax.set_xlim(-1.16, 1.16)
    ax.set_ylim(-0.24, 1.14)
    ax.set_aspect("equal")
    ax.axis("off")
    return ax


def composition_check(parts, names=None, max_slices=6, min_slice=1.0,
                      other_label="其他", pct_like="auto", verbose=True):
    """检查一组"局部整体"数据是否满足 **互斥、完备、同号** 三个前提。

    返回 ``dict(ok, warnings, n, sum, shares)``；``ok=False`` 表示至少有一条硬伤。
    这个函数只做机器能判断的部分：负值、零值、分块过多、过小分块、"其他"过大、
    以及"数值看起来像百分比但总和不是 100"的疑似不同分母/多选题。
    它无法判断两个类别是否在业务上互斥——那一条仍要人核对。
    """
    if isinstance(parts, dict):
        names = [str(k) for k in parts.keys()]
        vals = np.asarray([float(v) for v in parts.values()])
    else:
        pairs = list(parts)
        names = [str(a) for a, _ in pairs]
        vals = np.asarray([float(b) for _, b in pairs])
    if names is not None:
        names = list(names)
    res = {"n": len(vals), "sum": float(np.nansum(vals)), "ok": True,
           "warnings": [], "shares": {}}

    def _warn(msg):
        res["ok"] = False
        res["warnings"].append(msg)

    if np.any(~np.isfinite(vals)):
        _warn("存在缺失或非数值分量，先补数或显式标为缺失")
    finite = vals[np.isfinite(vals)]
    if np.any(finite < 0):
        _warn("有负值：角度和面积没有负的画法；有负分量的总量分解请改用 waterfall")
    if np.any(finite == 0):
        _warn("有 0 值分量：零扇区读不出任何角度，删除或并入「其他」")
    pos = finite[finite > 0]
    if len(pos) >= 2:
        shares = pos / pos.sum() * 100
        if names is not None:
            res["shares"] = {n: float(s) for n, s in zip(names, shares)}
        if len(pos) > max_slices:
            _warn("分块 %d 个 > 上限 %d：保留前 %d 大＋「%s」，或改横向条形图"
                  % (len(pos), max_slices, max_slices - 1, other_label))
        if shares.min() < min_slice:
            _warn("最小分块仅 %.2f%%：低于 %.1f%% 的扇区读不出来，并入「其他」"
                  % (shares.min(), min_slice))
        if names is not None and other_label in names:
            oi = names.index(other_label)
            if oi < len(vals) and vals[oi] > 0 and vals[oi] == np.max(vals):
                _warn("「%s」成了最大的一块：说明分类方式本身有问题，应重新分组"
                      % other_label)
    s = float(np.nansum(pos))
    looks_pct = (pct_like is True or
                 (pct_like == "auto" and len(pos) > 0 and pos.max() <= 100.5 and
                  ((90 <= s <= 110 and abs(s - 100) > 0.3) or (160 <= s <= 400))))
    if looks_pct and not (99.7 <= s <= 100.3):
        _warn("各分量之和为 %.1f，不是 100：若这些是百分比，检查是否多选题"
              "（可重复计入）或不同分母被拼进同一个圆" % s)
    if verbose:
        if res["warnings"]:
            print("composition_check [warn] " + "；".join(res["warnings"]))
        else:
            print("composition_check [ok] n=%d，合计 %.2f，通过" % (len(vals), s))
    return res


def _lighten(color, f):
    """把颜色向白色混合 f（0–1）。"""
    r, g, b = to_rgb(color)
    return (r + (1 - r) * f, g + (1 - g) * f, b + (1 - b) * f)


def pie(ax, parts, total=None, max_slices=6, others_label="其他", hole=0.0,
        center=None, unit="", dec=0, semi=False, startangle=None,
        show_pct=True, min_pct=3.0, label_fmt="{name}\n{pct:.1f}%",
        colors=None, check=True):
    """饼图 / 圆环图 / 半圆环，内置饼图五条规矩。

    * 自动按数值降序；超过 ``max_slices`` 块时保留前几大＋「其他」，其他永远最后；
    * 固定 12 点起、顺时针（``semi=True`` 时从左端起、顺时针扫 180°）；
    * 直接标注名称与百分比，不画图例；不提供 3D/阴影/爆炸参数；
    * ``hole>0`` 画圆环，``center`` 可放总量；环带过细（内半径 > 外半径 70%）会告警。

    饼图只回答"过没过半"和"大概谁大"。要精确比较、要排名，请改用 ``bar``。
    """
    pal = palette()
    if isinstance(parts, dict):
        items = [(str(k), float(v)) for k, v in parts.items()]
    else:
        items = [(str(a), float(b)) for a, b in parts]
    if check:
        composition_check(items, max_slices=max(99, max_slices),
                          other_label=others_label, verbose=True)
    if np.any([v < 0 for _, v in items]):
        raise ValueError("饼图不能有负值：有负分量的构成请用 vk.waterfall()")
    items = [(n, v) for n, v in items if v > 0]
    if not items:
        raise ValueError("没有正的分量可画")
    items.sort(key=lambda kv: kv[1], reverse=True)
    main = [(n, v) for n, v in items if n != others_label]
    rest = sum(v for n, v in items if n == others_label)
    if len(main) > max_slices - 1:
        rest += sum(v for _, v in main[max_slices - 1:])
        main = main[:max_slices - 1]
    if rest > 0:
        items = main + [(others_label, rest)]
    else:
        items = main
    if items and items[-1][0] == others_label and len(items) > 1:
        if items[-1][1] >= max(v for _, v in items[:-1]):
            print("pie [warn]「%s」合并后成了最大的一块：分类方式本身有问题，"
                  "应先重新分组，而不是把尾巴塞进「其他」" % others_label)
    vals = np.asarray([v for _, v in items], float)
    shares = vals / vals.sum() * 100.0
    hole = float(np.clip(hole, 0.0, 0.85))
    if hole > 0.70:
        print("pie [warn] 圆环内半径超过外半径的 70%%：扇区角度线索太弱，"
              "读者是在绕圈比弧长，不如直接画条形图")
    width = 1.0 - hole
    if colors is None:
        cols = series_colors(len(items))
        if items[-1][0] == others_label and len(items) > 1:
            cols = list(cols)
            cols[-1] = pal["muted"]
    else:
        cols = list(colors)
    sweep_total = 180.0 if semi else 360.0
    ang = float(startangle) if startangle is not None else (180.0 if semi else 90.0)
    for (name, val), share, col in zip(items, shares, cols):
        sweep = sweep_total * share / 100.0
        if semi:
            a1, a2 = ang - sweep, ang   # 顺时针：从左端 180° 扫向 0°（上半圆）
        else:
            a1, a2 = ang - sweep, ang   # 12 点起顺时针
        ax.add_patch(Wedge((0, 0), 1.0, a1, a2, width=width,
                           facecolor=col, edgecolor="white", linewidth=1.1,
                           zorder=3))
        mid = math.radians((a1 + a2) / 2.0)
        lum = rel_luminance(col)
        tcol = "white" if lum < 0.45 else pal["ink"]
        txt = label_fmt.format(name=name, pct=share, value=val)
        if not show_pct:
            txt = name
        r_in = (hole + 1.0) / 2.0
        fits = (math.radians(sweep_total * share / 100.0) * r_in >=
                0.058 * max(2, len(name)))
        if share >= min_pct and fits:
            ax.text(r_in * math.cos(mid), r_in * math.sin(mid), txt,
                    ha="center", va="center", color=tcol,
                    fontsize=_STATE["preset"]["note"] * 1.08,
                    linespacing=1.25, zorder=5)
        else:
            r = 1.13
            ha = "left" if math.cos(mid) >= 0 else "right"
            ax.plot([1.0 * math.cos(mid), 1.08 * math.cos(mid)],
                    [1.0 * math.sin(mid), 1.08 * math.sin(mid)],
                    color=pal["muted"], lw=0.6, zorder=2)
            ax.text(r * math.cos(mid), r * math.sin(mid),
                    ("%s %.1f%%" % (name, share)) if show_pct else name,
                    ha=ha, va="center",
                    color=pal["ink"], fontsize=_STATE["preset"]["note"],
                    zorder=5)
        ang = a1
    if center is not False:
        tot = float(total) if total is not None else float(np.nansum(vals))
        label = center if isinstance(center, str) else (
            fmt_num(tot, dec, unit) if hole > 0 else None)
        if label:
            y = 0.28 if semi else 0.0
            fs = (_STATE["preset"]["sub"] * 1.10 if hole >= 0.45
                  else _STATE["preset"]["note"] * 1.02)
            ax.text(0, y, label, ha="center", va="center", color=pal["ink"],
                    fontsize=fs, fontweight="bold", zorder=5)
    ax.set_aspect("equal")
    if semi:
        ax.set_xlim(-1.18, 1.18)
        ax.set_ylim(-0.10, 1.22)
    else:
        ax.set_xlim(-1.20, 1.20)
        ax.set_ylim(-1.20, 1.20)
    ax.axis("off")
    return ax


def sunburst(ax, labels, parents, values=None, unit="", dec=0, min_angle=10.0,
             show_pct=True, ring_height=1.0, legend=True, colors=None):
    """旭日图：同心圆环表示层级，内环是父层、外环是子层。

    输入是"节点表"：``labels`` 每行一个节点，``parents`` 写父节点名（顶层写
    ``""``/``None``），``values`` 只给**叶节点**的数值——父节点的值由子节点
    自动汇总，避免 Plotly ``branchvalues='remainder'`` 把父行重复相加。

    读法：**只看角度，不看面积**。外环半径比内环大，同样的角度外环面积更大，
    容易让人误以为外层类别更重要；要印刷读数请改用条形图/表格。
    ``ax`` 必须是 ``projection="polar"``。
    """
    pal = palette()
    labels = [str(x) for x in labels]
    parents = ["" if p is None or (isinstance(p, float) and np.isnan(p)) else str(p)
               for p in parents]
    n = len(labels)
    if values is None:
        values = np.ones(n)
    values = np.asarray(values, float)
    idx = {lab: i for i, lab in enumerate(labels)}
    children = [[] for _ in range(n)]
    roots = []
    for i, p in enumerate(parents):
        if p in ("", "None", "nan"):
            roots.append(i)
        elif p in idx:
            children[idx[p]].append(i)
        else:
            raise ValueError("父节点 %r 不在 labels 中" % p)
    val = {}

    def _calc(i):
        if children[i]:
            s = sum(_calc(c) for c in children[i])
            if values[i] > 0 and abs(values[i] - s) > 1e-6:
                print("sunburst [warn] 父节点「%s」自带值 %.3g 与子节点之和 %.3g 不一致，"
                      "已按子节点汇总" % (labels[i], values[i], s))
            val[i] = s
        else:
            val[i] = float(values[i])
        return val[i]

    for r in roots:
        _calc(r)
    total = sum(val[r] for r in roots) or 1.0
    maxdepth = 0
    for i in range(n):
        d, j = 0, i
        while parents[j] not in ("", "None", "nan"):
            d += 1
            j = idx[parents[j]]
        maxdepth = max(maxdepth, d)
    # 颜色锚点：单根时用它的第一层子节点分色；多根时每个根一色
    sole_root = roots[0] if len(roots) == 1 else None
    if sole_root is not None and children[sole_root]:
        anchors = list(children[sole_root])
        anchor_depth = 1
    else:
        anchors = list(roots)
        anchor_depth = 0
    if colors is None:
        anchor_cols = series_colors(len(anchors))
    else:
        anchor_cols = [colors[k % len(colors)] for k in range(len(anchors))]
    anchor_color = {a: anchor_cols[k] for k, a in enumerate(anchors)}
    anchor_set = set(anchors)

    def _branch_of(i):
        j = i
        while parents[j] not in ("", "None", "nan"):
            if j in anchor_set:
                return j
            j = idx[parents[j]]
        return j if j in anchor_set else (anchors[0] if anchors else i)

    def _draw(i, a0, a1, depth, branch):
        span = a1 - a0
        if span <= 0:
            return
        if i in anchor_color:
            branch = i
        if sole_root is not None and i == sole_root:
            color = pal["primary"]
        else:
            color = _lighten(anchor_color[branch],
                             min(0.62, 0.17 * max(0, depth - anchor_depth)))
        ax.bar((a0 + a1) / 2.0, ring_height * 0.985,
               width=max(span - 0.004, 0.0), bottom=depth * ring_height,
               color=color, edgecolor="white",
               linewidth=0.7, align="center", zorder=3)
        if math.degrees(span) >= min_angle:
            r = (depth + 0.5) * ring_height
            theta = (a0 + a1) / 2.0
            pct_txt = "%.1f%%" % (val[i] / total * 100.0)
            if show_pct and depth > anchor_depth:
                txt = labels[i] + ("\n" if depth == maxdepth else " ") + pct_txt
            else:
                txt = labels[i]
            tcol = "white" if rel_luminance(color) < 0.5 else pal["ink"]
            _t = ax.text(theta, r, txt, ha="center", va="center",
                         color=tcol, clip_on=False,
                         fontsize=_STATE["preset"]["note"] * (1.02 if depth else 1.10),
                         linespacing=1.2, zorder=5)
            _t.set_clip_path(None)
        cursor = a0
        for c in children[i]:
            cspan = span * val[c] / (val[i] or 1.0)
            _draw(c, cursor, cursor + cspan, depth + 1, branch)
            cursor += cspan

    cursor = 0.0
    for r in roots:
        span = 2 * math.pi * val[r] / total
        _draw(r, cursor, cursor + span, 0, r)
        cursor += span
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_ylim(0, (maxdepth + 1) * ring_height * 1.32)
    ax.set_axis_off()
    if legend and anchors:
        from matplotlib.patches import Patch
        ax.legend(handles=[Patch(facecolor=anchor_color[a], label=labels[a])
                           for a in anchors], loc="upper left",
                  bbox_to_anchor=(1.02, 1.0), frameon=False)
    return ax


def mosaic(ax, table, row_labels=None, col_labels=None, unit="", dec=0,
           gap=0.004, show_pct=True, label_min=0.045, residual=False,
           cmap=None, legend=True):
    """马赛克图（Marimekko / mosaic）：宽度＝组规模，高度＝组内构成。

    ``table`` 为行×列计数表（DataFrame 或二维数组）。它同时表达"组间大小"
    与"组内构成"；若两个分类变量**独立**，各列的切分位置会对齐成一条直线。
    ``residual=True`` 时按标准化残差着色（|r|>2 视为偏离独立），并给出
    最大残差的判读提示——这是马赛克图区别于堆积柱的统计价值。

    注意：马赛克图分段不沿共同基线，读数值很难；它适合"看结构/看独立性"，
    精确读数请回到表格或条形图。三维及以上列联表请先聚合，或用 statsmodels。
    """
    pal = palette()
    if isinstance(table, pd.DataFrame):
        df = table.astype(float)
    else:
        arr = np.asarray(table, float)
        df = pd.DataFrame(arr)
    if row_labels is not None:
        df.index = list(row_labels)
    if col_labels is not None:
        df.columns = list(col_labels)
    rows = df.index.astype(str).tolist()
    cols = df.columns.astype(str).tolist()
    row_tot = df.sum(axis=1).values.astype(float)
    col_tot = df.sum(axis=0).values.astype(float)
    N = float(row_tot.sum()) or 1.0
    # 标准化残差（双向列联表）
    resid = np.zeros_like(df.values, dtype=float)
    if residual:
        for i in range(len(rows)):
            for j in range(len(cols)):
                exp = row_tot[i] * col_tot[j] / N
                den = math.sqrt(max(exp * (1 - row_tot[i] / N) *
                                    (1 - col_tot[j] / N), 1e-12))
                resid[i, j] = (df.values[i, j] - exp) / den
    cm = cmap or div_cmap()
    col_cols = series_colors(len(cols))
    x = 0.0
    for i, rname in enumerate(rows):
        w = row_tot[i] / N
        if w <= 0:
            continue
        bottom = 0.0
        for j, cname in enumerate(cols):
            h = df.values[i, j] / (row_tot[i] or 1.0)
            if h <= 0:
                continue
            if residual:
                color = cm(0.5 + np.clip(resid[i, j], -3, 3) / 6.0)
            else:
                color = col_cols[j]
            ax.add_patch(Rectangle((x + gap / 2, bottom + gap / 2),
                                   max(w - gap, 0), max(h - gap, 0),
                                   facecolor=color, edgecolor="white",
                                   linewidth=0.8, zorder=3))
            if show_pct and h >= label_min and w >= 0.075:
                ax.text(x + w / 2, bottom + h / 2, "%.0f%%" % (h * 100),
                        ha="center", va="center",
                        color="white" if rel_luminance(color) < 0.5 else pal["ink"],
                        fontsize=_STATE["preset"]["note"] * 1.05, zorder=5)
            bottom += h
        ax.text(x + w / 2, 1.015, "%.1f%%" % (w * 100), ha="center",
                va="bottom", fontsize=_STATE["preset"]["note"],
                color=pal["muted"])
        ax.text(x + w / 2, -0.035, "%s\n%s" % (rname, fmt_num(row_tot[i], dec, unit)),
                ha="center", va="top", fontsize=_STATE["preset"]["tick"],
                color=pal["ink"], linespacing=1.35)
        x += w
    ax.set_xlim(0, 1.0)
    ax.set_ylim(-0.20, 1.10)
    ax.axis("off")
    from matplotlib.patches import Patch
    if legend and residual:
        ax.text(1.03, 0.98, "列内自上而下：\n" + "\n".join(cols),
                transform=ax.transAxes, ha="left", va="top",
                fontsize=_STATE["preset"]["tick"], color=pal["ink"],
                linespacing=1.4)
        handles = [Patch(facecolor=cm(1 / 6.0), label="残差 < −2"),
                   Patch(facecolor=cm(0.5), label="≈ 0"),
                   Patch(facecolor=cm(5 / 6.0), label="残差 > 2")]
        ax.legend(handles=handles, loc="upper left",
                  bbox_to_anchor=(1.02, 0.60), frameon=False)
    elif legend:
        ax.legend(handles=[Patch(facecolor=col_cols[j], label=cols[j])
                           for j in range(len(cols))], loc="upper left",
                  bbox_to_anchor=(1.01, 1.0), frameon=False)
    if residual:
        vmax = float(np.nanmax(np.abs(resid)))
        if vmax < 2:
            print("mosaic [ok] 最大标准化残差 |r|=%.2f < 2：各列切分基本对齐，"
                  "两个变量接近独立" % vmax)
        else:
            print("mosaic [warn] 最大标准化残差 |r|=%.2f ≥ 2：切分位置参差，"
                  "两个变量不独立（红=正残差，蓝=负残差）" % vmax)
    return ax


# ---------------------------------------------------------------------------
# 9c. 文本：词云
# ---------------------------------------------------------------------------
_CN_STOP = set("""但是 一个 自己 因此 没有 很多 可以 这个 虽然 因为 这样 已经 现在
一些 比如 不是 当然 可能 如果 就是 同时 这些 必须 由于 而且 并且 他们 她们
我们 你们 以及 其中 通过 进行 对于 关于 不是 可以 这种 那种 一种 什么 怎么
时候 还是 或者 不过 然后 其实 需要 应该 已经 目前 主要 相关 方面 问题 情况
""".split())


def _wc_tokens(text, use_jieba=True):
    """把一段文本切成词：中文用 jieba（若可用），否则按空白/标点切。"""
    import re
    text = str(text)
    has_cjk = bool(re.search(r"[\u4e00-\u9fff]", text))
    if has_cjk and use_jieba:
        try:
            import jieba
            words = jieba.lcut(text)
        except Exception:
            words = re.split(r"[^\u4e00-\u9fffA-Za-z0-9]+", text)
    else:
        words = re.split(r"[^\u4e00-\u9fffA-Za-z0-9]+", text)
    out = []
    for w in words:
        w = w.strip()
        if not w or w in _CN_STOP:
            continue
        if len(w) == 1 and re.match(r"[\u4e00-\u9fff]", w):
            continue                       # 中文单字多为虚词/噪声
        if len(w) == 1 and not w.isalpha():
            continue
        out.append(w)
    return out


def _default_cjk_font():
    """找一个可用的中文字体文件给 wordcloud/PIL 用。"""
    for p in (r"C:\Windows\Fonts\msyh.ttc", r"C:\Windows\Fonts\msyhbd.ttc",
              r"C:\Windows\Fonts\simhei.ttf", r"C:\Windows\Fonts\simsun.ttc"):
        if os.path.exists(p):
            return p
    return None


def _wordcloud_spiral(ax, freqs, max_words=60, colormap=None, background=None,
                      seed=42, min_font_size=8, max_font_size=None):
    """无 wordcloud 包时的纯 matplotlib 兜底：阿基米德螺旋 + 包围盒避让。"""
    pal = palette()
    fig = ax.figure
    fig.canvas.draw()
    try:
        renderer = fig.canvas.get_renderer()
    except Exception:
        renderer = None
    ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.axis("off")
    if background:
        ax.add_patch(Rectangle((0, 0), 1, 1, facecolor=background,
                               edgecolor="none", zorder=0))
    items = sorted(freqs.items(), key=lambda kv: kv[1], reverse=True)[:max_words]
    if not items:
        return ax
    fmax = float(items[0][1]) or 1.0
    default_f = _STATE["preset"]["title"] * 1.8
    fmin = min(float(max_font_size or default_f),
               _STATE["preset"]["title"] * 2.6)
    cols = [pal["primary"], pal["accent"], pal["secondary"], pal["ink"],
            pal["muted"]]
    if colormap is not None:
        try:
            cols = [colormap(x) for x in np.linspace(0.12, 0.88, 6)]
        except Exception:
            pass
    placed = []
    rng = np.random.default_rng(seed)
    order = list(range(len(items)))
    # 高频词先放中心；低频词后放，放不下就跳过
    for rank, idx in enumerate(order):
        word, f = items[idx]
        fs = min_font_size + (fmin - min_font_size) * math.sqrt(f / fmax)
        ok = False
        for step in range(900):
            t = step * 0.22 + rank * 0.35
            rad = 0.008 + 0.010 * t
            x = 0.5 + rad * math.cos(t) * 0.9
            y = 0.5 + rad * math.sin(t) * 0.8
            if not (0.04 < x < 0.96 and 0.04 < y < 0.96):
                continue
            txt = ax.text(x, y, word, ha="center", va="center",
                          fontsize=fs, color=cols[idx % len(cols)],
                          zorder=3, alpha=0.95)
            if renderer is None:
                placed.append((x - 0.1, y - 0.04, x + 0.1, y + 0.04))
                ok = True
                break
            bb = txt.get_window_extent(renderer=renderer).transformed(
                ax.transAxes.inverted())
            x0, x1, y0, y1 = bb.x0, bb.x1, bb.y0, bb.y1
            inside = (x0 > 0.01 and x1 < 0.99 and y0 > 0.01 and y1 < 0.99)
            clash = any(not (x1 < a or x0 > c or y1 < b or y0 > d)
                        for a, b, c, d in placed)
            if inside and not clash:
                placed.append((x0, y0, x1, y1))
                ok = True
                break
            txt.remove()
        if not ok:
            continue
    return ax


def wordcloud(ax, text=None, freqs=None, mask=None, font_path=None,
              max_words=100, stopwords=None, colormap=None, background=None,
              width=900, height=560, prefer_horizontal=0.9, seed=42,
              use_jieba=True, min_font_size=8, max_font_size=None,
              fallback=True):
    """词云：用字号表示词频（中文词云）。

    * 这是**文本概览**图型，不是数值图：字号是面积编码，只能读"哪个词更常出现"，
      读不出"多几倍"；要比较词频请用条形图（Top-N + 数值）；
    * 布局由随机种子决定，换种子就会换形状——同一份数据的两张词云不能互相比较；
    * 中文必须给中文字体路径，否则会画成方框；``mask`` 可传图片路径做轮廓；
    * ``max_font_size`` 默认取画布高度的 22%，避免单个高频词撑满画布被裁边；
    * 没装 ``wordcloud`` 包时自动退回纯 matplotlib 螺旋排布（``fallback=True``）。
    """
    pal = palette()
    if freqs is None:
        if text is None:
            raise ValueError("wordcloud: text 与 freqs 至少给一个")
        toks = _wc_tokens(text, use_jieba=use_jieba)
        if not toks:
            raise ValueError("wordcloud: 分词结果为空，检查文本/停止词")
        from collections import Counter
        freqs = Counter(toks)
    stop = set(_CN_STOP)
    try:
        from wordcloud import STOPWORDS as _WC_STOP
        stop |= set(_WC_STOP)
    except Exception:
        pass
    if stopwords:
        stop |= set(stopwords)
    freqs = {str(k): float(v) for k, v in freqs.items()
             if str(k) not in stop and float(v) > 0}
    if not freqs:
        raise ValueError("wordcloud: 去掉停止词后没有可画的词")
    bg = background or pal["bg"]
    try:
        from wordcloud import WordCloud
    except Exception:
        WordCloud = None
    if WordCloud is not None:
        fp = font_path or _default_cjk_font()
        mask_arr = None
        if mask is not None:
            if isinstance(mask, str):
                from PIL import Image
                mask_arr = np.array(Image.open(mask))
            else:
                mask_arr = np.asarray(mask)
        # 词云按排名循环使用深色系，避免顺序色板把高频词染成近白色
        dark = [pal["primary"], pal["accent"], pal["secondary"], pal["ink"],
                pal["muted"]]
        if colormap is not None:
            try:
                dark = [colormap(x) for x in np.linspace(0.45, 0.95, 7)]
            except Exception:
                pass
        ranked = {w: i for i, w in enumerate(
            sorted(freqs, key=freqs.get, reverse=True))}

        def _color(word, font_size, position, orientation,
                   random_state=None, **kwargs):
            return dark[ranked.get(word, 0) % len(dark)]

        wc = WordCloud(
            font_path=fp, width=int(width), height=int(height),
            background_color=bg, color_func=_color, max_words=int(max_words),
            prefer_horizontal=float(prefer_horizontal), random_state=int(seed),
            min_font_size=int(min_font_size),
            max_font_size=(int(max_font_size) if max_font_size is not None
                           else max(20, int(height * 0.22))),
            mask=mask_arr, stopwords=stop,
        )
        wc.generate_from_frequencies(freqs)
        ax.imshow(wc, interpolation="bilinear")
        ax.axis("off")
        return ax
    if not fallback:
        raise ImportError("wordcloud 未安装：pip install wordcloud，"
                          "或传 fallback=True 使用纯 matplotlib 版")
    return _wordcloud_spiral(ax, freqs, max_words=min(int(max_words), 70),
                             colormap=colormap, background=bg, seed=seed,
                             min_font_size=min_font_size,
                             max_font_size=max_font_size)


# ---------------------------------------------------------------------------
# 10. 内部工具
# ---------------------------------------------------------------------------
def _groups(df, color_by):
    """把 ``color_by``（列名 / 标签序列 / dict）统一成标签列表；None 返回 None。"""
    if color_by is None:
        return None
    if isinstance(color_by, str):
        return [str(g) for g in df[color_by].astype(str).values]
    if isinstance(color_by, dict):
        return [str(color_by.get(str(i), "其他")) for i in df.index]
    seq = color_by.values if hasattr(color_by, "values") else color_by
    return [str(g) for g in seq]


def _place_labels(ax, xs, ys, labels, priority=None, color=None, fontsize=None,
                  min_dx=0.085, min_dy=0.042, offsets=None):
    """把标签贴在点上，并自动跳过会互相压字的标签（点多时只标关键点）。"""
    pal = palette()
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    logx = ax.get_xscale() == "log"
    logy = ax.get_yscale() == "log"
    fx = _frac(xs, x0, x1, logx)
    fy = _frac(ys, y0, y1, logy)
    n = len(fx)
    order = list(priority) if priority is not None else list(range(n))
    placed = []
    for i in order:
        if i >= n or i < 0 or not labels[i]:
            continue
        if any(abs(fx[i] - a) < min_dx and abs(fy[i] - b) < min_dy for a, b in placed):
            continue
        placed.append((fx[i], fy[i]))
        off = offsets[i] if offsets else (4, 3)
        c = color[i] if isinstance(color, (list, tuple)) else color
        ax.annotate(str(labels[i]), (xs[i], ys[i]), xytext=off,
                    textcoords="offset points", ha="left", va="bottom",
                    fontsize=fontsize or _STATE["preset"]["note"],
                    color=c or pal["muted"], zorder=6)
    return placed


def _frac(vals, lo, hi, log=False):
    vals = np.asarray(vals, float)
    if log:
        lo, hi = np.log10(max(lo, 1e-12)), np.log10(max(hi, 1e-12))
        vals = np.log10(np.clip(vals, 1e-12, None))
    span = (hi - lo) or 1.0
    return (vals - lo) / span


def _wrap(s, n=5):
    """把过长的中文类别名折行（优于旋转 45° 或截断）。"""
    s = str(s)
    if len(s) <= n:
        return s
    return "\n".join(s[i:i + n] for i in range(0, len(s), n))


def _as_frame(table, cats, series_names=None) -> pd.DataFrame:
    if isinstance(table, pd.DataFrame):
        df = table.copy()
        if cats is not None and len(cats) == len(df) and not list(df.index) == list(cats):
            df.index = list(cats)
        return df
    if isinstance(table, dict):
        return pd.DataFrame(table, index=list(cats))
    arr = np.asarray(table, float)
    if arr.ndim == 1:
        names = series_names or ["数值"]
        return pd.DataFrame(arr.reshape(-1, 1), index=list(cats), columns=names)
    names = series_names or ["系列%d" % (i + 1) for i in range(arr.shape[1])]
    return pd.DataFrame(arr, index=list(cats), columns=names)


def _slice_dice(sizes, x=0.0, y=0.0, w=1.0, h=1.0):
    """Slice-and-dice 树图布局（Shneiderman 1992）：横竖交替切分，保留输入顺序。"""
    sizes = np.asarray(sizes, float)
    out = [None] * len(sizes)

    def rec(ids, x0, y0, ww, hh, vertical):
        if not ids:
            return
        if len(ids) == 1:
            out[ids[0]] = (x0, y0, ww, hh)
            return
        total = sum(sizes[i] for i in ids) or 1.0
        acc, cut = 0.0, 1
        for k in range(len(ids) - 1):
            acc += sizes[ids[k]]
            if acc >= total / 2.0:
                cut = k + 1
                break
        left, right = ids[:cut], ids[cut:]
        frac = sum(sizes[i] for i in left) / total
        if vertical:
            rec(left, x0, y0, ww * frac, hh, False)
            rec(right, x0 + ww * frac, y0, ww * (1 - frac), hh, False)
        else:
            rec(left, x0, y0, ww, hh * frac, True)
            rec(right, x0, y0 + hh * frac, ww, hh * (1 - frac), True)

    rec(list(range(len(sizes))), x, y, w, h, True)
    return out


def _squarify(sizes, x=0.0, y=0.0, w=1.0, h=1.0):
    """Squarified treemap（Bruls, Huizing & van Wijk 2000）。

    返回与 ``sizes`` 等长的 ``(x, y, w, h)`` 列表，矩形铺满给定矩形且长宽比尽量接近 1。
    """
    sizes = np.asarray(sizes, float)
    order = np.argsort(sizes)[::-1]
    areas = sizes[order] / (sizes.sum() or 1.0) * w * h
    out = []
    _squarify_rows(list(areas), x, y, w, h, out)
    rects = [None] * len(sizes)
    for rank, idx in enumerate(order):
        rects[idx] = out[rank]
    return rects


def _squarify_rows(sizes, x, y, w, h, out):
    if not sizes:
        return
    if len(sizes) == 1:
        out.append((x, y, w, h))
        return
    # 找出让最差长宽比最小的行长度
    best_i, best_ratio = 1, math.inf
    for i in range(1, len(sizes) + 1):
        ratio = _worst_ratio(sizes[:i], w, h)
        if ratio <= best_ratio:
            best_ratio, best_i = ratio, i
        elif i > 1:
            break
    row, rest = sizes[:best_i], sizes[best_i:]
    total = sum(sizes)
    covered = sum(row) / total
    if w >= h:
        row_w = w * covered
        _layout_row(row, x, y, row_w, h, out, vertical=True)
        _squarify_rows(rest, x + row_w, y, w - row_w, h, out)
    else:
        row_h = h * covered
        _layout_row(row, x, y, w, row_h, out, vertical=False)
        _squarify_rows(rest, x, y + row_h, w, h - row_h, out)


def _layout_row(row, x, y, w, h, out, vertical):
    total = sum(row) or 1.0
    if vertical:  # 行沿纵向排布，宽度固定
        cx, cy = x, y
        for a in row:
            bh = a / (w or 1.0)
            out.append((cx, cy, w, bh))
            cy += bh
    else:
        cx, cy = x, y
        for a in row:
            bw = a / (h or 1.0)
            out.append((cx, cy, bw, h))
            cx += bw


def _worst_ratio(row, w, h):
    """一行矩形里最差的长宽比（越小越"方"）。"""
    area = sum(row) or 1e-12
    if w >= h:  # 行沿纵向铺满高度 h，宽度 = area / h
        rw = area / h
        return max(max(rw / (a / rw), (a / rw) / rw) for a in row)
    rh = area / w
    return max(max(rh / (a / rh), (a / rh) / rh) for a in row)


def _spring_layout(nodes, edges, seed=7, iters=180):
    """极简 Fruchterman–Reingold 力导向布局（无需 networkx）。"""
    rng = np.random.default_rng(seed)
    n = len(nodes)
    idx = {nd: i for i, nd in enumerate(nodes)}
    P = rng.random((n, 2))
    k = 1.0 / math.sqrt(max(n, 2))
    for _ in range(iters):
        disp = np.zeros_like(P)
        for i in range(n):
            d = P[i] - P
            dist = np.linalg.norm(d, axis=1) + 1e-9
            rep = (k * k / dist ** 2)[:, None] * d / dist[:, None]
            disp[i] += rep.sum(axis=0)
        for e in edges:
            a, b = str(e[0]), str(e[1])
            if a not in idx or b not in idx:
                continue
            i, j = idx[a], idx[b]
            d = P[i] - P[j]
            dist = np.linalg.norm(d) + 1e-9
            att = (dist ** 2 / k) * (d / dist)
            disp[i] -= att
            disp[j] += att
        length = np.linalg.norm(disp, axis=1) + 1e-9
        P += disp / length[:, None] * np.minimum(length, 0.08 / math.sqrt(n))[:, None]
    P -= P.min(axis=0)
    span = P.max(axis=0)
    span[span == 0] = 1
    P = P / span
    return {nd: (float(P[i, 0]), float(P[i, 1])) for i, nd in enumerate(nodes)}


def demo_path(kind: str) -> str:
    """返回示例图片路径（见 skill 的 assets 目录）。"""
    here = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(here, "..", "assets", "gallery_%s.png" % kind)
