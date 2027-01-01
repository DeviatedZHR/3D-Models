from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
from foldbase import *
import rear4 as r
s,o,src=sourceF()

for f in [171,0,37,85,130,140,144,150,160]:
 activate(s,f);dg=C.evaluated_depsgraph_get()
 c=np.mean([np.array(src.matrix_world@src.pose.bones[side+'足D'].head) for side in ('左','右')],0)*1000
 a=np.array([src.pose.bones[side+'足D'].matrix.to_quaternion().rotation_difference(src.pose.bones['下半身'].matrix.to_quaternion()).angle for side in ('左','右')])
 print('frame',f,'c',c.round(2),'ang',a.round(2),flush=True)
 if f==171:
  print('std',std)
  for n in ['Dress','0940','0953','Middle','Cascade','Turn']+r.anchors+r.feathers:
   v,t=geom(o[n],dg)
   print(n,len(v),len(o[n].data.vertices),v.min(0).round(),v.max(0).round())
 L=['0972','0973','Middle','Cascade','Turn','0952']+r.labels
 data={n:geom(o[n],dg) for n in L}
 np.savez(cacheF/f'restback{f}.npz',c=c,**{n+'v':v for n,(v,t) in data.items()},**{n+'t':t for n,(v,t) in data.items()})

