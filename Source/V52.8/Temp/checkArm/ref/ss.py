import sys,bpy,numpy as np
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent
R=D.parents[3]
B,C=bpy.data,bpy.context
for k,name in [('D','References/Endministrator-F.blend'),('X','References/Si-LOD0.blend'),('K','V52.8/Blender/V52.8-基石少女.blend')]:
 bpy.ops.wm.open_mainfile(filepath=str(R/name),load_ui=False,use_scripts=False)
 if k=='K':C.window.scene=next(s for s in B.scenes if s['trial']=='UD3')
 s=C.scene;C.view_layer.update()
 with (D/f'{k}.txt').open('w',encoding='utf8') as f:
  say=lambda *a:print(*a,file=f)
  for o in s.objects:
   if o.type=='ARMATURE':
    say(o.name,len(o.pose.bones),o.location[:],o.scale[:],o.rotation_euler[:])
    for b in o.pose.bones:
     say(b.name,b.parent.name if b.parent else '-',np.round(o.matrix_world@b.head,4),np.round(o.matrix_world@b.tail,4),[co.type for co in b.constraints])
  for o in s.objects:
   if o.type=='MESH': say('mesh',o.name,len(o.data.vertices),o.hide_render,','.join(m.name if m else '-' for m in o.data.materials),','.join(m.type+':'+str(m.object.name) if m.type=='ARMATURE' and m.object else m.type for m in o.modifiers))

