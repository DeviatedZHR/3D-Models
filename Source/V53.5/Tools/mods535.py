from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from base535 import *
s=loadS()
for n,o in ids(s).items():
 if n in ('0937','0938','0940','0974','Dress','0959','0948','0958','0972'):
  print(n,o.name,'scale',o.scale[:],[(m.name,m.node_group.name,[i.default_value.name for x in m.node_group.nodes for i in x.inputs if i.type=='OBJECT' and i.default_value][:6])for m in o.modifiers if m.type=='NODES' and m.show_viewport])
print('others',[(o.name,o.type)for o in s.objects if o.type!='MESH'])
