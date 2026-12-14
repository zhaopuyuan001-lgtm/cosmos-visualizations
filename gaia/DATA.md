# Gaia DR3 太阳邻域贫金属星样本

本样本用于解释恒星运动的统计分布。它没有用速度、轨道偏心率或角动量筛选，也不提供 Gaia–Enceladus/Sausage 的逐星成员资格。Gaia 有视向速度和 XP 光谱的恒星仅覆盖部分亮度、颜色和天区，不能用这里的计数推算整个银晕的组成。

## 数据与复现

原始目录为 V. Belokurov (2026) [Galactic Dynamics Tutorial data](https://doi.org/10.5281/zenodo.23627795) 的 `halo_gse.parquet`（285,683 行）。文件 MD5 为 `1c0533ce89d6d95ff67406dcf2a95f31`。上游 [SQL](https://github.com/vasilybelokurov/galactic-dynamics-tutorial/blob/main/scripts/build_data.py) 将 Gaia DR3 与 Andrae、Rix 和 Chandra (2023) 的 [Gaia XP 金属丰度估计](https://doi.org/10.3847/1538-4365/acd53e) 按编号连接，选取估计 [M/H] < −1、有视向速度、视差/视差误差 > 5、RUWE < 1.4 的恒星。上游已依照 Katz et al. (2023) 式 (5) 对适用恒星的视向速度作星等修正。上游的 `feh` 实际是 `mh_xgboost`，因此导出为 `mh`，不解释为光谱逐星直接测得的 [Fe/H]。

进一步选择视差 ≥ 0.5 mas、视差/视差误差 > 10、视向速度误差 < 10 km/s，保留 56,781 颗。按十进制编号的 ASCII 字符串计算 SHA-256，按哈希值由小到大取前 20,000 颗。所有行等权。距离近似取未做零点修正的视差倒数，未传播单星误差，极端值可能受测量误差或光谱混叠影响。

执行 `python -m pip install numpy pyarrow astropy`，运行 `python make_stars.py`（原始文件不存在时自动下载），再运行 `python check_stars.py`。本次使用 Python 3.12、NumPy 2.5.5、PyArrow 26.0.1 和 Astropy 8.0.3。检查时还会逐行比较重建文件与页面的内嵌星表。全部 20,000 个编号均唯一。与 Astropy 计算的银道直角坐标和速度投影相比，舍入前六列最大绝对差分别小于 2.37×10⁻⁷ kpc 与 8.41×10⁻⁵ km/s。该核验检查坐标实现，不能排除输入数据本身的测量误差。输出 stars.csv 的 SHA-256 为 `f7fe5eddf845fd64a80aa8f4059916a63df0be6a80798435313b31cff4771c99`。

## 坐标

* source_id 为 Gaia DR3 源编号，JavaScript 必须以字符串读取，避免舍入 64 位整数。
* (X,Y,Z) 为银心直角坐标，单位 kpc。X 轴从银心指向太阳，Y 轴沿太阳附近银河系公转方向，Z 轴指向银北极。原点为银心，太阳置于 (8.277, 0, 0) kpc。这一约定使用左手系。
* (vR,vphi,vz) 为银心柱坐标下的速度，单位 km/s。vR 为沿银盘内半径向外的速度，vphi 顺行取正，vz 向北取正。与光谱测得的日心视向速度含义不同。太阳朝银心、顺行及朝银北极的速度分量采用 (9.3, 251.5, 8.59) km/s，参考 [Gaia Collaboration, Drimmel et al. 2023](https://doi.org/10.1051/0004-6361/202243797) §3.1 及式 (11)。
* mh 是 [M/H] 的估计值，以 dex 为单位。−1 约表示恒星中金属与氢的丰度比为太阳相应比例的十分之一。
* 示例统计以 CSV 显示精度计算。|vphi| < 100 km/s 时共 7,582 颗，σ(vR) 和 σ(vz) 分别为 170.26 和 79.64 km/s。150 < vphi < 270 km/s 时共 9,076 颗，分别为 58.46 和 43.48 km/s。按 vphi 选取的区间本身限制 σ(vphi)，不宜据此单独判断径向各向异性。

## 署名与许可证

V. Belokurov (2026), [Galactic Dynamics Tutorial data](https://doi.org/10.5281/zenodo.23627795), [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)。此处已做筛选、抽样、坐标转换及舍入。Gaia 原始数据来自 ESA/Gaia/DPAC，按 [CC BY-NC 3.0 IGO](https://www.cosmos.esa.int/web/gaia-users/license) 分发。Andrae et al. (2023) 的 [原始目录](https://doi.org/10.5281/zenodo.7945154) 采用 CC BY 4.0。

This work has made use of data from the European Space Agency (ESA) mission Gaia (https://www.cosmos.esa.int/gaia), processed by the Gaia Data Processing and Analysis Consortium (DPAC, https://www.cosmos.esa.int/web/gaia/dpac/consortium). Funding for the DPAC has been provided by national institutions, in particular the institutions participating in the Gaia Multilateral Agreement.
