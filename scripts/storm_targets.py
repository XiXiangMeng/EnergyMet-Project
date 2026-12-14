"""Evaluate local mean speed and sampled peak separately on matched UTC hours."""
from pathlib import Path
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
START={'FSD':'2022-07-05 19:00','DSM':'2020-08-10 13:00','SPI':'2023-06-29 14:00'}
def run():
    rows=[]
    for site,start in START.items():
        df=pd.read_csv(ROOT/f'data/processed/hourly/{site}_recomputed.csv',parse_dates=['UTC']).set_index('UTC')
        x=df.loc[pd.date_range(start,periods=7,freq='h'),['OBS_mean60','ERA5','HRRR']]
        assert x.notna().all().all()
        obs=x.OBS_mean60
        for series in x:
            y=x[series]
            rows.append(dict(site=site,series=series,mean=y.mean(),peak=y.max(),peak_UTC=y.idxmax(),mean_error=y.mean()-obs.mean(),peak_error=y.max()-obs.max(),peak_lag_h=(y.idxmax()-obs.idxmax()).total_seconds()/3600,mae=(y-obs).abs().mean(),rmse=((y-obs)**2).mean()**0.5))
    result=pd.DataFrame(rows)
    result.to_csv(ROOT/'results/tables/storm_targets.csv',index=False)
    errors=result[result.series!='OBS_mean60']
    summary=errors.groupby('series')[['mean_error','peak_error']].agg(lambda x: x.abs().mean())
    summary.to_csv(ROOT/'results/tables/three_case_absolute_errors.csv')
    return result
if __name__=='__main__': print(run().round(3).to_string(index=False))
