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
def apply(scene,start,end,report=None):
 """Use the current V39.5 adaptive shoulder curve as the contact detector.
 Refit only the left waving arm. Apply once in memory before downstream cloth.
 The input interval includes its endpoints. No implicit save or clip-specific masks."""
 s=scene
 old=s.frame_current;r=s.objects['RIG_FEMEND'];ac=r.animation_data.action
 a=int(start);z=int(end)
 f=next((f for l in ac.layers for st in l.strips for bg in st.channelbags for f in bg.fcurves if 'ShoulderSticky.L' in f.data_path),None)
 if f is None:return {}
 seq=np.arange(a,z+1);env=np.array([1-f.evaluate(float(t))for t in seq])
 use=seq[env>.01];T=use[::4].tolist()
 if len(T)<2:return {}
 if use[-1]-T[-1]>2:T.append(int(use[-1]))
 sel=lambda n:next(o for o in s.objects if o.name.startswith(n))
 obs=[sel(n)for n in ('35 · 肩缝','31 · 连肩长袖.L','31 · 钴蓝','31 · 肩部翻领')]
 # Anchor the sewing connections by solving the four panels together.
 s.frame_set(1)
 A=np.vstack([X(o)for o in obs]);base=[coords(o)for o in obs]
 for o,basis in zip(obs,base):
  if o.data.shape_keys and any(k.name.startswith('39.6 · 肩袖应变')for k in o.data.shape_keys.key_blocks):raise RuntimeError('Already applied. Reopen the V39.5 input first.')
  if not o.data.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
  o.data.shape_keys.key_blocks[0].data.foreach_get('co',basis.ravel())
 N=np.cumsum([0]+list(map(len,base)));n=len(A)
 edges=np.vstack([np.array([e.vertices[:]for e in o.data.edges])+N[i]for i,o in enumerate(obs)])
 L=X(sel('视频补件 · 白色三角肩章'))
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
 Xrest=A[u]
 edge=np.unique(np.sort(m[edges],axis=1),axis=0)
 edge=edge[edge[:,0]!=edge[:,1]]
 ll=length(Xrest[edge[:,0]]-Xrest[edge[:,1]])
 W0=ramp((A[:,0]-64)/31)*ramp((A[:,2]-995)/51)*ramp((346-A[:,0])/41)*ramp((nearest(L)-4)/8)
 W0[N[2]:]*=ramp((A[N[2]:,2]-1160)/52)
 W=np.ones(len(u));np.minimum.at(W,m,W0)
 active=(W[edge[:,0]]+W[edge[:,1]])>.002
 i,j=edge[active].T;target=ll[active];l=len(u)
 def scat(diff):
  return np.stack([np.bincount(i,weights=q,minlength=l)-np.bincount(j,weights=q,minlength=l)for q in diff.T],1)
 # Restore a limited fraction of shoulder travel on the previous contact envelope.
 # The original adaptive channel evaluates to one when no shoulder adjustment was needed.
 oldCurve=np.empty((len(f.keyframe_points),2),'f');f.keyframe_points.foreach_get('co',oldCurve.ravel())
 targets={};shoulders={}
 for t in T:
  s.frame_set(int(t));targets[t]=np.vstack([X(o)for o in obs])[u]
  shoulders[t]=np.asarray(r.pose.bones['UpperArm.L'].head)*1000.
 vals=oldCurve.copy();mask=(vals[:,0]>=a)&(vals[:,0]<=z)
 vals[mask,1]+=(1.-vals[mask,1])*.19
 f.keyframe_points.foreach_set('co',vals.ravel());f.update();ac.update_tag();r.update_tag()
 refs=[]
 for o in obs:
  k=o.shape_key_add(name='396_TEMP_CoJac',from_mix=False)
  refs.append(k)
 def solve(t):
  s.frame_set(int(t));Y=np.vstack([X(o)for o in obs]);P=Y[u]
  # Exact armature response to a displacement (linear blend with B-bone and object axes).
  J=[]
  for axis in range(3):
   for o,k,basis in zip(obs,refs,base):
    tmp=basis.copy();tmp[:,axis]+=.001
    k.data.foreach_set('co',tmp.ravel());k.value=1.0;o.data.shape_keys.update_tag();o.data.update()
   bpy.context.view_layer.update()
   J.append(np.vstack([X(o)for o in obs])-Y)
  for o,k in zip(obs,refs):k.value=0.;o.data.shape_keys.update_tag();o.data.update()
  J=np.stack(J,axis=2)
  jac=np.linalg.pinv(J,rcond=.095)
  # keep the rear-medial fold clear of the hair where the shoulder is raised into its volume
  q=np.array(r.pose.bones['UpperArm.L'].head)*1000
  dr=P-q
  moved=np.linalg.norm(q-shoulders[t])
  amp=ramp(env[t-a]/.5)
  anchor=ramp((60-dr[:,0])/35)*ramp((dr[:,2]-22)/30)*ramp((89-np.abs(dr[:,1]))/34)*amp*W
  anchor=np.maximum(anchor,ramp((123-dr[:,0])/46)*ramp((dr[:,2]+25)/42)*ramp((dr[:,1]+28)/28)*amp*W*(u>=N[3]))
  shift=targets[t]-P
  shift[:,2]-=.35*moved
  shift[:,0]+=.15*moved
  # Excess strain is projected onto the preceding sleeve, respecting the rigid attachment island.
  D=shift*anchor[:,None]
  budget=np.select([u<N[1],u<N[2],u<N[3]],[15.,17.,14.],9.)*W
  lim=np.where(u[i]<N[1],1.17,1.21)*target+.24
  cost=np.where(u[i]<N[1],np.clip(160/(target+.4)**2,.5,8.),np.clip(12/(target+.4),.5,4.))
  for loop in range(75):
   now=P+D;vec=now[i]-now[j];dist=length(vec)
   err=np.maximum(0.,dist-lim)
   factor=cost*(1.+np.maximum(err-5.,0.)**2/30.)
   rho=(np.bincount(i,weights=factor,minlength=l)+np.bincount(j,weights=factor,minlength=l)).clip(.1)
   F=scat((vec*(err/dist)[:,None]+.025*(D[i]-D[j]))*factor[:,None])
   D-=.8*(F/rho[:,None]+(.001+.035*(1-W[:,None]))*D)
   D*=np.minimum(1.,budget/length(D))[:,None]
   D+=(shift-D)*anchor[:,None]
  d=np.einsum('nij,nj->ni',jac,D[m])
  d*=np.minimum(1.,24./length(d))[:,None]
  d*=amp
  return d
 Q=np.array([solve(t)for t in T]);out={}
 for o,k in zip(obs,refs):o.shape_key_remove(k)
 s.frame_set(1)
 for no,o in enumerate(obs):
  for n,t in enumerate(T):
   kk=o.shape_key_add(name='39.6 · 肩袖应变 %03d'%n,from_mix=False)
   df=Q[n,N[no]:N[no+1]]*.001
   kk.data.foreach_set('co',np.asarray(base[no]+df,'f').ravel())
   for tau,val in [(T[n-1]if n else max(a-1,t-4),0.),(t,1.),(T[n+1]if n+1<len(T)else min(z+1,t+4),0.)]:
    kk.value=val;kk.keyframe_insert(data_path='value',frame=tau)
  for lay in o.data.shape_keys.animation_data.action.layers:
   for st in lay.strips:
    for bg in st.channelbags:
     for curve in bg.fcurves:
      if '39.6 · 肩袖应变' not in curve.data_path:continue
      for kt in curve.keyframe_points:kt.interpolation='BEZIER';kt.handle_left_type='AUTO_CLAMPED';kt.handle_right_type='AUTO_CLAMPED'
      curve.update()
  o.data.update()
  out[o.name]=[len(T),float(np.max(np.abs(Q[:,N[no]:N[no+1]])))]
 s.frame_set(old)
 if report:Path(report).write_text(json.dumps(out,indent=1,ensure_ascii=False),'utf8')
 return out
