"""Reproduce manuscript checks, using UTC and the same observation targets as storm_targets."""
from storm_targets import ROOT, START
import numpy as np
import pandas as pd
raw=ROOT/'data/raw'
out=ROOT/'results/tables'
cat=pd.read_csv(raw/'Table_S1_Derechos_NEXRAD.csv')
date=pd.to_datetime(cat.iloc[:,1],format='mixed')
reports=pd.read_csv(raw/'NEXRAD_Definitive_Derecho_Reports.csv',encoding='latin1')
t=pd.to_datetime(reports.iloc[:,0],format='mixed',errors='coerce')
notes=reports['Event Narrative'].fillna('')
summary={'June':(date.dt.month==6).sum(),'July':(date.dt.month==7).sum(),'tracks_over_1000km':(cat.iloc[:,8]>1000).sum()}
for k in ['power line','power outage']:
 summary[k]=notes.str.contains(r'\b'+k+r's?\b',case=False).sum()
for i,x in cat.groupby((date.dt.year-1996)//10):
 summary[str(1996+10*i)+' decade mean start latitude']=x.iloc[:,2].mean()
pd.Series(summary,name='value').to_csv(out/'archive_diagnostics.csv')
coords={'FSD':(43.5769,-96.7536),'DSM':(41.534,-93.663),'SPI':(39.8447,-89.6839)}
rows=[]
near=[]
for site,start in START.items():
 a=pd.read_csv(ROOT/f'data/processed/hourly/{site}_recomputed.csv',parse_dates=['UTC']).set_index('UTC')
 b=a.loc[pd.date_range(start,periods=7,freq='h')]
 for k in ['ERA5','HRRR']:
  e=(b[k]-b.OBS_mean60)**2
  rows.append([site,k,e.sum()/((a[k]-a.OBS_mean60)**2).sum(),e.max()/e.sum(),e.idxmax(),b.OBS_mean60.idxmax(),b.OBS_exact.notna().sum()])
 lat,lon=np.radians(coords[site])
 y,x=np.radians(reports.iloc[:,3]),np.radians(reports.iloc[:,4])
 dist=12742*np.arcsin(np.sqrt(np.sin((y-lat)/2)**2+np.cos(y)*np.cos(lat)*np.sin((x-lon)/2)**2))
 keep=(dist<=25)&(t>=b.index[0]-pd.Timedelta('30min'))&(t<b.index[-1]+pd.Timedelta('30min'))
 q=reports.loc[keep].copy()
 q['distance_km']=dist[keep]
 q['site']=site
 near.append(q)
pd.DataFrame(rows,columns=['site','product','storm_share_full_sse','worst_hour_share_storm_sse','worst_UTC','obs_peak_UTC','exact_n']).to_csv(out/'error_concentration.csv',index=False)
z=pd.concat(near)
z.to_csv(out/'nearby_reports.csv',index=False)
print(summary)
print(z.groupby(['site',z['Report Type'].str.strip()]).size())
print(z[z['Event Narrative'].str.contains('power line|power outage',case=False,na=False)][['site','Date and Time (UTC)','distance_km','Event Narrative']].to_string(index=False,max_colwidth=140)[:1300])
