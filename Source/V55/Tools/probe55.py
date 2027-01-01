import bpy,mathutils,sys,json
from pathlib import Path
base=Path(__file__).resolve().parents[1]
bpy.ops.wm.open_mainfile(filepath=str(base/'Temp/B1.blend'),load_ui=False,use_scripts=False)
s=next(x for x in bpy.data.scenes if x.get('trial')=='B1');bpy.context.window.scene=s;s.frame_set(171)
print(s.name,s.render.engine,s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.view_settings.gamma)
def val(o):
 try:return [round(a,5) for a in o]
 except:return str(o)
def dump(nt):
 return [[i,n.name,n.type,getattr(n,'operation',''),getattr(n,'blend_type',''),getattr(n,'label',''),getattr(getattr(n,'image',None),'name',''),getattr(getattr(n,'node_tree',None),'name',''),[[j,r.name,[[list(nt.nodes).index(l.from_node),l.from_socket.name] for l in r.links] if r.is_linked else val(getattr(r,'default_value',None))] for j,r in enumerate(n.inputs) if r.enabled],val(getattr(n.outputs[0],'default_value',None)) if len(n.outputs) and not len(n.inputs) else ''] for i,n in enumerate(nt.nodes)]
trees={}
def grab(tree,name):
 if name in trees:return
 trees[name]=dump(tree)
 for n in tree.nodes:
  if n.type=='GROUP' and n.node_tree:grab(n.node_tree,n.node_tree.name)
grab(s.world.node_tree,'world')
for o in s.objects:
 if o.type=='LIGHT':print('LIGHT',o.name,o.data.type,o.data.energy,val(o.location),val(o.rotation_euler))
 if o.type!='MESH' or o.hide_render:continue
 if max((o.matrix_world@mathutils.Vector(v)).z for v in o.bound_box)<1.5:continue
 print(o.name,len(o.data.vertices),[a.name for a in o.data.uv_layers], [m.name for m in o.data.materials],[(q.name,q.value) for q in (o.data.shape_keys.key_blocks if o.data.shape_keys else [])][:26])
 print('bounds',[[round(min(v[k] for v in [o.matrix_world@mathutils.Vector(v) for v in o.bound_box]),4),round(max(v[k] for v in [o.matrix_world@mathutils.Vector(v) for v in o.bound_box]),4)] for k in range(3)])
 for m in o.data.materials:
  if m and m.node_tree:grab(m.node_tree,m.name)
print([(n,len(v)) for n,v in trees.items()])
(base/'Audit'/'nodes.json').write_text(json.dumps(trees,ensure_ascii=False,indent=1),encoding='utf8')
