# EnergyMet Project：Derecho 的记录、模型再现与能源应用

本项目把美国 Derecho 的历史档案、地面风观测和 ERA5 / HRRR-MET 数据结合起来，研究三个问题：历史事件如何分布，同一场风暴在不同站点有什么差别，同一模型在不同事件中有哪些具体误差。

汇报分为两大板块：**文献研究**与**自主数据分析**。数据分析沿着“30 年历史变化 → 同一事件的站点差异 → 跨事件的模型表现”展开。

## 项目目前完成了什么

- 整理 1996–2025 年 96 场美国本土 Derecho 事件；从 16,269 条报告中筛出 3,667 条有效实测阵风报告。
- 检查 8 个站点的观测覆盖；完成 3 场事件中的 5 个局地模型对照测试。
- 比较 2023 年 6 月 29 日同一事件的 PIA、BMI、SPI 三个站点。
- 比较 FSD（2022）、DSM（2020）、SPI（2023）的七小时风暴窗口，以及完整时段和不同时间匹配方式。
- 保留最新 16 页英文 PPT 和中英文讲稿；全部独特图表按主题归档。

## 目录与阅读顺序

| 位置 | 内容 |
|---|---|
| [reports/presentation](reports/presentation/) | 唯一保留的最新 16 页 PPT、中英文讲稿 |
| [literature](literature/) | 18 篇文献综述、从综述提取的文字 |
| [results/figures](results/figures/) | 按主题分类的全部有效图表；详细结果也保留在这里 |
| [results/tables](results/tables/) | 可复核的误差、历史统计和原分析数值记录 |
| [data/raw](data/raw/) | 原始事件表、风报告、站点观测和模型站点文件 |
| [data/processed](data/processed/) | UTC 小时配对数据、筛选结果 |
| [scripts](scripts/) | 可运行 Python 分析和绘图代码 |
| [docs/METHODS.md](docs/METHODS.md) | 单位、时间匹配、窗口与指标的具体定义 |
| [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md) | 数据网站、下载入口、文件对应关系 |
| [docs/UPLOAD_GUIDE_中文.md](docs/UPLOAD_GUIDE_中文.md) | 不懂代码也可以完成的 GitHub 上传步骤 |
| [Word 论文（含附录）](reports/paper/Derecho_Report_Verified.docx) | 正文、参考文献及附录 A1–A3，合计 20 页 |

[文献和来源核验表](docs/reference_check.csv) · [三场风暴的原始预报对比](results/figures/I_native_forecasts/native_hrrr_by_lead.png) · [趋势检验](results/tables/trends.csv)

## 图表分类

| 文件夹 | 主题 |
|---|---|
| A_historical_changes | 年频率、实测阵风、路径规模和历史趋势检查 |
| B_geographic_distribution | 三个十年的起始位置和分析站点 |
| C_storm_scale | 风暴寿命与路径长度 |
| D_same_event_multiple_stations | 同一事件的站点观测差异、模型误差热图 |
| E_cross_event_model_performance | 同一模型跨事件的 RMSE / MAE、对照表 |
| F_event_case_details | FSD、DSM、SPI、CMI、AMW 的详细时序与缺测情况 |
| G_quality_and_sensitivity | 站点筛选、时间匹配、风暴窗口与完整时段的差别 |
| H_paper | 对应论文图 1–7 的高分辨率 PNG |
| I_native_forecasts | NOAA 原始预报与同一组机场观测，6 h 和 12 h |

每幅图的文件清单见 [all_figure_files.csv](results/all_figure_files.csv)。PNG 用于快速查看；SVG 用于论文中的矢量插图。名字带 `retained` 的是先前汇报中保留的独特图表面板，它们没有被删除，也不作为旧 PPT 版本存放。

## 从数据得到的具体结果

- **FSD，2022 年 7 月 5 日：**七小时风暴窗口 HRRR-MET 的 RMSE 为 1.41 m/s，ERA5 为 5.74 m/s；HRRR-MET 更接近当地的小时风速跃升。
- **DSM，2020 年 8 月 10 日：**ERA5 的 RMSE 略低（3.50 对 3.59 m/s），HRRR-MET 的 MAE 更低（2.39 对 2.85 m/s）；HRRR-MET 漏掉 16 UTC 的跃升，随后一小时达到自己的峰值。
- **SPI，2023 年 6 月 29 日：**ERA5 七小时 RMSE 为 1.12 m/s，HRRR-MET 为 5.96 m/s；HRRR-MET 在 18 UTC 的小时风速明显偏高。
- **同一场 2023 年事件的 16–20 UTC：**PIA 和 SPI 的 ERA5 RMSE 更低，BMI 的 HRRR-MET RMSE 更低。这个五小时比较与前面的七小时 SPI 比较使用不同窗口。

ERA5 用于重建历史；这里的 HRRR-MET 是历史产品比较。另用 NOAA 原始 HRRR 预报检验 6/12 小时风速误差。阵风与小时风速分开处理。

## 如何运行

只查看文件、上传仓库、阅读 PPT **不需要安装 Python**。需要在自己电脑重新生成结果时，安装 Python 后，在仓库主目录执行：

```bash
python -m pip install -r requirements.txt
python scripts/run_all.py
```

这两条命令会使用随包数据重新计算历史统计、小时匹配、误差和主要图表，不需要账号、密钥或在线抓取。大体积 ERA5 NetCDF 没有放入仓库；实际使用的站点小时数据已经随包提供。详见数据来源说明。

## PPT 地图与动画

第 6 页恢复真实风暴照片作为两大板块的过渡，第 8 页使用人口普查局真实州界。彩色圆点表示事件起点，黑色三角形表示五个验证站。

下载后在 PowerPoint 放映模式查看第 8 页：第 1 次点击出现蓝点，第 2 次点击蓝点消失、黄点出现，第 3 次点击黄点消失、绿点出现。网页静态预览不播放动画。全套仍为 16 页。完整站点筛选表另保留为 G 类图与 CSV。

## 讲稿与图表核对

PPT 备注的英文逐字稿和中文逐字稿均为可直接朗读的完整句子；操作说明、数据核对细节与引用另列在“非讲稿”中。另提供纯英文练习稿 English_Read_Aloud_Script.txt。英文约 1,414 词，按每分钟 125 词并留出停顿，接近 12 分钟。

时间和年度序列采用直线连接实际数据点，寿命与路径关系图仅保留散点；没有平滑拟合。2006 年没有事件，对应的阵风、寿命和路径统计留空。图表与数据的逐项核对见 docs/FIGURE_AND_SCRIPT_REVIEW.json。

## 论文分析与复现

[论文](reports/paper/Derecho_Report_Verified.docx)比较七小时均值、最大小时样本与峰值时刻。ERA5 在 DSM、SPI 的均值误差较小，HRRR-MET 在 DSM、FSD 的峰值误差较小。但按三场等权计算绝对误差，HRRR-MET 的均值误差更小，ERA5 的峰值误差更小。见 [逐场数据](results/tables/storm_targets.csv) 和 [等权结果](results/tables/three_case_absolute_errors.csv)。

scripts/storm_targets.py 计算两项假设的结果；scripts/paper_figures.py 生成 H_paper 中的七幅论文图。两者都由 run_all.py 调用。论文 Appendix A3 使用 [42 组原始 HRRR 站点数据](data/raw/models/native_hrrr.csv)，[配对明细](results/tables/forecast_pairs.csv) 和 [评分](results/tables/forecast_scores.csv)。6 小时和 12 小时的合并 RMSE 为 3.62 和 4.49 m/s。

## 风灾记录与误差集中度
[scripts/diagnostics.py](scripts/diagnostics.py) 复核月份、路径和涉及电力的报告条数，按球面距离筛选三个机场周围 25 km 及七小时窗口内的 43 条风灾记录，并计算误差集中度。参见 [历史统计](results/tables/archive_diagnostics.csv)、[附近风灾报告](results/tables/nearby_reports.csv) 与 [误差集中度](results/tables/error_concentration.csv)。报告出现关键词的次数按行计数，不等于独立停电次数。附录中 AMW 的整点比较来自 results/tables/source_checks/AMW_summary.json。

## 数据与文献入口
SPC 和 OpenEI 的网页对本次自动访问返回 403。事件与风报告原表见 data/raw/，HRRR-MET 站点文件见 data/raw/models/。在 WRDB 选择 HRRR MET Toolkit 60-minute。论文 DOI 和 Crossref 登记链接见 docs/reference_check.csv。演示文稿使用主题顺序；早期综述有自己的编号，以 DOI 对应。固定提前量实验在汇报后完成，详见论文表 A4、results/tables/forecast_scores.csv 和 I_native_forecasts。
