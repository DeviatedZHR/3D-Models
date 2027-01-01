import bpy,json,sys,collections,numpy as np
from pathlib import Path
R=Path(__file__).resolve().parents[1]
proj=next((R.parent/'V53.15/Blender').glob('*.blend'))
bpy.ops.wm.open_mainfile(filepath=str(proj),load_ui=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='C1')
bpy.context.window.scene=s;s.frame_set(171)
dg=bpy.context.evaluated_depsgraph_get()
def key(o):return 'Waist' if o.get('waist13') else o.get('id524',o.get('id523','')) or o.name
for ob in s.objects:
 if ob.type!='MESH' or ob.hide_render:continue
 ev=ob.evaluated_get(dg);m=ev.data
 if not len(m.polygons):continue
 d=ob.data;l=[len(x.polygons)for x in [d,m]]
 print(key(ob),d.users,('Y' if d.shape_keys else ''),l,len(d.vertices),len(m.vertices),len(d.uv_layers),len(m.uv_layers),(' '.join(q.type[:4] for q in ob.modifiers) if l[0]!=l[1] else ''))
 if key(ob)=='0940':
  for i in (280,1755):
   p=m.polygons[i];print('face',i,list(p.vertices),[k for k in p.loop_indices],[(m.uv_layers.active.data[t].uv[:])for t in p.loop_indices])
  print('source',[(q.name,q.type) for q in ob.modifiers],[(x.name,x.domain,x.data_type)for x in d.attributes])
  print('nodes',[(q.name,[(x.type,x.attribute_name if hasattr(x,'attribute_name') else x.uv_map if hasattr(x,'uv_map') else '-') for x in q.node_tree.nodes if x.type in ['ATTRIBUTE','UVMAP','TEX_COORD','TEX_IMAGE']]) for q in d.materials if q and q.node_tree])
  d.attributes.new('srcUvFace','INT','CORNER').data.foreach_set('value',np.arange(len(d.loops),dtype='i'))
  d.update();bpy.context.view_layer.update()
  me=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
  for i in (280,1755):
   p=me.polygons[i];print('source loop',i,[(me.attributes['srcUvFace'].data[k].value)for k in p.loop_indices])

