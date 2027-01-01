"""Extract the actual armature transforms of S1 in world space.
Run in a dedicated Blender background process. No .blend is saved.
"""
from pathlib import Path
import numpy as np,sys,bpy
sys.dont_write_bytecode=True
root=Path(__file__).resolve().parents[1]
V=root.parent/'V53.3'
bpy.ops.wm.open_mainfile(filepath=str(V/'Blender/V53.3-基石少女.blend'))
sc=next(s for s in bpy.data.scenes if s.get('trial')=='S1')
bpy.context.window.scene=sc
sc.frame_set(0);bpy.context.view_layer.update()
ar=next(o for o in sc.objects if o.type=='ARMATURE')
body=next(o for o in sc.objects if o.name.endswith(' / 0972'))
print('ARM',ar.matrix_world,body.matrix_world,'mods',[(m.type,getattr(m,'use_deform_preserve_volume',None)) for m in body.modifiers],flush=True)

o=next(o for o in sc.objects if o.name.endswith(' / 0009'))
print(o.name,len(o.data.vertices),o.matrix_world,[(m.type,getattr(m,'use_deform_preserve_volume',None)) for m in o.modifiers])
for v in o.data.vertices:
 if v.co.z<1.430:print(v.index,np.round(np.array(v.co)*1000,3),[(o.vertex_groups[x.group].name,x.weight) for x in v.groups])

