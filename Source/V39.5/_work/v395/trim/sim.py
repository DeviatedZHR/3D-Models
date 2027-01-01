import bpy,sys,numpy as np,runpy,json,time
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils import Matrix,Vector
from math import sin,cos,radians as d
v=Path(__file__).resolve().parent
def load():
 bpy.ops.wm.open_mainfile(filepath=str(v.parent/'base.blend'),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda q:q.name);bpy.context.window.scene=s;s.frame_set(1);return s
def pos(o,ev=True):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()) if ev else o;mesh=e.data
 pp=np.empty((len(mesh.vertices),3),'f');mesh.vertices.foreach_get('co',pp.ravel())
 W=np.array(e.matrix_world)
 return (pp@W[:3,:3].T+W[:3,3])*1000
def faces(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());return [f.vertices[:]for f in e.data.loop_triangles]
names=['31 · 肩部翻领与兜帽','31 · 钴蓝开襟与后腰','31 · 挂颈内裙与裙摆','31 · 右叶 · 双折领巾','31 · 左叶 · 双折领巾','31 · 蓝缎飘带','31 · 银星胸针与穿环','31 · 白色内袖.L','31 · 阔口袖筒.L','31 · 连肩长袖.L','31 · 袖箍与星扣.L','手掌与前臂.L']
def tree(o):return BVHTree.FromPolygons(pos(o).tolist(),faces(o),all_triangles=True)
def normal(a):return a/max(np.linalg.norm(a),1.e-9)

# Kelvin-Voigt first bending modes in transported frames.
# mass kg, tangent stiffness N/m, viscous ratio, acceleration & g gain,
# air area * drag coefficient m2, maximum lateral and outward travel mm.
params={
 'right':(.013,7.8,.53,.65,.63,.0075,7.,7.),
 'left':(.016,7.3,.58,.61,.66,.0096,9.,9.),
 'streamer':(.011,5.7,.46,.69,.60,.0098,11.,10.),
 'cuffL':(.030,33.,.62,.53,.53,.012,4.5,4.5),
 'cuffR':(.032,34.,.64,.53,.54,.012,4.5,4.5)}
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def mk(o,name,Q):
 # Store modes as relative displacements, in mm in A frame.
 if not o.data.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
 base=o.data.shape_keys.key_blocks[0]
 k=o.shape_key_add(name='39 · '+name,from_mix=False)
 k.slider_min=-1;k.slider_max=1;k.value=0.
 X=np.empty((len(base.data),3),'f');base.data.foreach_get('co',X.ravel())
 k.data.foreach_set('co',(X+Q@np.linalg.inv(np.array(o.matrix_world)[:3,:3]).T*.001).astype('f').ravel())
 return k
def write(k,T,val):
 k.value=0;k.keyframe_insert('value',frame=T[0]-1)
 k.keyframe_insert('value',frame=T[-1]+1)
 ad=k.id_data.animation_data
 fc=next(c for l in ad.action.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves if c.data_path==k.path_from_id('value'))
 p=fc.keyframe_points;p.add(len(T))
 p.foreach_set('co',np.c_[[T[0]-1,*T,T[-1]+1],[0.,*val,0.]].astype('f').ravel())
 for pt in p:pt.interpolation='LINEAR'
 fc.update()
def tree0(P,F):return BVHTree.FromPolygons(P.tolist(),F,all_triangles=True)
def integrate(tag,x,v,R,acc,wind,fps):
 m,k,zeta,inertia,gain,a,ax,ay=params[tag]
 lim=np.array([ax,ay])*.001
 # pre-loaded equilibrium at neutral orientation under local gravity.
 g=np.array([0.,0.,-9.81]);w=wind@R
 F=0.61*a*w*np.linalg.norm(w)+m*(gain*(g@R-g)-inertia*(acc@R))
 force=F[:2];c=2*zeta*np.sqrt(m*k);h=1./(fps*8)
 for sub in range(8):
  v+=h*(force-c*v-k*x)/m;x+=v*h
  if np.any(abs(x)>lim):
   v[abs(x)>lim]*=-.14;x=np.clip(x,-lim,lim)
 return x,v
def apply(s,env):
 start=time.time();s.frame_set(1)
 T=list(range(env['start'],env['end']+1));fps=env['fps']
 names2=names[:11]+[n[:-1]+'R' for n in names[7:11]]
 O=[s.objects[n] for n in names2]
 B=s.objects['RIG_FEMEND']
 def bone(n):return np.array(B.matrix_world@B.pose.bones[n].matrix)
 F=[faces(o) for o in O]
 P0=[pos(o) for o in O]
 I=[3,4,5,8,12]; tags=list(params)
 bones=['V36-Rigid-Chest']*3+['V36-Rigid-Forearm_2.'+side for side in 'LR']
 inverse=[np.linalg.inv(bone(n)[:3,:3]) for n in bones]
 modes=[];weights=[];kn=[];sleeve=[];ks=[]
 for i,t in enumerate(I):
  X=P0[t]
  if i<=2:
   z=X[:,2];w=np.clip((1244-z)/(1244-z.min()),0,1)**1.6 if i<2 else np.clip((1220-z)/(1220-z.min()),0,1)**1.7
   # Root and brooch remain stationary. Add a modest twist toward the free edge.
   w=w*(.93+.07*smooth(abs(X[:,0])/80))
   D=np.stack([w[:,None]*a for a in np.eye(3)[:2]])
  else:
   side='LR'[i-3];H=bone('DEF-Wrist.'+side)[:3,3]*1000
   axis=normal(H-bone('DEF-Forearm_2.'+side)[:3,3]*1000)
   long=P0[t+1];r=long-H;A=r@axis;r-=A[:,None]*axis;dst=np.linalg.norm(r,axis=1)

   tx=tree0(X,F[t]);dstc=np.array([tx.find_nearest(q)[3]for q in long])
   support=smooth((A+112)/31)*smooth((41.-dst)/10.)*smooth((dstc-4.)/8.)
   E=6.6*support[:,None]*r/dst[:,None];sleeve.append(E)
   ks.append(mk(O[t+1],'内袖空间 · '+side,E))
   tr=[tree0(P0[j],F[j])for j in (t-1,t+1,t+2)]
   space=np.array([min(y.find_nearest(q)[3]for y in tr)for q in X])
   w=smooth((space-7.)/15.)*smooth(((X-H)@axis+101)/66)
   D=np.stack([w[:,None]*a for a in np.eye(3)[:2]])
  w2=w**3;weights.append(w2/w2.sum());modes.append(D)
  kn.append([mk(O[t],nm,D[q]*params[tags[i]][-2+q]) for q,nm in enumerate(['侧弯','前后弯'])])
 fp=env['root']/'trim/dynamics.json'
 if env.get('cached',False):
  report=json.loads(fp.read_text(encoding='utf-8'))
  assert report['frames']==T and report['tags']==tags and report['params']=={k:list(v) for k,v in params.items()},'Dynamics cache does not match preset'
  cum=np.array(report['travel_mm']);control=np.array(report['lining']);coll=report['contact']
  for i,tag in enumerate(tags):
   for j,k in enumerate(kn[i]):write(k,T,cum[:,i,j]/params[tag][-2+j])
  for i,k in enumerate(ks):write(k,T,control[:,i])
  s.frame_set(T[0]);return dict(params=params,peak_mm=np.abs(cum).max(axis=0).tolist(),contact=np.max(coll,axis=0).tolist(),sleeve_peak_mm=(control.max(axis=0)*6.6).tolist(),settle_mm=float(np.max(np.abs(cum[-1]))))

 x=np.zeros((5,2));vel=x.copy();cum=[];last=None;lastv=np.zeros((5,3));coll=[];control=[];wout=[]
 for index,f in enumerate(T):
  s.frame_set(f);U=[np.array(bone(n)[:3,:3])@inv for n,inv in zip(bones,inverse)]
  P=[pos(o) for o in O]
  pt=np.array([weights[i]@P[t] for i,t in enumerate(I)])*.001
  speed=(pt-last)*fps if last is not None else np.zeros_like(pt);acc=(speed-lastv)*fps;last=pt;lastv=speed
  wind=np.array(env['wind'](f),float)
  for i in range(5):
   x[i],vel[i]=integrate(tags[i],x[i],vel[i],U[i],acc[i],wind,fps)
  # Project the cuff opening out of the white lining in its current frame.
  cr=[];hits=[]
  for i,t in enumerate(I[3:]):
   tr=tree0(P[t-1],F[t-1]);q=P[t+1]
   def overlap(g):return len(tr.overlap(tree0(q+g*(sleeve[i]@U[3+i].T),F[t+1])))
   count=overlap(0.);a=0.
   if count:
    b=0.;a=1.
    for _ in range(5):
     c=(a+b)*.5
     if overlap(c):b=c
     else:a=c
    a=min(1.,a+.07)
   hits.extend([count,overlap(a)]);cr.append(a)
  control.append(cr)
  # One-sided cloth contact and separation. The streamer is behind the right fold.
  C=tree0(P[1],F[1]);inner=tree0(P[2],F[2]);flaps=[]
  for i,t in enumerate(I[:3]):
   def here(xx):
    off=np.einsum('a,aij->ij',xx*1000,modes[i])@U[i].T
    return tree0(P[t]+off,F[t])
   if i<2:
    if x[i,1]>.00045:x[i,1]=.00045;vel[i,1]=min(0.,vel[i,1])
    z=here(x[i]);flaps.append(z)
   else:
    if x[i,1]>.00045:x[i,1]=.00045;vel[i,1]=min(0.,vel[i,1])
    z=here(x[i])
    count=len(z.overlap(C))+len(z.overlap(inner))+sum(len(z.overlap(l))for l in flaps)
    if count:
     cand=x[i].copy()
     # closest nonintersecting offset in local normal; penalize lateral change.
     for plus in (-.0012,.0012,-.0024,.0024,-.0036,.0036,-.0048,.0048,-.006,.006,-.008,.008):
      cand[1]=x[i,1]+plus
      if abs(cand[1])>.010:continue
      z2=here(cand)
      if not (z2.overlap(C)or z2.overlap(inner)or any(z2.overlap(l) for l in flaps)):
       z=z2;x[i]=cand;vel[i,1]=0.;break
    # The sleeve rim can contact the trailing strip when the elbow folds.
    for h,a in enumerate([8,12]):
     if np.linalg.norm(P[a].mean(axis=0)-P[t][-1])>183:continue
     cuff=tree0(P[a]+np.einsum('a,aij->ij',x[h+3]*1000,modes[h+3])@U[h+3].T,F[a])
     if z.overlap(cuff):
      cand=x[i].copy()
      for push in [2.,3.,4.,5.,6.,7.,8.,9.,10.]:
       cand[0]=np.clip(x[i,0]+(-1 if h==0 else 1)*push*.001,-.011,.011)
       z2=here(cand)
       if not(z2.overlap(cuff) or z2.overlap(C) or z2.overlap(inner) or any(z2.overlap(l)for l in flaps)):
        z=z2;x[i]=cand;vel[i,0]=0.;break
    hits.extend([count,len(z.overlap(C)),len(z.overlap(inner)),sum(len(z.overlap(l))for l in flaps)])
  coll.append(hits)
  cum.append(x.copy()*1000)

  if index%100==0: print('trim',f,round(time.time()-start,1),hits,flush=True)
 cum=np.array(cum);control=np.array(control)
 for i,tag in enumerate(tags):
  for j,k in enumerate(kn[i]):write(k,T,cum[:,i,j]/params[tag][-2+j])
 # Forward/backward speed envelope for the soft fold compression.
 for i,k in enumerate(ks):
  a=control[:,i]
  for j in range(1,len(T)):a[j]=max(a[j],a[j-1]*.69)
  for j in range(len(T)-2,-1,-1):a[j]=max(a[j],a[j+1]*.69)
  a[a<1.e-4]=0.;a[:1]=0.;write(k,T,a)
 report=dict(params=params,unit='kg, N/m, damping_ratio, inertia, gravity, CdA m2, travel x & y in mm',tags=tags,frames=T,travel_mm=cum.tolist(),lining=control.tolist(),contact=coll)
 (env['root']/'trim/dynamics.json').write_text(json.dumps(report,ensure_ascii=False,indent=1),'utf8')
 s.frame_set(T[0]);return dict(params=params,peak_mm=np.abs(cum).max(axis=0).tolist(),contact=np.max(coll,axis=0).tolist(),sleeve_peak_mm=(control.max(axis=0)*6.6).tolist(),settle_mm=float(np.max(np.abs(cum[-1]))))

