import bpy, numpy as np,sys,json,runpy,collections,math
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from pathlib import Path
p=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(p.parent/'draft.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s
O=s.objects;R=O['RIG_FEMEND'];view=bpy.context.view_layer
names=['双腿','35 · 安全','31 · 及膝袜.L','31 · 及膝袜.R','31 · 钴蓝','31 · 侧裙','31 · 挂颈内裙','31 · 下摆']
objs=[next(o for o in O if o.name.startswith(n)) for n in names]
def read(o):
 a=o.evaluated_get(dg)
 x=np.empty((len(a.data.vertices),3),'f');a.data.vertices.foreach_get('co',x.ravel())
 W=np.array(a.matrix_world);return ((x@W[:3,:3].T+W[:3,3])*1000.).astype(float)

s.frame_set(1);view.update();dg=bpy.context.evaluated_depsgraph_get()
a=objs[0]
print('PRESV',a.modifiers[0].use_deform_preserve_volume,flush=True)
def step(a,b,q):
 t=max(0.,min(1.,(q-a)/(b-a)))
 return t*t*(3.-2.*t)
p0=read(a)
for i,v in enumerate(a.data.vertices):
 x,y,z=(a.matrix_world@v.co)*1000
 if z>550:continue
 side='L' if x>0 else 'R'
 t=step(500,550,z)
 for g in v.groups:
  vg=a.vertex_groups[g.group];vg.add([i],g.weight*t,'REPLACE')
 a.vertex_groups['DEF-Knee_1.'+side].add([i],1.-t,'ADD')
a.data.update();view.update();dg=bpy.context.evaluated_depsgraph_get()
p1=read(a);err=np.linalg.norm(p0-p1,axis=1)
print('A LEG DRIFT',err.mean(),np.percentile(err,95),err.max(),err.argmax(),flush=True)
for o in objs[4:]:
 x0=read(o)
 if '及膝袜' in o.name:
  side=o.name[-1];b=o.vertex_groups.new(name='DEF-Thigh_2.'+side)
  for i,(x,y,z) in enumerate(x0):
   if z>410:
    t=.07*step(418,467,z)
    o.vertex_groups['DEF-Knee_1.'+side].add([i],1-t,'REPLACE')
    b.add([i],t,'REPLACE')
 else:
  for i,(x,y,z) in enumerate(x0):
   if y>-30 or z>970:continue
   t=step(-30,-110,y)*step(967,840,z)*.43
   lr=step(-64,64,x)
   for g in o.data.vertices[i].groups:
    vg=o.vertex_groups[g.group];vg.add([i],g.weight*(1-t),'REPLACE')
   for side,w in [('L',lr),('R',1-lr)]:
    vg=o.vertex_groups['DEF-Thigh_1.'+side];vg.add([i],w*t,'ADD')
 view.update();dg=bpy.context.evaluated_depsgraph_get()
 x1=read(o);d=(x0-x1)/1000.
 print('PRE',o.name,abs(d).max()*1000)
 for i,v in enumerate(o.data.vertices):v.co+=o.matrix_world.inverted().to_3x3()@Vector(d[i])
 o.data.update();view.update();dg=bpy.context.evaluated_depsgraph_get();print('POST',abs(read(o)-x0).max())

out={}
for t in [1,345,369,337,351,361,379]+[f for f in range(325,386) if f not in [345,369,337,351,361,379]]:
 s.frame_set(t);view.update();dg=bpy.context.evaluated_depsgraph_get()
 X=[read(o) for o in objs]
 if t==1:
  A=X;F=[np.array([l.vertices[:] for l in o.evaluated_get(dg).data.loop_triangles]) for o in objs]

 B=[BVHTree.FromPolygons(x.tolist(),f.tolist(),all_triangles=True) for x,f in zip(X,F)]
 result={}
 for i in [0,1]:
  for j in range(2,8):
   pairs=B[i].overlap(B[j])
   if pairs:
    a,b=np.array(pairs).T
    u=X[i][np.unique(F[i][a])]
    result[f'{i}x{j}']=[len(pairs),u.min(0).round().tolist(),u.max(0).round().tolist()]
 out[t]=result
 print(t,result,flush=True)
(p/'leg3.json').write_text(json.dumps(out,ensure_ascii=False,indent=1),encoding='utf8')

