"""Offline analysis using shipped observations and extracted model point series."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
R=Path(__file__).resolve().parents[1];RAW=R/'data/raw';P=R/'data/processed';T=R/'results/tables'
WINDOWS={'FSD':('2022-07-05 19:00','2022-07-06 01:00'),'DSM':('2020-08-10 13:00','2020-08-10 19:00'),'SPI':('2023-06-29 14:00','2023-06-29 20:00')}
def centered_hour(obs,targets):
    """Equal weight 5-minute bins in [t-30,t+30); require >=6 valid bins."""
    b=obs.sort_index().resample('5min').mean();rows=[]
    for t in targets:
        q=b.loc[(b.index>=t-pd.Timedelta(minutes=30))&(b.index<t+pd.Timedelta(minutes=30))];n=int(q.count());rows.append((n,q.mean() if n>=6 else np.nan))
    return pd.DataFrame(rows,index=targets,columns=['valid_bins','OBS_mean60'])
def read_obs(path):
    d=pd.read_csv(path,na_values='M');tc=next(c for c in ['valid','valid(UTC)','UTC','time_utc'] if c in d);d.index=pd.to_datetime(d[tc]);return (pd.to_numeric(d.sknt,errors='coerce')*.514444444444).groupby(level=0).mean()
def read_hrrr(path):
    with path.open() as f:v=f.readline().strip().split(',')
    meta=dict(zip(v[::2],v[1::2]));d=pd.read_csv(path,skiprows=1);d.index=pd.to_datetime(d[['Year','Month','Day','Hour','Minute']].rename(columns=str.lower))-pd.Timedelta(hours=float(meta['Data Timezone']));return d['wind speed at 10m (m/s)'].rename('HRRR')
def metrics(d,obs):
    x=d[['ERA5','HRRR',obs]].dropna();rows=[]
    for m in ['ERA5','HRRR']:
        e=x[m]-x[obs];rows.append(dict(model=m,n=len(x),bias=e.mean(),mae=e.abs().mean(),rmse=np.sqrt((e**2).mean())))
    return rows
def history():
    c=pd.read_csv(RAW/'Table_S1_Derechos_NEXRAD.csv');c['year']=pd.to_datetime(c.iloc[:,1],format='mixed').dt.year
    d=pd.read_csv(RAW/'NEXRAD_Definitive_Derecho_Reports.csv',encoding='cp1252');d['year']=pd.to_datetime(d['Date and Time (UTC)'],format='mixed',errors='coerce').dt.year;d['speed']=pd.to_numeric(d['Speed (Knots)'],errors='coerce');v=d[(d['Report Type'].astype(str).str.strip()=='Measured')&d.speed.gt(0)&d.year.between(1996,2025)].copy();v['mps']=v.speed*.514444444444
    a=pd.DataFrame(index=pd.Index(range(1996,2026),name='year'));a['count']=c.groupby('year').size().reindex(a.index,fill_value=0);a['measured_gust_p95']=v.groupby('year').mps.quantile(.95);a['measured_reports']=v.groupby('year').size().reindex(a.index,fill_value=0);a['median_track']=c.groupby('year')['Track Length (Kilometers)'].median();a['median_duration']=c.groupby('year')['Duration (Hours)'].median();a.to_csv(P/'historical_annual.csv')
    rows=[]
    for y in [1996,2006,2016]:
        cc=c[c.year.between(y,y+9)];vv=v[v.year.between(y,y+9)];rows.append(dict(start_year=y,events=len(cc),measured_reports=len(vv),pooled_measured_p95_mps=vv.mps.quantile(.95),median_track_km=cc['Track Length (Kilometers)'].median(),median_duration_hours=cc['Duration (Hours)'].median()))
    pd.DataFrame(rows).to_csv(T/'decade_summary.csv',index=False)
    r=np.corrcoef(c['Duration (Hours)'],c['Track Length (Kilometers)'])[0,1]
    (T/'catalog_checks.json').write_text(json.dumps(dict(events=len(c),raw_report_rows=len(d),valid_measured_reports=len(v),duration_track_r=r),indent=2));return c,a

def rebuild():
    for site in ['FSD','CMI','DSM','SPI','PIA','BMI']:
        stem=site+('_spatial_hourly' if site in ['PIA','BMI'] else '_hourly');model=pd.read_csv(RAW/'models'/(stem+'_model_points_UTC.csv'),index_col=0,parse_dates=True)
        obs=read_obs(RAW/'observations'/(site+('_1minute.csv' if site=='DSM' else '_reports.csv')));d=centered_hour(obs,model.index).join(model[['ERA5']]).join(read_hrrr(RAW/'models'/('HRRR_MET_'+site+'.csv')));d['OBS_exact']=obs.reindex(d.index);d.to_csv(P/'hourly'/(site+'_recomputed.csv'),index_label='UTC')
def compare():
    rows=[];checks=[]
    for site,(lo,hi) in WINDOWS.items():
        d=pd.read_csv(P/'hourly'/(site+'_recomputed.csv'),index_col=0,parse_dates=True)
        for window,x in [('full_period',d),('storm_7hours',d.loc[lo:hi])]:
            for r in metrics(x,'OBS_mean60'):rows.append(dict(station=site,window=window,**r))
            q=x.dropna(subset=['ERA5','HRRR','OBS_mean60','OBS_exact'])
            for method in ['OBS_exact','OBS_mean60']:
                for r in metrics(q,method):checks.append(dict(station=site,window=window,matching=method,**r))
    pd.DataFrame(rows).to_csv(T/'case_metrics.csv',index=False);pd.DataFrame(checks).to_csv(T/'paired_matching_sensitivity.csv',index=False);rows=[]
    for site in ['PIA','BMI','SPI']:
        d=pd.read_csv(P/'hourly'/(site+'_recomputed.csv'),index_col=0,parse_dates=True).loc['2023-06-29 16:00':'2023-06-29 20:00']
        for r in metrics(d,'OBS_mean60'):rows.append(dict(station=site,window='common_5hours_16to20UTC',**r))
    pd.DataFrame(rows).to_csv(T/'same_event_station_metrics.csv',index=False)
    d=pd.read_csv(P/'hourly/CMI_recomputed.csv',index_col=0,parse_dates=True);pd.DataFrame(metrics(d,'OBS_mean60')).to_csv(T/'CMI_background_metrics.csv',index=False)
def run():
    T.mkdir(parents=True,exist_ok=True);history();rebuild();compare();print('Rebuilt history, hourly matches, errors and sensitivity tables.')
if __name__=='__main__':run()
