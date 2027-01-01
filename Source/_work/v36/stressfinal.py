import bpy,math,json,sys,numpy as np
from pathlib import Path
from mathutils.bvhtree import BVHTree
from mathutils.geometry import intersect_ray_tri
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p/'candidate.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s
R=s.objects['RIG_FEMEND'];out={}
def get(o):
 a=o.evaluated_get(bpy.context.evaluated_depsgraph_get());M=np.array(a.matrix_world)
 v=a.data.vertices;P=np.empty((len(v),3),'f');v.foreach_get('co',P.ravel());return (P@M[:3,:3].T+M[:3,3])*1000.
s.frame_set(1)
obs=[o for o in s.objects if o.name.startswith(('35 · 肩缝','31 · ','视频补件'))and not o.hide_render]
A={o.name:get(o)for o in obs}
edges={o.name:np.array([e.vertices[:]for e in o.data.edges])for o in obs}
def measure(P,E):
 return np.linalg.norm(P[E[:,0]]-P[E[:,1]],axis=1)
angles={}
for f in [1,25,40,55,70,85,97,109,123,137,149,161,169,191,201,207,221,245,259,273,291,311,325,345,369,385]:
 s.frame_set(f);frame={}
 for o in obs:
  n=o.name;e=edges[n];a=measure(A[n],e);X=get(o);b=measure(X,e)
  keep=a>.5
  if not keep.any():continue
  ratio=b[keep]/a[keep]
  row={'percentile_1_5_50_95_99':np.percentile(ratio,[1,5,50,95,99]).round(4).tolist(),'edges':len(ratio),'double':int((ratio>=2).sum()),'half':int((ratio<=.5).sum())}
  for extreme,idx in [('long',ratio.argmax()),('short',ratio.argmin())]:
   j=np.where(keep)[0][idx];row[extreme]=dict(index=int(j),vertices=e[j].tolist(),initial_mm=round(float(a[j]),4),measured_mm=round(float(b[j]),4),midpoint_A=A[n][e[j]].mean(0).round(2).tolist(),midpoint_f=X[e[j]].mean(0).round(2).tolist())
  frame[n]=row
 out[f]=frame
 angles[f]={}
 for lr in 'LR':
  q=R.pose.bones
  elbow=q['DEF-Forearm_1.'+lr].head;wrist=q['DEF-Wrist.'+lr].head;shoulder=q['DEF-UpperArm_1.'+lr].head
  knee=q['DEF-Knee_1.'+lr].head;foot=q['DEF-Foot.'+lr].head;hip=q['DEF-Thigh_1.'+lr].head
  angles[f][lr]=[math.degrees((elbow-shoulder).angle(wrist-elbow)),math.degrees((knee-hip).angle(foot-knee)),float(foot.z*1000)]
(p/'stress.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
(p/'angles.json').write_text(json.dumps(angles,ensure_ascii=False),'utf8')
for f in [55,85,109,123,149,345,369]:print(f,np.round(angles[f]['L'],2))
for n,t in out[85].items():
 if t['double']or t['half']:print(n,t['percentile_1_5_50_95_99'],t['double'],t['half'],t['edges'],t['long'])
