import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b15 import *

sc,o,a=initial()
activate(sc,171)
co=o['0940']
g=[]
for j,m in enumerate(co.modifiers):
 if m.type!='NODES':
  print(j,m.type,m.name);continue
 ns=m.node_group.nodes
 tr=[n for n in ns if n.type=='OBJECT_INFO']
 print(j,m.name,','.join(n.inputs[0].default_value.name if n.inputs[0].default_value else '-' for n in tr))
 for n in tr:
  ob=n.inputs[0].default_value
  if ob and ob.get('v5313proxy'):
   ks=set(t.inputs['Name'].default_value for t in ns if t.type=='INPUT_NAMED_ATTRIBUTE')
   print('found',n.name,m.node_group.name,len(ns),ks)
   g.append(dict(index=j,modifier=m.name,group=m.node_group.name,node=n.name,object=ob.name,attrs=list(ks),to=[l.to_node.name for l in n.outputs['Geometry'].links]))
print('base points',len(co.data.vertices),'current',len(geom(co,C.evaluated_depsgraph_get())[0]))
print('attr',[(i.name,i.data_type)for i in co.data.attributes if 'v53' in i.name.lower()])
print('parent',co.parent,co.matrix_world)
(audit/'refsB1.json').write_text(json.dumps(g,ensure_ascii=False,indent=1),'utf8')

