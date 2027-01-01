from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parent))
from b13 import *
sc,o,src=initial()
z={};nms=labels+['0973','0972','0610','0727']
for i in range(172):
 activate(sc,i);d=C.evaluated_depsgraph_get()
 ang=[src.pose.bones[b+'足D'].matrix.to_quaternion().rotation_difference(src.pose.bones['下半身'].matrix.to_quaternion()).angle for b in ['左','右']]
 hip=np.mean([np.array(src.matrix_world@src.pose.bones[b+'足D'].head)for b in ['左','右']],axis=0)*1000
 z[str(i)+'a']=np.r_[ang,hip]
 if i>130 or max(ang)>.08:print(i,np.round(z[str(i)+'a'],3),flush=True)
 if i and i<131 and max(ang)<.08:continue
 p=[];ix=[0]
 for n in nms:
  v,t=indexed(o[n],d)[:2]if n in labels else geom(o[n],d)
  if n=='0972':t=t[(v[t,2].min(1)<hip[2]+260)&(v[t,2].max(1)>hip[2]-600)]
  z[str(i)+'t'+n]=t+ix[-1];p.append(v);ix.append(ix[-1]+len(v))
 z[str(i)+'p']=np.vstack(p)
 if not i:oldix=ix;print(ix,flush=True)
np.savez(temp/'all.npz',ix=ix,names=nms,**z)
