from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
from studio import *
openfile(src)
s=C.scene
print(s.name,src,dst)
for o in s.objects:
 if o.type!='MESH':print(o.name,o.type);continue
 p=co(o.data.vertices)*1000
 if not 'Game_' in o.name or not (int(o.name[-4:])>928 or int(o.name[-4:])<9):continue
 print(o.name,len(p),p.min(0).round(1),p.max(0).round(1),[a.name for a in o.data.materials],[(m.name,m.type) for m in o.modifiers if m.show_render])
 if '0937' not in o.name:continue
 for mat in o.data.materials:
  print('SHADER', mat.name)
  for n in mat.node_tree.nodes:
   print(n.name,n.type, getattr(n,'operation',''),[(x.name,x.links[0].from_node.name if x.is_linked else (str(x.default_value)[:35] if hasattr(x,'default_value') else '-'))for x in n.inputs][:7])
  print('ATTR',[(a.name,a.data_type)for a in o.data.attributes])
print('CYCLES',[(v.name,v.type)for v in C.preferences.addons['cycles'].preferences.devices])