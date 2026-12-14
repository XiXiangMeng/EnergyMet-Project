"""Replay the original moving-block bootstrap and the five two-sided trend tests."""
from analysis import P,T,RAW
import pandas as pd
import numpy as np
rng=np.random.default_rng(637)
ci=[]
for site in ['CMI','FSD']:
    frame=pd.read_csv(P/f'hourly/{site}_recomputed.csv')[['ERA5','HRRR','OBS_exact']].dropna()
    n=len(frame)
    diff=((frame.HRRR-frame.OBS_exact).abs()-(frame.ERA5-frame.OBS_exact).abs()).values
    samples=[]
    for _ in range(3000):
        ix=np.concatenate([(rng.integers(n)+np.arange(6))%n for j in range((n+5)//6)])[:n]
        samples.append(diff[ix].mean())
    ci.append([site,n,diff.mean(),*np.percentile(samples,[2.5,97.5])])
pd.DataFrame(ci,columns=['site','n_exact','HRRR_minus_ERA5_MAE','lower_95','upper_95']).to_csv(T/'block_bootstrap.csv',index=False)
c=pd.read_csv(RAW/'Table_S1_Derechos_NEXRAD.csv')
year=pd.to_datetime(c.iloc[:,1],format='mixed').dt.year
counts=year.value_counts().reindex(range(1996,2026),fill_value=0)
def trend(label,x,y):
    x=np.asarray(x,float);y=np.asarray(y,float);x=x-x.mean()
    slope=x@y/(x@x)
    null=np.array([x@rng.permutation(y)/(x@x) for _ in range(10000)])
    p=(1+(abs(null)>=abs(slope)).sum())/10001
    return [label,10*slope,p,min(1,5*p),p<.01]
tests=[trend('annual_count',counts.index,counts.values)]
for i in (7,8,3,2):tests.append(trend(c.columns[i],year,c.iloc[:,i]))
pd.DataFrame(tests,columns=['variable','slope_per_decade','permutation_p','bonferroni_p','significant']).to_csv(T/'trends.csv',index=False)
