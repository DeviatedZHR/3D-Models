import bpy,sys
sys.path.insert(0,'D:/model/V53.3/Tools')
from core533 import *
sc=source()['R1'];activate(sc,0);obs=ids(sc)
for n,o in obs.items():
 for mod in o.modifiers:
  if mod.type!='NODES':continue
  targets=[]
  for nd in mod.node_group.nodes:
   if nd.type=='OBJECT_INFO':
    x=nd.inputs[0].default_value
    targets.append((x.name if x else None,nd.transform_space,nd.inputs[1].default_value,len(nd.outputs['Geometry'].links)))
  if targets:print(n,mod.name,targets[:9])
