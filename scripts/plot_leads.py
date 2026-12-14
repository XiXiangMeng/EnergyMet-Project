"""Visualize all 42 fixed-lead forecasts and corresponding observed wind summaries."""
from analysis import R,T
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
out=R/'results/figures/I_native_forecasts'
out.mkdir(exist_ok=True)
d=pd.read_csv(T/'forecast_pairs.csv',parse_dates=['valid_UTC'])
fig,axes=plt.subplots(1,3,figsize=(13,4.6),sharey=True)
for ax,site,title in zip(axes,['FSD','DSM','SPI'],['Sioux Falls | 5–6 Jul 2022','Des Moines | 10 Aug 2020','Springfield | 29 Jun 2023']):
    x=d[d.station==site].pivot(index='valid_UTC',columns='lead_hours',values='speed_mps')
    y=d[(d.station==site)&(d.lead_hours==6)].set_index('valid_UTC').obs.reindex(x.index)
    ax.plot(range(7),y,'o-',color='#16304a',label='Airport centered mean')
    ax.plot(range(7),x[6],'s--',color='#0072b2',label='HRRR 6 h')
    ax.plot(range(7),x[12],'^:',color='#d55e00',label='HRRR 12 h')
    ax.set(xticks=range(7),xticklabels=x.index.strftime('%H'),ylim=(0,20),xlabel='Valid hour (UTC)',title=title)
    ax.grid(axis='y',alpha=.25)
    ax.spines[['top','right']].set_visible(False)
axes[0].set_ylabel('10 m wind speed (m/s)')
fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=3,frameon=False)
fig.subplots_adjust(bottom=.24,top=.86,left=.06,right=.98,wspace=.1)
for ext in ('png','svg'):fig.savefig(out/('native_hrrr_by_lead.'+ext),dpi=200)
plt.close(fig)
