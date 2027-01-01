from pathlib import Path
import sys
sys.dont_write_bytecode=True;sys.path.insert(0,str(Path(__file__).resolve().parent))
from base536 import *
from hit535 import tree,selfcheck
bpy.ops.wm.open_mainfile(filepath=str(P6),load_ui=False)
sc=next(s for s in B.scenes if s.get('trial')=='U1')
oo=ids(sc);activate(sc,0)
o=oo['0937']
patches=[[628,629,1002,1007],[625,630,676],[626,631,636],[632,633,637]]
def kadd(amt):
 m=o.shape_key_add(name='U1 · 后颈修形',from_mix=False);dst=np.empty((len(o.data.vertices),3),'f')
 m.data.foreach_get('co',dst.ravel());d=np.zeros_like(dst)
 for j,z in enumerate(amt):d[patches[j]]=np.asarray([-.018*z,-.22*z,z])
 m.data.foreach_set('co',np.ascontiguousarray(dst+.001*d@np.linalg.inv(np.array(o.matrix_world)[:3,:3]).T,dtype='f').ravel())
 m.value=0;return m
candidates=[(0,-1.81,0,2.1),(1.7,-1.2,-.3,1.15),(1.,-1.41,-.46,1.15),(1.8,-1,0,1.45),(.56,-1.52,-.03,1.65),(0,-.81,-.09,1.07),(0,-.385,0,.42)]
keys=[kadd(a) for a in candidates]
samples=[0,37,78,120,121,137,144,150,157,163,164,171]
for amt,key in zip(candidates,keys):
 key.value=1.
 total=[]
 for f in samples:
  activate(sc,f);dg=C.evaluated_depsgraph_get();p,t=geom(o,dg);h=selfcheck(tree(p,t),t)
  total.append(len(h))
 print(amt,total,flush=True)
 key.value=0.
