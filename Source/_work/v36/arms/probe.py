import bpy,json
import numpy as np
from pathlib import Path
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v.parents[1]/'v35/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s;bpy.context.view_layer.update()
R=s.objects['RIG_FEMEND']
def tag(o):
 return o.name.startswith(('31 · 连肩长袖','31 · 阔口袖筒','31 · 白色内袖','31 · 袖箍与星扣','31 · 肩袖吊扣','视频补件 · 白色三角肩章'))
obs=[o for o in s.objects if tag(o)]
def coords(o):
 ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get());W=np.array(ev.matrix_world)
 return (np.array([x.co[:]for x in ev.data.vertices])@W[:3,:3].T+W[:3,3])*1000
for b in R.pose.bones:
 if b.name.startswith('DEF') and not b.name.endswith('.R') and (b.head.z>1 or 'Thumb' in b.name):print(b.name,np.round(np.array(R.matrix_world@b.head)*1000,2),np.round(np.array(R.matrix_world@b.tail)*1000,2),b.bone.use_deform)
 if 'Thumb' in b.name and '.R' not in b.name:print('THUMB',b.name,[c.name for c in b.constraints],b.parent.name if b.parent else '')
for o in obs:
 P=coords(o)
 print('OBJ',o.name,len(P),P.min(0).round(1),P.max(0).round(1))
 print('VGS',[g.name for g in o.vertex_groups])
 print('MOD',[(m.type,m.show_viewport) for m in o.modifiers],o.parent)

