from pathlib import Path
import bpy,sys,json,numpy as np
root=Path(__file__).resolve().parents[1]
for game in (True,False):
 src=next((root.parent/'V46').glob('*'+('游戏运行版'if game else'制作母版')+'.blend'))
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 s=bpy.context.window.scene=next(x for x in bpy.data.scenes if x.name.startswith(('01','40')))
 print('scenes',[(e.name,len(e.objects))for e in bpy.data.scenes],s.name,flush=True)
 for name in (['Game_%04d'%i for i in (559,844,848,849,850,971,940,946,959,10)]if game else ['肩颈 · 挂领内侧','手掌与前臂.R','手掌与前臂.L','双腿 · 原始轮廓','35 · 安全裤 · 靛蓝贴身内层','46 · 靛蓝贴身内衬','31 · 钴蓝开襟与后腰','31 · 挂颈内裙与裙摆']):
  o=s.objects[name]
  print(name,[m.name for m in o.data.materials],[(m.name,m.type,getattr(m,'use_deform_preserve_volume',None))for m in o.modifiers],o.parent,[j.name for j in o.users_collection],o.data.shape_keys and len(o.data.shape_keys.key_blocks),flush=True)
  if name in ['Game_0559','肩颈 · 挂领内侧','Game_0849','双腿 · 原始轮廓']:
   print([[(n.name,n.type)for n in m.node_tree.nodes][:20]for m in o.data.materials])
 print('CTRL',[(k,v)for k,v in s.objects['V46 · 通用形变'].items()][:8]);print('rig',s.objects['Keystone'if game else'RIG_FEMEND'].matrix_world)
 print('actions',len(bpy.data.actions),'stat',s.frame_current,len(bpy.data.objects))

