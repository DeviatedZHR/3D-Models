from pathlib import Path
import numpy as np,json
from mathutils.bvhtree import BVHTree
path=Path(__file__).resolve().parent
def norm(v):return np.linalg.norm(v)
def unit(v):return v/max(1e-5,norm(v))
def ramp(t,a,b):
 q=np.clip((t-a)/(b-a),0,1);return q*q*(3-2*q)
def project(X,tr,n,dist=300.):
 # measured oriented support via the evaluated triangles
 base=X+n*dist
 inv=tuple(-n)
 return max((dist-pt[3]for v in base.tolist() if (pt:=tr.ray_cast(v,inv,dist*1.4))[3]!=None),default=-150)
def solve(d,F):
 pel=d['T'][1:3].mean(0);axis=d['T'][1]-d['T'][2];axis[2]=0;axis=unit(axis);U=np.array([0.,0.,1.]);fw=np.cross(axis,U)
 W=[d['w'+h]-pel for h in 'LR'];P=[d[str(j)]for j in (6,7)];A=[d[str(j)]for j in (8,9)]
 def tr(keys):
  V=[];T=[];i=0
  for k in keys:
   k=str(k);V.append(d[k]);T.append(F[k]+i);i+=len(d[k])
  return BVHTree.FromPolygons(np.vstack(V).tolist(),np.vstack(T).tolist(),all_triangles=True)
 leg=tr([4]);cloth=tr([0,1,2,3]);field=np.zeros((2,3));q=[]
 down=ramp(pel[2],852,770)
 for j,w in enumerate(W):
  h=(1-j*2);x=w@axis*h;y=w@fw;z=w[2]
  side=axis*h
  a=unit(side+.45*np.clip(y/130,-.7,1)*fw)
  if z>365:q.append([0.]*8);continue
  clasp=ramp(x,161,117)*ramp(y,30,73)*ramp(z,20,78)*(1-down)
  lap=down*ramp(y,73,157)*ramp(z,5,81)
  release=down*ramp(y,64,152)*(1-ramp(z,5,81))
  # hand contact normal on garment 
  n=unit(a*(1-clasp-lap-release)+fw*clasp+U*lap+release*unit(fw*1.2+side))
  delta=field[j]
  if lap>.25:
   delta+=lap*max(0,83-x)*side
   delta+=lap*min(52.,max(0.,project(A[j]+delta,cloth,fw)-21))*fw
  arm=P[j]+delta
  lo=project(arm,leg,n)
  cf=project(arm,cloth,n,124 if lap>.45 else 300)
  # protect skin; pressure against material is handed over to the panel solver
  near=project(A[j]+delta,leg,n)
  upper=project(A[j]+delta,cloth,n)
  normal=max(0,lo+7,min(16,cf*.24),near-68)
  normal=max(normal,min(max(0,cf-42),60)*down)
  if clasp>.1:normal=max(normal,clasp*max(0,cf+4))
  if lap>.92:normal=max(lo+4,min(74.,cf+1),-24.)
  if release>.5:normal=max(normal,lo+21)
  bare=min(normal,157.)
  delta+=n*bare
  q.append([x,y,z,clasp,lap,lo,cf,normal])
 if q[0][3]+q[1][3]>.35 and np.linalg.norm(W[0]-W[1])<284:
  # Find the least separating shift for clasped palms in the actor's captured layering.
  from mathutils.kdtree import KDTree
  n=unit(fw*.42+U*.905);a=P[0]+field[0];b=P[1]+field[1]
  M=np.stack([axis,np.cross(n,axis),n],1);a=a@M;b=b@M
  K=KDTree(len(a))
  for i,v in enumerate(a):K.insert((v[0],v[1],0.),i)
  K.balance()
  depth=max((a[i,2]-v[2]-.05*r**2 for v in b for _,i,r in K.find_range((v[0],v[1],0.),5.)),default=-1.)
  d=n*max(0,min(96,depth+5))
  field[1]+=.63*d
  field[0]-=.37*d
  off=max(0,max(project(P[i]+field[i],cloth,fw)+1 for i in range(2)))
  field+=fw*min(40,off)
 for j in range(2):
  # Increase clearance transiently at the change of contact normal on the lap.
  h=1-2*j
  if q[j][1]>86 and down>.05 and q[j][4]<.95:
   n=unit(fw*.95+axis*h+.3*U)
   gap=project(P[j]+field[j],leg,n)
   field[j]+=n*np.clip(10+gap,0,27)*down
 return field,q
def smooth(T,v,first,last):
 tt=np.arange(first,last+1)
 D=np.array([np.interp(tt,T,l) for l in v.reshape(len(T),-1).T]).T
 x=np.arange(-6,7);w=np.exp(-x*x/(2*1.5**2));w/=w.sum();D=np.pad(D,((6,6),(0,0)),mode='edge')
 return np.stack([np.convolve(a,w,'valid')for a in D.T],1).reshape(len(tt),2,3)

def recalc_from_body(s,first,last,stride=1,reference_sample=False):
 r=s.objects['RIG_FEMEND'];B=r.pose.bones
 def sel(n):return next(o for o in s.objects if o.name.startswith(n))
 def P(o):
  e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());X=np.empty((len(e.data.vertices),3),'f')
  e.data.vertices.foreach_get('co',X.ravel());M=np.array(e.matrix_world);return (X@M[:3,:3].T+M[:3,3])*1000
 g=[sel('31 · '+n) for n in ('挂颈内裙','侧裙','钴蓝','下摆')]
 hands=[sel('手掌与前臂.'+ss)for ss in 'LR']
 sleeves=[sel('31 · 阔口袖筒.'+ss)for ss in 'LR']
 extra=[sel(n)for n in ['双腿','31 · 蓝缎飘带']]
 O=g+extra+hands+sleeves
 s.frame_set(1)
 ms=[sel("31 · "+x)for x in ('右叶','左叶','银星胸','斜襟链')]
 O=O+ms;dg=bpy.context.evaluated_depsgraph_get()
 F=[np.asarray([t.vertices[:]for t in o.evaluated_get(dg).data.loop_triangles])for o in O];dg=None
 indices=[]
 for h,o in zip('LR',hands):
  X=P(o);W=np.asarray(B['IK-Wrist.'+h].head)*1000
  mask=(abs(X[:,0])>366) if reference_sample else (np.linalg.norm(X-W,axis=-1)<190)
  indices.append(np.where(mask)[0][::11])
 FF={str(i):v for i,v in enumerate(F)};values=[]
 T=sorted(set(list(range(first,last+1,stride))+[last]))
 for t in T:
  s.frame_set(t)
  X={str(i):(P(o)[indices[i-6]]if i in (6,7)else P(o)).astype('f')for i,o in enumerate(O)}
  for h in 'LR':
   wr=B['IK-Wrist.'+h];X['w'+h]=np.array(wr.head)*1000;X['n'+h]=np.array(wr.matrix)[:3,:3]
  X['T']=np.array([B[k].head for k in ['TORSO-Spine','Thigh.L','Thigh.R','UpperArm.L','UpperArm.R']])*1000
  delta,q=solve(X,FF)
  values.append(delta)
 D=smooth(T,np.array(values),first,last)
 return D

"""Cached contact projection on the calibrated timeline. Use recalc=True for a different clip."""
import bpy,numpy as np
from pathlib import Path
p=Path(__file__).resolve().parent
def apply(s,first=701,last=1276,recalc=False,stride=1):
 r=s.objects['RIG_FEMEND'];old=s.frame_current;s.frame_set(first);B=r.pose.bones
 D=recalc_from_body(s,first,last,stride) if recalc else np.load(p/'controls.npy')[first-701:last-700]
 s.frame_set(first)
 ac=r.animation_data.action
 for i,h in enumerate('LR'):
  w=B['IK-Wrist.'+h]
  K=np.linalg.inv((np.array(w.matrix)@np.linalg.inv(np.array(w.matrix_basis)))[:3,:3])
  d=D[:,i]@K.T*.001
  for l in ac.layers:
   for st in l.strips:
    for g in st.channelbags:
     for c in g.fcurves:
      if c.data_path!='pose.bones["IK-Wrist.'+h+'"].location':continue
      pt=c.keyframe_points;a=np.empty((len(pt),2),'f');pt.foreach_get('co',a.ravel())
      idx=np.round(a[:,0]).astype(int)-first;I=(idx>=0)&(idx<len(D));a[I,1]+=d[idx[I],c.array_index]
      pt.foreach_set('co',a.ravel());c.update()
 sl=r.animation_data.action_slot;r.animation_data.action=None;r.animation_data.action=ac;r.animation_data.action_slot=sl;r.update_tag()
 s.frame_set(old);bpy.context.view_layer.update()
 return {'peak_mm':np.linalg.norm(D,axis=2).max(0).tolist()}
