from pathlib import Path
exec((Path(__file__).parent/'shoot55.py').read_text('utf8').split('data=base/')[0])
import numpy as np
o=obj('0538');m=o.data
p=np.array([v.co for v in m.vertices])*1000
def getco(o):
 ev=evaluate(o);return np.array([ev.matrix_world@v.co for v in ev.data.vertices])*1000
w=getco(o)
e=np.array([e.vertices[:] for e in m.edges])
np.savez(base/'Temp/info.npz',p=p,w=w,e=e)
for o in s.objects:
 if o.type=='MESH' and not o.hide_render and o.name.startswith('K2 / 05') and 540<=int(o.name[5:9])<=558:
  pts=getco(o)
  print(o.name,len(o.data.vertices),len(pts),o.data.materials[0].name,np.round(pts.min(0),1),np.round(pts.max(0),1),[(m.type,m.name)for m in o.modifiers],len(o.vertex_groups))
s.frame_set(37);update()
np.savez(base/'Temp/arm.npz',p=getco(obj('0538')),sleeve=getco(obj('0974')),orn=getco(obj('0954')))
for i in ['0954','0974']:
 print(i,[m.name for m in obj(i).data.materials])
for t in bpy.data.node_groups:
 if t.name.startswith('55 · 虹膜'):
  for n in t.nodes:
   if n.label or n.type not in ['MATH','MAP_RANGE']:print(n.label,n.name,n.type,getattr(n,'blend_type',''),[(i.links[0].from_node.name+'-'+i.links[0].from_socket.name) if i.is_linked else str(i.default_value) if hasattr(i,'default_value') and type(i.default_value) is float else '-' for i in n.inputs if i.enabled])
