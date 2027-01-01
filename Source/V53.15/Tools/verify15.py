import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b15 import *

links=[]
summary={}
for tag in ['B1','C1']:
 sc,o,src=get15(tag,False);co=o['0940'];dr=o['Dress'];activate(sc,171)
 trace=[]
 for j,m in enumerate(co.modifiers):
  if m.type!='NODES':continue
  for n in m.node_group.nodes:
   if n.type!='OBJECT_INFO':continue
   obj=n.inputs[0].default_value
   if obj is None:continue
   if obj==dr or obj.get('v5313proxy'):
    trace.append(dict(index=j,modifier=m.name,group=m.node_group.name,node=n.name,target=obj.name,target_code=obj.get('id524'),direct=obj==dr))
 refs=[x for x in trace if x['index'] in [6,21,22,23]]
 assert len(refs)==5 and all(x['direct']==(tag=='C1')for x in refs)
 assert sum(bool(m.get('v5313proxy'))for m in sc.objects)==int(tag=='B1')
 summary[tag]=dict(refs=refs,all=trace,coatTopology=[len(co.data.vertices),len(co.data.polygons)],visible=sorted([ob.get('id524',ob.get('id523','extra'))or 'extra'for ob in sc.objects if ob.type=='MESH' and not ob.hide_render]))
 assert all(a['target_code']=='Dress'for a in trace if tag=='C1')
print([(n,len(q['all']))for n,q in summary.items()])
assert summary['B1']['coatTopology']==summary['C1']['coatTopology']
assert summary['B1']['visible']==summary['C1']['visible']
(audit/'control15.json').write_text(json.dumps(summary,ensure_ascii=False,indent=1),'utf8')

