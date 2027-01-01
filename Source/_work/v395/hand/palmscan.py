from pathlib import Path
import numpy as np,bpy,sys,json,runpy
from mathutils.bvhtree import BVHTree
path=Path(__file__).resolve().parent
args=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=str(path.parent/'D.blend'),load_ui=False,use_scripts=False)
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
np.savez(path/'palmF.npz',**{str(i):f for i,f in enumerate(F)})
for f in [1000,946,999,1010,1038,938,970,980,990,948,1031]+[j for j in range(931,1039,3) if j not in [1000,946,999,1010,1038,938,970,980,990,948,1031]]:
 s.frame_set(f)
 X=[P(o)for o in O]
 d={str(i):x for i,x in enumerate(X)}
 for h in 'LR':
  b=B['IK-Wrist.'+h]
  d['w'+h]=np.array(b.matrix);d['b'+h]=np.array(b.matrix_basis)
 np.savez(path/f'palm{f}.npz',**d)
 print(f,flush=True)
