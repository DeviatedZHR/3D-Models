from pathlib import Path
import bpy,sys
D=Path(__file__).resolve().parents[2]
bpy.ops.wm.open_mainfile(filepath=str(next((D/'V52.7/Blender').glob('*.blend'))),load_ui=False,use_scripts=False)
for sc in bpy.data.scenes:
 if sc['trial'] not in ('RR2','RH0'):continue
 bpy.context.window.scene=sc
 print(sc.name,len(sc.objects),sc.world.name)
 for o in sc.objects:
  n=o.get('id524',o.get('id523',''))
  if o.type=='LIGHT':print(o.name,o.data.energy,o.matrix_world.translation)
  if o.type=='MESH' and n in ('Metal','Seat','Pin','0957','0969','0970'):
   print(n,o.name,o.matrix_world.translation,o.dimensions,[m.name for m in o.data.materials])
   if n=='Metal':print(o.data['part_names'])
   for mat in o.data.materials:print(mat.name,[n.type for n in mat.node_tree.nodes if n.type in ('TEX_COORD','LAYER_WEIGHT','LIGHT_PATH','AMBIENT_OCCLUSION','NEW_GEOMETRY','OBJECT_INFO')])
