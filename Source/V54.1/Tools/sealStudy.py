from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
T=ROOT541/'Temp'
A=ROOT541.parent/'基石少女-V54.1-定档'
candidate=A/'基石少女-V54.1-B1-定档.blend'

s,o=load541('B1',out)
hair=o['0538'];hk=hair.data.shape_keys
for key in list(hk.key_blocks)[1:]:key.mute=True
for i in (171,18,24,31,37,42,48,57,85,130):
 b16.activate(s,i)
 dg=C.evaluated_depsgraph_get();h=b16.tree(*b16.geom(hair,dg))
 print('HIT',i,[(x,n)for x in ['0937','0940','0943','0938','0939','0972','Dress','Facing'] if(n:=len(b16.hits(h,b16.tree(*b16.geom(o[x],dg)))))],flush=True)
for x in [*o,*(t for t in s.objects if t.get('waist13') or t.get('binding13'))]:
 ob=o.get(x) if isinstance(x,str) else x
 if ob.type!='MESH' or ob.hide_render: continue
 v,f=b16.geom(ob,dg)
 if len(v) and v[:,2].min()<990 and v[:,2].max()>490 and abs(v[:,0]).min()<240 and not (isinstance(x,str) and x.startswith(('06','07','08'))):
  print(str(x),v.min(0).round(),v.max(0).round(),[n.inputs[0].default_value.name for m in ob.modifiers if m.type=='NODES' for n in m.node_group.nodes if n.type=='OBJECT_INFO' and n.inputs[0].default_value][:6])
from renders541 import prep,shot
prep(s)
for i in [37,171]:
 shot(s,T/f'sealH{i}.webp',i,28,(0,0,1475),568,(585,540),5,0)
