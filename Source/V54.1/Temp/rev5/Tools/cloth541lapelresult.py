from pathlib import Path
import numpy as np,json
R=Path(__file__).resolve().parents[1]
d=np.load(R/'Temp/cloth_G0937.npz');f=d['idx'];pts=d['p'][d['li']];inds=d['li'][f];l=np.linalg.norm(pts[f]-pts[np.roll(f,-1,1)],axis=2);res={}
for tag in ('G0937',):
 c=np.load(R/('Temp/clothUV_'+tag+'.npz'));t=c['uv']*1024/c['ppm'];lt=np.linalg.norm(t[f]-t[np.roll(f,-1,1)],axis=2)
 stats=np.percentile((lt/l)[l>.2],[0,1,5,50,95,99,100])
 i,j=np.argwhere((inds==223)&(np.roll(inds,-1,1)==225))[0]
 vals={'quantiles_uv_vs_physical':stats.tolist(),'physical_223_225':float(l[i,j]),'uv_223_225':float(lt[i,j]),'min_ratio':float((lt/l).min()),'max_ratio':float((lt/l).max())}
 print(vals);res['after']=vals
(R/'Audit/cloth541lapel.json').write_text(json.dumps(res,indent=1),'utf8')
a=dict(np.load(R/'Temp/clothUV_G0937.npz'));a['old']=155;np.savez(R/'Temp/clothUV_0937.npz',**a)
b=json.loads((R/'Audit/clothUV_G0937.json').read_text());b['previous']=155
(R/'Audit/clothUV_0937.json').write_text(json.dumps(b,indent=1),'utf8')

