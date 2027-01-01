import numpy as np,sys,json
from pathlib import Path
R=Path(__file__).resolve().parents[1];A=R.parent/'V53.16';T=R/'Temp'
sys.path[:0]=[str(R/'Tools'),str(A/'Tools')]
import b16
sys.path.insert(0,str(R/'Tools'))
import yoke541
bpy=b16.bpy;make=b16.activate;C=bpy.context;dg=C.evaluated_depsgraph_get
bpy.ops.wm.open_mainfile(filepath=str(next((R.parent/'V54/Blender').glob('*.blend'))),load_ui=False)
s=next(sc for sc in bpy.data.scenes if sc.get('trial')=='A1');make(s,171);o=b16.ids(s)
print('old',[[a.name,a.data_type,a.domain]for a in o['Dress'].data.attributes],flush=True)

for key in ['KS_Bake16','KS_Textile54']:
 chunks=[]
 for obj in s.objects:
  if obj.type!='MESH' or obj.hide_render or key not in obj.data.uv_layers or (key=='KS_Textile54' and obj!=o['Dress']):continue
  m=obj.data;m.calc_loop_triangles();uv=np.empty((len(m.loops),2),'f');m.uv_layers[key].data.foreach_get('uv',uv.ravel());ix=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('loops',ix.ravel());chunks.append(uv[ix])
 np.save(T/f'yoke541-{key}.npy',np.vstack(chunks))

