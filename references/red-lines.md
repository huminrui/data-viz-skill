# 作图红线的依据：为什么这些规矩不是审美偏好

每一条红线都对应可查的实验或业界规范。写报告时可以据此拒绝一个错误的图型。

---

## 1. 编码精度：位置 > 长度 > 角度/面积 > 体积 > 明度

**Cleveland & McGill (1984), JASA 79(387):531–544** 让被试判断"两个标记中较小者占较大者的百分比"，
按误差排出六级精度：

| 级别 | 编码 | 典型图型 |
|---|---|---|
| 1 | 沿共同刻度的位置 Position along a common scale | 柱形、条形、点图 |
| 2 | 非对齐刻度的位置 Nonaligned scales | 小倍数图 |
| 3 | 长度、方向、角度 Length / direction / angle | 饼图（角度）、斜率图 |
| 4 | 面积 Area | 气泡、树图、矩形面积 |
| 5 | 体积、曲率 Volume / curvature | 3D 柱 |
| 6 | 明度、饱和度 Shading / color saturation | 热力图 |

**Heer & Bostock (2010), CHI** 用众包（Mechanical Turk）复现，排序基本一致，并补充两点：
① 矩形面积判断中，长宽比 1:1（正方形）反而误差最大——读者退化成"比边长"；
② 图高低于约 40 像素、网格过密时误差陡增，约 80 像素以上才稳定。

**Stevens 幂定律** 给出机制：感知量 = k × 物理量^a。

| 编码 | 指数 a | 含义 |
|---|---|---|
| 长度 | ≈1.0 | 看到的就是真的 |
| 面积 | ≈0.8 | 真实 2 倍 ≈ 感知 1.74 倍；4 倍 ≈ 3.03 倍 |
| 明度 | ≈0.33 | 极度迟钝 |

**推论（本技能的铁律）**：要读者看准数，就把数交给长度/位置；面积、角度、体积、明度
只能回答"大概谁大"。气泡图必须按**面积**缩放（按半径 → 2 倍值画成 4 倍圆）。

---

## 2. 零基线：柱形图必须从 0 起，折线图可以不

**判据是编码方式，不是图型名字。**

- 柱形图用**填充长度**编码：那块实心面积在向读者宣告"我是从 0 累积到这里的"。
  抬高基线后，柱长不再正比于数值，读者读到的是差额却以为是总量。
- 折线图用**位置与斜率**编码：没有填充面积，就没有"从 0 累积"的暗示，
  只要刻度标清楚，非零基线不改变"升还是降"的判断。

**证据**

- **Pandey et al. (CHI 2015)**：被试看到截断纵轴的图后，"以夸大的形式理解了图的信息"。
- **Correll, Bertini & Franconeri (CHI 2020)《Truncating the Y-Axis: Threat or Menace?》**：
  截断程度 0% → 25% → 50%，被试对"差异严重程度"的主观评分显著上升（F(2,76)=89, p<0.0001）；
  加"断轴符号"或"底部渐变提示"都**无法**消除夸大效应。
- **Fox News 案例**（该论文 Figure 1b 复现）：税率 35% → 39.6%，实际 1.13 倍；
  纵轴从 34% 起，看起来是 6 倍。**每个数字都是真的，标注也在柱顶**——但读者先读形状，再读文字。
- **Datawrapper** 在软件层面禁止柱形图纵轴起点 >0。
- **Cairo / Bergstrom & West / Tufte** 三人都支持"折线图可不从 0 起"；
  反向案例：2015 年《National Review》把全球气温折线从 0°F 起，波动被压成一条直线。

**允许非零基线的图型**：折线图、点图、哑铃图、斜率图、散点图、连接散点。
**必须标出起点数值**（不是"标注了断轴符号"就没事）。

**坐标范围规则**：数据最小/最大值各向外留 5%–10% 空白，保证每个点完整可见；
多图对比统一范围；对数刻度必须在轴标题写明。

---

## 3. 排序是信息，不是美化

- **名义变量**（省份、行业、消费类目）→ 按数值降序。字母序对读者零信息量。
- **有序变量**（收入五分组、教育程度、满意度）→ 保持自然序，绝不能按数值重排。
- **时间/有序轴** → 顺序由它自己决定，**不能被数值排序覆盖**。

**佐治亚州 COVID 事故（2020-05）**：州公共卫生部发布"疫情最重 5 县"分组柱形图，
横轴日期乱跳（4/28 → 4/27 → 4/29），且每天内部按当日病例数重排，同一种颜色在不同日期换位置。
视觉上柱子阶梯下降 → 看起来疫情好转；实际各县病例仍在上升。
官方承认是"incorrect sorting logic that did not consider the date"，州长办公室致歉、图表撤下重发。
**教训**：技术完全合法、渲染完全正常、数字全对，结论却完全相反——最危险的错图不是画得难看的那种。

**多系列的组内顺序必须固定**：第一根永远是同一个系列，否则读者无法跟踪。

---

## 4. 颜色：编码通道，不是装饰

- 类别已由位置区分，再用颜色区分一遍就是**冗余**（"一根柱一种颜色"）。
- 单系列 → 单色；要强调 → 一个强调色 + 其余转灰（这时颜色才在做事）。
- 多系列 → 同色系深浅（深青/浅青）或色觉安全板。
- **红绿相邻**必须避免：男性红绿色觉障碍约 8%（1/12）、亚洲人约 5%（1/20）。
- **Okabe & Ito 八色板**（专为色觉障碍设计）：
  `#E69F00 #56B4E9 #009E73 #F0E442 #0072B2 #D55E00 #CC79A7 #000000`
  设计要点：红色改朱红；避开黄绿色相；绿色改蓝绿；紫色改红紫。
- **对比度（WCAG 2.1）**：文字与背景 ≥ **4.5:1**（大号字 ≥3:1）；
  图形对象与背景 ≥ **3:1**。计算式：(L1+0.05)/(L2+0.05)。

**发散数据**用发散色板（负一色、正一色、0 为白），并**固定刻度**（相关系数 −1~1），
不要让软件按数据最大最小值自动拉伸。

---

## 5. 数据墨水比（Tufte）

定义：数据墨水 ÷ 全部墨水。五条法则：显示数据、最大化数据墨水比、擦掉非数据墨水、
擦掉冗余数据墨水、反复修改。

**优先擦掉**：3D 效果与阴影、立体边框、渐变填充与纹理、浓重网格、单系列时的图例、
柱顶已标数值时重复的纵轴刻度、封闭的图表外框。

**该留的**：类别 >10 时的淡网格（视线需要"轨道"对回刻度）、需要引用的数据标签、
多系列时的图例（更好的是行内标注）。

**操作顺序**：先把能擦的全擦掉 → 再看还能不能读懂 → 读不懂就把刚擦的逐项加回来一件。

**注意**：Heer & Bostock 也提示网格线能帮助定位，但过密反而有害；图太矮＋网格太密 = 更不准。

---

## 6. 双轴图：能不用就不用

**问题**：两条轴的比例彼此独立、可以任意调，所以线与柱"谁高谁低""在哪里交叉"都没有客观含义。

- **Few, S. (2008)《Dual-Scaled Axes in Graphs: Are They Ever the Best Solution?》**：
  会诱导读者比较两个本不可比的量。
- **Isenberg, Bezerianos, Dragicevic & Fekete (2011)《A Study on Dual-Scale Data Charts》**：
  比较 4 种双刻度设计，叠加式双轴图准确率和速度都最差，被试称"非常令人困惑"，
  除一人外所有被试都把它排在最后。

**替代方案（按优先级）**

1. **指数化**：都以某年 = 100，只用一条纵轴。Datawrapper 的全球 GDP vs 德国 GDP 案例：
   双轴看"同步上涨"，指数化后才看出全球 +80%、德国 +40%。
2. **上下分面**：两张小图共用横轴，各用各的纵轴，不叠在一起。
3. **连接散点图**：一个变量 X、另一个 Y。
4. 确需双轴（如帕累托图、"量+率"柱线组合，或同一数据的两种单位 ℃/℉）→
   必须标清哪条线对应哪条轴、两轴颜色与系列一致，并在图注说明为什么不用上述替代；
   "量+率"组合还不得暗示"柱越高、线越高"（两轴交叉位置没有含义）。

---

## 7. 过度绘制（点太多）

5 000 个点直接画 → 密处与疏处一样黑，两个密度中心完全看不见。

| 方法 | 适用 | 代价 |
|---|---|---|
| 缩小点＋半透明（alpha≈0.1） | 几千个点 | 颜色深浅≈密度，需要解释 |
| 分箱计数（hexbin / 2D histogram） | 上万点 | 单点消失 |
| 抖动 jitter | 整数取值（次数、评分） | 引入人为噪声 |
| 随机子样本 | 极大数据 | 丢掉稀有结构 |
| 按类别分面 | 组间差异是重点 | 版面变大 |

**选择原则**：处理之后，读者能否看出"哪里密、哪里稀"？看不出就换方法。

---

## 8. 长宽比：同一组数据，拉扁拉高就是两个故事

- **Cleveland (1993)《Visualizing Data》** 提出 banking to 45°：调整长宽比，
  让线段平均倾斜角接近 45°，此时人对斜率变化的判断最准确。
- **Heer & Agrawala (2006)《Multi-Scale Banking to 45 Degrees》** 给出多尺度实现。
- **本技能口径**：散点图绘图区接近正方形；折线图以 45° 法则为起点再按版面微调；
  不接受为迁就版面把图压成细长条——宁可换版式。

---

## 9. 关系型图表特有的两个陷阱

### 相关 ≠ 因果
- **Messerli (2012, NEJM)**：23 国人均巧克力消费与诺贝尔奖得主数"紧密、显著线性相关"。
  作者本人写明结论基于相关分析。可能的解释：第三个变量（富裕程度）、方向反了、纯属巧合。
- **Spurious Correlations（Tyler Vigen）** 用真实公开数据批量展示荒唐但高度相关的一对对变量。
- **辛普森悖论**：**Bickel, Hammel & O'Connell (1975, Science)** 的伯克利录取数据——
  合计男生 44%、女生 35%；但 6 个最大院系中 4 个女生录取率更高（女生更多申请录取率低的院系）。
  按院系校正后，存在"小而显著有利于女性的偏差"。
- **作图启示**：画整体关系之前先问"有没有一个分组变量（院系、城乡、行业、年份）可能改变结论"；
  用颜色或分面把分组画出来；汇总关系不能直接套用到子群体。

### 统计量会骗人，眼睛也会骗人
- **Anscombe (1973)** 四组数据：均值、方差、r=0.816、回归线全部相同，画出来分别是
  正常散点、完美抛物线、一个离群点拉歪直线、X 全等于 8 只靠一个极端点制造相关。
- **Datasaurus（Matejka & Fitzmaurice, CHI 2017）** 用模拟退火生成 13 组"同统计量不同图形"
  的数据（恐龙、星星、圆圈、靶心……），说明这种数据可以无限生成。
- **Rensink & Baldridge (2010), CGF 29(3)**：让被试看 100 点的散点图估计相关强度，
  发现 0.2 < r < 0.6 时**严重低估**（真实 0.6 感觉只有约 0.35），|r| < 0.2 时几乎感觉不到相关。
  估计函数 g(r) = ln(1 − b·r)/ln(1 − b)，b ≈ 0.89。

**结论（也是评审关注点）**：先画散点图看形状，再算 r，**然后把 r 与 n 直接标在图上**。

---

## 10. 时间型图表的两条红线

### 10.1 时间轴神圣：升序、等距、缺失留空

- **佐治亚州 COVID 柱形图（2020-05）**：x 轴日期按病例数从高到低排序，柱高整齐下降，
  读者自然读成"疫情逐日好转"——而当时该州正在讨论重新开放。CDC/哥伦比亚大学法学院
  气候法博客的记录用词是 "misrepresented trends … by arranging the dates on the x-axis in
  non-chronological order"；该部门随后更正。
- **路透社枪击死亡图（2014）**：y 轴被倒置（0 在顶部、数值向下增大），"下降"的红色区域
  其实是死亡人数上升。Sociological Images 的评论："the gun deaths are counted from top (0)
  to bottom (800). The highest peaks are the fewest gun deaths."
- **共同点**：两张图渲染正常、数字无误，错误的只是**排序/方向**——这正是"第 6 步必须真的
  看图"的原因。
- **作图启示**：时间轴顺序由时间决定，绝不按数值排序；y 轴向上为大；确有需要反转
  （如排名第 1 在上）必须在轴上醒目标注。缺失期留空，不挤掉、不补 0。

### 10.2 变化口径写清、预测带区间

- **基数效应**：2020Q1 GDP 同比 −6.9%（疫情冲击），2021Q1 同比 +18.7%——分母是极低的
  2020Q1。国家统计局同期报告"两年平均"增速约 5.1%。只画同比会把"恢复"读成"超高速增长"。
- **季节当趋势**：CO₂ 每年 5 月见顶、9—10 月见底；只截 5—8 月能"证明"CO₂ 在下降。
  FT 的原则："Choosing the correct time period is important." 至少覆盖 2—3 个完整周期，
  或并列长短两张图。
- **预测扇形图**：英格兰银行 1996 年 2 月起把通胀预测画成概率分布（fan chart）。
  单独一条预测线会被读者当成"一定会发生"；FT："Use to show the uncertainty in future
  projections – usually this grows the further forward to projection."
- **作图启示**：副标题写清同比/环比、名义/实际、现价/不变价、是否季调；低基数补两年平均；
  预测至少给一层区间，最好 50%/80%/95% 三层。

---

## 10b. 构成型追加四条（局部整体专题）

11. **先验数据：互斥、完备、同号。** FT《Visual Vocabulary》Part-to-whole 的前提是
    "一个整体拆成组成部分"；不同分母的百分比不能相加（Fox News 49%+72%+53%=174%
    的圆环图就是把三个独立群体拼进了一个圆）。多选题应改横向条形图，每根柱各自对
    总样本量取百分比；有负分量的总量分解用瀑布图（角度和面积没有负的画法）。
12. **饼图五规矩**：12 点起顺时针、从大到小、「其他」置底且不参与排序、≤5—6 块、
    直接标注、无 3D/阴影/爆炸。Few《Save the Pies for Dessert》给出分块数与直接标注
    建议；"≤5—6 片"是经验阈值（Tableau 产品文档、Desbarats 2024 的讨论），不是
    同行评议实验结论。Spence & Lewandowsky (1991) 发现饼图的优势任务是判断
    "A+B 是否大于 C+D"，相邻扇区可以视觉相加。
13. **面积/半径要诚实**：扇形面积=½r²θ，θ 固定时面积∝r²，所以要让面积∝数值，
    半径必须取 √数值（Nightingale 1858 原法）。ECharts `roseType` 的 `'radius'` 与
    `'area'` 都是"半径∝数值"，会把大值平方放大。树图面积编码的判读精度低
    （Heer & Bostock 2010：矩形长宽比接近 1:1 时判读最差；Bruls 等 2000 的 squarified
    算法把长宽比压向 1）；旭日图外环面积更大，只能看角度。
14. **堆积图不许考中间层**：读一个量的变化靠"共同基线上的位置"（Cleveland & McGill
    第 1 级编码）；底层有 0 基线、顶层有 100% 基线，只有中间层两条边都在动。
    把重点层放底部，或拆小倍数/多条折线；百分比堆积加 50% 参考线、只标首尾年份。

---

## 10c. 进阶图型的追加纪律（雷达/仪表盘/词云/聚类/3D）

15. **雷达图：轴序就是结论的一部分。** 多边形面积随轴序改变，读者无法从面积读"综合实力"；
    轴序要有业务含义、≤6 轴、2—3 条轮廓，且只读"哪边更外突"。要排名/精确比较，
    用平行坐标或小倍数条形图。示例把雷达图作为"多维"示例，不等于它是首选。
16. **仪表盘只配单指标。** 指针角度是低精度编码，不能并排比较多个指标；它适合汇报/看板，
    不进论文。多指标"现值 vs 目标"用子弹图（`bullet`），同一把长度尺子。
17. **词云的字号是面积编码，布局是随机的。** 只能读"哪个词更常出现"，不能读倍数；
    同一份数据换随机种子就是另一张图，两张词云不能互相比较；要比较词频用 Top-N 条形图。
18. **聚类不是检验。** KMeans 的 k、是否标准化、距离度量，层次聚类的链接方法，都会改变
    分组/树形；95% 椭圆与树状图高度都不是 p 值。参数必须写进图注，结论只能说"结构上更像"。
19. **3D 示例图不进交付。** 3D 曲面、3D 瀑布、3D 柱/饼，按第 1 节编码精度
    排序一律改为 2D＋颜色/大小/分面；静态 3D 的透视与遮挡会二次失真。

---

## 11. 参考清单（可直接写进参考文献）

- Anscombe, F. J. (1973). Graphs in Statistical Analysis. *The American Statistician*, 27(1), 17–21.
- Bruls, M., Huizing, K., & van Wijk, J. J. (2000). Squarified Treemaps. *Data Visualization 2000*, 33–42.
- Desbarats, N. (2024). How many slices can you put in a pie chart? *Practical Reporting*.
- Few, S. (2007). Save the Pies for Dessert. *Perceptual Edge*.
- Hartigan, J. A., & Kleiner, B. (1981). Mosaics for Contingency Tables. *Computer Science and Statistics: Proceedings of the 13th Symposium on the Interface*, 268–273.
- Kosara, R., & Skau, D. (2016). Judgment Error in Pie Chart Variations. *EuroVis Short Papers*.
- Nightingale, F. (1858). *Notes on Matters Affecting the Health, Efficiency, and Hospital Administration of the British Army*.
- Playfair, W. (1801). *The Statistical Breviary*. T. Bensley.
- Shneiderman, B. (1992). Tree Visualization with Tree-Maps: 2-D Space-Filling Approach. *ACM TOG*, 11(1), 92–99.
- Spence, I., & Lewandowsky, S. (1991). Displaying Proportions and Percentages. *Applied Cognitive Psychology*, 5(1), 61–77.
- Tableau. What is a pie chart. tableau.com/chart/what-is-pie-chart.
- Bickel, P. J., Hammel, E. A., & O'Connell, J. W. (1975). Sex Bias in Graduate Admissions. *Science*, 187(4175), 398–404.
- Britton, E., Fisher, P., & Whitley, J. (1998). The Inflation Report projections: understanding the fan chart. *Bank of England Quarterly Bulletin*, Feb 1998, 30–37.
- Cleveland, W. S. (1993). *Visualizing Data*. Hobart Press.
- Cleveland, W. S., & McGill, R. (1984). Graphical Perception. *JASA*, 79(387), 531–544.
- Cleveland, W. S., McGill, M. E., & McGill, R. (1988). The Shape Parameter of a Two-Variable Graph. *JASA*, 83(402), 289–300.
- Cleveland, R. B., Cleveland, W. S., McRae, J. E., & Terpenning, I. (1990). STL: A Seasonal-Trend Decomposition Procedure Based on Loess. *Journal of Official Statistics*, 6(1), 3–73.
- Correll, M., Bertini, E., & Franconeri, S. (2020). Truncating the Y-Axis: Threat or Menace? *CHI 2020*.
- Datawrapper Blog. Why not to use two axes, and what to use instead.
- Few, S. (2008). Dual-Scaled Axes in Graphs. *Perceptual Edge*.
- Heer, J., & Agrawala, M. (2006). Multi-Scale Banking to 45 Degrees. *IEEE TVCG*.
- Heer, J., & Bostock, M. (2010). Crowdsourcing Graphical Perception. *CHI 2010*, 203–212.
- Isenberg, P., Bezerianos, A., Dragicevic, P., & Fekete, J.-D. (2011). A Study on Dual-Scale Data Charts. *IEEE TVCG*.
- Matejka, J., & Fitzmaurice, G. (2017). Same Stats, Different Graphs. *CHI '17*, 1290–1294.
- Messerli, F. H. (2012). Chocolate Consumption, Cognitive Function, and Nobel Laureates. *NEJM*, 367(16), 1562–1564.
- Rensink, R. A., & Baldridge, G. (2010). The Perception of Correlation in Scatterplots. *CGF*, 29(3), 1203–1210.
- Stevens, S. S. (1946). On the Theory of Scales of Measurement. *Science*, 103(2684), 677–680.
- Stevens, S. S. (1957). On the Psychophysical Law. *Psychological Review*, 64(3), 153–181.
- Tufte, E. R. (1983). *The Visual Display of Quantitative Information*. Graphics Press.
- Tufte, E. R. (1990). *Envisioning Information*. Graphics Press.
- Tufte, E. R. (2006). *Beautiful Evidence*. Graphics Press.（sparkline）
- UK Office for National Statistics (2016). Does the axis have to start at zero? Part 1 – line charts / Part 2 – bar charts. *ONS Digital blog*.
- Columbia Law School, Sabin Center Climate Law Blog. COVID-19 Data Misrepresented by Georgia Health Department.
- The Sociological Images (2014-12-28). How to Lie with Statistics: "Stand Your Ground" and Gun Deaths.
- Financial Times Visual Journalism Team. *Visual Vocabulary*.
- W3C (2018). *Web Content Accessibility Guidelines (WCAG) 2.1*, SC 1.4.3 / 1.4.11.
- Okabe, M., & Ito, K. (2008). Color Universal Design (CUD).
