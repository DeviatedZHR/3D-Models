import sys,pathlib
root=pathlib.Path('D:/model/V53.1')
sys.path[:0]=[str(root/'Tools'),str(root.parent/'V53/Tools')]
from core53 import *
from sleeve12 import mesh,points,spin
from sleeve13 import coords
rr.load(P);sc=next(s for s in B.scenes if s['trial']=='P3');activate(sc,0);ob=ids(sc)
o=ob['0938'];m=o.data;sk=m.shape_keys;print('mods', [(mod.name,mod.type)for mod in o.modifiers])
print('keys', [k.name for k in sk.key_blocks]);print('at',m.attributes.keys())
for j in [945,1147]:
 print("vertex",j,m.vertices[j].co,[(o.vertex_groups[i.group].name,i.weight)for i in m.vertices[j].groups])
for f in [0,1,13,37,85,120,130,137,140,150,160,171]:
 activate(sc,f)
 p=points(mesh(o))
 print(f,'keys',[(k.name,round(k.value,3))for k in sk.key_blocks if abs(k.value)>.00001], np.round(p[[945,1147]],2).tolist())

