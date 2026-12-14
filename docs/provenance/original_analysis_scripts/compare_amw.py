from pathlib import Path
import zipfile,io,json,shutil
import pandas as pd
import numpy as np
import xarray as xr
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
ROOT=Path(__file__).resolve().parent
DATA=ROOT/'data' if (ROOT/'data').exists() else ROOT.parent/'data'
# The supplied file labels its timestamps as fixed UTC-6, not daylight saving time.
with zipfile.ZipFile(DATA/'hrrr_amw.zip') as z:
 name=next(n for n in z.namelist() if n.endswith('.csv'))
 raw=z.read(name)
 h=pd.read_csv(io.BytesIO(raw),skiprows=1)
 (ROOT/'hrrr_amw_2020.csv').write_bytes(raw)
h.index=pd.to_datetime(h[['Year','Month','Day','Hour','Minute']].rename(columns=str.lower))+pd.Timedelta(hours=6)
h=h.rename(columns={'wind speed at 10m (m/s)':'HRRR_MET'})[['HRRR_MET']]
if (DATA/'era5_download.nc').exists():
 d=xr.open_dataset(DATA/'era5_download.nc',engine='h5netcdf')
 p=d.sel(latitude=41.99044,longitude=360-93.61852,method='nearest')[['u10','v10']].load()
 p.to_netcdf(ROOT/'era5_amw_nearest.nc',engine='h5netcdf')
else:
 p=xr.load_dataset(ROOT/'era5_amw_nearest.nc',engine='h5netcdf')
e=np.hypot(p.u10,p.v10).to_series().rename('ERA5'); e.index.name='time_utc'
o=pd.read_csv(DATA/'amw_observations.csv',na_values='M');o['time_utc']=pd.to_datetime(o.valid)
o['OBS']=o.sknt*0.5144444444444445;o['GUST']=o.gust*0.5144444444444445
# Identical time stamps only; no interpolation across outages. Gusts excluded from error metrics.
o=o.sort_values('time_utc').drop_duplicates('time_utc').set_index('time_utc')
x=pd.concat([e,h],axis=1).reindex(e.index).join(o[['OBS']]);x.to_csv(ROOT/'hourly_comparison_UTC.csv')
o.to_csv(ROOT/'observations_UTC.csv');shutil.copy(DATA/'amw_1min.csv',ROOT/'observations_1min_check.csv')
common=x.dropna();metrics=[]
for window,a in [('Aug08-12',common),('Aug10',common.loc['2020-08-10'])]:
 for c in ['ERA5','HRRR_MET']:
  err=a[c]-a.OBS
  metrics.append(dict(window=window,product=c,n=len(a),bias_mps=err.mean(),mae_mps=err.abs().mean(),rmse_mps=np.sqrt((err**2).mean())))
pd.DataFrame(metrics).to_csv(ROOT/'metrics.csv',index=False)
event=x.loc['2020-08-10'];peaks={c:dict(speed_mps=float(event[c].max()),time_utc=str(event[c].idxmax())) for c in ['ERA5','HRRR_MET']}
valid=o[o.OBS.notna()];gaps=valid.index.to_series().diff().sort_values(ascending=False).head(5)
summary=dict(era5_grid=[float(p.latitude),float(p.longitude)],hrrr_grid=[41.99729,-93.610596],metrics=metrics,model_event_peaks=peaks,largest_gaps={str(t):str(v) for t,v in gaps.items()},obs_max_aug10=float(o.loc['2020-08-10'].OBS.max()),gust_max_aug10=float(o.loc['2020-08-10'].GUST.max()))
(ROOT/'summary.json').write_text(json.dumps(summary,indent=2))
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
fig,axs=plt.subplots(2,1,figsize=(12,8),layout='constrained')
for ax,(start,end,title) in zip(axs,[('2020-08-08','2020-08-13','Five-day context'),('2020-08-10 12:00','2020-08-11 00:00','Derecho day: observations stop during the event period')]):
 a=x.loc[start:end]; ob=o.loc[start:end]
 ax.plot(a.index,a.ERA5,color='#2878B5',label='ERA5: hourly samples',marker='o',ms=3)
 ax.plot(a.index,a.HRRR_MET,color='#D97732',label='HRRR-MET: hourly samples',marker='o',ms=3)
 ax.scatter(ob.index,ob.OBS,color='#252525',s=7,label='Reported sustained wind',zorder=4)
 ax.scatter(ob.index,ob.GUST,color='#8A8A8A',s=12,marker='x',label='Reported gust (not used in errors)')
 ax.axvspan(pd.Timestamp('2020-08-10 16:02'),pd.Timestamp('2020-08-11 18:05'),color='#888888',alpha=.12,label='Gap in retrieved station wind record')
 ax.set_xlim(pd.Timestamp(start),pd.Timestamp(end));ax.set_title(title,loc='left',weight='bold');ax.set_ylabel('10 m wind speed (m/s)');ax.grid(alpha=.2)
 ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %d\n%H:%M'))
axs[0].legend(fontsize=8,ncol=2,loc='upper left');axs[1].set_xlabel('Time (UTC); no observation values filled across missing periods')
fig.suptitle('Ames airport | 8–12 August 2020 | preliminary comparison',fontsize=17)
fig.savefig(ROOT/'AMW_wind_comparison.png',dpi=180);fig.savefig(ROOT/'AMW_wind_comparison.pdf')
print(json.dumps(summary,indent=2))
