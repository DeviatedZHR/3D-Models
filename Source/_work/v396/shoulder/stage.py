"""Armhole strain corrector. Solve an upper-bound distance-projection field across welded UV seams,
with soft tangential regularization and fixed mount hardware, then convert the projected displacements
back through the actual evaluated Blender skin Jacobian. No change to topology or rig constraints."""
import bpy,numpy as np,json
from pathlib import Path
def X(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel());M=np.array(e.matrix_world)
 return (a@M[:3,:3].T+M[:3,3])*1000.
def coords(o):
 a=np.empty((len(o.data.vertices),3),'f');o.data.vertices.foreach_get('co',a.ravel());return a
def ramp(x):
 t=np.clip(x,0.,1.);return t*t*(3-2*t)
def length(x):return np.sqrt(np.sum(x*x,axis=1)).clip(1.e-7)
def apply(s,start=None,end=None,report=None):
 old=s.frame_current;r=s.objects['RIG_FEMEND'];ac=r.animation_data.action
 a=int(start);z=int(end)
 f=next((f for l in ac.layers for st in l.strips for bg in st.channelbags for f in bg.fcurves if 'ShoulderSticky.L' in f.data_path),None)
 if f is None:return {}
 seq=np.arange(a,z+1);env=np.array([1-f.evaluate(float(t))for t in seq])
 use=seq[env>.01];T=use[::4].tolist()
 if len(T)<2:return {}
 if use[-1]-T[-1]>2:T.append(int(use[-1]))
 sel=lambda n:next(o for o in s.objects if o.name.startswith(n))
 obs=[sel(n)for n in ('35 · 肩缝','31 · 连肩长袖.L')]
 # No modifications to collar or body. Exact matches along adjacent panels are fixed.
 s.frame_set(1)
 A=np.vstack([X(o)for o in obs]);base=[coords(o)for o in obs]
 for o,basis in zip(obs,base):
  if not o.data.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
  o.data.shape_keys.key_blocks[0].data.foreach_get('co',basis.ravel())
 N=np.cumsum([0]+list(map(len,base)));n=len(A)
 edges=np.vstack([np.array([e.vertices[:]for e in o.data.edges])+N[i]for i,o in enumerate(obs)])
 F=np.vstack([X(sel(q))for q in ('31 · 钴蓝','31 · 肩部翻领')]);L=X(sel('视频补件 · 白色三角肩章'))
 def nearest(P):
  return np.concatenate([lengthlocal(a,P)for a in np.array_split(A,19)])
 def lengthlocal(a,P):
  return np.sqrt(((a[:,None]-P[None])**2).sum(-1).min(1))
 # Duplicate-index weld map, inferred only from coincident vertices.
 from mathutils.kdtree import KDTree
 kdt=KDTree(n)
 for i,v in enumerate(A):kdt.insert(v,i)
 kdt.balance()
 labels=np.array([min([i]+[int(j)for _,j,d in kdt.find_range(v,.06)])for i,v in enumerate(A)])
 _,u,m=np.unique(labels,return_index=True,return_inverse=True);m=m.reshape(-1)
 Xrest=A[u];x,y,h=Xrest.T
 edge=np.unique(np.sort(m[edges],axis=1),axis=0)
 edge=edge[edge[:,0]!=edge[:,1]]
 ll=length(Xrest[edge[:,0]]-Xrest[edge[:,1]])
 W0=ramp((A[:,0]-64)/31)*ramp((A[:,2]-1130)/58)*ramp((255-A[:,0])/42)*ramp(nearest(F)/3)*ramp((nearest(L)-5)/14)
 W=np.ones(len(u));np.minimum.at(W,m,W0)
 active=(W[edge[:,0]]+W[edge[:,1]])>.002
 i,j=edge[active].T;target=ll[active];l=len(u)
 deg=np.bincount(np.r_[i,j],minlength=l).clip(1)
 def scat(diff):
  return np.stack([np.bincount(i,weights=q,minlength=l)-np.bincount(j,weights=q,minlength=l)for q in diff.T],1)
 