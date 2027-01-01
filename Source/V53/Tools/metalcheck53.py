"""Check raw BVH self intersections against point-on-edge distance in mm."""
import sys,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent))
from hits53 import BVHTree,A,T
def pair(a,b):
 d=b-np.roll(b,1,axis=0);y=a[:,None]-b[None]
 t=np.clip((y*d[None]).sum(-1)/np.maximum(.00000001,(d*d).sum(-1))[None],-1.,0.)
 return float(np.linalg.norm(y-t[:,:,None]*d[None],axis=-1).min())
def check(k):
 d=dict(np.load(T/f'{k}.npz'));v=np.load(T/f'film{k}.npy',mmap_mode='r');fs=np.load(T/f'tris{k}.npy',mmap_mode='r')
 out={}
 for n in ['0955','0956']:
  lab=d['ids'][d['part']];ii=np.flatnonzero(lab==n)
  rows=out[n]=[]
  for j in range(171):
   p=np.asarray(v[j,ii],dtype='d')
   x=fs[j];f=x[lab[x[:,0]]==n]-ii[0]
   b=BVHTree.FromPolygons((p*.001).tolist(),f.tolist(),all_triangles=True)
   for i,l in b.overlap(b):
    if i>=l:continue
    a,c=p[f[i]],p[f[l]]
    if np.linalg.norm(a[:,None]-c[None],axis=2).min()<=.002:continue
    rows.append([j,f[i].tolist(),f[l].tolist(),round(min(pair(a,c),pair(c,a)),7)])
  print(k,n,len(rows),sum(r[-1]>.002 for r in rows),rows[:3],flush=True)
 return out
res={k:check(k)for k in ['P3','P2','P1','P0']}
(A/'metalseams16.json').write_text(json.dumps(dict(fields=['frame','triangle_a','triangle_b','minimum_point_to_edge_mm'],trials=res),separators=(',',':')),'utf8')
