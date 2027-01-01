"""Collect neutral world coordinates for the display-only deformation field."""
import sys,bpy,numpy as np,json
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(D.parent/'V50.1/Blender/game.blend'),load_ui=False,use_scripts=False)
scene=bpy.context.scene;scene.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
a={}
for ob in scene.objects:
 if ob.type!='MESH' or not ob.name.startswith('Game_'):continue
 eo=ob.evaluated_get(dg)
 assert np.max(np.abs(np.asarray(eo.matrix_world)-np.eye(4)))<1e-5
 co=np.zeros((len(eo.data.vertices),3),'f')
 eo.data.vertices.foreach_get('co',co.ravel())
 a[ob.name]=co
np.savez_compressed(D/'Temp'/'static.npz',**a)
print(len(a),'mesh groups; neutral body residual mm',np.max(np.abs(a['Game_0972']-np.load(D/'Audit'/'shapes.npz')['O']))*1000)
