# 物理模型、数据来源与数值核验

[返回演示目录](README.md) · [在线演示](https://zhaopuyuan001-lgtm.github.io/cosmos-visualizations/)

这里按作品编号列出计算条件、数据处理和复核方法。文件链接指向仓库源码。每一作网页中的原理说明还列出了相应的公式和资料。

## 第一作 · 黑洞轨道、潮汐瓦解与并合

[施瓦西黑洞](blackhole/orbit.html)、[潮汐瓦解](blackhole/tde.html)和[双黑洞并合](blackhole/bbh.html)是三个独立演示。潮汐瓦解算例沿测地线计算运动，用简化模型表示碎片流和发光区域，省略流体和磁场的演化。双黑洞轨道使用最低阶引力辐射近似，画面和波形均由模型生成。各页的“物理说明”列出了假设。

## 第二作 · 早期宇宙的演化

直接打开 [bigbang/index.html](bigbang/index.html) 即可离线运行。默认播放两分钟，时间轴按光子温度分配镜头时长。暴胀段以相对膨胀倍数展示。后续从 100 GeV 算到宇宙年龄五亿年。页面的“物理读数”列出模型、观测数据来源和画面中的示意部分。

运行 `node bigbang/verify.mjs` 可检查物理时间单调性、原初核合成附近的温度量级、复合红移与声视界，并核验内嵌全天温差图。其球谐系数和复合内核取自第二十作，密度场使用独立的随机初始条件。

运行 `python3 bigbang/verify_web.py` 可用 Python Playwright 与本机 Chrome 检查播放、进度条、转场前后帧差、回看一致性和六种视口的布局。

## 第三作 · 银河系与仙女座星系的轨道演化

[单文件作品](milkomeda/index.html)用一条两分钟时间轴呈现未来 100 亿年。切换“并合”和“远掠”时保留同一物理时刻。点击“间距压缩”查看等比例投影，拖动旋转，双指或滚轮缩放。可从 `#passage`、`#tails`、`#return`、`#merge`、`#remnant` 或 `#flyby` 进入指定镜头。

两组情景共用初始间距 780 kpc、径向速度 −110 km/s、星系质量和粒子采样，仅将横向速度从 26 改为 75 km/s。每个星系使用双分量 Plummer 势，两核的相对加速度另加经验阻尼项 `−0.014 Gyr × G(M₁+M₂) v / (r² + (50 kpc)²)^(3/2)`。系统没有纳入其他本星系群成员，演示时刻不代表对真实并合时间的预测。

WebGL 2 的变换反馈按固定步长推进示踪粒子，三个画质档分别使用 65,536、262,144 和 786,432 个粒子。尘带和旋臂亮度由程序化体渲染给出。轨道积分和相机各自独立，近距离交会前会自动取消间距压缩。首页封面取自程序的渲染帧。

- `node milkomeda/verify.mjs` 核验成对初值、无阻尼守恒量、减半步长收敛性和轨道事件。
- `python3 milkomeda/verify_web.py` 用本机 Chrome 和 Playwright 比较 CPU 与 GPU 的示踪星位置，检查回看、交互、两种轨道与多种屏幕布局。

## 第四作 · 相对论性运动中的星空

[单文件演示](starflight/index.html)模拟沿织女星方向的 25 光年直线航程。两分钟的进度条与飞船固有时间成正比。点击星名可跟踪该星的视方向、多普勒因子和可见光亮度。“静止对照”取当前位置、速度为零的观测者。“模型与设置”中的速度实验固定当前位置，原进度条改为调节快度，范围对应 0 至 0.9999 c。退出实验后恢复原航程。可使用 `#departure`、`#aberration`、`#midpoint`、`#braking` 或 `#arrival` 定位。

飞船先加速 12.5 光年，再减速 12.5 光年，固有加速度大小为 9.80665 m/s²。按[匀固有加速度运动方程](https://math.ucr.edu/home/baez/physics/Relativity/SR/Rocket/rocket.html)计算，在地球参考系中经过 26.868 年，船上经过 6.440 年。恒星位置固定在地球参考系内，暂不考虑自行、引力与星际消光的变化。终点距织女星约 0.045 光年。

- 星表选自 [Astronexus HYG v4.1](https://github.com/astronexus/HYG-Database/tree/main/hyg/CURRENT)，保留 mag ≤ 9 或 dist ≤ 30 pc 的条目。衍生星表（包括内嵌的 `CATALOG` 和具名星索引）依据 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) 提供。位置、距离、视星等与 B−V 经筛选与量化。每条记录按小端序存储为 10 字节，前三个无符号 16 位整数记录赤经、赤纬和对数距离，后两个有符号 16 位整数记录千分之一星等的亮度和色指数。缺失色指数取 0.64。太阳与织女星等具名星的距离单列。另有 5,316 个条目按无限远处理。
- 恒星色温采用 [Ballesteros（2012）](https://arxiv.org/abs/1201.1809)近似。逐星计算距离平方反比、光行差与多普勒因子，以普朗克谱和明视觉响应函数估计可见光亮度。三维空间中恒星的视差与光行差分开计算。像素亮度经过非线性压缩，定量比较采用模型读数。
- 银河背景采用 [Deep Star Maps 2020](https://svs.gsfc.nasa.gov/4851/) 的赤道坐标分层 `milkyway_2020_4k.exr`，经平方根编码和 WebP 压缩内嵌。原始制图为 Ernie Wright，NASA/Goddard Space Flight Center Scientific Visualization Studio。Gaia DR2 来自 ESA/Gaia/DPAC。背景按无限远的面源处理，频移用 5,100 K 连续谱近似。
- `node starflight/verify.mjs` 核验航程导数、洛伦兹变换及逆变换、投影、视差和距离平方反比。运行 `python3 starflight/verify_web.py` 可用 Playwright 和 Chrome 检查 WebGL 画面、时间轴、参考星读数、定点实验以及 12 种屏幕布局。

## 第五作 · 超新星 SN 1054 与蟹状星云

[单文件演示](sn1054/index.html)以两分钟连续播放 1054 至 2026 年的演化。拖动进度条可回看，拖动画面可旋转视角，滚轮或双指可缩放。使用 `#record`、`#light`、`#ejecta`、`#wind`、`#core`、`#crab` 进入相应位置。支持离线查看。

宋代史料提供的是客星可见时长。星等节点属于示例假设，首次记录未必与爆发或峰值同时。光学丝状气体和射电同步辐射区采用 [Bietenholz 与 Nugent（2015）](https://academic.oup.com/mnras/article/454/3/2416/1198929) 的膨胀指数，参考半径为绘图选取的尺度。气体细丝、赤道环、喷流和弥散辐射采用程序生成的三维结构，亮度和配色不作定量测量。脉冲星模型采用 [Martín 等（2012）表 1](https://arxiv.org/abs/1209.0300) 的周期、周期变化率和转动惯量，按 4π²IṖ/P³ 复算参考时刻功率得 4.46 × 10³⁸ erg/s，原表为 4.53 × 10³⁸ erg/s。

“物理说明”包含光变曲线、两种膨胀尺度及独立的球形薄壳实验。实验在均匀介质中积分半径、激波速度和内能，采用简化的辐射冷却函数，可调节爆发能量、抛射质量和环境氢数密度，查看最长一百万年的结果。该计算未包含脉冲星供能，单独用于比较参数变化。

- `node sn1054/verify.mjs` 检查时间映射、星等换算、速度和功率的数值导数、薄壳能量上限与步长收敛性。
- `python3 sn1054/verify_web.py` 使用 Playwright 和 Chrome 检查实际渲染、回看一致性、图层、时间轴、模型参数与 12 种屏幕尺寸。

## 第六至第十作

每个目录包含可离线运行的 `index.html`、实时渲染的 `cover.webp`、数值检查 `verify.mjs` 和浏览器检查 `verify_web.py`。例如在仓库根目录运行 `node wormhole/verify.mjs` 与 `python3 wormhole/verify_web.py`，后者使用 Playwright 和 Chrome。每一作均可用同一条两分钟进度条向前或向后拖动。各页的原理部分列出公式、物理假设及来源。

### 第六作 · 双中子星并合

[双星旋近](gw170817/index.html#tidal)与[千新星光度](gw170817/index.html#optical)共用一条时间轴。以 [GW170817](https://arxiv.org/abs/1710.05832) 为例，采用最低阶后牛顿近似，计入宿主星系红移，在两球相接时截断。潮汐形变、喷流和抛射物形态为示意。双组分扩散模型的参数独立选定，未对 [Waxman 等（2018）表 B2](https://academic.oup.com/view-large/121775535) 给出的 19 组光度估计拟合。观测记录页列出误差与偏差。

### 第七作 · 宇宙大尺度结构的形成

[当今的宇宙网](cosmic-web/index.html#today)采用周期边界，边长 100 h⁻¹ Mpc。由 64³ 个粒子和同等分辨率的引力网格计算演化。比较粒子网格法与泽尔多维奇近似时保持初始相位、观测方向和时间不变。可切片或点按测量密度。参数参考 [Planck 2018 VI](https://arxiv.org/abs/1807.06209)。网格间距约 1.56 h⁻¹ Mpc，无法分辨星系内部结构。

### 第八作 · 虫洞时空中的光线传播

[临界像](wormhole/index.html#critical)与[喉部](wormhole/index.html#throat)采用假设的静态球对称时空。以 [Ellis 度规](https://arxiv.org/abs/1204.3710) 为基准，改变圆柱段长度，用 Carlson 对称椭圆积分计算光线方位角，另用径向运动方程复算选定轨迹。镜头位置对应一系列静止观测者。A 侧银河使用 [NASA Deep Star Maps 2020](https://svs.gsfc.nasa.gov/4851/) 的银河底图，由 Ernie Wright、NASA Goddard Scientific Visualization Studio 制作。Gaia DR2 数据来自 ESA/Gaia/DPAC。B 侧星云及两侧星点由程序生成。

### 第九作 · 基本粒子与相互作用

[氢原子定态](particle-zoo/index.html#atom)以径向分布逆采样和实球谐函数加权绘制，颜色表示波函数符号。各定态间的切换用于比较形状。粒子表和强子电荷参照[粒子数据组资料](https://pdg.lbl.gov/2024/download/db2024.pdf)。[重夸克对静态势](particle-zoo/index.html#potential)采用 Cornell 势示例。[自由中子衰变](particle-zoo/index.html#beta)按三体运动学计算能量分配，谱形使用允许跃迁相空间近似，忽略库仑与辐射等修正。

### 第十作 · 土星环的轨道共振

[土卫一与 B 环](saturn-rings/index.html#mimas)的共振位置根据土星的 J₂、J₄、J₆ 和卫星平均角速度求解。以[卡西尼号研究](https://arxiv.org/abs/0912.3489)与 [PDS 环表](https://pds-rings.seti.org/saturn/saturn_rings_table.html)为依据。[基勒环缝](saturn-rings/index.html#keeler)采用共转系平面 Hill 方程，可切换卫星引力并比较初始缝宽。未求解垂直波动，环面细纹和大气纹理为示意。

## 第十一作 · 宇宙的长期演化

[单文件演示](cosmic-future/index.html)以两分钟连续展示从现在至 10¹⁰¹ 年后的若干演化时标。进度条采用非匀速时间映射，展开白矮星冷却初期和黑洞蒸发后期。点击曲线可查看公式、假设与来源。“时标对照”按年数的常用对数比较时间，点击任一行可定位。支持离线运行与 `#now`、`#cmb`、`#dwarf`、`#cooling`、`#escape`、`#proton`、`#blackhole`、`#half`、`#comparison` 链接。

- 宇宙微波背景采用 [Planck 2018 VI](https://arxiv.org/abs/1807.06209) 的平直 ΛCDM 参数和 [Fixsen（2009）](https://arxiv.org/abs/0911.1955) 的背景温度。以今天为时间零点，比较背景温度与三种黑洞的初始霍金温度。
- 低质量恒星的核燃烧时标来自 [Laughlin 等（1997）](https://doi.org/10.1086/304125)。白矮星为独立算例，假定经过 2 × 10¹³ 年时冷却年龄为 10⁸ 年、有效温度为 12,000 K，按 [Mestel（1952）](https://doi.org/10.1093/mnras/112.6.583) 定律外推。低温采用伪彩色。星系逃逸时标按 [Adams 与 Laughlin（1997）](https://arxiv.org/pdf/astro-ph/9701131#page=12) 的式 3.1–3.2 估算。受束缚比例采用指数衰减示例。恒星表面、星系形态和散射轨迹均为示意。
- 质子可设为稳定或给定假设平均寿命。实验对特定衰变通道给出部分寿命下限，见 [Super-Kamiokande 合作组（2020）](https://arxiv.org/abs/2010.16098)。
- [霍金温度](https://doi.org/10.1007/BF02345020)与[视界面积黑体近似](https://arxiv.org/pdf/2008.09683#page=23)用于孤立、无自旋黑洞算例。计时从背景温度等于初始霍金温度开始，忽略吸积、灰体因子与末期量子引力效应。图中亮带采用人工背光。数值积分 Schwarzschild 零测地线求散射角，在 GPU 上按冲量参数查表，阴影半径随剩余质量变化。
- `node cosmic-future/verify.mjs` 核对 Friedmann 方程、冷却律、衰减、黑洞质量变化、光线偏折、时间轴单调性和反解。`python3 cosmic-future/verify_web.py` 通过 Playwright 和 Chrome 检查渲染、拖动回看、情景切换及 12 种屏幕布局。

## 第十二至第二十作

每作的 `index.html` 可以单独离线运行。默认播放两分钟，拖动时间轴可定位或回看。首页的 `cover.webp` 是从实时画面导出的静帧。各页的原理说明列出数据出处、模型假设和适用范围。切换脉冲星、中微子、微波背景的专题计算时，程序暂停主画面，单独加载实验。返回演示后释放实验资源。

| 作品与入口 | 可比较的量 | 解释范围 |
|---|---|---|
| [黑洞吸积盘成像](gargantua/index.html#lens) | 盘面倾角、光线偏折、多普勒频移与高阶像 | 施瓦西黑洞与不透明薄盘。沿零测地线追踪，忽略光行时差。见 [Gralla 等](https://arxiv.org/abs/1906.00873)。 |
| [脉冲星的辐射与自转](pulsar/index.html#beam) | 两个磁极的脉冲轮廓、自转减慢与消色散 | 周期取近似参考值。辐射束几何为演示设定，声音由脉冲轮廓合成。参见 [ATNF 脉冲星表](https://arxiv.org/abs/astro-ph/0412641)。 |
| [宇宙膨胀与红移](expansion/index.html#light) | 静态、匀速膨胀与平直 ΛCDM 三种模型中的光程和波长 | 主模型在演示时段内忽略辐射、本动与引力红移。参见 [Planck 2018 VI](https://arxiv.org/abs/1807.06209)。 |
| [旅行者探测器的引力助推](voyager/index.html#jupiter) | 两艘探测器的六次飞掠与日心速度变化 | [JPL Horizons](https://ssd.jpl.nasa.gov/horizons/manual.html) 早期轨迹为近似解，飞掠表另列 [NASA 任务记录](https://nssdc.gsfc.nasa.gov/planetary/voyager-periapse.html)。独立双曲线实验用于解释能量交换。 |
| [球对称引力坍缩](collapse/index.html#horizon) | 物质表面固有时、事件视界与远方接收时刻 | 采用 [Oppenheimer–Snyder 均匀无压球](https://doi.org/10.1103/PhysRev.56.455)和径向光信号。剖面展示几何关系。 |
| [三体问题的周期解与混沌](trisolaris/index.html#orbit) | 八组平面周期解、初始条件微扰与试验行星辐照 | [八字形轨道](https://arxiv.org/abs/math/0011268)等算例独立积分，微扰实验测量有限时间内的位置差。 |
| [地月系统的潮汐演化](tides/index.html#wumishan) | 月地距离、地球日长与全食几何 | 以地质记录约束距离，按近似角动量守恒计算日长。未来的全食条件取决于耗散模型。见 [Lantink 等](https://doi.org/10.1073/pnas.2117146119)。 |
| [中微子振荡与探测](neutrino/index.html#det) | 太阳与地球中的味转化、模拟光环、超新星候选事件 | 使用 [NuFIT 6.0](https://arxiv.org/abs/2410.05380)。[SN 1987A 表 3](https://arxiv.org/abs/astro-ph/0107260)全样本含 29 条记录，专题计数给 Kamiokande-II 加上 7.5 MeV 阈值后合计 24 条。 |
| [宇宙微波背景](cmb/index.html#sky) | 声视界、[FIRAS 光谱](https://lambda.gsfc.nasa.gov/product/cobe/firas_monopole_get.html)、[Planck 温度图](https://irsa.ipac.caltech.edu/data/Planck/release_3/all-sky-maps/)与角功率谱 | 温度图保留 ℓ = 2–600。主画面的角功率谱取自独立的 TT 分箱表。专题计算可在浏览器内重新求解玻尔兹曼方程。 |

在仓库根目录运行 `node cmb/verify.mjs` 可核对参考值、黑体拟合、声视界与球谐合成。运行 `python3 cmb/verify_web.py` 可用 Playwright 和 Chrome 检查布局、画面、时间轴与专题入口。替换目录名即可核验其他作品。

## 第二十一作 · 恒星与行星系统的形成

直接打开 [starbirth/index.html](starbirth/index.html) 即可离线运行。首页封面是网页实时渲染的静帧，作品运行时不读取该图片。默认全片时长 3 分钟。整条进度轴支持连续播放、双向拖动和全片循环。左上角显示对应模型的物理时间和长度标尺。五个转场会同时渲染相邻场景，镜头与叠化权重由播放位置决定。关键位置可通过 `#cloud`、`#collapse`、`#protostar`、`#disk`、`#solids`、`#solar` 定位。

云核坍缩和原恒星吸积共用球对称等温解。圆化半径由角动量守恒估计，转动不反馈到球壳。原行星盘、星子聚合和现代太阳系采用各自的初始条件。金牛座 HL 的三条暗环位置是输入，毫米波亮度比用于比较。各模型的物理假设和资料链接见页面“原理与来源”。

- `node starbirth/verify.mjs` 从页面读取物理内核，核对解析解、分辨率、守恒量和 JPL Horizons 参照位置。
- `python3 starbirth/verify_web.py` 用 Python Playwright 与本机 Chrome 验证渲染和交互。设置 `STARBIRTH_SHOTS` 可指定截图目录。

## 第二十二作 · 引力透镜

[单文件演示](lensing/index.html)在两分钟内连续改变光源位置、速度弥散和外剪切。前六段用播放时间排列实验条件，最后一段用观测者测得的天数表示同一次脉冲的到达时延。可从 [双像](lensing/index.html#double)、[爱因斯坦环](lensing/index.html#ring)、[环内质量](lensing/index.html#mass)、[焦散](lensing/index.html#caustic)、[四重像](lensing/index.html#quad)和[时延](lensing/index.html#delay)定位。主画面和小图均可拖动。点按光弧时，程序先反推发光点的位置，再求出该点的不同像。

- 主算例固定透镜红移 0.45 与光源红移 1.8，取平直 ΛCDM 模型，H₀ = 67.4 km/s/Mpc、Ωₘ = 0.315，忽略辐射。距离由径向共动距离积分换算。参数参照 [Planck 2018 VI](https://arxiv.org/abs/1807.06209)，质量换算采用 [IAU 2015 B3](https://arxiv.org/abs/1510.07674) 的标称太阳质量参数。
- 透镜采用奇异等温球和沿坐标轴的均匀外剪切。角位置满足 β = θ − b θ / |θ| − γ(θₓ, −θᵧ)。在剪切为零时，爱因斯坦角半径 b = 4π(σ/c)² Dₗₛ / Dₛ。剪切非零时，b 仍指球对称部分的角尺度。按 [Finch 等（2002）](https://arxiv.org/abs/astro-ph/0205489)求临界线与焦散，用[费马势差](https://arxiv.org/abs/astro-ph/9606001)换算相对到达时间。像数与时延取光源中心的点源解。扩展星系的亮弧可以彼此相连。
- 画面按像素反向追踪，星系源面与深场纹理由程序合成，已嵌入网页。金色前景星系的发光轮廓与质量模型分开设置。只对选定的背景星系施加偏折，其他天体为示意。色调映射和闪光标记不用于测光。封面取自演示本身。
- [观测估算](lensing/index.html#weigh)使用 [Belokurov 等（2007）](https://arxiv.org/abs/0706.2326)报告的另一套数据。马蹄形亮环的直径约为 10″，前景和背景红移分别为 0.444 和 2.379。圆对称近似给出约 29.5 kpc 的投影半径和约 5.4 × 10¹² 个太阳质量的环内投影质量。这里没有拟合[哈勃图像](https://esahubble.org/images/potw1151a/)。
- `node lensing/verify.mjs` 核对距离、质量、像位置、临界线、焦散和时延。`python3 lensing/verify_web.py` 使用 Playwright 与 Chrome 核对布局、渲染、交互与时间轴。

## 第二十三作 · Gaia 矮星系

[单文件演示](gaia/index.html)的前段模拟 Gaia–Sausage–Enceladus（GSE）矮星系的潮汐瓦解，后段展示独立的 [Gaia DR3 恒星样本](gaia/index.html#gaia)。[Helmi 等（2018）](https://arxiv.org/abs/1806.06038)结合运动、化学成分与年龄推断这次并合约发生在一百亿年前。[Belokurov 等（2018）](https://arxiv.org/abs/1802.03414)分析了恒星晕中显著的径向运动偏好。演示时间轴不把模型时间换算为精确的宇宙年代。

[轨道计算](gaia/MODEL.md)采用固定的球对称银河势和移动的 Plummer 势。矮星系中心受到动力摩擦，按瞬时潮汐半径估算质量损失。每颗模拟星独立积分 21.6 亿年，步长 50 万年。页面根据设备绘制 6,000、9,000 或 18,000 颗示踪粒子。盘面为程序生成的光度示意，未计算银盘响应。轨道参数用于演示，未对 Gaia 星表做拟合。

[观测数据](gaia/DATA.md)来自 ESA/Gaia/DPAC、[Andrae 等的金属丰度目录](https://doi.org/10.3847/1538-4365/acd53e)和 [Belokurov 汇编的教学数据集](https://doi.org/10.5281/zenodo.23627795)。按距离和测量质量筛选后抽取 20,000 颗贫金属星。图中按绕行速度分组，比较径向速度的离散程度。分组不能确定单颗恒星的起源。模拟粒子与观测记录没有逐一对应关系。

在仓库根目录运行 `node gaia/verify.mjs` 检查轨道、步长收敛和内嵌星表，运行 `python3 gaia/verify_web.py` 检查 Chrome 下的桌面与触屏交互。独立复算需 NumPy、PyArrow 和 Astropy，方法见 [DATA.md](gaia/DATA.md)。

## 第二十四作 · 太阳风暴与极光

[单文件演示](aurora/index.html)用一条两分钟的进度条串联[太阳爆发](aurora/index.html#eruption)、[日地传播](aurora/index.html#transit)、[磁层受压](aurora/index.html#pressure)、[磁重联](aurora/index.html#reconnection)、[地磁暴记录](aurora/index.html#storm)、[极光带](aurora/index.html#oval)和[地面极光](aurora/index.html#aurora)。各段采用不同的时间和空间比例。观测记录与前段参数实验相互独立。

### 抛射物的传播与磁层顶位置

从 20 个太阳半径到 1 au，采用[恒定背景太阳风的阻力模型](https://doi.org/10.3389/fspas.2021.639986)。设背景速度为 w，初始速度差 Δv = v₀ − w，固定 γ = 1.5 × 10⁻⁸ km⁻¹。速度为 v(t) = w + Δv / (1 + γ |Δv| t)，日心距离为 r(t) = r₀ + wt + sgn(Δv) ln(1 + γ |Δv| t) / γ。用二分法求抵达 1 au 的时刻。默认 v₀ = 1,500 km/s、w = 400 km/s，计算段用时约 38.8 小时，末速度约 733 km/s。前沿中央的位置由模型给出。侧向形状、亮度和太阳附近的加速阶段为示意，未拟合具体抛射事件。

磁层顶采用 [Shue 等（1998）](https://doi.org/10.1029/98JA01103)的经验模型。P 为太阳风动压（nPa），Bz 为行星际磁场在地心太阳磁层坐标系中的南北分量（nT）。向阳侧距离 r₀ = [10.22 + 1.29 tanh(0.184(Bz + 8.14))] P^(−1/6.6)，单位为地球半径。形状参数 α = (0.58 − 0.007 Bz)(1 + 0.024 ln P)，边界为 r(θ) = r₀ [2 / (1 + cos θ)]^α。默认实验从 P = 2、Bz = +3 变为 P = 15、Bz = −14，向阳侧边界从 10.32 变到 6.10 个地球半径。内部磁力线在偶极场基础上向夜侧延伸，用来说明磁尾结构和电子沉降方向。场线、磁重联与极光亮度没有通过三维磁流体方程求解。

### 观测记录与光谱

采用 NASA SPDF 的 [OMNI 分钟数据](https://doi.org/10.48322/45bb-8792)，时间范围为 2024 年 5 月 10 日 12:00 至 11 日 12:00 UTC。太阳风和磁场来自 Wind，时间已平移至地球弓激波的向阳端。[SYM-H](https://doi.org/10.14989/267216) 和 [AE](https://doi.org/10.17593/15031-54800) 由京都大学地磁世界数据中心提供，分别为暂定值和速报值。图中保留缺测区间。该段用于非商业科普，版本、出处和重建步骤见 [DATA.md](aurora/DATA.md)。

极光视图展示原子氧 557.7 与 630.0 nm 发射线，以及氮分子离子 427.8 nm 发射带。可切换发光成分，比较太空和地面视角。地面视图沿视线积分多层极光帘，颜色、强度、形态与地形为程序生成的示意，未根据指数反演某一地点或时刻的极光。参见 [NASA 极光资料](https://science.nasa.gov/sun/auroras/)和[多波段极光成像研究](https://doi.org/10.1029/2018JA025229)。地球纹理来自 NASA Earth Observatory 的 [Blue Marble](https://science.nasa.gov/earth/earth-observatory/blue-marble-next-generation/base-map/) 与 [Black Marble 2016](https://science.nasa.gov/earth/earth-observatory/earth-at-night/maps/)。

### 复核

运行 `node aurora/verify.mjs` 校验传播解、边界及内嵌观测表。运行 `python3 aurora/verify_web.py` 使用 Playwright 和 Chrome 检查屏幕布局、渲染、参数实验、观测曲线与光谱开关。无 WebGL 2 时使用内嵌的示意帧，参数改变数值和曲线，环视与分色功能仅在实时渲染时可用。
