# How well do ERA5 and HRRR-MET capture winds during U.S. derechos?

A brief surge in wind speed can be easy to miss in a storm average. This project compares ERA5 reanalysis and the HRRR-MET Toolkit with airport observations to assess how closely each product captures the mean 10 m wind speed, the highest hourly wind speed, and the timing of that peak during three U.S. derechos.

[Research paper and appendix](reports/paper/) · [Presentation](reports/presentation/) · [Literature review](literature/) · [Figures](results/figures/) · [Results tables](results/tables/)

## Explore the analysis

| Question | Data and comparison | Results |
|---|---|---|
| How did U.S. derechos vary from 1996 to 2025? | The historical analysis covers 96 events and 3,667 measured gust reports. It examines annual event counts, gusts, storm duration, and track length. | [Historical trends](results/tables/trends.csv) · [Geographic distribution](results/figures/B_geographic_distribution/) |
| How much did winds vary within one storm? | Peoria, Bloomington, and Springfield, Illinois, share a five-hour observation window from 16:00 to 20:00 UTC on June 29, 2023. | [Station comparison](results/figures/D_same_event_multiple_stations/) · [Station metrics](results/tables/same_event_station_metrics.csv) |
| How well did each product capture different storms? | Seven-hour windows cover Des Moines, Iowa (2020), Sioux Falls, South Dakota (2022), and Springfield, Illinois (2023). Peak wind here means the highest hourly sample, not a short gust. | [Mean and peak errors](results/tables/storm_targets.csv) · [Cross-event figures](results/figures/E_cross_event_model_performance/) |
| Did shorter forecast lead times improve accuracy? | A separate test compares native HRRR forecasts issued 6 and 12 hours before the same 21 observation times with a persistence forecast that holds the last observed wind speed constant. | [Forecast scores](results/tables/forecast_scores.csv) · [Lead-time comparison](results/figures/I_native_forecasts/) |

## Reproduce the analysis

Download and extract the repository or clone it with Git. Open a terminal in the project folder containing [requirements.txt](requirements.txt). With Python 3 installed, run:

```bash
python -m pip install -r requirements.txt
python scripts/run_all.py
```

The first command installs the required packages. The second runs the analysis offline using the included data. It requires no API keys or additional weather downloads. Running it again overwrites the generated tables and figures.

| Directory | Contents |
|---|---|
| [data/raw/](data/raw/) | Event records, wind reports, airport observations, and model time series |
| [data/reference/](data/reference/) | State boundaries and map coordinates |
| [data/processed/](data/processed/) | Standardized event records and hourly wind data matched in UTC |
| [scripts/](scripts/) | Python code for data preparation, station matching, statistical tests, forecast verification, and plotting |
| [results/tables/](results/tables/) | Station screening, wind errors, trend tests, and forecast scores |
| [results/figures/](results/figures/) | Figures grouped by research question, including [Figures 1–7 from the paper](results/figures/H_paper/) |
| [docs/](docs/) | [Data sources](docs/DATA_SOURCES.md), [methods](docs/METHODS.md), and [forecast initialization times](docs/forecast_request.csv) |

## Source datasets

The repository includes the station time series used in the analysis. The full ERA5 and native HRRR gridded files are available from the providers below.

| Source | Data used |
|---|---|
| [NOAA Storm Prediction Center](https://www.spc.noaa.gov/about/derechos/archive/) | U.S. derecho catalog and associated wind reports |
| [Iowa Environmental Mesonet](https://mesonet.agron.iastate.edu/request/download.phtml) | Airport wind observations |
| [Copernicus Climate Data Store](https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels) | Hourly ERA5 eastward and northward wind components at 10 m |
| [Wind Resource Database](https://wrdb.nlr.gov/data-viewer) | HRRR MET Toolkit 60-minute wind speed at 10 m |
| [NOAA HRRR archive](https://registry.opendata.aws/noaa-hrrr-pds/) | Native HRRR 10 m wind components at 6- and 12-hour lead times |
| [U.S. Census Bureau](https://www2.census.gov/geo/tiger/GENZ2024/shp/cb_2024_us_state_20m.zip) | State boundaries for the event maps |
