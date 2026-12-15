# 2024 年 5 月 10 至 11 日的太阳风与地磁扰动

演示采用 NASA Space Physics Data Facility 的 [OMNI 1-min Data Set](https://doi.org/10.48322/45bb-8792)（OMNI_HRO_1MIN，版本 1）。摘取 2024 年 5 月 10 日 12:00 至 11 日 12:00 UTC 的记录，含首尾共 1,441 个时间点。每个时标代表一分钟平均区间的起点。

这个时段的太阳风和行星际磁场记录来自 Wind 飞船，原始文件中有效记录的 IMF 和 PLS 卫星代码均为 51。[OMNI 的处理方法](https://omniweb.gsfc.nasa.gov/html/HROdocum.html)将太阳风与磁场的观测时间换算到地球弓激波的向阳端，传播时延有估计误差。无需再加一段从飞船到地球的传播时间。地磁指数来自地面磁力仪台站。

## 字段与时间

| 列 | CDF 变量 | 含义 | 有效行数 |
|---|---|---|---:|
| t | Epoch | 自 5 月 10 日 12:00 UTC 起经过的分钟 | 1,441 |
| v | flow_speed | 太阳风整体流速，km/s | 1,020 |
| bz | BZ_GSM | 行星际磁场在地心太阳磁层坐标系中的南北分量，nT。负值表示向南 | 1,311 |
| p | Pressure | 太阳风动压，nPa。由质子数密度与流速计算 | 1,020 |
| sym | SYM_H | 中纬度水平磁场的对称扰动，nT。此时段为暂定值 | 1,441 |
| ae | AE_INDEX | 极光电集流指数，nT。此版 OMNI 收录的是速报值 | 1,441 |

按 CDF 各变量的 FILLVAL 标记缺测，CSV 中留空。流速与动压各缺 421 分钟，最长连续缺 37 分钟。Bz 缺 130 分钟，最长连续缺 33 分钟。未用零值代替，未对观测表插值。动压采用 OMNI 自带的计算结果，近似为 2 × 10⁻⁶ n v²，其中 n 为质子数密度（cm⁻³），v 为流速（km/s），结果单位为 nPa。

## 观测与解读

- 5 月 10 日约 17:05 UTC，第一道行星际激波抵达近地空间。17:02 和 17:05 两分钟的流速分别为 447.4 和 713.7 km/s，动压分别为 5.96 和 49.46 nPa。中间两分钟两项数据均缺测。17:06 起可以看到 SYM-H 快速上升，17:15 达到 +88 nT。
- 17:54 时 SYM-H 在突增后首次转负。以此为磁暴主相开始的参考时刻。5 月 11 日 02:14，SYM-H 在本段数据中达到最低值 −518 nT。SYM-H 受环电流和其他电流系统共同影响，与按小时编制的 Dst 有区别。
- 5 月 10 日 19:48 的 AE 为 4,098 nT，在此版 OMNI 这一时间段内最高。这个数值等于同一分钟的 AU 减 AL，即 301 − (−3,797) nT。京都大学 WDC 还提供[这一事件的暂定 AE 指数](https://wdc.kugi.kyoto-u.ac.jp/aeasy/index.html)，不同版本的峰值可以不同。AE 描述极光区电流引起的磁扰动，不能直接换算成某地的极光亮度或颜色。
- 5 月 11 日 00:36 记录到本段最强的南向磁场，Bz 为 −47.85 nT。该分钟的流速与动压缺测。太阳风与地磁指数可以帮助理解磁暴，无法单独重建极光的形态、位置和发射光谱。

事件时刻参见 [Maletckii 与 Astafyeva（2024）](https://doi.org/10.1029/2024JA032664)及 [Zhang 等（2026）](https://doi.org/10.1029/2026SW005367)。上列数值均从本次下载的分钟数据直接计算。

## 复现与核验

安装 Python、NumPy 和 cdflib，以 `python3 make_storm.py` 生成 `storm.csv`。脚本读取 [2024 年 5 月的 NASA 原始文件](https://spdf.gsfc.nasa.gov/pub/data/omni/omni_cdaweb/hro_1min/2024/omni_hro_1min_20240501_v01.cdf)，核验 SHA-256、逐分钟时标、有效范围、缺测数、动压公式与 AE 恒等式。如文件修订，先核对版本变化再更新。复现环境为 Python 3.12、NumPy 2.5.5、cdflib 1.3.16。

- CDF SHA-256 `43742c60c61168ed03ea9aa6241693336672e5ba93283371cd458b914c15bb02`
- CSV SHA-256 `dbcc726e769c8fe26cc94a03e1c79448000e525798f1531044912102363f2ab4`

## 署名及使用范围

感谢 Wind 仪器组、地磁观测台站、NASA GSFC 的 J. H. King 和 N. E. Papitashvili 以及 NASA SPDF / NSSDC。地磁指数由京都大学地磁世界数据中心（WDC for Geomagnetism, Kyoto）提供。本例供非商业科普和科学研究使用。京都大学 WDC [数据使用说明](https://wdc.kugi.kyoto-u.ac.jp/wdc/Sec3.html)要求标注来源与指数 DOI，并明确地磁指数不得用于商业用途。

- Papitashvili, N. E., & King, J. H. (2020). [OMNI 1-min Data Set](https://doi.org/10.48322/45bb-8792). NASA Space Physics Data Facility. 访问日期为 2026 年 12 月 14 日。
- World Data Center for Geomagnetism, Kyoto, S. Imajo, A. Matsuoka, H. Toh, & T. Iyemori (2022). [Mid-latitude Geomagnetic Indices ASY and SYM](https://doi.org/10.14989/267216).
- World Data Center for Geomagnetism, Kyoto, M. Nose, T. Iyemori, M. Sugiura, T. Kamei, A. Matsuoka, S. Imajo, & T. Kotani (2015). [Geomagnetic AE index](https://doi.org/10.17593/15031-54800).
