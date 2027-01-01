from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.11/FoldStudy/Tools'))
from foldbase import *
sc,o,src=trialF('Y5')
p=Path(__file__).resolve().parents[1]/'Temp'
print(o['0973'].matrix_world[:],o['0973'].modifiers[:],flush=True)
vs={};th={};ts={}
for frame in range(172):
 activate(sc,frame);dg=C.evaluated_depsgraph_get()
 rot=lambda side:src.pose.bones[side+'足D'].matrix.to_quaternion().rotation_difference(src.pose.bones['下半身'].matrix.to_quaternion()).angle
 a=[rot(side)for side in ['左','右']]
 th[str(frame)]=a
 if max(a)>.02:print(frame,*np.round(a,4),flush=True)
 if frame<130:continue
 for n in ['0972','0973','Dress','0940']:
  v,t=indexed(o[n],dg)[:2] if n=='0940' else geom(o[n],dg)
  if frame==130:
   if n=='0972':t=t[(v[t,2].max(1)>720)&(v[t,2].min(1)<1150)&(abs(v[t,0]).min(1)<219)]
   ts[n+'F']=t
  vs.setdefault(n,[]).append(v)
np.savez(p/'shortD.npz',th=np.array(list(th.values())),**ts,**vs)


