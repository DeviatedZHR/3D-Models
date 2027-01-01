from pathlib import Path
import sys,numpy as np,json,hashlib,bpy
here541=Path(__file__).resolve().parents[1];temp541=here541/'Temp'
sys.path.insert(0,str(here541.parent/'V53.16/Tools'))
import b16
sys.path.insert(0,str(here541/'Tools'))
bpy.ops.wm.open_mainfile(filepath=str(next((here541.parent/'V54/Blender').glob('*.blend'))),load_ui=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='A1')
b16.activate(s,171)
o=b16.ids(s)
dg=bpy.context.evaluated_depsgraph_get()

m=o['0937'];P=b16.geom(m,dg)[0]
m.modifiers[-1].show_viewport=False;bpy.context.view_layer.update()
v=b16.geom(m,bpy.context.evaluated_depsgraph_get())[0]
dist=np.linalg.norm(v[:,None]-P[None,:],axis=-1)
print(len(v),len(P),dist.min(1).max(),len(np.unique(dist.argmin(1))))
np.save(temp541/'collarmapping.npy',dist.argmin(1))

