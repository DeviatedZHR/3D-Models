from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
s,o=load541('B1',next((ROOT541/'Temp/rev6').glob('*.blend')));b16.activate(s,171);dg=C.evaluated_depsgraph_get()
m=o['0940'];print([(x.name,x.type)for x in m.modifiers],m.matrix_world.tolist() if hasattr(m.matrix_world,'tolist')else m.matrix_world,m.data.has_custom_normals,flush=True)
p,f=b16.geom(m,dg);d=np.load(ROOT541/'Temp/hoodGeo.npz')
print('delta',abs(p-d['0940v']).max(),abs(p[238:325]-d['0940v'][238:325]).max(),'is smooth',m.evaluated_get(dg).data.polygons[491].use_smooth,flush=True)
print([(a.name,a.data_type,a.domain)for a in m.data.attributes],flush=True)
ev=m.evaluated_get(dg).data
norm=np.array([tuple(a.vector)for a in ev.corner_normals]);n=np.array([a.vertex_index for a in ev.loops]);np.savez(ROOT541/'Temp/chestBasis.npz',p=p,f=f,norm=norm,n=n)
for i in [279,281,274,271,267,280,284]:print(i,norm[n==i].round(2),flush=True)
