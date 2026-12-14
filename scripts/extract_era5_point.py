"""Optional: python scripts/extract_era5_point.py input.nc LAT LON output.csv"""
import argparse
import numpy as np
import xarray as xr
p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('latitude',type=float);p.add_argument('longitude',type=float);p.add_argument('output');a=p.parse_args()
with xr.open_dataset(a.input) as d:
    lon=a.longitude%360 if float(d.longitude.max())>180 else a.longitude
    q=d.sel(latitude=a.latitude,longitude=lon,method='nearest');s=np.hypot(q.u10,q.v10).to_series().rename('ERA5');s.to_csv(a.output,index_label='UTC');print('Grid',float(q.latitude),float(q.longitude),'rows',len(s))
