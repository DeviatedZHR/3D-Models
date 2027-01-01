import sys,os
from pathlib import Path
sys.path.insert(0,str(Path('../V53.2/Tools').resolve()))
from core532 import *
rr.load(P)
sc=next(x for x in B.scenes if x['trial']=='R1');activate(sc,0)
ob=ids(sc);arm=rigof(sc);o=ob['0972']
print(o.matrix_world,[(m.type,m.name)for m in o.modifiers]);print(o.data.has_custom_normals)
print([(b.name,b.value)for b in o.data.shape_keys.key_blocks][:30])
for b in arm.pose.bones:
 if b.name.endswith('.L') and ('Finger' in b.name or 'Wrist' in b.name or 'Thumb' in b.name or 'Arm' in b.name):print(b.name,np.round(np.array(b.head)*1000,2),np.round(np.array(b.tail)*1000,2))
x=morph10.coords(o.data.vertices)
np.save('Temp/armbase.npy',x)
print('diff',np.max(abs(morph10.coords(o.evaluated_get(C.evaluated_depsgraph_get()).data.vertices)-x)))
print('allgroups',[(g.index,g.name)for g in o.vertex_groups if any(z in g.name for z in ['Finger','Wrist','Thumb','Forearm']) and g.name.endswith('.L')])
