from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
from base5311 import *
sc,oo,src=get5311('Y3')
o=oo['0972'];fs=oo['Facing']
print('mesh',len(o.data.vertices),[(m.type,m.show_viewport,m.show_render)for m in o.modifiers])
g=fs.modifiers[0].node_group
for node in g.nodes:
 if node.bl_idname=='FunctionNodeCompare':
  print([(i.name,i.type,i.enabled,i.is_linked,str(i.default_value)) for i in node.inputs[:6]])
for fr in (171,37,160):
 data=[]
 for u in (True,False):
  for m in o.modifiers:
   if m.type=='MASK':m.show_viewport=u
  activate(sc,fr);C.view_layer.update()
  dg=C.evaluated_depsgraph_get()
  v,f=geom(o,dg);tr=tree(v,f);p,t=geom(fs,dg);data.append(p)
  print(fr,len(v),p.min(0),p.max(0),np.percentile([tr.find_nearest(pt)[3]for pt in p],[0,50,100]))
 print('max delta',np.max(np.linalg.norm(data[0]-data[1],axis=1)))

