from pathlib import Path
import bpy, numpy as np, json
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
v=p.parents[1]/'V42'
def world(x):
 e=x.evaluated_get(bpy.context.evaluated_depsgraph_get())
 m=e.to_mesh(); a=np.array([e.matrix_world @ q.co for q in m.vertices]);t=np.array([tuple(tri.vertices)for tri in m.loop_triangles]); e.to_mesh_clear()
 return a,t
for n in ['游戏运行版','制作母版']:
 bpy.ops.wm.open_mainfile(filepath=str(next(v.glob('*'+n+'.blend'))),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(s for s in bpy.data.scenes if s.name.startswith(('01','40')))
 s.frame_set(1)
 print(n,s.name,flush=True)
 for ob in s.objects:
  if ob.type in {'MESH','CURVE'} and any(k in ob.name for k in ('0560','0561','0559','锁骨','肩颈','颈肩','颈部')):
   m=ob.data
   print(ob.name,ob.type,'visible',ob.visible_get(), 'mat',[j.name for j in m.materials], 'parent',ob.parent and ob.parent.name,'mod',[(q.type,q.name,q.show_viewport) for q in ob.modifiers],flush=True)
   if ob.type=='MESH':
    print('verts',len(m.vertices),'weight',[(g.name,sum(1 for t in m.vertices if any(u.group==g.index and u.weight>.01 for u in t.groups)))for g in ob.vertex_groups][:18],'shapes',m.shape_keys and list(m.shape_keys.key_blocks.keys())[:15],flush=True)
   a,t=world(ob)
   print('world',a.shape,t.shape,'min',a.min(0),'max',a.max(0),flush=True)
 if n=='制作母版':continue
 out={}
 for k in [1,719,736,750,758,844,883,1065,1192]:
  s.frame_set(k);x,t=world(s.objects['Game_0559']);tree=BVHTree.FromPolygons(x.tolist(),t.tolist(),all_triangles=True)
  out[str(k)]=dict(shoulder=x.tolist(),tri=t.tolist())
  for name in ['Game_0560','Game_0561']:
   v0,f=world(s.objects[name]);proj=[tree.find_nearest(q)for q in v0]
   dim=np.array([r[-1]for r in proj])*1e3
   print('frame',k,name,len(dim),np.round(np.percentile(dim,[0,50,90,100]),4),flush=True)
   out[str(k)][name]=dict(v=v0.tolist(),t=f.tolist(),dest=[list(x[0])for x in proj],ii=[int(x[2])for x in proj])
 (p/'study.json').write_text(json.dumps(out))

