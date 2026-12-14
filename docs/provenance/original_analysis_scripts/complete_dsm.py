from pathlib import Path
import pandas as pd,numpy as np,json
P=Path(__file__).parent
raw=(P/'DSM_HRRR.csv').read_text();v=raw.splitlines()[0].split(',');m=dict(zip(v[::2],v[1::2]));d=pd.read_csv(P/'DSM_HRRR.csv',skiprows=1);d.index=pd.to_datetime(d[['Year','Month','Day','Hour','Minute']].rename(columns=str.lower))-pd.Timedelta(hours=float(m['Data Timezone']));h=pd.read_csv(P/'DSM_1min_hourly_ERA5.csv',index_col=0,parse_dates=True);h['HRRR']=d['wind speed at 10m (m/s)'];h.to_csv(P/'DSM_complete_hourly.csv');out={'metadata':m,'metrics':{}}
for name,x in [('five_days',h),('storm',h.loc['2020-08-10 13:00':'2020-08-10 19:00'])]:
 out['metrics'][name]={}
 for c in ['ERA5','HRRR']:
  e=(x[c]-x.OBS_mean60).dropna();out['metrics'][name][c]={'n':len(e),'bias':float(e.mean()),'mae':float(e.abs().mean()),'rmse':float(np.sqrt((e**2).mean()))}
o=pd.read_csv(P/'DSM_1min.csv',na_values='M');o['UTC']=pd.to_datetime(o['valid(UTC)']);a=o[o.UTC.between('2020-08-10 10:00','2020-08-10 22:00')];g=h.loc['2020-08-10 10:00':'2020-08-10 22:00'];out['chart']={'ox':((a.UTC-pd.Timestamp('2020-08-10')).dt.total_seconds()/3600).tolist(),'obs':(a.sknt*.51444444444).tolist(),'gust':(a.gust_sknt*.51444444444).tolist(),'x':g.index.hour.tolist(),'ERA5':g.ERA5.tolist(),'HRRR':g.HRRR.tolist(),'mean':g.OBS_mean60.tolist()};(P/'DSM_complete.json').write_text(json.dumps(out).replace('NaN','null'));print(json.dumps(out['metrics'],indent=2));print(g.to_string())
