"""Measure the evaluated sole surface and PMX seat load over the CMU sequence."""
from pathlib import Path
import bpy,sys,numpy as np,json
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(p.parent/(args[0]+'.blend')),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
def sel(n):return next(o for o in s.objects if o.name.startswith(n))
def P(o):
 m=o.evaluated_get(bpy.context.evaluated_depsgraph_get())
 w=np.array(m.matrix_world)
 a=np.empty((len(m.data.vertices),3),'f');m.data.vertices.foreach_get('co',a.ravel())
 return (a@w[:3,:3].T+w[:3,3])*1000
r=s.objects['RIG_FEMEND'];s.frame_set(1)
if len(args)>1:
 import runpy
 runpy.run_path(str(p/'patch.py'))['apply'](s)
sole=[sel('31 · 皮鞋.'+side+' · 鞋底')for side in 'LR']
seat=sel('38 · 座垫')
pants=sel('35 · 安全')
dress=[sel('31 · '+n) for n in ('挂颈内裙','侧裙','钴蓝','下摆')]
objects=[seat,pants,sel('双腿')]+dress
faces=[[list(t.vertices) for t in ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data.loop_triangles] for ob in objects]
def tree(X,F):return BVHTree.FromPolygons(X.tolist(),F,all_triangles=True)
out={};last=None
for t in range(879,1106):
 s.frame_set(t)
 S=[P(o)for o in sole]
 n={'min_z':[round(float(a[:,2].min()),3)for a in S],'contact_xy':[],'flat_xy':[],'ankles':np.round(np.array([r.pose.bones['IK-Foot.'+k].head[:]for k in 'LR'])*1000,2).tolist()}
 if last:
  for a,b in zip(last,S):
   mask=(abs(a[:,2])<=3.)&(abs(b[:,2])<=3.)
   d=np.linalg.norm(a[mask,:2]-b[mask,:2],axis=-1)
   n['contact_xy'].append(round(float(d.max()),3)if len(d)else None)
   n['flat_xy'].append(round(float(np.median(d)),3)if len(d)and np.linalg.norm(np.ptp(a[mask,:2],axis=0))>=90 else None)
 last=S
 if 920<=t<=1059:
  X=[P(o)for o in objects]
  T=tree(X[0],faces[0])
  n['hits']={objects[j].name:k for j in range(1,len(objects)) if (k:=len(T.overlap(tree(X[j],faces[j]))))}
  n['top']=float(round(X[0][:,2].max(),3))
  n['seat_gap']=float(round(min(T.find_nearest(v)[3]for v in X[1][X[1][:,2]<=X[1][:,2].min()+3]),3))
 out[t]=n
 if not t%20:print('support',t,n,flush=True)
def report(a,b):
 d=[out[t]for t in range(a,b+1)]
 f=np.array([n['min_z']for n in d]);both=np.min(f,axis=1)
 return {'frames':[a,b],'lowest_mm':f.min(0).tolist(),'highest_mm':f.max(0).tolist(),'peak_either_foot_mm':round(float(both.max()),4),'both_above_3mm':[a+int(q) for q in np.flatnonzero(both>3)],'under_floor_atleast_1mm':[a+int(q) for q in np.flatnonzero(both< -1)],'max_flat_drift_mm':[max([n['flat_xy'][i]for n in d if n['flat_xy'] and n['flat_xy'][i]is not None],default=None)for i in range(2)],'max_near_drift_mm':[max([n['contact_xy'][i]for n in d if n['contact_xy'] and n['contact_xy'][i]is not None],default=None)for i in range(2)]}
rep={'range':report(884,1091),'supported':report(911,1065),'bridge':report(1091,1105),'seat_gap_mm_940_1040_min_med_max':np.percentile([out[q]['seat_gap']for q in range(940,1041)],[0,50,100]).round(3).tolist(),'seat_intersections':{k:n['hits']for k,n in out.items()if n.get('hits')}}
print('SUMMARY',rep,flush=True)
(p/('support_'+args[0]+('_patch'if len(args)>1 else '')+'.json')).write_text(json.dumps(dict(summary=rep,result=out),ensure_ascii=False,indent=1),'utf8')

