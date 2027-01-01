from pathlib import Path
import bpy, sys, numpy as np,json
d=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(d.parent/'V51.2/Editable/game.blend'),load_ui=False,use_scripts=False)
b=bpy.data;sc=bpy.context.scene
sc['V512_Model']=3;sc.update_tag();sc.frame_set(1)
bpy.context.view_layer.update()
def log(txt):print(txt,flush=True)
log((sc.name,sc.render.engine,sc.camera,[(o.name,o.type,o.hide_render) for o in sc.objects if not o.name.startswith('Game_')][:20]))
log([(im.name,im.size[:],im.packed_file is not None) for im in b.images])
for o in sc.objects:
 if not o.name.startswith('Game_'):continue
 i=int(o.name[-4:]);me=o.data
 if i<935 and i not in [0,1,3,7,10,12,610,612,729,843]:continue
 u=[(len(l.data),l.name)for l in me.uv_layers]
 uv=np.zeros(len(me.loops)*2,'f')
 if u:
  me.uv_layers.active.data.foreach_get('uv',uv);p=uv.reshape(-1,2)
  bounds=(np.round(p.min(0),2).tolist(),np.round(p.max(0),2).tolist())
 else: bounds=None
 log((o.name,len(me.vertices),o.hide_render,o.hide_viewport,len(me.uv_layers),bounds,[(s.name,sum(1 for x in me.polygons if x.material_index==j))for j,s in enumerate(o.material_slots)]))
ms={}
for m in b.materials:
 name=m.name;ms[name]={'col':list(m.diffuse_color),'nodes':[]}
 if m.node_tree:
  for n in m.node_tree.nodes:
   ms[name]['nodes'].append([n.name,n.type,n.image.name if n.type=='TEX_IMAGE'and n.image else '',[(p.name,((p.default_value if type(p.default_value) in [float,str,int,bool] else list(p.default_value)) if hasattr(p,'default_value') and not p.is_linked and p.type in ['VALUE','RGBA','VECTOR'] else None),[(l.from_node.name,l.from_socket.name) for l in p.links])for p in n.inputs if p.is_linked or p.name in ['Base Color','Metallic','Roughness','Color','Strength']]])
(d/'Temp/mats.json').write_text(json.dumps(ms,ensure_ascii=False),'utf8')
log(len(ms))
