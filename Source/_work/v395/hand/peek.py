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

s.frame_set(1000)
for b in B:
 if b.name.endswith('.L') and any(y in b.name.lower()for y in ('wrist','index','pinky','middle','ring','thumb','little','forearm')):
  print(b.name,np.round(np.array(b.head)*1000).astype(int),np.round(np.array(b.tail)*1000).astype(int),b.rotation_mode)
for h in 'LR':
 for j in ['IK-Wrist.','Wrist.']:
  b=B[j+h];print(j+h,np.round(np.array(b.matrix),3),np.array(b.matrix_basis).round(3))
print([c.data_path for l in r.animation_data.action.layers for st in l.strips for cb in st.channelbags for c in cb.fcurves if 'IK-Wrist.L' in c.data_path],flush=True)
