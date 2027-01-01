import bpy,sys,bmesh,json,hashlib,math,numpy as np,collections
from pathlib import Path
root=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parent
def output(m):
 def linked_outputs(n):
  return [t.to_node.name+'|'+t.to_socket.name for x in n.outputs for t in x.links]
 def vals(inp):
  if not hasattr(inp,'default_value'):return ''
  v=inp.default_value
  if isinstance(v,(float,int,bool,str)): return v
  try:return [round(float(t),6) for t in v]
  except:return str(v)
 def inner(t,lev):
  ops={}
  def rec(n):
   if n.name in ops:return
   record={'type':n.type,'name':n.name,'label':n.label}
   ops[n.name]=record
   for k in ('operation','blend_type','attribute_name','layer_name','samples','only_local','inside','vector_type','data_type','space'):
    if hasattr(n,k):record[k]=getattr(n,k)
   if n.type=='TEX_IMAGE' and n.image:
    record['image']=[n.image.name,n.image.colorspace_settings.name,list(n.image.size)]
   record['inputs']=[(j,x.name,vals(x) if not x.is_linked else '@'+x.links[0].from_node.name+'|'+x.links[0].from_socket.name)for j,x in enumerate(n.inputs)if x.is_linked or x.enabled]
   if n.type=='GROUP':
    record['group']=n.node_tree.name
    if lev>0:record['ops']=inner(n.node_tree,lev-1)
   for x in n.inputs:
    if x.is_linked:rec(x.links[0].from_node)
  for n in t.nodes:
   if n.type in ('OUTPUT_MATERIAL','GROUP_OUTPUT')and n.is_active_output:rec(n)
  return ops
 return inner(m.node_tree,3)
for tag,src in [('run',next(root.glob('*V40-游戏运行版.blend'))),('master',next(root.glob('*V40-制作母版.blend'))),('pelica',root/'References/Perlica.blend'),('admin',root/'References/Endministrator-F.blend')]:
 print(tag,src,flush=True)
 bpy.ops.wm.open_mainfile(filepath=str(src),load_ui=False,use_scripts=False)
 s=bpy.context.scene
 s.frame_set(1)
 info={'src':src.name,'sha':hashlib.sha256(src.read_bytes()).hexdigest(),'scene':s.name,'objs':{},'shaders':{},'images':{}}
 for img in bpy.data.images:
  if img.users:info['images'][img.name]=[img.colorspace_settings.name,list(img.size),bool(img.packed_file)]
 for o in s.objects:
  if o.type!='MESH':continue
  names=[m.name if m else ''for m in o.data.materials]
  if not any(p.lower()in (o.name+' '.join(names)).lower() for p in ('face','iris','颏缘','虹膜','肌肤','颊色','hair','银色','Game_0010','Game_0012','Game_0538','Game_0539')):continue
  cc=collections.Counter(f.material_index for f in o.data.polygons)
  info['objs'][o.name]={'count':len(o.data.vertices),'polys':dict(cc),'materials':names,'uv':[u.name for u in o.data.uv_layers],'shadow':o.visible_shadow,'vis':not o.hide_render,'nm':o.data.has_custom_normals}
  for i,m in enumerate(o.data.materials):
   if m and m.node_tree and cc[i]>0 and m.name not in info['shaders']:info['shaders'][m.name]=output(m)
 (out/(tag+'.json')).write_text(json.dumps(info,ensure_ascii=False),encoding='utf8')
 print(info['scene'],len(info['objs']),list(info['shaders'])[:7],flush=True)

