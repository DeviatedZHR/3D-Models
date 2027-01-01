"""Rebuild flow and short-range visibility from bind geometry in Blender's Python."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from model import *
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import math
from time import time
t0=time()
summary={}
attrs=np.frombuffer(buf,'i1',4*m['n'],at(5)).reshape(-1,4)/127
out=np.zeros((m['n'],4),'uint8')
def unit(x):return x/np.maximum(1e-12,np.linalg.norm(x,axis=-1,keepdims=True))
def tree(slots):
 tris=np.concatenate([sets[s]for s in slots])
 return BVHTree.FromPolygons(P[:,:3].tolist(),tris.tolist(),all_triangles=True)
hair=tree([47,48,49])
neck=tree([40,47,48,49,10,11,12,13,14,15,16,17,18,19])
# Uniform equal-area directions evaluated in the hemisphere of each vertex.
rays=[]
for i in range(98):
 z=1-2*(i+.5)/98;r=math.sqrt(1-z*z);phi=i*2.39996323
 rays.append(Vector((r*math.cos(phi),r*math.sin(phi),z)))
cloth=tree([10,11,12,13,14,15,16,17,18,19,20,21,26,27,28,29,33,37,43])
for slot in [47,48,49,40,43,10,11,12,13,14,16,17,18,19,20,21,26,27,28,29]:
 tris=sets[slot]
 I=np.unique(tris)
 if slot==43:I=I[(I<51939)&(P[I,2]>1.25)]
 if slot==40:I=I[P[I,2]>1.43]
 tr=neck if slot==43 else hair
 if slot<40:tr=cloth
 D=.028 if slot!=43 else .061
 if slot<40:D=.018
 h=slot in [47,48,49]
 n=unit(N[I])
 assert np.min(np.linalg.norm(n,axis=1))>.8
 # Primary flow is the V derivative. Repair degenerate islands with gravity tangent.
 b=np.cross(n,attrs[I,:3])*attrs[I,3:4]
 seed=unit(P[I,:3]-[.013,.018,1.699]);seed[:,2]-=.62
 f=unit(seed-n*np.sum(seed*n,axis=1,keepdims=True))
 b*=np.where(np.sum(b*f,axis=1,keepdims=True)<0,-1,1)
 good=(np.linalg.norm(b,axis=1)>.5)&(np.abs((b*f).sum(1))>.4)&(slot!=49)
 v=unit(np.where(good[:,None],b*.68+f*.32,f))
 orig=np.zeros((len(I),4));orig[:,:3]=v
 for a,i in enumerate(I):
  if slot==40 and P[i,2]<1.471:continue
  pos=Vector(P[i,:3]);normal=Vector(n[a])
  pos+=normal*.00065
  w=0;occ=0
  for ray in rays:
   s=normal.dot(ray)
   if s<.04:continue
   if not h and slot>=40:s*=max(0,ray.z+.4)
   w+=s
   d=tr.ray_cast(pos,ray,D)[3]
   if d is not None:occ+=s*(1-d/D)**.68
  orig[a,3]=occ/max(.001,w)
 # Average attributes only along incident edges and same-position UV splits.
 e=np.unique(np.sort(np.stack([tris.ravel(),np.roll(tris,1,1).ravel()],1),axis=1),axis=0)
 r=np.full(m['n'],-1);r[I]=np.arange(len(I));e=r[e];e=e[np.all(e>=0,axis=1)]
 x,y=np.vstack([e,e[:,::-1]]).T
 weight=np.clip((n[x]*n[y]).sum(1),0,1)
 a=np.bincount(x,weights=weight,minlength=len(I))[:,None]
 _,groups=np.unique(np.rint(P[I,:3]*1e5),axis=0,return_inverse=True);groups=groups.ravel()
 for j in range(4 if h else 6):
  q=np.zeros_like(orig);np.add.at(q,x,orig[y]*weight[:,None])
  orig=(orig*3+q)/(a+3)
  orig[:,3]=np.bincount(groups,weights=orig[:,3])[groups]/np.bincount(groups)[groups]
 out[I,:3]=np.rint(127.5*(unit(orig[:,:3])+1)) if h else 128
 out[I,3]=np.round(np.clip(orig[:,3]*295.,0,255))
 uv=P[tris,3:5];a=uv[:,1]-uv[:,0];b=uv[:,2]-uv[:,0]
 summary[slot]={'vertices':len(I),'triangles':len(tris),'degenerateUV':int((abs(a[:,0]*b[:,1]-a[:,1]*b[:,0])<1e-11).sum()),'normalLength':np.percentile(np.linalg.norm(N[I],axis=1),[0,50,100]).tolist(),'alignedFlow':int(good.sum()),'occlusion':np.percentile(out[I,3],[0,25,50,75,95,100]).tolist()}
 print(slot,summary[slot],time()-t0,flush=True)
(dst/'surface.gz').write_bytes(gzip.compress(out.tobytes(),9,mtime=0))
(base/'Review/flow.json').write_text(json.dumps(summary,indent=2))

