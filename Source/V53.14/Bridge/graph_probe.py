from pathlib import Path
import bpy,json,hashlib
R=Path(__file__).resolve().parent
blend=R.parents[1]/'References/Endministrator-F.blend'
with bpy.data.libraries.load(str(blend),link=False) as (a,b):b.materials=['M_actor_endminf_cloth_01']
mat=b.materials[0]
groups=[n.node_tree for n in mat.node_tree.nodes if n.type=='GROUP']
gt=next(g for g in groups if 'PBRToonBase' in g.name)
def nodeinfo(node):
 return (node.label or node.name)+' ('+node.type+')'+(node.node_tree.name if node.type=='GROUP' else '')
links=[];sums={}
for node in gt.nodes:
 if node.type=='GROUP_INPUT':
  for so in node.outputs:
   if not so.name.startswith(('_N','_P','_D','_E','_M')):continue
   for ln in so.links:
    links.append([so.name,nodeinfo(ln.to_node),ln.to_socket.name])
for g in bpy.data.node_groups:
 if 'decodenormal' in g.name.lower():
  ops=[]
  for n in g.nodes:
   ops.append({'name':n.name,'label':n.label,'op':getattr(n,'operation',n.type),'inputs':[(s.name,[(x.from_node.name,x.from_socket.name)for x in s.links]if s.links else (list(s.default_value) if hasattr(getattr(s,'default_value',None),'__len__') else str(getattr(s,'default_value',''))))for s in n.inputs if s.enabled]})
  sums[g.name]=ops
decode=[]
for node in gt.nodes:
 if node.type=='GROUP' and 'DecodeNormal' in node.node_tree.name:
  decode.append(dict(group=node.node_tree.name,inputs=[(s.name,[(x.from_node.name,x.from_socket.name)for x in s.links])for s in node.inputs]))
z={'decode':decode,'direct':links,'normal_decode':sums,'normal_group_names':[g.name for g in bpy.data.node_groups if 'normal' in g.name.lower()]}
print(links,z['normal_group_names'])
(R/'normal_links.json').write_text(json.dumps(z,ensure_ascii=False,indent=1),'utf8')

