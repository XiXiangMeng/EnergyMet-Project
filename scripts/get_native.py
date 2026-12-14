"""Download only the instantaneous 10 m U/V GRIB records. Requires curl."""
from pathlib import Path
import csv,subprocess,datetime,concurrent.futures,sys
root=Path(__file__).resolve().parents[1]
cache=Path(sys.argv[1] if len(sys.argv)>1 else 'grib_cache')
cache.mkdir(exist_ok=True)
rows=list(csv.DictReader((root/'docs/forecast_request.csv').open()))
def get(r):
 t=datetime.datetime.fromisoformat(r['initialize_UTC']);lead=int(r['lead_hours'])
 assert t+datetime.timedelta(hours=lead)==datetime.datetime.fromisoformat(r['valid_UTC'])
 key=f'hrrr.{t:%Y%m%d}/conus/hrrr.t{t:%H}z.wrfsfcf{lead:02}.grib2'
 file=cache/key.replace('/','_')
 if file.exists():return
 for host in ['https://noaa-hrrr-bdp-pds.s3.amazonaws.com/','https://storage.googleapis.com/high-resolution-rapid-refresh/','https://noaa-hrrr-bdp-pds.s3.us-east-1.amazonaws.com/']:
  url=host+key
  try:
   curl=['curl','-fsSL','--max-time','60']
   idx=subprocess.check_output(curl+[url+'.idx']).decode().splitlines()
   def loc(k):
    return next(i for i,s in enumerate(idx) if f':d={t:%Y%m%d%H}:{k}:10 m above ground:{lead} hour fcst:' in s)
   i=loc('UGRD');assert loc('VGRD')==i+1
   start,mid,end=[int(s.split(':')[1]) for s in idx[i:i+3]]
   data=subprocess.check_output(curl+['--max-filesize',str(end-start),'-r',f'{start}-{end-1}',url])
   assert len(data)==end-start and data[:4]==data[mid-start:mid-start+4]==b'GRIB' and data[-4:]==b'7777'
   file.with_suffix('.txt').write_text(url+'\n'+'\n'.join(idx[i:i+3]))
   file.write_bytes(data)
   print('OK',file.name,flush=True);return
  except Exception as e:print('retry',key,repr(e),flush=True)
 print('FAILED',key,flush=True)
with concurrent.futures.ThreadPoolExecutor(8) as pool:list(pool.map(get,rows))
