"""Plot verified U.S. Census boundaries in Conus Albers with the five test sites."""
import json
import numpy as np,pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pyproj import Transformer
from pathlib import Path
R=Path(__file__).resolve().parents[1]
def run():
    features=json.loads((R/'data/reference/census_conus_states.geojson').read_text())['features'];p=Transformer.from_crs('EPSG:4326','EPSG:5070',always_xy=True);f,ax=plt.subplots(figsize=(12,6.4));allxy=[]
    for feat in features:
        g=feat['geometry'];parts=[g['coordinates']] if g['type']=='Polygon' else g['coordinates']
        for part in parts:
            for ring in part:
                q=np.array(ring);x,y=p.transform(q[:,0],q[:,1]);allxy.append(np.column_stack([x,y]));ax.fill(x,y,color='#F5F9FD',ec='#8196A8',lw=.5,zorder=1)
    c=pd.read_csv(R/'data/raw/Table_S1_Derechos_NEXRAD.csv');yr=pd.to_datetime(c.iloc[:,1],format='mixed').dt.year
    for year,col in [(1996,'#0072CE'),(2006,'#D4A000'),(2016,'#25854A')]:
        a=c[yr.between(year,year+9)];x,y=p.transform(a['Start Longitude (Degrees)'].values,a['Start Latitude (Degrees)'].values);ax.scatter(x,y,s=18,c=col,label=f'{year}–{year+9} ({len(a)} events)',zorder=3)
    sites=[('FSD',43.5769,-96.7536),('DSM',41.534,-93.663),('PIA',40.6675,-89.6839),('BMI',40.4771,-88.9159),('SPI',39.8447,-89.6839)]
    for site,lat,lon in sites:
        x,y=p.transform(lon,lat);ax.scatter(x,y,c='#111111',marker='^',s=27,zorder=5,label='Validation stations' if site=='FSD' else None)
    q=np.concatenate(allxy);mn=q.min(axis=0);mx=q.max(axis=0);W,H,pad=850,452,20;s=min((W-2*pad)/(mx[0]-mn[0]),(H-2*pad)/(mx[1]-mn[1]));cx,cy=(mn+mx)/2
    ax.set(xlim=(cx-W/(2*s),cx+W/(2*s)),ylim=(cy-H/(2*s),cy+H/(2*s)),aspect='equal',title='Derecho start locations and five validation stations, 1996–2025');ax.axis('off');ax.legend(loc='lower left',frameon=False);f.tight_layout()
    out=R/'results/figures/B_geographic_distribution';out.mkdir(exist_ok=True,parents=True)
    for ext in ['png','svg']:f.savefig(out/('all_three_decades_and_analysis_stations.'+ext),dpi=220,bbox_inches='tight')
    plt.close(f)
if __name__=='__main__':run()
