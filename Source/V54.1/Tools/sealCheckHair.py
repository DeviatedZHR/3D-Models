from pathlib import Path
import sys,collections
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
T=ROOT541/'Temp'
A=ROOT541.parent/'基石少女-V54.1-定档'
candidate=A/'基石少女-V54.1-B1-定档.blend'

s,o=load541('B1',candidate);hair=o['0538'];hk=hair.data.shape_keys
print(hk,[(x.name,x.mute)for x in hk.key_blocks])
def test():
 a=hair.modifiers[0].object;vs=[]
 for i in (171,37):
  s.frame_set(i);dg=C.evaluated_depsgraph_get();ar=a.evaluated_get(dg);m=np.array((ar.matrix_world@ar.pose.bones['DEF-Head'].matrix).inverted())
  v,f=b16.geom(hair,dg);vs.append(v@m[:3,:3].T+m[:3,3]*1000)
 print('delta',np.linalg.norm(vs[0]-vs[1],axis=1).max(),[x.value for x in hk.key_blocks],flush=True)
test()
hk.animation_data_clear()
for x in list(hk.key_blocks)[1:]:x.value=0;x.mute=True
test()