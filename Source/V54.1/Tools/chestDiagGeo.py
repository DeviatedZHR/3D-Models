from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import geom
R=ROOT541;T=R/'Temp'
h=hashlib.sha256(out.read_bytes()).hexdigest()
assert h.startswith('6d1626b7')
print(h,flush=True)
s,o=load541('B1',out);b16.activate(s,171);dg=C.evaluated_depsgraph_get()
ob=o['0940'];p,f=geom(ob,dg)
print(ob.name,len(ob.data.vertices),len(p),ob.data.has_custom_normals)
print('modifiers',[(x.name,x.type,bool(x.show_viewport))for x in ob.modifiers])
print('shapes',[(x.name,x.value)for x in ob.data.shape_keys.key_blocks if abs(x.value)>1.e-5]if ob.data.shape_keys else None)
print('keys',list(ob.keys()))
sel=[248,251,252,253,254,255,259,270,271,272,273,274,275,277,279,281,317]
for j in sel:
 v=ob.data.vertices[j]
 print(j, np.array(ob.matrix_world@v.co).round(4)*1000,p[j].round(1),[(ob.vertex_groups[g.group].name,round(g.weight,3))for g in v.groups if g.weight>.001])
m=ob.evaluated_get(dg).data
m.calc_loop_triangles()
v=np.array([l.vertex_index for l in m.loops]);nx=np.array([l.vector[:]for l in m.corner_normals]);nf=np.array([l.normal[:]for l in m.loop_triangles]);fi=np.array([l.loops[:]for l in m.loop_triangles])
M=np.array(ob.matrix_world)[:3,:3]
np.savez(T/'chestDiagGeo.npz',p=p,f=f,v=v,nx=nx,nf=nf,fi=fi,M=M,h=h)
