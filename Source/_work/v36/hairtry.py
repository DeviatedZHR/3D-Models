from pathlib import Path
import bpy,numpy as np,json,collections,sys
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p/'master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda a:a.name);bpy.context.window.scene=s
R=s.objects['RIG_FEMEND']
prefixes=['手掌与前臂.L','手掌与前臂.R','31 · 钴蓝','31 · 肩部翻领','31 · 连肩长袖.L','31 · 连肩长袖.R','31 · 挂颈内裙','31 · 侧裙','31 · 蓝缎','31 · 左叶','31 · 右叶','31 · 银星胸针','31 · 立领','银发 · 11 主体','31 · 阔口袖筒.L','31 · 阔口袖筒.R','光羽 · 上部','光羽 · 上部.001','35 · 安全裤','双腿 · 原始','31 · 皮鞋.L','31 · 皮鞋.R','31 · 及膝袜.L','31 · 及膝袜.R']
O=[next(o for o in s.objects if o.name.startswith(n))for n in prefixes]
plan=[(i,j)for i in [0,1] for j in [2,6,7,8,9,10,11,12,16,17]]+[(2,6),(2,7),(6,7),(8,9),(8,10),(9,10),(13,3),(13,4),(13,5),(13,12),(14,2),(15,2),(18,19),(20,22),(21,23),(2,3),(4,2),(5,2)]
out={};tr={}
def mesh(i):
 o=O[i].evaluated_get(dg);v=o.data.vertices;u=o.data.loop_triangles
 if i not in tr:
  x=np.empty((len(u),3),'i');u.foreach_get('vertices',x.ravel());tr[i]=x.tolist()
 x=np.empty((len(v),3),'f');v.foreach_get('co',x.ravel());W=np.array(o.matrix_world);Y=(x@W[:3,:3].T+W[:3,3])*1000
 return BVHTree.FromPolygons(Y.tolist(),tr[i],all_triangles=True)

s.frame_set(1)
print(__import__('runpy').run_path(str(p/'hair.py'))['apply'](s))
for f in [1,34,40,47,55,62,72,85,93,109,123,191]:
 s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 tree=mesh(13);hits=[k for j in [3,4,5] for k,z in tree.overlap(mesh(j))]
 e=O[13].evaluated_get(dg);x=np.empty((len(e.data.vertices),3),'f');e.data.vertices.foreach_get('co',x.ravel());W=np.array(e.matrix_world);Y=(x@W[:3,:3].T+W[:3,3])*1000
 q=[round(R.pose.bones[k+'.L'].head.z*1000) for k in ('DEF-UpperArm_1','DEF-Forearm_1','DEF-Wrist')]
 print(f,q,[round(a.value,2) for a in O[13].data.shape_keys.key_blocks[-2:]],len(hits),end=' ')
 if hits:
  a=Y[np.array(tr[13])[hits]].mean(1)
  for d in [a[a[:,0]<0],a[a[:,0]>0]]:
   if len(d):print(d.min(0).round(),d.max(0).round(),end=' ')
 print()
