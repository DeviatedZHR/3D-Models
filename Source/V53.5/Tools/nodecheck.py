from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from base535 import *
sc=loadS()
for m in ids(sc)['0938'].modifiers:
 if not m.name.startswith('529'):continue
 for n in m.node_group.nodes:
  print(n.type,n.label,n.name,[(i.name,str(i.default_value)[:45])for i in n.inputs if not i.is_linked and not i.hide and hasattr(i,'default_value')][:3])

