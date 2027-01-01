from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import geom
R=ROOT541;T=R/'Temp'
h=hashlib.sha256(out.read_bytes()).hexdigest()
assert h.startswith('970a598f')
s,o=load541('B1',out);b16.activate(s,171);dg=C.evaluated_depsgraph_get()
data={}
for key in ['Metal','Seat','Pin','0948','0949','0950']:
 ob=o[key];p,f=geom(ob,dg);data[key+'p']=p;data[key+'f']=f
 print(key,ob.name,len(ob.data.vertices),len(p),len(f),ob.data.has_custom_normals,ob.parent,ob.matrix_world,flush=True)
 print('modifiers',[(m.name,m.type,bool(m.show_viewport))for m in ob.modifiers])
 print('shape keys',[(m.name,m.value) for m in ob.data.shape_keys.key_blocks]if ob.data.shape_keys else [])
 print('groups',[(m.index,m.name)for m in ob.vertex_groups][:50])
 print('materials',[(m.name)for m in ob.data.materials])
 print('custom',ob.keys())
 data[key+'r']=np.array([v.co[:]for v in ob.data.vertices])*1000
 data[key+'n']=np.array([v.normal[:]for v in ob.evaluated_get(dg).data.vertices])
np.savez(T/'tieGeom.npz',**data)
