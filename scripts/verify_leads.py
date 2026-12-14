"""Offline fixed-lead verification, with persistence at or before initialization."""
from analysis import RAW,P,T,read_obs
import pandas as pd
import numpy as np
z=pd.read_csv(RAW/'models/native_hrrr.csv',parse_dates=['valid_UTC','initialize_UTC'])
assert len(z)==42 and not z.duplicated(['station','valid_UTC','lead_hours']).any()
assert np.allclose(np.hypot(z.u,z.v),z.speed_mps)
assert ((z.valid_UTC-z.initialize_UTC)==pd.to_timedelta(z.lead_hours,unit='h')).all()
for site,x in z.groupby('station'):
 hourly=pd.read_csv(P/f'hourly/{site}_recomputed.csv',parse_dates=['UTC']).set_index('UTC')
 hist=read_obs(RAW/'observations'/(site+('_1minute.csv' if site=='DSM' else '_reports.csv'))).dropna().sort_index()
 z.loc[x.index,'obs']=hourly.loc[x.valid_UTC,'OBS_mean60'].values
 times=hist.index[hist.index.get_indexer(x.initialize_UTC,method='pad')]
 z.loc[x.index,'persistence']=hist.loc[times].values
 z.loc[x.index,'age_min']=(x.initialize_UTC-times).dt.total_seconds()/60
assert z[['obs','persistence','age_min']].notna().all().all() and z.age_min.min()>=0
z.to_csv(T/'forecast_pairs.csv',index=False)
def metrics(x):
 e=x.speed_mps-x.obs
 return dict(n=len(e),rmse=np.sqrt((e**2).mean()),mae=e.abs().mean(),bias=e.mean(),persistence_rmse=np.sqrt(((x.persistence-x.obs)**2).mean()),observed_peak=x.obs.max(),forecast_peak=x.speed_mps.max(),peak_lag_h=(x.loc[x.speed_mps.idxmax(),'valid_UTC']-x.loc[x.obs.idxmax(),'valid_UTC']).total_seconds()/3600)
results=[]
for h,g in z.groupby('lead_hours'):
 assert len(g)==21
 for st,x in g.groupby('station'):
  assert len(x)==7
  results.append(dict(station=st,lead=h,**metrics(x)))
 results.append(dict(station='Pooled',lead=h,**{k:v for k,v in metrics(g).items() if 'peak' not in k}))
q=pd.DataFrame(results)
q.to_csv(T/'forecast_scores.csv',index=False)
print(q.round(3).to_string(index=False),z.age_min.max())
