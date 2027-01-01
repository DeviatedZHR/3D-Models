import sys
from collar541map import *
import json
d=dict(np.load(T/'collar0.npz'))
V=np.load(T/'collartrial.npz')['out'];F=d['0937_f']
def test(d):
 r={}
 for angle in [-70,-58,-45,-39,-32,-20,0,20,32,39,45,58,70]:
  for el in [25,40,43,50,60,72]:
   lab,p,ix=ray(d,angle,el,1350.,360.,720)
   ids=lab==0;skin=p[ids];x,y,z=skin.T;mask=(np.abs(x)>65)&(y<0)&(z<1315)&(z>1230)
   r[f'{angle}/{el}']=[int(mask.sum()),int(ids.sum()),float(z[np.abs(x)>65].min(initial=1500))]
 return r
out={}
for name,mesh in [('A1',d['0937_p']),('trial',V[171])]:
 q=d.copy();q['0937_p']=mesh
 results=test(q);out[name]=results
 print(name,results['39/40'],results['58/43'],sum(h[0]for h in results.values()),[(k,v[0])for k,v in results.items()if v[0]>0],flush=True)
(R/'Audit/collarAngles.json').write_text(json.dumps(out),'utf8')

