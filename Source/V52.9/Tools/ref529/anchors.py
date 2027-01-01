"""Track original near-surface witnesses on the same sleeve triangles through all 37 frames."""
from pathlib import Path
import numpy as np,json
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
from mathutils import Vector
T=Path(__file__).resolve().parent;D=T.parents[1]/'Temp/ref'
out={}
for k in 'DX':
 d=dict(np.load(D/f'{k}.npz'));seq=dict(np.load(D/f'{k}seq.npz'))
 f=d['f'];p=d['p'];w=d['ws'];mm=d['part'][f[:,0]];n=d['n']
 bi=d['ids'][np.arange(len(p)),w.argmax(1)]
 out[k]={}
 for id in ([85] if k=='D' else [85,83]):
  which=59 if id==85 else 33
  inds=np.where(bi==id)[0];assert (w[inds].max(1)==1.).all()
  sf=f[(mm>=10)&(mm<=13)&(np.isin(bi[f],[which,which+1,which+2,which+3]).sum(axis=1)>=2)]
  v=seq['v'][0]
  tree=BVHTree.FromPolygons(v.tolist(),sf.tolist(),all_triangles=True)
  near=[]
  for ix in inds:
   a,b,c,h=tree.find_nearest(v[ix])
   near.append((h,ix,sf[c],a))
  first=sorted(near,key=lambda u:u[0])[:30]
  dist={}
  for frame,q in zip(seq['f'],seq['v']):
   anchors=[]
   for _,i,t,pt in first:
    at=barycentric_transform(pt,*[Vector(x)for x in v[t]],*[Vector(x)for x in q[t]])
    anchors.append(np.linalg.norm(np.array(at)-q[i]))
   dist[int(frame)]=np.percentile(anchors,[25,50,75]).round(4).tolist()
  out[k][str(n[id])]=dict(nearest_sample=30,target_triangles=len(sf),Q25_Q50_Q75=dist,max_median_mm=max(v[1]for v in dist.values()))
  print(k,n[id],len(sf),dist[1],dist[37],max(v[1]for v in dist.values()))
(D/'anchors.json').write_text(json.dumps(out,indent=1),'utf8')

