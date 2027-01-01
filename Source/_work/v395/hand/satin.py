"""Small contact proxy for the two neckerchief tails and the blue streamer.
The pose is resolved in the chest transport frame. At each sample evaluate
a bank of compliant bending, lateral and folding modes against the actual
skinned arms, cuffs and torso panels. Temporal path selection with a discrete
minimum-energy objective precedes short filtered projection of the residual.
The solve is layered on the V39 inertial result, with fixed brooch anchors.
"""
from pathlib import Path
from mathutils.bvhtree import BVHTree
import bpy,numpy as np,time,json
def world(o):
 e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel());W=np.array(e.matrix_world)
 return 1000*(a@W[:3,:3].T+W[:3,3])
def curve(o,D,title,times,value):
 if not o.data.shape_keys:o.shape_key_add(name='Basis',from_mix=False)
 base=o.data.shape_keys.key_blocks[0]
 k=o.shape_key_add(name='39.5 · '+title,from_mix=False)
 k.slider_min=-5;k.slider_max=5;k.value=0
 X=np.empty((len(base.data),3),'f');base.data.foreach_get('co',X.ravel())
 k.data.foreach_set('co',(X+D@np.linalg.inv(np.array(o.matrix_world)[:3,:3]).T*.001).astype('f').ravel())
 k.keyframe_insert('value',frame=int(times[0])-1)
 k.keyframe_insert('value',frame=int(times[-1])+1)
 ad=k.id_data.animation_data
 fc=next(c for l in ad.action.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves if c.data_path==k.path_from_id('value'))
 p=fc.keyframe_points;p.add(len(times))
 p.foreach_set('co',np.c_[[times[0]-1,*times,times[-1]+1],[0.,*value,0.]].astype('f').ravel())
 for pt in p:pt.interpolation='LINEAR'
 fc.update()
def apply(s,first=701,last=1276,stride=1,tid=None,diagnose=False):
 start=time.perf_counter();old=s.frame_current
 T=np.arange(first,last+1,stride)if tid is None else np.array(tid)
 select=lambda n:next(o for o in s.objects if o.name.startswith(n))
 names=['31 · 挂颈内裙','31 · 侧裙','31 · 钴蓝','31 · 下摆','手掌与前臂.L','手掌与前臂.R','31 · 阔口袖筒.L','31 · 阔口袖筒.R','31 · 右叶','31 · 左叶','31 · 蓝缎']
 O=[select(x)for x in names]
 r=s.objects['RIG_FEMEND'];bone=lambda:np.array(r.matrix_world@r.pose.bones['V36-Rigid-Chest'].matrix)
 s.frame_set(1)
 dg=bpy.context.evaluated_depsgraph_get()
 F=[np.array([t.vertices[:]for t in o.evaluated_get(dg).data.loop_triangles])for o in O];fl=[f.tolist()for f in F]
 W0=bone();R=np.linalg.inv(W0[:3,:3])
 initial=[world(o)for o in O]
 def tree(X,i):return BVHTree.FromPolygons(X.tolist(),fl[i],all_triangles=True)
 modes=[];candidates=[]
 for j,o in enumerate(O[8:]):
  x=initial[8+j];z=x[:,2]
  f=np.clip((1255-z)/(1255-z.min()),0,1)
  # tangent-continuous bending at the pin. Transverse compression tapers toward free ends.
  u=f**1.23;skew=u*(1-u)*3.
  M=np.stack([u[:,None]*(e*50)for e in np.eye(3)]+[skew[:,None]*np.array([0.,50.,0.])])
  modes.append(M)
  sign=1 if j!=1 else -1
  c=[[0,0,0,0]]
  for dy in [3,-3,7,-7,13,-13,21,-21,30,-30,40,-42,54,-55]:
   c.append([0,dy,0,.32*dy])
  for mag in [10,21,32,44,58,76]:
   for dy in (0,mag*.45,-mag*.52):
    c.append([sign*mag*.78,dy,mag*(.68 if j==2 else .33),-.19*mag])
    if j==2:
     c.append([-mag*.73,dy,-mag*.2,.08*mag])
    c.append([sign*mag*.34,dy,mag*.89,-.31*mag])
  if j<2:c=[a for a in c if np.linalg.norm(a)<55]
  for amount in (12.,26.,39.):
   for pressure in (-amount,.6*amount):
    c.extend([[sign*amount*.55,0.,amount*.75,pressure],[sign*amount*.81,pressure*.6,amount*.52,pressure],[0.,pressure*.45,0.,pressure]])
    if j==2:c.append([amount,pressure*.7,amount*1.15,pressure*.68])
  cand=np.array(c)/50
  candidates.append(cand)
 singles=[[]for j in modes];before=[];ids=[8,9,10]
 def fits(A,B,r=0):return (A.max(0)+r>=B.min(0)).all()and(B.max(0)+r>=A.min(0)).all()
 for ii,fr in enumerate(T):
  s.frame_set(int(fr));mat=bone()[:3,:3]@R
  X=[world(o)for o in O]
  bounds=[(q.min(0),q.max(0))for q in X]
  Z={}
  def query(i,j,a):
   if j not in Z:Z[j]=tree(X[j],j)
   return a.overlap(Z[j])
  for i in ids:
   j=i-8
   tests=[h for h in range(8) if fits(X[i],X[h],73)]
   if i==10:tests+=[8,9]
   Y=X[i];tr=tree(Y,i);raw=[len(query(i,h,tr))for h in tests if fits(Y,X[h])]
   c=candidates[j];scores=np.zeros((len(c),3))
   def assess(a,q):
    occ=np.zeros(3)
    lo=q.min(0);hi=q.max(0)
    for h in tests:
     if (lo>bounds[h][1]).any() or (hi<bounds[h][0]).any():continue
     cut=query(i,h,a)
     if not cut:continue
     k=0 if h<4 else 1 if h<8 else 2
     occ[k]+=len(cut)
    return occ
   scores[0]=assess(tr,Y)
   if any(raw):
    trans=np.einsum('aq,qnz->anz',c,modes[j])@mat.T
    for m in range(1,len(c)):
     q=Y+trans[m]
     scores[m]=assess(tree(q,i),q)
   singles[j].append(scores)
  if diagnose or fr%30==0:print('satin',fr,[(a[-1][0].astype(int).tolist(),a[-1].sum(1).min())for a in singles],round(time.perf_counter()-start,1),flush=True)
 report=[]
 for j,(cost,can,M) in enumerate(zip(singles,candidates,modes)):
  cost=np.stack(cost);A=can*50
  energy=np.sum(A*A,1)**.5
  weight=cost@np.array([3.4,1.,1.4])
  penalty=np.where(weight>0,540+130*np.sqrt(weight),0)
  on=weight[:,0]>0
  local=np.convolve(np.pad(on,(3,3)),np.ones(7),'valid')>0
  B=penalty+energy[None,:]**1.27*.44+(~on[:,None])*energy[None,:]*.55
  B[~local,1:]+=15000
  trn=np.sum((A[:,None]-A[None,:])**2,-1)*.41
  prev=[np.arange(len(can))];c=B[0]
  for a in B[1:]:
   score=c[:,None]+trn
   prev.append(score.argmin(0));c=a+score.min(0)
  sel=[int(c.argmin())]
  for idx in prev[:0:-1]:sel.append(int(idx[sel[-1]]))
  sel=np.array(sel[::-1]);v=can[sel]
  if diagnose:
   print(j,'before',cost[:,0].astype(int).tolist(),'choices',np.round(A[sel]).astype(int).tolist(),'after',cost[np.arange(len(T)),sel].astype(int).tolist(),flush=True)
  else:
   v2=np.stack([np.convolve(np.pad(a,(2,2)),[.06,.21,.46,.21,.06],'valid')for a in v.T],axis=1)
   # Use the smoother envelope when it doesn't visibly diverge from the admissible set.
   blend=np.where(on,.55,1.)[:,None]
   v=v+blend*(v2-v)
   if stride>1:
    X=np.arange(first,last+1);v=np.stack([np.interp(X,T,w)for w in v.T],axis=1)
   for k,d in enumerate(M):
    if np.max(abs(v[:,k]))>1e-7:curve(O[8+j],d,('侧滑','受压','回折','弧顶')[k],np.arange(first,last+1),v[:,k])
  report.append(dict(piece=O[j+8].name,frames_used=T[on].tolist(),before=cost[:,0].astype(int).tolist(),predicted=cost[np.arange(len(T)),sel].astype(int).tolist(),mm=(v*50).round(4).tolist()))
 for o in O[8:11]:
  o.data.shape_keys.update_tag();o.data.update()
 s.frame_set(old);bpy.context.view_layer.update()
 (Path(__file__).parent/('satin_test.json'if diagnose else 'satin.json')).write_text(json.dumps(report,ensure_ascii=False),'utf8')
 return dict(active=[len(x['frames_used'])for x in report],max_tip_mm=[np.round(np.linalg.norm(np.array(x['mm'])[:,:3],axis=1).max(),3) for x in report])
if __name__=='__main__':
 import sys
 path=Path(__file__).resolve().parent
 args=sys.argv[sys.argv.index('--')+1:];bpy.ops.wm.open_mainfile(filepath=str(path.parent/(args[0]+'.blend')),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
 if 'produce' in args:
  print('BEGINS',flush=True)
  print(apply(s),flush=True)
  s.frame_set(701);bpy.context.preferences.filepaths.save_version=0
  bpy.ops.wm.save_as_mainfile(filepath=str(path.parent/'satin.blend'),relative_remap=False,compress=True)
 else:print(apply(s,tid=[740,798,812,825,836,844,851,864,876,891,915,920,941,944,1000,1045,1051,1056,1060,1065,1192],diagnose=True),flush=True)
