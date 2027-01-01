import sys
from pathlib import Path
sys.path.insert(0,str(Path.cwd()/'Tools'))
from core14 import *
s=source()['U1'];activate(s,171);arm=rigof(s)
for b in arm.pose.bones:
 if 'head' in b.name.lower() or 'neck' in b.name.lower():print(b.name,b.parent.name,b.rotation_mode,list(b.scale),list(b.location),list(b.head),[a.name for a in b.children][:16])
for n,o in sorted(ids(s).items()):
 if n.isnumeric() and 600<int(n)<931:continue
 if n.isnumeric() and int(n)<600 or n=='0972':
  vs=o.data.vertices;print(n,len(vs),o.name,o.parent.name if o.parent else None,o.parent_bone,[m.type for m in o.modifiers],[(o.vertex_groups[g.group].name,round(g.weight,2))for g in vs[0].groups if g.weight>.01][:4],flush=True)
print('hidden', [n for n,o in ids(s).items()if o.hide_viewport or o.hide_render]);print('collection',[(c.name,c.hide_viewport,c.hide_render,len(c.objects))for c in s.collection.children]);print('display',[(n,m.diffuse_color[:])for n,m in [(i,ids(s)[i].data.materials[0])for i in ('0938','0010','0538')]])

