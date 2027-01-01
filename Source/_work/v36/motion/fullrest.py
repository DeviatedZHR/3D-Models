import bpy, numpy as np,sys,json,runpy,collections,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parent/'master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s
O=s.objects;R=O['RIG_FEMEND'];view=bpy.context.view_layer

runpy.run_path(str(p/'fixrest.py'))['apply'](s)
names=['手掌与前臂.L','手掌与前臂.R','31 · 阔口袖筒.L','31 · 阔口袖筒.R','31 · 连肩长袖.L','31 · 连肩长袖.R','31 · 钴蓝','31 · 侧裙','31 · 挂颈内裙']
objs=[next(o for o in O if o.name.startswith(n)) for n in names]
out={}
last=None;peak=[]
for t in [*range(1,55),*range(191,386)]:
 s.frame_set(t);dg=bpy.context.evaluated_depsgraph_get()
 now=[R.pose.bones[k+h].matrix.to_quaternion() for h in ['.L','.R'] for k in ['UpperArm','Forearm','Wrist']]
 if last and t!=191:peak.append((max(math.degrees(a.rotation_difference(b).angle) if a.dot(b)>0 else 360.-math.degrees(a.rotation_difference(b).angle) for a,b in zip(now,last)),t))
 last=now
 b=[BVHTree.FromObject(o,dg) for o in objs]
 if not out:print([np.array(o.matrix_world).round(2).tolist() for o in objs],flush=True)
 result={f'{i}x{j}':len(b[i].overlap(b[j])) for i in range(6) for j in range(6,9)}
 out[t]={k:v for k,v in result.items() if v}
 print(t,out[t],flush=True)

print(sorted(peak)[-15:])

