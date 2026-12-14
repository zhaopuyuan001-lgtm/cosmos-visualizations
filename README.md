# 宇宙可视化系列 · A Computed Universe

二十一部交互式天体物理可视化，从大爆炸到黑洞蒸发，从夸克到宇宙之网。

**没有一帧是预先做好的动画** —— 每一页都在浏览器里实时求解真实的物理方程（测地线 / N 体 / ODE / 波函数），
配有独立 Node 数值内核对拍与无头浏览器验证闸门；能算的一定真算，不能算的在各页「声明」里逐条列明。

在线访问：https://zhaopuyuan001-lgtm.github.io/cosmos-visualizations/

| # | 作品 | 目录 |
|---|------|------|
| 1 | 黑洞三部曲（施瓦西轨道 / TDE / GW150914） | `blackhole/` |
| 2 | [大爆炸创生 · 宇宙最初五亿年](bigbang/index.html)（热史积分 / 原初核合成示意 / RECFAST / Planck 全天图 / 密度场） | `bigbang/` |
| 3 | 银河×仙女并合 Milkomeda | `milkomeda/` |
| 4 | 0.9c 星际漫游 | `starflight/` |
| 5 | 超新星 SN 1054 → 蟹状星云 | `sn1054/` |
| 6 | 中子星并合 GW170817 | `gw170817/` |
| 7 | 宇宙之网 ΛCDM | `cosmic-web/` |
| 8 | 穿越虫洞 Morris–Thorne | `wormhole/` |
| 9 | 万物之砖 · 粒子动物园 | `particle-zoo/` |
| 10 | 土星环交响曲 | `saturn-rings/` |
| 11 | 宇宙未来年表 | `cosmic-future/` |
| 12 | Gargantua 吸积盘 | `gargantua/` |
| 13 | 脉冲星灯塔 | `pulsar/` |
| 14 | 膨胀的宇宙（科普向） | `expansion/` |
| 15 | 旅行者弹弓 · 大巡游 | `voyager/` |
| 16 | 奥本海默坍缩 · 黑洞的诞生 | `collapse/` |
| 17 | 三体舞蹈与乱纪元 · 周期解画廊+混沌 | `trisolaris/` |
| 18 | 地月潮汐离婚 · 潮汐演化+地质锚 | `tides/` |
| 19 | 幽灵粒子 · 中微子(太阳 MSW / 振荡实验室 / Super-K / SN 1987A) | `neutrino/` |
| 20 | 最古老的光 · 微波背景(雾散了 / 完美黑体 / 原初声波 / 婴儿照 / 调一个宇宙) | `cmb/` |
| 21 | [恒星的诞生 · 从分子云到太阳系](starbirth/index.html)（云核坍缩 / 原恒星吸积 / 黏性盘开隙 / 星子聚合 / JPL 轨道） | `starbirth/` |

全部单文件 WebGL2，无外部依赖；45fps 帽 + 省电档，笔记本友好。

### 第二十一作 · 本地运行与核验

直接打开 [starbirth/index.html](starbirth/index.html) 即可离线运行。首页封面是网页实时渲染的静帧，作品运行时不读取该图片。默认全片时长 3 分钟。整条进度轴支持连续播放、双向拖动和全片循环。左上角显示对应模型的物理时间和长度标尺。五个转场会同时渲染相邻场景，镜头与叠化权重由播放位置决定。关键位置可通过 `#cloud`、`#collapse`、`#protostar`、`#disk`、`#solids`、`#solar` 定位。

云核坍缩和原恒星吸积共用球对称等温解。圆化半径由角动量守恒估计，转动不反馈到球壳。原行星盘、星子聚合和现代太阳系采用各自的初始条件。金牛座 HL 的三条暗环位置是输入，毫米波亮度比用于比较。各模型的物理假设和资料链接见页面“原理与来源”。

- `node starbirth/verify.mjs` 从页面读取物理内核，核对解析解、分辨率、守恒量和 JPL Horizons 参照位置。
- `python3 starbirth/verify_web.py` 用 Python Playwright 与本机 Chrome 验证渲染和交互。设置 `STARBIRTH_SHOTS` 可指定截图目录。

## 第二作 · 大爆炸创生

直接打开 [bigbang/index.html](bigbang/index.html) 即可离线运行。默认播放两分钟，时间轴按光子温度分配镜头时长。暴胀段以相对膨胀倍数展示。后续从 100 GeV 算到宇宙年龄五亿年。页面的“物理读数”列出模型、观测数据来源和画面中的示意部分。

运行 `node bigbang/verify.mjs` 可检查物理时间单调性、原初核合成附近的温度量级、复合红移与声视界，并核验内嵌全天温差图。其球谐系数和复合内核取自第二十作，密度场使用独立的随机初始条件。

运行 `python3 bigbang/verify_web.py` 可用 Python Playwright 与本机 Chrome 检查播放、进度条、转场前后帧差、回看一致性和六种视口的布局。

Built with Claude · 2026
