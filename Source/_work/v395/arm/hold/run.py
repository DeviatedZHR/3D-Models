"""Out-of-sample deformation audit. Blender 5.3 --disable-autoexec -P run.py -- B.blend [wavefull turnleft sit32 rise32]"""
import bpy,json,sys,runpy,math,numpy as np
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Euler
from pathlib import Path
p=Path(__file__).resolve().parent;v=p.parents[1];q=v.parent/'v385'
args=sys.argv[sys.argv.index('--')+1:]
src=Path(args[0]).resolve() if args else q/'B.blend'
def module(n):return runpy.run_path(str(v/(n+'.py')))
def keys(ac):return {(c.data_path,c.array_index):c for l in ac.layers for st in l.strips for g in st.channelbags for c in g.fcurves}
def track(s,name):
 r=s.objects['RIG_FEMEND'];an=r.animation_data
 ac=next(a for a in bpy.data.actions if a.name.startswith('38.5 B')and a.name.endswith('/ '+name))
 # Calibration sample from neutral A, not one of the scored motion frames.
 footref=next(a for a in bpy.data.actions if a.name.startswith('38.5 C')and a.name.endswith('/ '+name))
 first=911 if name in ('sit32','rise32') else 701
 last=first+round(ac.frame_range[1]-ac.frame_range[0])
 ref=keys(an.action);act=ac.copy();act.name='39.5 D · validation · '+name
 for k,c in keys(act).items():
  for pt in c.keyframe_points:pt.co.x+=first-701
  c.keyframe_points.insert(1,ref[k].evaluate(1));c.update()
 an.action=act;an.action_slot=act.slots[0];r.update_tag();s.frame_start=first;s.frame_end=last;s.frame_set(first)
 return first,last,act,footref
def select(s,n):return next(o for o in s.objects if o.name.startswith(n))
def samples(s,first,last,name):
 rig=s.objects['RIG_FEMEND'];B=rig.pose.bones
 O=[select(s,t)for t in ['31 · 连肩长袖.L','31 · 连肩长袖.R','31 · 阔口袖筒.L','31 · 阔口袖筒.R','手掌与前臂.L','手掌与前臂.R','31 · 肩部翻领','31 · 钴蓝','31 · 挂颈内裙','31 · 侧裙','双腿','35 · 安全','银发 · 11 主体','S_actor_endminf_face','38 · 座垫','31 · 皮鞋.L · 鞋底','31 · 皮鞋.R · 鞋底']]
 D=bpy.context.evaluated_depsgraph_get()
 def geo(o):
  e=o.evaluated_get(D);a=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',a.ravel());M=np.array(e.matrix_world)
  return (a@M[:3,:3].T+M[:3,3])*1000.
 F={}
 for j,o in enumerate(O):
  if j==12:continue
  e=o.evaluated_get(D);tt=e.data.loop_triangles;ff=np.empty((len(tt),3),'i');tt.foreach_get('vertices',ff.ravel());F[j]=ff.tolist()
 J=['Wrist.L','Wrist.R','UpperArm.L','UpperArm.R','Forearm.L','Forearm.R','Thigh.L','Thigh.R','Chest','Neck']
 out={}
 for f in range(first,last+1):
  s.frame_set(f);Q=np.array([B[k].head[:]for k in J])*1000
  W={j:geo(o)for j,o in enumerate(O)if j!=12}
  T={};cuts={}
  def tree(j):
   if j not in T:T[j]=BVHTree.FromPolygons(W[j].tolist(),F[j],all_triangles=True)
   return T[j]
  def add(a,n):
   if n:cuts[a]=cuts.get(a,0)+n
  bound={j:(x.min(0),x.max(0))for j,x in W.items()}
  def compare(label,left,right):
   for i in left:
    for j in right:
     if np.any(bound[i][0]>bound[j][1])or np.any(bound[i][1]<bound[j][0]):continue
     add(label,len(tree(i).overlap(tree(j))))
  compare('hand_clothing',[4,5],[7,8,9]);compare('cuff_clothing',[2,3],[7,8,9]);compare('hand_leg',[4,5],[10,11])
  compare('leg_skirt',[10,11],[7,8,9]);compare('face_upper',[13],[0,1,2,3,4,5,6])
  if name in ('sit32','rise32'):compare('chair',[14],[7,8,9,10,11])
  if name=='wavefull' or max(Q[:2,2])>Q[9,2]-90:
   H=BVHTree.FromObject(O[12],D);M=np.array(O[12].evaluated_get(D).matrix_world.inverted())
   for j in range(7):
    if bound[j][1][2]<Q[9,2]-185:continue
    treej=BVHTree.FromPolygons((W[j]@M[:3,:3].T*.001+M[:3,3]).tolist(),F[j],all_triangles=True)
    add('hair_upper',len(H.overlap(treej)))
  out[f]=dict(j=Q.round(5).tolist(),cuts=cuts,soles=[round(float(W[j][:,2].min()),3)for j in (15,16)],follow=round(float(B['Properties_Character_Human']['ShoulderSticky.L']),5))
  if f%30==0:print('progress',name,f,cuts,flush=True)
 return out
def report(out):
 A=np.stack([d['j']for d in out.values()]);H=A[:,9]-A[:,6:8].mean(1)
 return dict(contacts={k:sum(d['cuts'].get(k,0)>0 for d in out.values()) for k in sorted(set(k for d in out.values()for k in d['cuts']))},height=float((A[:,0,2]-A[:,2,2]).max()),trunk=float(np.degrees(np.arctan2(-H[:,1],H[:,2])).max()),foot_min=[round(float(x),3)for x in np.min([d['soles']for d in out.values()],axis=0)])
def run(name):
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 s=min(bpy.data.scenes,key=lambda m:m.name);bpy.context.window.scene=s
 first,last,ac,footref=track(s,name);set0=samples(s,first,last,name)
 print('B',name,first,last,report(set0),flush=True)
 meta={}
 if name in ('wavefull','turnleft'):
  bank=keys(footref)
  for k,c in keys(ac).items():
   if 'IK-Foot.' in k[0]:
    for z in c.keyframe_points:
     if z.co.x>=701:z.co.y=bank[k].evaluate(z.co.x)
    c.update()
  r=s.objects['RIG_FEMEND'];slot=r.animation_data.action_slot;r.animation_data.action=None;r.animation_data.action=ac;r.animation_data.action_slot=slot;r.update_tag()
  module('lap/garments')['adapt'](s,{name:[first,last]})
 else:module('lap/adapt')['apply'](s)
 meta['shoulder']=module('arm/adapt')['apply'](s,first,last)
 meta['pressure']=module('arm/compress')['apply'](s,first,last)
 meta['hands']=module('hand/adapt')['apply'](s,first,last,recalc=True)
 print('D prepare',name,meta,flush=True)
 s.frame_set(first);bpy.context.preferences.filepaths.save_version=0
 bpy.ops.wm.save_as_mainfile(filepath=str(p/(name+'.blend')),compress=True,relative_remap=False)
 set1=samples(s,first,last,name)
 raw=np.array([d['j']for d in set0.values()]);fit=np.array([d['j']for d in set1.values()])
 delta=np.linalg.norm(fit-raw,axis=2)
 res=dict(name=name,first=first,last=last,count=len(raw),meta=meta,B=report(set0),D=report(set1),delta_max_mm=delta.max(0).round(5).tolist(),delta_avg_mm=delta.mean(0).round(5).tolist(),joints=['Wrist.L','Wrist.R','UpperArm.L','UpperArm.R','Forearm.L','Forearm.R','Thigh.L','Thigh.R','Chest','Neck'])
 print('D',name,res['D'],flush=True)
 (p/(name+'.json')).write_text(json.dumps(dict(summary=res,B=set0,D=set1),default=float,indent=1,ensure_ascii=False),'utf8')
for name in (args[1:]or ['wavefull','turnleft','sit32','rise32']):run(name)
