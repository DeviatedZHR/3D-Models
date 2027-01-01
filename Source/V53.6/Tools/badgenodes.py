import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base536 import *
sc,t,oo=start()
modify(sc,oo,True)

for n in ['0000','0954','0974']:
 o=oo[n]
 for m in o.modifiers:
  if m.type!='NODES':continue
  print(n,m.name,len(m.node_group.nodes),m.show_viewport)
  for nd in m.node_group.nodes:
   if nd.type in ['OBJECT_INFO','INPUT_NAMED_ATTRIBUTE','SAMPLE_INDEX','INPUT_INDEX','GROUP','SAMPLE_NEAREST_SURFACE','INPUT_NORMAL']:
    print(nd.type,[x.default_value if x.type in ['INT','STRING','OBJECT'] and not x.is_linked else [(y.from_node.name)for y in x.links]for x in nd.inputs if x.enabled])
