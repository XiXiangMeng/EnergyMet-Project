# 数据来源与文件对应

## 可以打开的网站

1. NOAA / SPC Derecho 档案： https://www.spc.noaa.gov/about/derechos/archive/
   - 原始 `Table_S1_Derechos_NEXRAD.csv` 和 `NEXRAD_Definitive_Derecho_Reports.csv` 放在 data/raw。
   - 相关论文：https://doi.org/10.1175/BAMS-D-25-0002.1 。论文覆盖更长历史，本项目实际采用 1996–2025 年表格。
2. 地面站点观测下载：https://mesonet.agron.iastate.edu/request/download.phtml
   - 选择机场观测、站点、日期、UTC、风速和阵风，CSV 输出。
   - 原始常规报告在 data/raw/observations；DSM 与 SPI 另有一分钟资料。原请求记录在 results/tables/source_checks/observation_request_log.json。
3. ERA5 每小时单层气象数据：https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels
   - 选择事件日期、每小时、10 m u-component / v-component of wind 和所需区域，下载 NetCDF。
   - 网站下载需要个人账号并接受数据条款；本仓库离线运行不需要账号或密钥。
   - 原全球文件接近 1 GB，不随仓库发布；小型站点风速序列在 data/raw/models/*model_points_UTC.csv。它们来自之前已下载文件及配对表中的实际 ERA5 数值，不是重新合成的数据。原 NetCDF 文件名、大小见 provenance/original_file_inventory.csv。
4. HRRR-MET 数据介绍：https://data.openei.org/submissions/8636
   - 地图下载：https://wrdb.nlr.gov/data-viewer
   - 在地图选点，选择 HRRR MET Toolkit 60-minute、10 m wind speed 和相应年份。邮件中的 ZIP 解压为 CSV，首行有经纬度和时区。本仓库把已用 CSV 按站点改为易读文件名，放在 data/raw/models。
5. 美国人口普查局州界：https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_state_20m.zip
   - 最新 PPT 与地理分布主图使用该官方 2024 年州界，经 EPSG:5070 投影。已提取美国本土 48 州及华盛顿特区到 data/reference/census_conus_states.geojson。
   - 早期 PublicaMundi 州界仍保留作来源记录：https://github.com/PublicaMundi/MappingAPI/blob/master/data/geojson/us-states.json 。

## 主站点与时间

| 站点 | 名称 | 事件 | 观测坐标（纬度，经度） | 用途 |
|---|---|---|---|---|
| FSD | Sioux Falls | 2022-07-05 | 43.5769, -96.7536 | 完整事件测试 |
| DSM | Des Moines | 2020-08-10 | 41.534, -93.663 | 一分钟资料补全后测试 |
| SPI | Springfield | 2023-06-29 | 39.8447, -89.6839 | 事件测试与三站点比较 |
| PIA | Peoria | 2023-06-29 | 40.6675, -89.6839 | 三站点比较 |
| BMI | Bloomington | 2023-06-29 | 40.4771, -88.9159 | 三站点比较 |
| CMI | Champaign | 2023-06-29 | 40.0324, -88.2755 | 背景比较与缺测检查 |
| AMW | Ames | 2020-08-10 | 41.9904, -93.6185 | 缺测检查、早期背景比较 |
| DEC | Decatur | 2023-06-29 | 见原报告经纬度列 | 覆盖检查 |

模型网格与站点坐标不同，具体 HRRR 坐标在各 CSV 首行；ERA5 网格坐标在 source_checks 的对应 JSON 中。点选不是精确同址观测。

## 既有下载与筛选过程

最初 AMW 和 CMI 遇到事件附近观测缺口；AMW 保留为质量检查，CMI 保留可用的背景对照。随后补充 DSM、SPI、PIA、BMI，并检查 DEC。请求 MIW、CID、IND 时曾遇到网站限流，它们不计入已完成的八站检查。BMI 一分钟请求没有获得有效记录，不把该空文件当作资料覆盖。

早期另一个靠近 AMW 的下载点没有进入最终验证，单独放在 data/raw/models/unused_downloads，不能与最终 AMW 点混用。

## 图片、引用与数据使用

封面真实风暴照片：Maddie Murphy，Sugar Grove，2020-08-10，NWS Chicago：https://www.weather.gov/lot/2020aug10 。PPT 备注保留逐页来源。JHU 标志仅用于课程汇报的学校标识。

文献综述在 literature/；PPT 最后一页有主要参考文献和数据库。原文论文 PDF 不随本仓库重新分发。数据继续适用各提供方的使用与引用要求；本项目没有替数据提供方授予新许可。

第二张风暴照片：Jaden Miller，Sioux Falls，2022-07-05，NWS Sioux Falls：https://www.weather.gov/fsd/20220705-Derecho-sesdnwia 。

## 原始 HRRR 预报（与 HRRR-MET 分开）
来源：https://registry.opendata.aws/noaa-hrrr-pds/ 。data/raw/models/native_hrrr.csv 保存 42 组风矢量、站点、原始地址、网格行列和两条风场记录的 SHA256。scripts/verify_leads.py 随 run_all.py 离线运行。各站 7 个实测小时分别与提前 6 和 12 小时的预报配对。起报时间取模式初始化时刻，不等于公开上线时刻。每个小时使用不同批次的预报，峰值时间描述固定提前量序列。持续性基准沿用起报时的站点报告。合并 RMSE 对 21 个平方误差平均后开方。
如需重新下载，在根目录安装 curl 和 GDAL 命令行工具（gdalinfo、gdallocationinfo），然后依次运行：
```
python scripts/get_native.py grib_cache
python scripts/extract_native.py grib_cache
python scripts/verify_leads.py
```

## 数据与文献入口
SPC 和 OpenEI 的网页对本次自动访问返回 403。事件与风报告原表见 data/raw/，HRRR-MET 站点文件见 data/raw/models/。在 WRDB 选择 HRRR MET Toolkit 60-minute。论文 DOI 和 Crossref 登记链接见 docs/reference_check.csv。演示文稿使用主题顺序；早期综述有自己的编号，以 DOI 对应。固定提前量实验在汇报后完成，详见论文表 A4、results/tables/forecast_scores.csv 和 I_native_forecasts。
