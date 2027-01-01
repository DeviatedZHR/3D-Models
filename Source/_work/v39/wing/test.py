import bpy,sys,runpy,json
from pathlib import Path
from mathutils import Vector, Matrix,Quaternion
from mathutils.bvhtree import BVHTree
import numpy as np
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parents[1]/'v38/master.blend'),use_scripts=False,load_ui=False)
s=min(bpy.data.scenes,key=lambda o:o.name)
bpy.context.window.scene=s
s.frame_set(701)
r=s.objects['RIG_FEMEND']
dg=bpy.context.evaluated_depsgraph_get()
B=r.pose.bones
def P(o):
 e=o.evaluated_get(dg);m=e.data
 x=np.empty(3*len(m.vertices),'f');m.vertices.foreach_get('co',x)
 W=np.array(e.matrix_world);return 1000*(x.reshape(-1,3)@W[:3,:3].T+W[:3,3])
wing=[o for o in s.objects if o.type=='MESH' and o.parent_bone.startswith('V36-Wing')]

obs=[o for o in s.objects if o.type=='MESH' and o.name.startswith(('31 · 连肩','31 · 钴蓝','31 · 阔口','31 · 侧裙','31 · 挂颈','31 · 下摆','31 · 袖箍','双腿','手掌','38 · 座垫'))]
v0={o:np.array([t.vertices[:] for t in o.evaluated_get(dg).data.loop_triangles],dtype='i') for o in wing+obs}
def inspect():
 out={}
 for fr in [701,727,737,745,754,772,779,785,793,804,811,818,829,845,857,865,886,914,922,928,935,940,949,956,959,962,966,971,980]:
  s.frame_set(fr)
  pts={o:P(o) for o in v0};trees={o:BVHTree.FromPolygons(pts[o].tolist(),v0[o].tolist(),all_triangles=True) for o in v0}
  distances={o:np.linalg.norm(pts[o] - np.array(B[o.parent_bone].head)*1000,axis=1) for o in wing}
  hits={}
  for o in wing:
   for q in obs+wing:
    if q in wing and (wing.index(q)>=wing.index(o) or q.parent_bone==o.parent_bone):continue
    over=trees[o].overlap(trees[q])
    if over:
     ix=np.array(over)[:,0];sel=v0[o][ix].reshape(-1);rr=distances[o][sel]
     hits['%s/%s'%(o.name,q.name)]=[len(over),int(rr.min()),int(rr.max()),(pts[o][sel].mean(axis=0)).round(1).tolist()]
  print(fr,list(hits.items())[:4],flush=True);out[fr]=hits
 (p/'hits.json').write_text(json.dumps(out,ensure_ascii=False),'utf8')
inspect()
