import sys
sys.path.insert(0,'Tools')
from core13 import *
sc=source()['T1'];activate(sc,0);ar=rigof(sc);ob=ids(sc)
print('root',[(o.name,o.type) for o in sc.collection.objects])
print('nonchildren',[o.name for o in sc.objects if not any(o.name in cl.objects for cl in sc.collection.children)])
print('arm',ar.matrix_world)
for f in [0,1,170]:
 activate(sc,f)
 for n in ['DEF-UpperArm_1.L','DEF-Forearm_1.L','DEF-Wrist.L']:
  a=ar.pose.bones[n];print(f,n,a.parent.name,a.rotation_mode,list(a.head),list(a.rotation_quaternion))
for n in ['0972','0939','0958','Dress','0940']:
 o=ob[n];print(n,o.matrix_world,[(m.type,m.name)for m in o.modifiers]);print([k.name for k in o.data.shape_keys.key_blocks]if o.data.shape_keys else None)
 for m in o.modifiers:
  if m.type=='NODES' and m.node_group.animation_data:print(m.name,len(m.node_group.animation_data.drivers))

