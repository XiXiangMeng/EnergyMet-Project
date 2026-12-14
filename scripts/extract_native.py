"""Use GDAL CLI to verify time metadata and sample the nearest native grid cell."""
from pathlib import Path
import csv,subprocess,datetime,sys,hashlib,json,re,math,concurrent.futures
root=Path(__file__).resolve().parents[1]
cache=Path(sys.argv[1] if len(sys.argv)>1 else 'grib_cache')
rows=list(csv.DictReader((root/'docs/forecast_request.csv').open()))
def read(r):
 t=datetime.datetime.fromisoformat(r['initialize_UTC']).replace(tzinfo=datetime.timezone.utc)
 lead=int(r['lead_hours'])
 file=cache/f'hrrr.{t:%Y%m%d}_conus_hrrr.t{t:%H}z.wrfsfcf{lead:02}.grib2'
 assert file.exists(),file
 meta=json.loads(subprocess.check_output(['gdalinfo','-json',file]))
 assert len(meta['bands'])==2
 for b,k in zip(meta['bands'],['UGRD','VGRD']):
  m=b['metadata']['']
  assert m['GRIB_ELEMENT']==k and m['GRIB_SHORT_NAME']=='10-HTGL' and m['GRIB_UNIT']=='[m/s]'
  assert int(m['GRIB_REF_TIME'])==int(t.timestamp()) and int(m['GRIB_FORECAST_SECONDS'])==lead*3600
  assert int(m['GRIB_VALID_TIME'])==int(t.timestamp())+lead*3600
 info=subprocess.check_output(['gdallocationinfo','-wgs84',file,r['lon'],r['lat']],text=True)
 col,row=re.search(r'Location: \((\d+)P,(\d+)L\)',info).groups()
 u,v=map(float,re.findall(r'Value: (\S+)',info))
 assert 0<=math.hypot(u,v)<100
 r.pop('status')
 return dict(**r,grid_col=col,grid_row_from_north=row,u=u,v=v,speed_mps=math.hypot(u,v),url=file.with_suffix('.txt').read_text().splitlines()[0],uv_sha256=hashlib.sha256(file.read_bytes()).hexdigest())
with concurrent.futures.ThreadPoolExecutor(4) as p:data=list(p.map(read,rows))
with (root/'data/raw/models/native_hrrr.csv').open('w') as f:
 w=csv.DictWriter(f,fieldnames=data[0]);w.writeheader();w.writerows(data)
