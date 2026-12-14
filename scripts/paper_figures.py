from pathlib import Path
import json,numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.dates import DateFormatter

R=Path(__file__).resolve().parents[1];O=R/'results/figures/H_paper';O.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.top':False,'axes.spines.right':False,'axes.titlesize':10,'legend.fontsize':8})
D=json.loads((R/'results/tables/source_checks/integrated_results.json').read_text());c=pd.read_csv(R/'data/raw/Table_S1_Derechos_NEXRAD.csv');yr=pd.to_datetime(c.iloc[:,1],format='mixed').dt.year
ERA='#0072B2';HRRR='#D55E00'
def save(f,n):
 f.savefig(O/(n+'.png'),dpi=300,bbox_inches='tight',facecolor='white');plt.close(f)
a=pd.read_csv(R/'data/processed/historical_annual.csv');f,axs=plt.subplots(2,2,figsize=(6.45,3.8),layout='constrained')
for ax,k,t,u in zip(axs.flat,['count','measured_gust_p95','median_track','median_duration'],['(a) Annual event count','(b) Measured gust: annual p95','(c) Median track length','(d) Median system lifetime'],['Events','m/s','km','h']):
 ax.plot(a.year,a[k],'o-',ms=2.5,lw=1,color=ERA);ax.set(title=t,ylabel=u,xlabel='Year');ax.grid(alpha=.2);ax.set_xticks([1996,2006,2016,2025])
save(f,'fig01_history')
f,axs=plt.subplots(2,1,figsize=(6.45,5.0),gridspec_kw={'height_ratios':[1.3,1]},layout='constrained');ax=axs[0]
# Reuse the previously verified Census projection and its exact point transform.
geo=json.loads((R/'data/reference/map_positions.json').read_text());background=plt.imread(R/'data/reference/us_census_basemap.png');ax.imshow(background,extent=(0,850,452,0))
for group in geo['groups']:
 q=np.array(group['points']);ax.scatter(q[:,0],q[:,1],s=8,color=group['color'],label=group['period']+f" (n={group['n']})",zorder=3)
for i,site in enumerate(geo['sites']):
 x,y=site['xy'];ax.scatter(x,y,c='black',marker='^',s=15,zorder=5,label='Validation stations' if i==0 else None)
ax.set_aspect('equal');ax.set_title('(a) Event starts and local validation sites',loc='left');ax.axis('off');ax.legend(loc='lower left',bbox_to_anchor=(-.03,-.03),frameon=False,fontsize=7)
ax=axs[1];ax.scatter(c['Duration (Hours)'],c['Track Length (Kilometers)'],s=12,color=ERA);ax.scatter([16],[1336],s=45,c=HRRR,marker='*',label='July 2022');ax.scatter([11],[1024],s=25,c='#173141',marker='D',label='June 2023');ax.set(title='(b) System lifetime and track length, r = 0.841',xlabel='Catalog lifetime (h)',ylabel='Track length (km)');ax.legend(frameon=False);ax.grid(alpha=.2);save(f,'fig02_geography_scale')
f,axs=plt.subplots(1,2,figsize=(6.45,2.65),gridspec_kw={'width_ratios':[1.55,1]},layout='constrained');sites=['PIA','BMI','SPI'];names=['Peoria','Bloomington','Springfield'];colors=[ERA,'#009E73',HRRR]
for n,label,col in zip(sites,names,colors):axs[0].plot(D['sites'][n]['x'],D['sites'][n]['OBS'],'o-',color=col,label=label,ms=3)
axs[0].set(xlabel='Hour UTC, 29 June 2023',ylabel='Centered-hour wind (m/s)',xticks=range(16,21),ylim=(0,10));axs[0].legend(frameon=False,fontsize=7);axs[0].grid(alpha=.2)
g=[D['sites'][n]['observed_peak_16to20']['reported_gust'] for n in sites];axs[1].bar(range(3),g,color='#536878');axs[1].set(xticks=range(3),xticklabels=['PIA','BMI','SPI'],ylabel='Maximum reported gust (m/s)',ylim=(0,31))
for i,v in enumerate(g):axs[1].text(i,v+.5,f'{v:.2f}',ha='center',fontsize=8)
save(f,'fig03_local_winds')
f,axs=plt.subplots(1,2,figsize=(6.45,2.35),layout='constrained')
for ax,m in zip(axs,['ERA5','HRRR']):
 a=np.array([D['sites'][n]['errors'][m] for n in sites]);im=ax.imshow(a,cmap='RdBu_r',vmin=-15,vmax=15,aspect='auto');ax.set(xticks=range(5),xticklabels=range(16,21),yticks=range(3),yticklabels=sites,xlabel='Hour UTC',title=m if m=='ERA5' else 'HRRR-MET')
 for row in range(3):
  for col in range(5):ax.text(col,row,f'{a[row,col]:.1f}',ha='center',va='center',fontsize=8,color='white' if abs(a[row,col])>9 else 'black')
f.colorbar(im,ax=axs,label='Model − observation (m/s)',shrink=.8);save(f,'fig04_errors')
f,axs=plt.subplots(3,1,figsize=(6.45,4.8),layout='constrained')
windows={'FSD':('2022-07-05 19:00','2022-07-06 01:00'),'DSM':('2020-08-10 13:00','2020-08-10 19:00'),'SPI':('2023-06-29 14:00','2023-06-29 20:00')}
for ax,(site,(lo,hi)) in zip(axs,windows.items()):
 d=pd.read_csv(R/'data/processed/hourly'/(site+'_recomputed.csv'),index_col=0,parse_dates=True).loc[pd.Timestamp(lo)-pd.Timedelta(hours=3):pd.Timestamp(hi)+pd.Timedelta(hours=3)]
 ax.plot(d.index,d.OBS_mean60,'ko-',ms=3,lw=1,label='Observation summary')
 for m,col in [('ERA5',ERA),('HRRR',HRRR)]:ax.plot(d.index,d[m],'o-',color=col,ms=2.5,lw=1,label=m if m=='ERA5' else 'HRRR-MET')
 ax.axvspan(pd.Timestamp(lo),pd.Timestamp(hi),color='gray',alpha=.10);ax.set(title=f'{site}: {lo[:10]}'+('–06' if site=='FSD' else ''),ylabel='m/s',ylim=(0,20));ax.xaxis.set_major_formatter(DateFormatter('%H'));ax.grid(alpha=.2)
axs[0].legend(ncol=3,frameon=False,fontsize=7);axs[-1].set_xlabel('Hour UTC');save(f,'fig05_event_series')
m=pd.read_csv(R/'results/tables/case_metrics.csv');f,axs=plt.subplots(1,2,figsize=(6.45,2.8),layout='constrained')
for ax,model,col in zip(axs,['ERA5','HRRR'],[ERA,HRRR]):
 q=m[(m.model==model)&(m.window=='storm_7hours')].set_index('station').loc[['FSD','DSM','SPI']]
 for metric,marker,style,dy in [('rmse','o','-',7),('mae','s','--',-12)]:
  ax.plot(range(3),q[metric],marker+style,color=col,label=metric.upper(),ms=4,lw=1)
  for i,v in enumerate(q[metric]):ax.annotate(f'{v:.2f}',(i,v),xytext=(0,dy),textcoords='offset points',ha='center',fontsize=8)
 ax.set(title=model if model=='ERA5' else 'HRRR-MET',xticks=range(3),xticklabels=['FSD\n2022','DSM\n2020','SPI\n2023'],ylabel='Error (m/s)',ylim=(0,7));ax.legend(frameon=False,fontsize=8);ax.grid(alpha=.2)
save(f,'fig06_cross_event')
f,axs=plt.subplots(1,2,figsize=(6.45,2.8),layout='constrained');s=pd.read_csv(R/'results/tables/paired_matching_sensitivity.csv');s=s[(s.station=='FSD')&(s.window=='full_period')]
for j,(model,col) in enumerate([('ERA5',ERA),('HRRR',HRRR)]):
 vals=s[s.model==model].set_index('matching').loc[['OBS_exact','OBS_mean60'],'rmse'].values;axs[0].bar(np.arange(2)+(j-.5)*.32,vals,width=.32,color=col,label=model)
 q=m[(m.station=='FSD')&(m.model==model)].set_index('window').loc[['full_period','storm_7hours'],'rmse'];axs[1].bar(np.arange(2)+(j-.5)*.32,q,width=.32,color=col,label=model)
 for i,v in enumerate(vals):axs[0].text(i+(j-.5)*.32,v+.035,f'{v:.2f}',ha='center',fontsize=8)
 for i,v in enumerate(q):axs[1].text(i+(j-.5)*.32,v+.10,f'{v:.2f}',ha='center',fontsize=8)
axs[0].set(title='(a) Identical 119 hours',xticks=[0,1],xticklabels=['Exact hour','Centered hour'],ylabel='RMSE (m/s)',ylim=(0,1.95));axs[1].set(title='(b) Fixed observation method',xticks=[0,1],xticklabels=['Five days','Storm'],ylabel='RMSE (m/s)',ylim=(0,6.8))
for ax in axs:ax.legend(frameon=False,fontsize=7)
save(f,'fig07_sensitivity')
print('Saved 7 publication figures.')
