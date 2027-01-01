import bpy,json,sys,math,numpy as np
from pathlib import Path
v=Path(__file__).resolve().parent
bpy.ops.wm.open_mainfile(filepath=str(v.parent/'shared/v33/master.blend'),load_ui=False,use_scripts=False)
s=min(bpy.data.scenes,key=lambda s:s.name);bpy.context.window.scene=s;bpy.context.view_layer.update()
M={};report={}
for o in s.objects:
 if o.hide_render or o.name.startswith('WGT'):continue
 if o.type=='LIGHT':print('LIGHT',o.name,list(o.location),o.data.type,o.data.energy,list(o.data.color),o.users)
 if o.type not in {'MESH','CURVE'}:continue
 for i,sl in enumerate(o.material_slots):
  m=sl.material
  if not m:continue
  if m not in M:M[m]=[]
  M[m].append((o.name,i))
 if o.name.startswith(('S_actor_endminf_face','双腿 ·','手掌与前臂.R','眼睫 · 13 .L','肩颈 ·')):
  print(o.name,len(o.users_scene),o.data.users,[(u.name,u.data_type)for u in o.data.attributes if not u.name.startswith('.')])
lamp=s.objects['13 · Studio'];print('STUDIO',lamp.name,lamp.keys(),str({k:str(lamp[k])[:40]for k in lamp.keys()})[:700])
for i,(m,obj)in enumerate(M.items()):
 if not m.node_tree:continue
 t=m.node_tree
 report[i]=[m.name,len(t.nodes),len(obj),obj[:3]]
 print(i,m.name,len(t.nodes),len(obj),obj[0])
 def val(a):
  if a.is_linked:return ','.join(f'{link.from_node.name}.{link.from_socket.name}'for link in a.links)
  x=getattr(a,'default_value',None)
  return str(x if isinstance(x,(int,str,float)) else [round(u,4)for u in x] if x!=None else '-')
 texts=[]
 for n in t.nodes:
  inputs=[f'{a.name}={val(a)}'for a in n.inputs if a.is_linked or (a.enabled and n.type not in ('BSDF_PRINCIPLED',))]
  texts.append(n.name+' '+n.label+' '+getattr(n,'operation',getattr(n,'blend_type',getattr(n,'attribute_name','')))+' '+' / '.join(inputs))
  if n.type=='VALTORGB':texts.append(str([(round(e.position,4),[round(q,4)for q in e.color])for e in n.color_ramp.elements]))
 (v/f'mat{i}.txt').write_text('\n'.join(texts),'utf8')
(v/'inventory.json').write_text(json.dumps(report,ensure_ascii=False),'utf8')
print('ENGINE',s.render.engine,s.view_settings.view_transform,s.view_settings.look,s.view_settings.exposure,s.view_settings.gamma,s.camera.name,s.frame_current)
