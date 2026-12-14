from pathlib import Path
import pandas as pd,numpy as np,xarray as xr,json
P=Path(__file__).parent
meta=(P/'SPI_HRRR.csv').read_text().splitlines()[0].split(',');meta=dict(zip(meta[::2],meta[1::2]));hr=pd.read_csv(P/'SPI_HRRR.csv',skiprows=1);hr.index=pd.to_datetime(hr[['Year','Month','Day','Hour','Minute']].rename(columns=str.lower))-pd.Timedelta(hours=float(meta['Data Timezone']))
ds=xr.open_dataset(P.parent/'upload/f0740f2841367a070fa3775796fbf265.nc');print(ds);point=ds.sel(latitude=39.8447,longitude=-89.6839,method='nearest');era=np.hypot(point.u10,point.v10).to_series().rename('ERA5')
o=pd.read_csv(P/'SPI.csv',na_values='M');o['UTC']=pd.to_datetime(o.valid);obs=o.groupby('UTC')[['sknt','gust']].mean()*.514444444444;bins=obs.sknt.resample('5min').mean();h=pd.DataFrame({'ERA5':era,'HRRR':hr['wind speed at 10m (m/s)']}).loc['2023-06-27':'2023-06-30 23:00'];h['OBS_exact']=obs.sknt.reindex(h.index);h['valid_bins']=[bins.loc[(bins.index>=t-pd.Timedelta(minutes=30))&(bins.index<t+pd.Timedelta(minutes=30))].count() for t in h.index];h['OBS_mean60']=[bins.loc[(bins.index>=t-pd.Timedelta(minutes=30))&(bins.index<t+pd.Timedelta(minutes=30))].mean() if h.loc[t,'valid_bins']>=6 else np.nan for t in h.index];h.to_csv(P/'SPI_complete_hourly.csv',index_label='UTC')
# Window fixed from the 17:17 UTC NWS storm report, not model performance.
windows={'four_days':h,'storm_14to20UTC':h.loc['2023-06-29 14:00':'2023-06-29 20:00']};out={'metadata':meta,'era_grid':[float(point.latitude),float(point.longitude)],'window':['2023-06-29 14:00','2023-06-29 20:00'],'metrics':{},'sensitivity':{}}
for name,a in windows.items():
 v=a.dropna(subset=['ERA5','HRRR','OBS_mean60']);out['metrics'][name]={'n':len(v)}
 for c in ['ERA5','HRRR']:
  e=v[c]-v.OBS_mean60;out['metrics'][name][c]={'bias':e.mean(),'mae':e.abs().mean(),'rmse':np.sqrt((e**2).mean())}
 v=a.dropna(subset=['ERA5','HRRR','OBS_exact','OBS_mean60']);out['sensitivity'][name]={'n':len(v)}
 for rule in ['OBS_exact','OBS_mean60']:out['sensitivity'][name][rule]={c:float(np.sqrt(((v[c]-v[rule])**2).mean())) for c in ['ERA5','HRRR']}
a=obs.loc['2023-06-29 11:00':'2023-06-29 23:00'];b=h.loc['2023-06-29 11:00':'2023-06-29 23:00'];out['chart']={'ox':((a.index-pd.Timestamp('2023-06-29')).total_seconds()/3600).tolist(),'obs':a.sknt.tolist(),'gust':a.gust.tolist(),'x':b.index.hour.tolist(),'ERA5':b.ERA5.tolist(),'HRRR':b.HRRR.tolist(),'mean':b.OBS_mean60.tolist()};(P/'SPI_results.json').write_text(json.dumps(out,default=float).replace('NaN','null'));print(json.dumps(out['metrics'],indent=2));print(h.loc['2023-06-29 14:00':'2023-06-29 20:00'].to_string());print(out['sensitivity'])
# Independent minute-archive check; do not replace the report-based primary series.
minute=pd.read_csv(P/'SPI_1min.csv',na_values='M');minute.index=pd.to_datetime(minute['valid(UTC)']);w=minute.loc[(minute.index>=pd.Timestamp('2023-06-29 17:30'))&(minute.index<pd.Timestamp('2023-06-29 18:30'))].sknt
out['one_minute_check_18UTC']={'valid_minutes':int(w.count()),'target_minutes':60,'mean_mps':float(w.mean()*.514444444444),'role':'independent check; primary observation source unchanged'}
(P/'SPI_results.json').write_text(json.dumps(out,default=float).replace('NaN','null'))
print(out['one_minute_check_18UTC'])
