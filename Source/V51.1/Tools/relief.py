"""Local interfold thickness adjustment. Keep original IDs, same-location split vertices, and the shoulder seam pinned."""
from pathlib import Path
import sys, json, numpy as np
from mathutils.bvhtree import BVHTree
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).parent))
from cross import *
parts=(940,944,946,974)
link=np.load(D.parent/"V50.1/Blender/bridge.npz")
pairs=[(i,i) for i in parts]+[(944,946),(944,940),(946,940)]
B=src('B')
def collect(p):
 trees={i:BVHTree.FromPolygons((p[i]*.001).tolist(),F[i].tolist(),all_triangles=True) for i in parts}
 found=[]
 for i,j in pairs:
  a=np.array([(f,h)for f,h in trees[i].overlap(trees[j]) if i!=j or f<h],int).reshape(-1,2)
  if not len(a):continue
  if i==j:
   x,y=a.T
   ds=p[i][F[i][x]][:,:,None,:]-p[i][F[i][y]][:,None,:,:]
   a=a[np.min((ds*ds).sum(3),axis=(1,2))>4e-6]
  found.extend([(i,j,int(g),int(h))for g,h in a])
 return sorted(found)
def axis(u,v,refa,refb):
 x=u-np.roll(u,1,axis=0);y=v-np.roll(v,1,axis=0)
 n=np.vstack([np.cross(x[0],x[1]),np.cross(y[0],y[1]),np.cross(x[:,None,:],y[None,:,:]).reshape(-1,3)])
 n=n[np.linalg.norm(n,axis=1)>1e-7]
 n/=np.linalg.norm(n,axis=1)[:,None]
 n=np.concatenate((n,-n),0)
 off=(v@n.T).min(0)-(u@n.T).max(0)
 prev=(refb@n.T).min(0)-(refa@n.T).max(0)
 # Choose a nearby separating plane. Preserve order at pre-existing close faces.
 rank=off+.13*np.clip(prev,-6,1)
 return n[np.argmax(rank)]
def resolve(v):
 p=src(v);old={i:p[i].copy()for i in parts}
 dup={}
 for i in parts:
  nodes=B[i]
  groups={}
  for j,r in enumerate(nodes):groups.setdefault(tuple(np.round(r,3)),[]).append(j)
  dup[i]={j:ids for ids in groups.values() for j in ids}
 report=[]
 constraints={}
 for loop in range(10):
  hits=collect(p);report.append(len(hits))
  if not hits:break
  for key in hits:
   i,j,g,h=key;a,b=F[i][g],F[j][h]
   constraints[key]=axis(p[i][a],p[j][b],B[i][a],B[j][b])
  for it in range(6):
   for key,n in constraints.items():
    i,j,g,h=key;a,b=F[i][g],F[j][h]
    x=p[i][a]@n;y=p[j][b]@n
    u=x.max();w=y.min()
    need=u-w+.085
    if need<.0001:continue
    for ix,vv,amt in ((i,a,-np.maximum(0,x-u+.51*need)),(j,b,np.maximum(0,w-y+.51*need))):
     for ii,shift in zip(vv,amt):
      if shift!=0 and not (ix==974 and ii==32):p[ix][dup[ix][ii]]+=n*shift
  for i in parts:p[i]=(p[i]*.001).astype('f').astype(float)*1e3
 # Matched shoulder/lining anchors move with the surface they are sewn to.
 for a,j,n in link['anchors974']:
  if np.linalg.norm(p[974][a]-old[974][a])>1e-4:
   ids=np.linalg.norm(B[j]-B[j][n],axis=1)<.002
   p[j][ids]=p[974][a]
  else:p[974][a]=p[j][n]
 for a,j,n in link['anchors975']:p[975][a]=p[j][n]
 assert max(np.linalg.norm(p[i][j]-p[k][n]) for i,j,k,n in link['joined'])<.002
 stats={str(i):dict(max_mm=float(np.linalg.norm(p[i]-old[i],axis=1).max()),moved=int((np.linalg.norm(p[i]-old[i],axis=1)>.0003).sum()))for i in parts}
 print(v,report,stats)
 assert max(d['max_mm']for d in stats.values())<5
 np.savez_compressed(T/('fit-'+v+'.npz'),**{f'Game_{i:04d}':(q*.001).astype('f') for i,q in p.items()})
 return dict(stats=stats,pairs=report)
(D/'Audit/relief.json').write_text(json.dumps({v:resolve(v)for v in '123'},indent=1),'utf8')
