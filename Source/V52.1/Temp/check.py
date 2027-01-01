from pathlib import Path
import bpy,numpy as np,sys,hashlib,json,math
from mathutils.bvhtree import BVHTree
from mathutils import Vector
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1];R=D.parent;B=bpy.data;C=bpy.context
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
read=lambda p:json.loads(p.read_bytes())
src=R/'V52/Blender/V52-基石少女.blend'
def gam(i):return 'Game_%04d'%i
def open_scene(src):
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 sc=C.scene;sc.frame_set(1);C.view_layer.update()
 bpy.context.preferences.filepaths.save_version=0
 return sc
sc=open_scene(src)
print('types',[(o.type,o.name,o.hide_render) for o in sc.objects if o.type!='MESH'])
for i in [0,10,937,938,940,944,946,947,953,954,972,975]:
 o=B.objects[gam(i)];m=o.data
 print(i,'mesh',m.name, o.parent and o.parent.name,[str(a.type)for a in o.modifiers],(len(m.shape_keys.key_blocks)if m.shape_keys else 0),o.active_material.name,tuple(round(a,3)for a in o.location))
 if i==940:
  for n in o.active_material.node_tree.nodes:
   if n.label or n.type=='MIX_SHADER':print(n.name,n.label,[(a.name,a.links[0].from_node.name if a.is_linked else '')for a in n.inputs[:3]])
print('scenes',list(B.scenes.keys()),'world',sc.world.name)
print('activekey',C.scene.name)

