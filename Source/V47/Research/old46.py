"""Evaluate V46 in Blender with actual game skinning, geometric BVH queries and two orthographic ray grids."""
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import defaultdict
import numpy as np,json,hashlib
P=Path(__file__).resolve().parent;M=P.parent/'Motion'
D=dict(np.load(P/'Scratch/f46.npz'));bind=D['bind']
clips=np.fromfile(M/'seat.bin','<f4').astype(float).reshape(-1,156,7)
def f(k):return D[str(k)+'faces']
def p(k):return D[str(k)+'pos']
def skin(k,palette):
 if palette is None:return p(k)
 i=D[str(k)+'ids'];w=D[str(k)+'weights']
 a=palette[i];x=p(k)[:,None]-bind[i]
 t=2*np.cross(a[:,:,:3],x)
 return np.sum((x+a[:,:,3:4]*t+np.cross(a[:,:,:3],t)+a[:,:,4:])*w[:,:,None],axis=1)
def transform(x,palette):
 if palette is None:return x
 a=palette[1]
 v=-a[:3];u=x-a[4:];t=np.cross(v,u)*2
 return u+t*a[3]+np.cross(v,t)+bind[1]
def geo(k,palette):
 x=transform(skin(k,palette),palette)*1.e3
 return x,BVHTree.FromPolygons(x,f(k),all_triangles=True)
def loops(F):
 e=np.column_stack((F.ravel(),np.roll(F,1,1).ravel()));E,n=np.unique(np.sort(e,1),axis=0,return_counts=True)
 a=E[n==1];adj=defaultdict(set)
 for i,j in a:adj[i].add(j);adj[j].add(i)
 sets=[]
 while adj:
  i=next(iter(adj));stack={i};seen=set()
  while stack:
   u=stack.pop();seen.add(u)
   if u in adj:stack.update(adj.pop(u)-seen)
  sets.append(sorted(seen))
 return sets
def nearest(x,T):
 h=[T.find_nearest(Vector(i))for i in x];length=np.array([i[3] for i in h])
 return [round(float(i),4) for i in np.percentile(length,[0,50,100])]
def selfcross(T,k):
 pairs=np.asarray(T.overlap(T),dtype=int).reshape(-1,2);pairs=pairs[pairs[:,0]<pairs[:,1]]
 if not len(pairs):return 0
 F=f(k);a,b=pairs.T;return int((~(F[a,:,None]==F[b,None,:]).any((1,2))).sum())
def zone(o):
 k=971;F=f(k);x,t=geo(k,o);s,U=geo(850,o)
 # Cast front and back rays through the pelvis region. Only count rays that meet both objects.
 # Measure projected offsets, not signed Euclidean penetration depth.
 projections={}
 for sign in [1,-1]:
  q=[];m=0
  for a in range(-150,151,5):
   for z in range(785,971,5):
    eye=Vector([a,-450*sign,z]);aim=Vector((0,sign,0))
    A=t.ray_cast(eye,aim,900);B=U.ray_cast(eye,aim,900)
    if B[0] is None:continue
    m+=1
    if A[0] is None:continue
    if int(D['971region'][F[A[2],0]]) in [2,3]:continue
    q.append(B[3]-A[3])
  delta=np.asarray(q)
  projections['front' if sign==1 else 'rear']=dict(pants=m,both=len(delta),over_1mm=int((delta>1.).sum()),over_5mm=int((delta>5.).sum()),max_advance_mm=round(float(delta.max()),4) if len(delta) else None)
 # Local witness: cast along shorts' geometric outward normals, with a 25 mm finite support.
 # Keep forward intersections of similarly oriented surfaces. Exclude top and leg rims.
 triangles=s[f(850)];A,B,C=triangles.transpose(1,0,2)
 normals=np.cross(B-A,C-A);normals/=np.maximum(1.e-9,np.linalg.norm(normals,axis=1)[:,None])
 centroids=triangles.mean(1)
 inner=~np.isin(f(850),np.concatenate(ring[850])).any(1)
 points=[]
 for eye,normal in zip(centroids[inner],normals[inner]):
  ray=t.ray_cast(Vector(eye),Vector(normal),25)
  if ray[0] is None or ray[1].dot(Vector(normal))<.45:continue
  if int(D['971region'][F[ray[2],0]]) not in [4,5,6]:continue
  points.append(ray[3])
 points=np.asarray(points)
 local=dict(tested=int(inner.sum()),outward_gt1=int((points>1).sum()),outward_gt5=int((points>5).sum()),max_outward_mm=round(float(points.max()),4) if len(points)else 0.)
 out=dict(self_pairs=selfcross(t,k),shorts_pairs=len(t.overlap(U)),shell_rays=projections,pants_normal_rays=local,arms={})
 for k,sleeve in [(844,939),(848,938)]:
  v,handT=geo(k,o);b=ring[k][0]
  _,outer=geo(sleeve,o)
  out['arms'][str(k)]=dict(edge_mm=nearest(v[b],t),hand_pairs=len(handT.overlap(t)),sleeve_pairs=len(outer.overlap(t)))
 return out
ring={k:loops(f(k))for k in [559,844,848,849,850,971,959,960,961,962,963,964]}
out={'source_sha256':hashlib.sha256((M/'seat.bin').read_bytes()).hexdigest(),'bind':zone(None),'topology':{},'samples':[]}
for k,L in ring.items():
 v=p(k)*1.e3
 out['topology'][k]=dict(n=len(v),tris=len(f(k)),z_mm=np.round([v[:,2].min(),v[:,2].max()],3).tolist(),open=[dict(edges=len(q),z_mm=np.round([v[q,2].min(),v[q,2].max()],3).tolist())for q in L],max_seam_weight_delta=float(D[str(k)+'seam'].max()) if k!=971 else 0.)
print(out['bind'],flush=True)
for i,a in enumerate(clips,1):
 out['samples'].append(zone(a))
 if i in [5,16,64,87,106,107,117,125]:print(i,out['samples'][-1]['self_pairs'],out['samples'][-1]['shorts_pairs'],flush=True)
(P/'old46.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')

