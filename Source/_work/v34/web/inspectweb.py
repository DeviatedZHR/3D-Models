import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from initweb import *
s={}
for im in bpy.data.images:
 if im.packed_file:print('image',im.name,im.packed_file.size,im.size[:])
for o in sc.objects:
 if not valid(o):continue
 for i,m in enumerate(o.data.materials):
  if not m:continue
  rec=s.setdefault(m.name,[[],list(m.diffuse_color),{}])
  rec[0].append((o.name,i))
  if m.use_nodes:rec[2]={'tex':[n.image.name if n.image else '?'for n in m.node_tree.nodes if n.type=='TEX_IMAGE'],'emit':[list(n.inputs[0].default_value[:3])if not n.inputs[0].is_linked else None for n in m.node_tree.nodes if n.type=='EMISSION']}
for m,(obj,c,ext) in s.items():print(m,len(obj),obj[0],np.round(c,2),ext)
(base/'materials.json').write_text(json.dumps(s,ensure_ascii=False),'utf8')
