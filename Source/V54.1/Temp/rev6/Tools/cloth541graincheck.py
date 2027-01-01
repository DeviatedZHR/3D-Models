from pathlib import Path
import numpy as np,sys,bpy
R541=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R541.parent/'V53.16/Tools'))
import b16
bpy.ops.wm.open_mainfile(filepath=str(next((R541.parent/'V54/Blender').glob('*.blend'))),load_ui=False)
sc=next(s for s in bpy.data.scenes if s.get('trial')=='A1');b16.activate(sc,171)
o=b16.ids(sc)
sys.path.insert(0,str(R541/'Tools'))
import yoke541
yoke541.apply(sc,o)
bpy.context.view_layer.update()

import cloth541
cloth541.apply(sc,o)
import cloth541grainfit
cloth541grainfit.apply(sc,o)
dg=bpy.context.evaluated_depsgraph_get()
for k in cloth541.KEYS:
 if k=='0937':continue
 me=o[k].evaluated_get(dg).data
 assert me.attributes['KS541_Grain'] and me.attributes['KS541_Direction']
print(sc.camera,sc.camera.data.type,sc.camera.data.ortho_scale)
for key in cloth541.KEYS:
 m=o[key].data.materials[0]
 print(key,m.name,len(o[key].data.uv_layers),m.node_tree.nodes['相机采样 · 像素每毫米'].outputs[0].default_value,m.node_tree.animation_data.drivers[0].driver.is_valid)
