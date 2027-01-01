"""Record per-corner UV values + positions from Blender's visible UV channel at bind pose."""
import bpy,sys,json,csv,numpy as np,hashlib
from pathlib import Path
p=Path(__file__).resolve().parent
def argv():
 return sys.argv[sys.argv.index('--')+1:]if '--'in sys.argv else []
a=argv()
path=Path(a[0]) if a else p.parent/'基石少女-V42-游戏运行版.blend'
mapping=Path(a[1]) if len(a)>1 else p/'Materials.csv'
rows=list(csv.DictReader(mapping.open(encoding='utf-8-sig')))
mats={x['source']:x for x in rows}
bpy.ops.wm.open_mainfile(filepath=str(path.resolve()),load_ui=False,use_scripts=False)
s=bpy.context.scene;s.frame_set(1);g=bpy.context.evaluated_depsgraph_get()
info={};arrays={}
for o in s.objects:
 if o.type!='MESH' or o.hide_render:continue
 e=o.evaluated_get(g);m=e.data
 if not o.name.startswith('Game_'):continue
 P=np.empty(len(m.vertices)*3,np.float32);m.vertices.foreach_get('co',P);P=P.reshape(-1,3)
 P=P@np.array(e.matrix_world)[:3,:3].T + np.array(e.matrix_world)[:3,3]
 m.calc_loop_triangles();T=np.empty(len(m.loop_triangles)*3,np.int32);I=np.empty(len(m.loop_triangles),np.int32)
 m.loop_triangles.foreach_get('loops',T);T=T.reshape(-1,3);m.loop_triangles.foreach_get('material_index',I)
 v=np.empty(len(m.loops),np.int32);m.loops.foreach_get('vertex_index',v)
 U=np.empty((len(m.loops),2),np.float32)
 if m.uv_layers.active:m.uv_layers.active.data.foreach_get('uv',U.ravel())
 else:U.fill(0)
 for i in np.unique(I):
  mat=m.materials[int(i)];name=mat.name
  if name not in mats:continue
  slot=mats[name];label=slot['slot']
  if not slot['sRGB_RGB']and slot['layer']!='Hair':continue
  group=slot['sRGB_RGB'].replace('.png','')or label;tri=T[I==i]
  arrays.setdefault(group,[]).append(np.concatenate((U[tri],P[v[tri]]),axis=2))
  info.setdefault(group,[]).append([o.name,label,len(tri),m.uv_layers.active.name if m.uv_layers.active else None])
np.savez_compressed(p/'charts.npz',**{k:np.vstack(v)for k,v in arrays.items()})
(p/'rows.json').write_text(json.dumps({'file':path.name,'sha':hashlib.sha256(path.read_bytes()).hexdigest(),'material':info},ensure_ascii=False,indent=1),encoding='utf8')
print({k:len(v)for k,v in arrays.items()})

