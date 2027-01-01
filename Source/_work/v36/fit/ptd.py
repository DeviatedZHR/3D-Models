import bpy,numpy as np,json,sys,runpy
from pathlib import Path
from mathutils.bvhtree import BVHTree
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parent/'master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
O=[s.objects[x]for x in ['35 · 安全裤 · 靛蓝贴身内层','双腿 · 原始轮廓']]
def mesh(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());M=np.array(ev.matrix_world)
 P=np.empty((len(ev.data.vertices),3),'f');ev.data.vertices.foreach_get('co',P.ravel());P=(P@M[:3,:3].T+M[:3,3])*1000
 F=np.empty((len(ev.data.loop_triangles),3),'i');ev.data.loop_triangles.foreach_get('vertices',F.ravel())
 return P,F,BVHTree.FromPolygons(P.tolist(),F.tolist(),all_triangles=True)
L=O[1].modifiers[1]
print('type',[(o.modifiers[0].use_deform_preserve_volume)for o in O],L.levels,L.render_levels)
s.frame_set(1);B=mesh(O[0])[0]

o=O[0];o.modifiers[0].use_deform_preserve_volume=True
W=np.zeros((len(o.data.vertices),len(o.vertex_groups)))
names=[g.name for g in o.vertex_groups];print(names,flush=True)
for i,v in enumerate(o.data.vertices):
 for g in v.groups:W[i,g.group]=g.weight
X={}
for frame in [1,345,369,339]:
 s.frame_set(frame);bpy.context.view_layer.update()
 X['p'+str(frame)],X['f'],_=mesh(O[0]);X['q'+str(frame)],X['g'],_=mesh(O[1])
def put(Y):
 for i,row in enumerate(Y):
  for j,w in enumerate(row):o.vertex_groups[j].add([i],float(w),'REPLACE')
 o.data.update()
for k in ['DEF-Thigh_1.L','DEF-Thigh_1.R','DEF-Spine']:
 j=names.index(k);Y=W*.88;Y[:,j]+=.12;put(Y)
 for frame in [345,369,339]:
  s.frame_set(frame);bpy.context.view_layer.update()
  X[k+str(frame)]=(mesh(o)[0]-X['p'+str(frame)])/.12
np.savez(p/'pd.npz',**X,W=W,n=names)
