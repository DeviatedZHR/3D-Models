import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b15 import *

sc,o,a=initial();co=o['0940']
links=[]
for row in json.loads((audit/'refsB1.json').read_text('utf8')):
 m=co.modifiers[row['index']];ns=m.node_group.nodes
 node=ns[row['node']];links.append(node)
 if row['node']!='Object Info':continue
 print(row['index'])
 for n in ns:
  if n.bl_idname=='GeometryNodeInputNamedAttribute':print(n.name,n.inputs['Name'].default_value);continue
  print(n.name[:20],getattr(n,'operation',''),','.join((l.from_node.name[:12]+l.from_node.name[12:])for i in n.inputs for l in i.links),[(i.name,round(i.default_value,5))for i in n.inputs if not i.is_linked and i.enabled and i.type=='VALUE'])
before=links[0].inputs[0].default_value
saved={};log={}
for f in [171,37,130,150,160,140]:
 activate(sc,f)
 def data():
  C.view_layer.update()
  return geom(co,C.evaluated_depsgraph_get())
 def result():
  p,t=data();ct=tree(p,t);dr,dt=geom(o['Dress'],C.evaluated_depsgraph_get());sk,st=geom(o['0972'],C.evaluated_depsgraph_get())
  return p,t,dict(self=len(selfcheck(ct,t)),Dress=len(hits(ct,tree(dr,dt))),skin=len(hits(ct,tree(sk,st))))
 v,t,r=result()
 if f in (171,37):
  for j,n in enumerate(links):
   n.inputs[0].default_value=o['Dress'];w,_=data();n.inputs[0].default_value=before;d=np.linalg.norm(v-w,axis=1)
   if len(d[d>.001]):print('control',j,f,sum(d>.001),d.max(),v[d>.001].min(0).round(),v[d>.001].max(0).round())
  for idx in reversed([0,4,5,6,7,8,11,20,21,22,23,30,32]):
   for j,m in enumerate(co.modifiers):m.show_viewport=j<=idx
   x,y=data()
   saved[f's{idx}_{f}']=x;saved[f't{idx}_{f}']=y
  for m in co.modifiers:m.show_viewport=True
 for n in links:n.inputs[0].default_value=o['Dress']
 w,h,b=result();saved[f'w{f}']=w;saved[f'h{f}']=h;log[f]=[r,b];print('test',f,r,b)
 for n in links:n.inputs[0].default_value=before
np.savez(temp/'trace.npz',**saved)
(audit/'testTarget.json').write_text(json.dumps(log),'utf8')
