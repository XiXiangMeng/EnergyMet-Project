from pathlib import Path
import pandas as pd,numpy as np,xarray as xr,zipfile,io,json
P=Path(__file__).resolve().parent;R=P.parent
cases=[dict(id='CMI',date='2023-06-29',start='2023-06-27',end='2023-07-02',lat=40.0324,lon=-88.2755,era=['5b46d622638cbdc3714ad6e5f317561c.nc'],hrrr='b88d9ab4da27d42e9ccd473f26cdfd29.zip',window=['2023-06-29 16:00','2023-06-29 22:00']),dict(id='FSD',date='2022-07-05',start='2022-07-03',end='2022-07-08',lat=43.5769,lon=-96.7536,era=['95606e482369eccb487b0ebe0608b7b4.nc','abd9c25a1d7168c65b8f6b8804c48f8d.nc'],hrrr='7e345aecf639d0cf02288a81ca5f1e5c.zip',window=['2022-07-05 19:00','2022-07-06 01:00'])]
out={};rng=np.random.default_rng(637)
def metrics(d,obs):
 d=d[['ERA5','HRRR',obs]].dropna();ans={'n':len(d)}
 for m in ['ERA5','HRRR']:
  e=d[m]-d[obs];ans[m]={'bias':e.mean(),'mae':e.abs().mean(),'rmse':np.sqrt((e**2).mean())}
 return ans
for c in cases:
 obs=pd.read_csv(P/(c['id']+'_obs.csv'),na_values=['M']);obs['time']=pd.to_datetime(obs.valid)
 obs['wind']=pd.to_numeric(obs.sknt,errors='coerce')*0.514444444444;obs['gust_ms']=pd.to_numeric(obs.gust,errors='coerce')*0.514444444444
 obs=obs.groupby('time')[['wind','gust_ms']].mean().sort_index();obs=obs.loc[c['start']:pd.Timestamp(c['end'])-pd.Timedelta(seconds=1)]
 frames=[]
 for name in c['era']:
  with xr.open_dataset(R/'upload'/name) as ds:
   d=ds.sel(latitude=c['lat'],longitude=c['lon'],method='nearest').load();e=pd.DataFrame({'ERA5':np.hypot(d.u10.values,d.v10.values)},index=pd.DatetimeIndex(d.valid_time.values));frames.append(e)
   c['era_grid']=[float(d.latitude),float(d.longitude)]
 era=pd.concat(frames).sort_index();era=era[~era.index.duplicated()].loc[c['start']:pd.Timestamp(c['end'])-pd.Timedelta(seconds=1)]
 z=zipfile.ZipFile(R/'data'/c['hrrr']);raw=z.read(z.namelist()[0]).decode();head=raw.splitlines()[0].split(',');meta=dict(zip(head[::2],head[1::2]));h=pd.read_csv(io.StringIO(raw),skiprows=1)
 h.index=pd.to_datetime(h[['Year','Month','Day','Hour','Minute']].rename(columns=str.lower))-pd.Timedelta(hours=float(meta['Data Timezone']));h=h[['wind speed at 10m (m/s)']].rename(columns={'wind speed at 10m (m/s)':'HRRR'})
 c['hrrr_grid']=[float(meta['Latitude']),float(meta['Longitude'])]
 d=era.join(h).join(obs['wind'].rename('OBS'))
 # sensitivity: mean of available winds within [-30,+30) minutes, require >=6 records
 binned=obs.wind.resample('5min').mean()
 d['OBS_mean60']=[binned.loc[(binned.index>=t-pd.Timedelta(minutes=30))&(binned.index<t+pd.Timedelta(minutes=30))].mean() if binned.loc[(binned.index>=t-pd.Timedelta(minutes=30))&(binned.index<t+pd.Timedelta(minutes=30))].count()>=6 else np.nan for t in d.index]
 valid=obs.wind.dropna();gaps=valid.index.to_series().diff();event=obs.loc[c['window'][0]:c['window'][1]];model=d.loc[c['window'][0]:c['window'][1]]
 peaks={}
 for k,s in [('observed_sustained',event.wind),('observed_gust',event.gust_ms),('ERA5',model.ERA5),('HRRR',model.HRRR),('hourly_observed',model.OBS)]:
  peaks[k]={'value':float(s.max()),'time':str(s.idxmax())}
 # paired moving-block bootstrap for mean absolute error difference HRRR - ERA5; 6h blocks
 common=d[['ERA5','HRRR','OBS']].dropna();diff=(common.HRRR-common.OBS).abs().values-(common.ERA5-common.OBS).abs().values;n=len(diff);boots=[]
 for _ in range(3000):
  ix=np.concatenate([(rng.integers(n)+np.arange(6))%n for j in range((n+5)//6)])[:n];boots.append(diff[ix].mean())
 out[c['id']]={'config':c,'rows':len(obs),'valid_wind':len(valid),'largest_gap_minutes':float(gaps.max().total_seconds()/60),'event_largest_gap_minutes':float(event.wind.dropna().index.to_series().diff().max().total_seconds()/60),'peaks':peaks,'metrics':metrics(d,'OBS'),'mean60_metrics':metrics(d,'OBS_mean60'),'same_sample_exact':metrics(d.dropna(),'OBS'),'same_sample_mean60':metrics(d.dropna(),'OBS_mean60'),'mean60_event_metrics':metrics(model,'OBS_mean60'),'event_metrics':metrics(model,'OBS'),'mae_difference_CI':list(np.percentile(boots,[2.5,97.5]))}
 d.to_csv(P/(c['id']+'_hourly.csv'),index_label='UTC');obs.to_csv(P/(c['id']+'_observations.csv'),index_label='UTC')
 # exact output chart data 12h focused window
 lo=pd.Timestamp(c['window'][0])-pd.Timedelta(hours=3);hi=pd.Timestamp(c['window'][1])+pd.Timedelta(hours=3)
 sub=obs.loc[lo:hi];mod=d.loc[lo:hi]
 out[c['id']]['chart']={'origin':str(lo),'obs_x':((sub.index-lo).total_seconds()/3600).tolist(),'obs':sub.wind.tolist(),'gust':sub.gust_ms.tolist(),'mean60':mod.OBS_mean60.tolist(),'exact':mod.OBS.tolist(),'model_x':((mod.index-lo).total_seconds()/3600).tolist(),'ERA5':mod.ERA5.tolist(),'HRRR':mod.HRRR.tolist()}
cat=pd.read_csv(R/'upload/Table_S1_Derechos_NEXRAD.csv');cat['time']=pd.to_datetime(cat.iloc[:,1]);cat['year']=cat.time.dt.year
counts=cat.groupby('year').size().reindex(range(1996,2026),fill_value=0)
def trend(x,y):
 x=np.asarray(x,dtype=float);y=np.asarray(y,dtype=float);xc=x-x.mean();slope=float(xc@y/(xc@xc));null=np.array([xc@rng.permutation(y)/(xc@xc) for _ in range(10000)]);return {'slope_per_decade':slope*10,'permutation_p':float((np.sum(abs(null)>=abs(slope))+1)/10001)}
out['archive']={'n':len(cat),'counts':counts.tolist(),'years':counts.index.tolist(),'count_trend':trend(counts.index,counts.values),'duration_trend':trend(cat.year,cat['Duration (Hours)']),'track_trend':trend(cat.year,cat['Track Length (Kilometers)']),'longitude_trend':trend(cat.year,cat['Start Longitude (Degrees)']),'latitude_trend':trend(cat.year,cat['Start Latitude (Degrees)']),'median_duration':float(cat['Duration (Hours)'].median()),'median_track':float(cat['Track Length (Kilometers)'].median()),'decade_counts':[int(((cat.year>=a)&(cat.year<=a+9)).sum()) for a in [1996,2006,2016]],'months':cat.time.dt.month.value_counts().reindex(range(1,13),fill_value=0).tolist(),'lon':cat['Start Longitude (Degrees)'].tolist(),'lat':cat['Start Latitude (Degrees)'].tolist(),'event_year':cat.year.tolist(),'duration':cat['Duration (Hours)'].tolist(),'track':cat['Track Length (Kilometers)'].tolist()}
# JSON nulls for missing chart values
s=json.dumps(out,default=str);s=s.replace('NaN','null');(P/'results.json').write_text(s)
print(json.dumps({k:{a:b for a,b in v.items() if a not in ['chart','config']} for k,v in out.items() if k!='archive'},indent=2));print('ARCHIVE',{k:v for k,v in out['archive'].items() if k not in ['lon','lat','event_year','duration','track','years','counts','months']})
