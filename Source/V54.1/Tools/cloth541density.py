"""Final F171 registration check, Blender payload must pass cloth541final.py first."""
from pathlib import Path
import numpy as np, json,hashlib
R=Path(__file__).resolve().parents[1]
get=lambda p:json.loads((R/p).read_text('utf8'))
hash_value=hashlib.sha256(next((R/'Blender').glob('*.blend')).read_bytes()).hexdigest()
d=get('Audit/cloth541final.json')
assert hash_value==d['sha256']
def stats(p,xy):
 a=p[:,1:]-p[:,0:1];b=xy[:,1:]-xy[:,0:1]
 area=.5*np.linalg.norm(np.cross(a[:,0],a[:,1]),axis=1)
 uvarea=.5*np.linalg.det(b)
 def percent(v,w):
  v=v.ravel();w=w.ravel()
  i=np.argsort(v);cdf=np.cumsum(w[i])/w.sum()
  return np.interp([.01,.05,.5,.95,.99],cdf,v[i]).round(6).tolist()
 ratio=np.linalg.norm(xy-np.roll(xy,1,axis=1),axis=2)/np.linalg.norm(p-np.roll(p,1,axis=1),axis=2)
 return dict(triangles=len(p),geometry_mm2=round(area.sum(),3),inverted_or_collapsed=int((uvarea<=0).sum()),physical_edge_scale_area_weighted=percent(ratio,area.repeat(3)),physical_area_scale_area_weighted=percent(uvarea/area,area),physical_edge_scale_min_max=[ratio.min(),ratio.max()],area_share_outside_half_to_double_edge_scale_percent=round(float(100*area[((ratio>2)|(ratio<.5)).any(1)].sum()/area.sum()),5))
out={'sha256':hash_value,'method':'F171. Compare length mapped in nominal yarn millimetres with geometric edge length. Area-weighted first, fifth, fiftieth, ninety-fifth and ninety-ninth percentiles. The independent 2K UV layer drives local masks on both main cloth pieces. Actual repeat rate is controlled separately by the grain vector on 11 cloth pieces and by the lapel atlas for 0937. Edge scale extremes include sub-millimetre triangles.'}
for k in d:
 if k=='sha256':continue
 g=np.load(R/f'Temp/clothFormal_{k}.npz');f=g['idx'];p=g['p'][g['li']][f]
 chartkey=d[k].get('atlas_tag',k);c=np.load(R/f'Temp/clothUV_{chartkey}.npz')
 uv=c['uv'][f].astype('d')
 mm=uv*float(c['res'])/float(c['ppm'])
 flow=(np.load(R/'Tools/fitWeave.npz' if k=='0940' and d[k].get('static_fit') else R/f'Tools/static{k}.npz' if d[k].get('static_fit') else R/f'Temp/clothFlow_{chartkey}.npz')['attribute'][f][:,:,:2].astype('d')*float(c['res'])/float(c['ppm']) if k!='0937' else mm)
 out[k]={'atlas_fraction':float(.5*np.linalg.det(uv[:,1:]-uv[:,0:1]).sum()),'grain_scale':stats(p,flow)}
 if k in ('Dress','0940'):
  o=get('../V54/Audit/packing.json')[k]
  out[k]['atlas_fraction_A1']=o['uv_area']
  out[k]['mask_pixels_mm_A1']=o['pixel_per_mm']
  out[k]['mask_pixels_mm_B1']=float(c['ppm'])
 if k=='Dress':out[k]['yoke_grain_only']=stats(p[18593:],flow[18593:])
 if k in ('0941','0942') and chartkey.startswith('CF'):
  cut=f.min(1)>=len(np.load(R/f'Temp/cloth_{k}.npz')['li'])
  out[k]['prior_face_grain_only']=stats(p[~cut],flow[~cut])
  out[k]['fold_grain_only']=stats(p[cut],flow[cut])
 x=out[k]['grain_scale']
 print(k,x['physical_edge_scale_area_weighted'],x['inverted_or_collapsed'],x['area_share_outside_half_to_double_edge_scale_percent'])
(R/'Audit/cloth541density.json').write_text(json.dumps(out,indent=1),'utf8')
