import urllib.request,urllib.parse,concurrent.futures,pathlib,json
P=pathlib.Path(__file__).parent
jobs=[('DSM','2020-08-08','2020-08-13'),('MIW','2020-08-08','2020-08-13'),('CID','2020-08-08','2020-08-13'),('SPI','2023-06-27','2023-07-02'),('DEC','2023-06-27','2023-07-02'),('IND','2023-06-27','2023-07-02')]
def get(j):
 s,a,b=j;aa=a.split('-');bb=b.split('-');p=[('station',s),('data','sknt'),('data','gust'),('year1',aa[0]),('month1',aa[1]),('day1',aa[2]),('year2',bb[0]),('month2',bb[1]),('day2',bb[2]),('tz','Etc/UTC'),('format','onlycomma'),('latlon','yes'),('elev','no'),('missing','M'),('trace','T'),('direct','no'),('report_type','1'),('report_type','2'),('report_type','3'),('report_type','4')];u='https://mesonet.agron.iastate.edu/cgi-bin/request/asos.py?'+urllib.parse.urlencode(p)
 try:
  raw=urllib.request.urlopen(u,timeout=90).read();(P/(s+'.csv')).write_bytes(raw);return {'station':s,'url':u,'bytes':len(raw)}
 except Exception as e:return {'station':s,'error':str(e)}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:r=list(ex.map(get,jobs))
(P/'requests.json').write_text(json.dumps(r,indent=2));print(r)
