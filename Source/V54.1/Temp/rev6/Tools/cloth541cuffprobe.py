from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541('B1',out)
for k in ('0938','0939','0941','0942'):
 ob=o[k]
 print(k, ob.name, ob.data.uv_layers.keys(),ob.data.uv_layers.active.name,len(ob.data.loops))
 m=ob.data.materials[0]
 for n in m.node_tree.nodes:
  if n.type=='TEX_IMAGE':
   print(n.name,n.image.name,n.image.size[:],n.image.colorspace_settings.name,[i.from_node.name for i in n.inputs['Vector'].links], n.image.filepath)
  if n.type in ('UVMAP','ATTRIBUTE','TEX_COORD'):print(n.name,getattr(n,'uv_map',getattr(n,'attribute_name','')))
 print([n.name for n in m.node_tree.nodes if n.type in ['GROUP','BUMP']])

