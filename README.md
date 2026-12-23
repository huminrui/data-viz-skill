# data-viz：Claude Code 的学术绘图技能

一个面向中文论文、研究报告与汇报的 matplotlib 绘图工具箱。按**六类分析意图**
（类别比较 / 数据关系 / 数据分布 / 时间序列 / 局部整体 / 地理空间）组织选图逻辑，
把常用图型封装成一行调用，并内置编码语法、感知理论、作图红线与交付自检。

- **60+ 图型**：排序条形、分组/堆积/发散条形、帕累托、瀑布、漏斗、Marimekko、树图/多级树图、旭日、马赛克、华夫饼、直方/箱线/小提琴/蜂群/雨云/山脊、人口金字塔、ECDF、Q-Q、洛伦兹、折线/指数化/小多图/迷你图/扇图/日历热力、散点/气泡/连接散点/LOESS/聚类椭圆、热力图/SPLOM/平行坐标、桑基（横/竖）/网络、雷达、仪表盘、词云、聚类树/聚类热图等。
- **九套学术配色**：墨青陶土、墨蓝暖砂、松绿香槟、绛红灰粉等；所有图型共用同一套配色与字号阶梯。
- **中文排版**：微软雅黑 + Times 回退，负号、单位、直接标注、来源页脚、300 dpi PNG/PDF。
- **进阶图型**：雷达、仪表盘、词云、聚类树/聚类热图、LOESS、聚类散点、极坐标堆积、竖向桑基、分组箱线、多级树图。

## 快速开始

```bash
pip install -r requirements.txt
```

```python
import sys
sys.path.insert(0, "scripts")   # 指向本仓库的 scripts 目录
import vizkit as vk

vk.use_theme("academic", palette="teal")
fig, axes = vk.figure(16, 9)    # 厘米
ax = axes[0]

vk.bar(ax, cats=["食品烟酒", "居住", "交通通信"],
       vals=[9957, 8008, 4876], orient="h", unit="元",
       highlight=["居住"])

vk.finish(
    fig,
    title="食品烟酒与居住两项占消费的一半以上",
    subtitle="2024 年｜全国居民人均消费支出｜单位：元/人｜当年价名义值｜n = 8",
    source="数据来源：国家统计局《2024年居民收入和消费支出情况》，2025-01-17。",
)
vk.save(fig, "fig1.png", also_pdf=True)
```

## 目录

| 路径 | 内容 |
|---|---|
| `SKILL.md` | 总调度：意图地图、工作流、六类选图、vizkit API、红线、自检、故障表 |
| `references/` | 比较 / 关系 / 分布 / 时序 / 局部整体 / 图表基础 / 复合图 / 配色 / AI 作图 / 意图导航等专题 |
| `scripts/vizkit.py` | 绘图执行器（matplotlib） |
| `scripts/gallery.py` | 33 张示例图的可运行源码，也是最小示例集 |
| `assets/` | 示例图库与索引 |
| `requirements.txt` | 核心与可选依赖 |

## 示例图

![gallery](assets/g29_radar_gauge_radial.png)

更多示例见 `assets/`；`python scripts/gallery.py` 可一键重生成全部图片。

## 说明

- 本技能只负责**数值图/统计图**；思维导图、技术路线图、框架图、流程图请使用 `mind-map` 技能。
- 外部示例中的配色（Set1/Reds/husl 等）仅作对照，本仓库统一使用自己的九套配色。
- `references/` 中只保留通用方法提炼与代码实现，不依赖任何外部材料。
