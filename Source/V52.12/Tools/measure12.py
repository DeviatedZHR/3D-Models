"""Independent, index-matched B3 strain and bidirectional rest skin check."""
import bpy,numpy as np,json
from mathutils.bvhtree import BVHTree
from pathlib import Path
R=Path(__file__).resolve().parents[1]
models={n:dict(np.load(R/'Temp'/f'{n}.npz'))for n in ['B3','T1']}
def part(k,n):
 d=models[k];i=np.flatnonzero(d['ids'][d['part']]==n);t=d['f'];f=t[(t[:,0]>=i[0])&(t[:,0]<=i[-1])]-i[0]
 return d['v'][:,i],f
def skin(a,b):
 p,_=part(a,'0972');q,f=part(b,'0972');tree=BVHTree.FromPolygons(q[0].tolist(),f.tolist(),all_triangles=True)
 d=np.array([tree.find_nearest(v)[-1]for v in p[0]])
 return dict(mean=float(d.mean()),p95=float(np.percentile(d,95)),peak=float(d.max()))
r={};out={}
for k in models:
 ratios=[]
 for n in ['0937','0938','0939','0940','0943','0974','Dress']:
  base,f=part('B3',n);trial,_=part(k,n)
  e=np.unique(np.sort(np.concatenate([f[:,mask]for mask in [(0,1),(1,2),(2,0)]]),axis=1),axis=0)
  x,y,z=base[1,e].mean(1).T;valid=(np.abs(x)>=70)&(np.abs(x)<=200)&(z>=1150)&(z<1390)
  def dist(p):return np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)
  normal=dist(base[1]);mask=valid&(normal>2.)
  ratios.extend((dist(trial[4])[mask]/normal[mask]).tolist())
  assert models[k]['frames'][4]==37
 v=np.asarray(ratios)
 out[k]=dict(n=len(v),above=int((v>2).sum()),percent=float((v>2).mean()*100),p95=float(np.percentile(v,95)),peak=float(v.max()))
r['F37_given_B3_edges']=out
r['F0_skin_mm']={'B3_to_T1':skin('B3','T1'),'T1_to_B3':skin('T1','B3')}
print(r)
(R/'Audit'/'independent.json').write_text(json.dumps(r,indent=1),'utf8')
