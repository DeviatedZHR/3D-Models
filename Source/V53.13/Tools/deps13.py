from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from b13 import *
s,o,a=get13("A1")
d=o['Dress']
print('obj',d.name,d.hide_render,[(x.name,x.get('id524'),x.get('id523'))for x in s.objects if x.get('v5313proxy')]);import inspect;print(inspect.getsource(_ids) if '_ids' in globals() else inspect.getsource(begin))
print('found',[(ob.name,ob.hide_render,[(k) for k,oo in o.items() if oo==ob]) for ob in s.objects if ob.get('waist13') or ob.get('binding13')])
for ob in s.objects:
 for m in ob.modifiers:
  if m.type=='NODES':
   g=m.node_group
   for n in g.nodes:
    if n.type=='OBJECT_INFO' and n.inputs[0].default_value==d:
     print('uses',ob.name,m.name,g.name,n.name)
   for k in []:
    if type(m[k])==bpy.types.Object and m[k]==d:print('attr',ob.name,m.name,k)
  if getattr(m,'target',None)==d:print('target',ob.name,m.name)
  if getattr(m,'object',None)==d:print('object',ob.name,m.name)
print('dress',d.name,'coat',o['0940'].name)
print('users',[(type(t).__name__,t.name)for t in bpy.data.user_map(subset=[d])[d]])
