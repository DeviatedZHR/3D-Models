import bpy
from pathlib import Path
v=Path(__file__).resolve().parent;p=v.parents[1]/'shared/v33/master.blend'
bpy.ops.wm.open_mainfile(filepath=str(p),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda x:x.name);bpy.context.window.scene=s
prefixes=('31 ·','33 ·','视频补件','腰袢座','腰部悬扣','腰扣 ·','发卡 ·','镂空星 ·','长棱 ·','四芒银心','垂尖','海蓝指环','银边.R')
dis=set()
for o in s.objects:
 if o.type=='LIGHT':print('LIGHT',o.name,o.data.energy,tuple(o.location))
 if not o.name.startswith(prefixes):continue
 M=o.data.materials
 print(o.name,len(o.users_scene),o.data.users, [m.name for m in M],o.get('pmx_kind','?'))
 for m in M:
  if m in dis:continue
  dis.add(m)
  print('MAT',m.name,tuple(round(x,4) for x in m.diffuse_color),[n.type for n in m.node_tree.nodes])
  for n in m.node_tree.nodes:
   if n.type=='BSDF_PRINCIPLED':print('BS',tuple(round(x,4)for x in n.inputs[0].default_value),n.inputs['Metallic'].default_value)
print('end')
