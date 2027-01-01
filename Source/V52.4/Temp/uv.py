from pathlib import Path
import sys
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Tools'))
from rig import *
load(src)
for n in ['0937','0940']:
 o=next(ob for ob in C.scene.objects if ob.type=='MESH' and get(ob)==n)
 m=o.data;name=m.materials[0].node_tree.nodes['UV Map'].uv_map
 print(n,name,list(m.uv_layers.keys()))
 d=m.uv_layers[name] if name else m.uv_layers.active
 p=np.array([v.co[:] for v in m.vertices])*1000
 u=np.array([v.uv[:]for v in d.data]);idx=np.array([v.vertex_index for v in m.loops])
 x,y,z=p[idx].T;ok=(x<10)&(x>-123)&(y<-70)&(z>1250)
 print(np.round(np.unique(np.c_[p[idx][ok],u[ok]*4096].round(1),axis=0),1)[:65])
 print('nodes',[(m.name,m.type) for m in o.modifiers])
