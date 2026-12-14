# 代码用途与运行

| 文件 | 功能 |
|---|---|
| run_all.py | 一次执行离线分析与主要图表绘制 |
| 01_prepare_catalog.py | 原仓库保留并更新的入口：原始事件表转标准事件表与年数量 |
| analysis.py | 风报告筛选、时区转换、五分钟箱、中心小时匹配、误差与同样本敏感性检查 |
| plot_core.py | 历史四联图、同事件站点对比、误差热图和跨事件模型图 |
| plot_all.py | 调用核心绘图，并输出地理分布、规模、事件时序与窗口/匹配检查图 |
| plot_census_map.py | 用人口普查局真实州界及 EPSG:5070 投影绘制主地图 |
| extract_era5_point.py | 可选：从新的 ERA5 NetCDF 提取最近网格 10 m 风速 |
| trends.py | 复算 3,000 次区块自助法与五项 10,000 次置换检验 |
| storm_targets.py | 按案例检验均值、峰值和到达时间 |
| diagnostics.py | 档案关键词、附近报告、误差集中度 |
| verify_leads.py | 42 组原始预报与持续性基准 |
| paper_figures.py | 论文图 1–7 |
| plot_leads.py | 三站 6/12 h 预报图 |
| get_native.py、extract_native.py | 可选在线下载和原始 GRIB 提取，详见 docs/DATA_SOURCES.md |

在项目主目录运行：

```bash
python -m pip install -r requirements.txt
python scripts/run_all.py
```

没有任何联网下载。输出写入 data/processed、results/tables 和 results/figures；保留图面板不会被删除。入口也重建 events.csv；如仅更新该表可运行 `python scripts/01_prepare_catalog.py`。

新增 NetCDF 的可选例子：

```bash
python scripts/extract_era5_point.py downloaded.nc 39.8447 -89.6839 SPI_ERA5.csv
```

这里 downloaded.nc 是你实际下载文件的路径。提取函数要求文件含 latitude、longitude、u10、v10；最终使用的资料格式相同。新增事件还需要提供站点观测、HRRR CSV，并在 analysis.py 的窗口及输入映射中新增配置。

原开发过程使用过的脚本放在 docs/provenance/original_analysis_scripts，仅用于追溯；它们保留当时的输入目录约定。重现当前结果使用本目录脚本。
