from pathlib import Path
import sys,time
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R.parent/'V53.12/Tools'))
from b12 import *
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'Tools'))
s,o,src=get12('Z1')
from mathutils.bvhtree import BVHTree
import json,math
dg=C.evaluated_depsgraph_get()
for n in ['0972','0973','Dress']:
 ob=o[n];v,t=geom(ob,dg)
 print(n,len(ob.data.vertices),v.shape,t.shape,ob.name,list(ob.keys())[:15],ob.parent.name if ob.parent else '-',ob.matrix_world)
 print('mods',[(m.name,m.type)for m in ob.modifiers])
 print('mats',[m.name for m in ob.data.materials])
 if n=='0972':print(v[[2951,2960,3100]])
 print('position ranges',v.min(0),v.max(0))
 print('normals',np.cross(v[t[0,1]]-v[t[0,0]],v[t[0,2]]-v[t[0,0]]))
print('extras',[(ob.name,len(ob.data.vertices),ob.get('id524'))for ob in add_ons(s,o)])

