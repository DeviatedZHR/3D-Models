from pathlib import Path
import sys,bpy,numpy as np,json,time
R=Path(__file__).resolve().parents[1];T=R/'Temp'
sys.path.insert(0,str(R/'Tools'))
from base541 import load541,out,b16,C
s,o=load541('B1',out)
for k in ('0937','0940','0943'):
 b=o[k]
 for m in b.modifiers:
  if m.type!='NODES':continue
  print(k,m.name,[n.inputs[0].default_value.name for n in m.node_group.nodes if n.type=='OBJECT_INFO' and n.inputs[0].default_value],flush=True)
 print(k,[a.name for a in b.data.attributes if 'KS541' in a.name],b.matrix_world)
 print(k,[p.material_index for p in b.data.polygons[:10]])
