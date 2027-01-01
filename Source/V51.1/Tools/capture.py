import bpy,numpy as np,sys,json
from pathlib import Path
D=Path(__file__).resolve().parents[1]
data={};log={}
for ver in ('game','master'):
 bpy.ops.wm.open_mainfile(filepath=str(D.parent/('V50.1/Blender/'+ver+'.blend')),load_ui=False,use_scripts=False)
 sc=bpy.context.scene;sc.frame_set(1);dg=bpy.context.evaluated_depsgraph_get()
 for o in sc.objects:
  if o.type!='MESH':continue
  eo=o.evaluated_get(dg);mm=eo.data;nv=len(mm.vertices)
  log[o.name]={'count':nv,'raw':len(o.data.vertices),'mesh':o.data.name,'mods':[m.name for m in o.modifiers],'keys':len(o.data.shape_keys.key_blocks) if o.data.shape_keys else 0,'mats':[m.name for m in eo.material_slots],'at':np.asarray(o.matrix_world).round(5).tolist()}
  if ver=='master' or not o.name.startswith('Game_'):continue
  i=o.name[-4:]
  mm.calc_loop_triangles()
  f=np.empty(len(mm.loop_triangles)*3,'i');mm.loop_triangles.foreach_get('vertices',f)
  data[i]=f.reshape(-1,3);data['mat'+i]=np.array([t.material_index for t in mm.loop_triangles])
 (D/'Audit'/(ver+'-layout.json')).write_text(json.dumps(log,ensure_ascii=False),'utf8');log={}
np.savez(D/'Temp/tri.npz',**data)
