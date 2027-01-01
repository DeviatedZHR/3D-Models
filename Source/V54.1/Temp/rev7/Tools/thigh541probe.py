from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from base541 import *
from b16 import geom,coords
R=ROOT541;T=R/'Temp'
s,o=load541('B1',out);b16.activate(s,171)
ob=o['0972'];m=ob.data
print('matrix',ob.matrix_world,flush=True)
print('mods',[(x.name,x.type,x.show_viewport,x.show_render)for x in ob.modifiers],flush=True);print('keys',m.shape_keys,flush=True)
if m.shape_keys:print('shapes',len(m.shape_keys.key_blocks),[x.name for x in m.shape_keys.key_blocks][:30])
print('attrs',[(x.name,x.domain)for x in m.attributes],flush=True);print(len(m.vertices),m.has_custom_normals,m.users)
dg=C.evaluated_depsgraph_get();p,f=geom(ob,dg);print('body',p.shape,f.shape)
print('other',list(o.keys())[:75])
v=np.array([x.co[:]for x in m.vertices]);M=np.array(ob.matrix_world)
verts=v@M[:3,:3].T+M[:3,3]
np.savez(T/'thigh541base.npz',v=v,p=p,f=f,M=M,base=verts*1000)
