from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
T=ROOT541/'Temp'
A=ROOT541.parent/'基石少女-V54.1-定档'
candidate=A/'基石少女-V54.1-B1-定档.blend'

s,o=load541('B1',out)
import ridgeFinish
ridgeFinish.apply(s,o)
hair=o['0538'];hk=hair.data.shape_keys
for key in list(hk.key_blocks)[1:]:key.mute=True
arm=hair.modifiers[0].object
for i in (171,23,27,33,37,44,50,53):
 b16.activate(s,i);dg=C.evaluated_depsgraph_get()
 a=arm.evaluated_get(dg);rig=np.array(a.matrix_world@a.pose.bones['DEF-Head'].matrix)
 v,f=b16.geom(hair,dg);h=b16.tree(v,f)
 d={'v':v,'f':f,'rig':rig}
 for x in ['0937','0938','0939','0943','0940','0972','Dress','Facing']:
  p,t=b16.geom(o[x],dg);b=b16.tree(p,t);d[x]=p;d[x+'f']=t
  hits=np.asarray(b16.hits(h,b))
  if hits.size:
   z=v[np.unique(f[hits[:,0]])]; print(i,x,len(hits),z.min(0).round(),z.max(0).round(),(v.min(0).round(),v.max(0).round())if x=='0937'else '',flush=True)
 np.savez(T/f'sealClash{i}.npz',**d)