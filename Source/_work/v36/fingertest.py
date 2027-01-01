from pathlib import Path
import bpy,numpy as np,json,collections,sys
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p/'candidate.blend'),load_ui=False,use_scripts=False)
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
frames=[1,13,25,40,55,70,85,97,109,123,137,143,149,153,161,169,179,191,205,221,245,259,273,291,311,325,339,345,351,369,385]
frames=sorted(set(frames)|set(range(1,386,6))|set(range(43,98))|set(range(137,162))|set(range(193,210))|set(range(325,386)))
for f in [1]+list(range(137,162)):
 s.frame_set(f);dg=bpy.context.evaluated_depsgraph_get()
 mm={k:mesh(k)for k in set(j for a in plan for j in a)}
 row={prefixes[i]+' × '+prefixes[j]:len(mm[i].overlap(mm[j]))for i,j in plan}
 if f in (1,109,169,191) or 137<=f<=161:
  for i in (0,1):
   row[prefixes[i]+' 自交']=len([1 for a,b in mm[i].overlap(mm[i]) if a<b and not set(tr[i][a]).intersection(tr[i][b])])
 out[f]=row
 print('CHECK',f,flush=True)
(p/'newsecondary.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),'utf8')
for k,x in out[1].items():
 a,b=max((z.get(k,0),f)for f,z in out.items())
 if a:print(k,x,'max',a,'@',b)
