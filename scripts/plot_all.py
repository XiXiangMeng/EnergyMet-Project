"""Generate standalone categorized figures. Existing retained panels are preserved."""
from pathlib import Path
import json,runpy
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from analysis import R,WINDOWS
O=R/'results/figures'
ERA='#0072B2';HRRR='#D55E00'
def save(f,cat,name):
    d=O/cat;d.mkdir(exist_ok=True,parents=True)
    for ext in ['png','svg']:f.savefig(d/(name+'.'+ext),dpi=200,bbox_inches='tight')
    plt.close(f)
def run():
    runpy.run_path(str(Path(__file__).with_name('plot_core.py')))
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11})
    c=pd.read_csv(R/'data/raw/Table_S1_Derechos_NEXRAD.csv');yr=pd.to_datetime(c.iloc[:,1],format='mixed').dt.year
    states=json.loads((R/'data/reference/us_states.json').read_text());f,ax=plt.subplots(figsize=(12,7))
    for feat in states['features']:
        g=feat['geometry'];parts=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
        for part in parts:
            q=np.array(part[0]);ax.plot(q[:,0],q[:,1],color='#B1BEC8',lw=.65)
    for y,col in [(1996,'#0072CE'),(2006,'#D4A000'),(2016,'#25854A')]:
        q=c[yr.between(y,y+9)];ax.scatter(q['Start Longitude (Degrees)'],q['Start Latitude (Degrees)'],s=25,c=col,label=f'{y}–{y+9}: {len(q)} events')
    for n,lat,lon in [('FSD',43.5769,-96.7536),('DSM',41.534,-93.663),('SPI',39.8447,-89.6839),('PIA',40.6675,-89.6839),('BMI',40.4771,-88.9159)]:
        ax.scatter(lon,lat,c='black',marker='x',s=30);ax.annotate(n,(lon,lat),xytext=(5,5),textcoords='offset points',fontsize=8)
    ax.set(xlim=(-125,-66),ylim=(24,51),xlabel='Longitude',ylabel='Latitude',title='Derecho start locations, 1996–2025');ax.legend(loc='lower left');save(f,'B_geographic_distribution','all_three_decades_and_analysis_stations')
    f,ax=plt.subplots(figsize=(9,6));x=c['Duration (Hours)'];y=c['Track Length (Kilometers)'];ax.scatter(x,y,s=25,color=ERA);ax.set(xlabel='Catalog storm lifetime (hours)',ylabel='Track length (km)',title=f'Longer-lived systems generally travel farther | r = {np.corrcoef(x,y)[0,1]:.3f}');ax.grid(alpha=.2);save(f,'C_storm_scale','duration_track_scatter')
    for site,(lo,hi) in WINDOWS.items():
        d=pd.read_csv(R/'data/processed/hourly'/(site+'_recomputed.csv'),index_col=0,parse_dates=True).loc[pd.Timestamp(lo)-pd.Timedelta(hours=3):pd.Timestamp(hi)+pd.Timedelta(hours=3)]
        f,ax=plt.subplots(figsize=(11,5));ax.plot(d.index,d.OBS_mean60,'ko-',label='Centered-hour observation',lw=1.5)
        for m,col in [('ERA5',ERA),('HRRR',HRRR)]:ax.plot(d.index,d[m],'o-',color=col,label=m if m=='ERA5' else 'HRRR-MET')
        ax.axvspan(pd.Timestamp(lo),pd.Timestamp(hi),alpha=.08,color='gray');ax.set(ylabel='10 m wind (m/s)',xlabel='UTC',title=f'{site}: local wind and model representation');ax.legend();ax.grid(alpha=.2);f.autofmt_xdate();save(f,'F_event_case_details/'+{'FSD':'FSD_2022','DSM':'DSM_2020','SPI':'SPI_2023'}[site],'centered_hour_timeseries')
    m=pd.read_csv(R/'results/tables/case_metrics.csv');f,axs=plt.subplots(1,3,figsize=(14,4),layout='constrained')
    for ax,site in zip(axs,['FSD','DSM','SPI']):
        q=m[m.station==site]
        for j,(model,col) in enumerate([('ERA5',ERA),('HRRR',HRRR)]):
            a=q[q.model==model].set_index('window').loc[['full_period','storm_7hours'],'rmse'];ax.bar(np.arange(2)+(j-.5)*.32,a,width=.32,color=col,label=model)
        ax.set(xticks=[0,1],xticklabels=['Full period','Storm window'],ylabel='RMSE (m/s)',title=site);ax.legend()
    save(f,'G_quality_and_sensitivity','all_cases_storm_vs_full_period')
    s=pd.read_csv(R/'results/tables/paired_matching_sensitivity.csv');q=s[(s.station=='FSD')&(s.window=='full_period')];f,ax=plt.subplots(figsize=(8,5))
    for j,(model,col) in enumerate([('ERA5',ERA),('HRRR',HRRR)]):
        a=q[q.model==model].set_index('matching').loc[['OBS_exact','OBS_mean60'],'rmse'];ax.bar(np.arange(2)+(j-.5)*.32,a,width=.32,color=col,label=model)
    ax.set(xticks=[0,1],xticklabels=['Exact-hour reports','Centered summaries'],ylabel='RMSE (m/s)',title='FSD: identical paired hours, different time matching');ax.legend();save(f,'G_quality_and_sensitivity','FSD_paired_matching')
    from plot_census_map import run as census_map
    census_map()
    # Inventory every figure, including retained detailed panels.
    rows=[]
    for p in sorted(O.rglob('*')):
        if p.suffix.lower() in ['.png','.svg','.pdf']:rows.append({'path':str(p.relative_to(R)),'category':p.relative_to(O).parts[0],'format':p.suffix[1:],'bytes':p.stat().st_size})
    pd.DataFrame(rows).to_csv(R/'results/all_figure_files.csv',index=False)
    print(f'Figure inventory: {len(rows)} files, including vector formats and retained panels.')
if __name__=='__main__':run()
