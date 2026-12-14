from pathlib import Path
import json,numpy as np,matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=Path(__file__).resolve().parents[1];D=json.loads((P/'results/tables/source_checks/integrated_results.json').read_text());O=P/'results/figures';O.mkdir(exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False})
def save(fig,name):
 category={'01_historical_changes':'A_historical_changes','02_same_event_station_observations':'D_same_event_multiple_stations','03_same_event_model_error_heatmaps':'D_same_event_multiple_stations','04_each_model_across_events':'E_cross_event_model_performance'}[name];dest=O/category;dest.mkdir(parents=True,exist_ok=True);fig.savefig(dest/(name+'.png'),dpi=200,bbox_inches='tight');fig.savefig(dest/(name+'.svg'),bbox_inches='tight');plt.close(fig)
h=D['history'];f,axs=plt.subplots(2,2,figsize=(13,8),layout='constrained')
for ax,key,title,unit in zip(axs.flat,['count','measured_gust_p95','median_track','median_duration'],['Annual confirmed event count','Annual 95th percentile of measured gust reports','Median event track length','Median event lifetime'],['Events','m/s','km','Hours']):
 vals=np.array([np.nan if v is None else v for v in h[key]]);ax.plot(h['years'],vals,'o-',color='#0072B2',ms=3);ax.set(title=title,ylabel=unit,xlabel='Year');ax.grid(alpha=.2)
f.suptitle('U.S. derecho records, 1996–2025 | 96 events, 3,667 valid measured gust reports');save(f,'01_historical_changes')
names=['PIA','BMI','SPI'];labels=['Peoria','Bloomington','Springfield'];colors=['#0072B2','#009E73','#D55E00'];f,ax=plt.subplots(1,2,figsize=(13,5),gridspec_kw={'width_ratios':[2,1]},layout='constrained')
for n,l,c in zip(names,labels,colors):ax[0].plot(D['sites'][n]['x'],D['sites'][n]['OBS'],'o-',label=l,color=c)
ax[0].set(xlabel='Hour UTC, 29 June 2023',ylabel='Centered-hour mean wind (m/s)',xticks=range(16,21));ax[0].legend();ax[0].grid(alpha=.2)
g=[D['sites'][n]['observed_peak_16to20']['reported_gust'] for n in names];ax[1].bar(labels,g,color='#536878');ax[1].set(ylabel='Maximum reported gust (m/s)',ylim=(0,30));ax[1].tick_params(axis='x',labelrotation=20)
for i,v in enumerate(g):ax[1].text(i,v+.3,f'{v:.2f}',ha='center')
save(f,'02_same_event_station_observations')
f,axs=plt.subplots(1,2,figsize=(14,4.8),layout='constrained')
for ax,m in zip(axs,['ERA5','HRRR']):
 a=np.array([D['sites'][n]['errors'][m] for n in names]);im=ax.imshow(a,cmap='RdBu_r',vmin=-15,vmax=15,aspect='auto');ax.set(xticks=range(5),xticklabels=range(16,21),yticks=range(3),yticklabels=labels,xlabel='Hour UTC, 29 June 2023',title='ERA5' if m=='ERA5' else 'HRRR-MET')
 for r in range(3):
  for c in range(5):ax.text(c,r,f'{a[r,c]:.2f}',ha='center',va='center',color='white' if abs(a[r,c])>10 else 'black')
f.colorbar(im,ax=axs,label='Model − observed mean wind (m/s)',shrink=.8);save(f,'03_same_event_model_error_heatmaps')
f,axs=plt.subplots(1,2,figsize=(13,5),layout='constrained');cases=['Sioux Falls\n2022','Des Moines\n2020','Springfield\n2023']
for ax,name,col,r,m in zip(axs,['ERA5','HRRR-MET'],['#0072B2','#D55E00'],[[5.74,3.50,1.12],[1.41,3.59,5.96]],[[4.90,2.85,.95],[1.26,2.39,3.87]]):
 ax.plot(cases,r,'o-',label='RMSE',color=col);ax.plot(cases,m,'s--',label='MAE',color=col);ax.set(title=name,ylabel='Wind-speed error (m/s)',ylim=(0,7));ax.legend();ax.grid(alpha=.2)
 for i,v in enumerate(r):ax.annotate(f'{v:.2f}',(i,v),xytext=(0,8),textcoords='offset points',ha='center')
 for i,v in enumerate(m):ax.annotate(f'{v:.2f}',(i,v),xytext=(0,-15),textcoords='offset points',ha='center')
f.suptitle('Seven-hour storm windows | case order, not a time trend');save(f,'04_each_model_across_events')
print('Saved four PNG and four SVG figures.')
