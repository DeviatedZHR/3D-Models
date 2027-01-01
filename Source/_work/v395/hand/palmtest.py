from pathlib import Path
import numpy as np,bpy,sys,json,runpy
from mathutils.bvhtree import BVHTree
path=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(path/'testp.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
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


C=[sel(n)for n in ['31 · 右叶','31 · 左叶','31 · 连肩长袖.L','31 · 连肩长袖.R','31 · 白色内袖.L','31 · 白色内袖.R']]
O+=C;dg=bpy.context.evaluated_depsgraph_get()
F=[np.array([t.vertices[:]for t in o.evaluated_get(dg).data.loop_triangles])for o in O]

for f in [1000,941,946,970,1020,1031,1038,949,955,959,965,990,1003,1010,1025,1034,938,944]:
 s.frame_set(f)
 X=[P(o)for o in O];T=[BVHTree.FromPolygons(x.tolist(),F[i].tolist(),all_triangles=True) for i,x in enumerate(X)]
 H={f'{i}-{j}':len(z) for i in [6,7,8,9] for j in (list(range(6))+[10,11]+([7]if i==6 else [])) if (z:=T[i].overlap(T[j]))}
 print(f,H,[np.array(B['Finger_Index1.'+h].head).round(3).tolist()for h in 'LR'],flush=True)
