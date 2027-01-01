from pathlib import Path
import sys,bpy,numpy as np
p=Path(__file__).resolve().parent;sys.path.insert(0,str(p))
from verify47 import *
D={}
for game,tag in [(True,'游戏运行版'),(False,'制作母版')]:
 bpy.ops.wm.open_mainfile(filepath=str(next(root.glob('*'+tag+'.blend'))),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith(('01','40')))
 o=s.objects['Game_0940'if game else names['Game_0940']]
 src=o if game else bpy.data.objects['47 · 运行索引 · Game_0940']
 for m in list(src.modifiers):
  if m.name.startswith('47'):src.modifiers.remove(m);continue
  if m.name.startswith('44'):
   for n in m.node_group.nodes:
    if n.type=='OBJECT_INFO':print('44Ref',tag,n.inputs['Object'].default_value)
    if n.type=='VALUE':print('44val',tag,n.outputs[0].default_value)
   pass
   if m.node_group.animation_data:print('44drivers',[(d.data_path,d.driver.expression,[(v.name,v.targets[0].id)for v in d.driver.variables])for d in m.node_group.animation_data.drivers])

 for f in [2180,1397,701,701,1174,1193,1276,1301,1397]:
  s.frame_set(f);bpy.context.view_layer.update()
  dg=bpy.context.evaluated_depsgraph_get()
  a=src.evaluated_get(dg);w=a.data.shape_keys
  r=src.modifiers[0].object.evaluated_get(dg)
  X={'pos':points(o),'src':points(src),'rig':np.array([r.pose.bones[b['name']].matrix[:] for b in rig]),'shape':np.array([k.value for k in w.key_blocks])}
  if game:D[f]=X
  print('diff',f,[(k,round(float(np.max(abs(x-D[f][k]))),6))for k,x in X.items()],flush=True)
  print('subgraph',[(m.name,m.show_viewport)for m in a.modifiers],flush=True)
  print('probe',tag,f,'ctrl',list(s.objects[pack.CONTROL].items()),'keys',len(w.key_blocks),sum(k.value for k in w.key_blocks),[k.name for k in w.key_blocks if k.value][:6],flush=True)
  print('mods',[(m.name,m.show_viewport)for m in o.evaluated_get(dg).modifiers])
  print('pos',points(o)[0],points(src)[0],maximum(points(o),points(src)),len(a.data.vertices))
  print('curve',w.animation_data and w.animation_data.action,src.data.shape_keys.animation_data and src.data.shape_keys.animation_data.action,flush=True)

