from pathlib import Path
import sys,numpy as np
base54=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(base54.parent/'V53.5/Tools'))
import build535 as b
from hit535 import tree,selfcheck
old=b.U5
base54=Path(__file__).resolve().parents[1]
out=base54/'Temp/Recovery'
d=np.load(old/'offset.npy').copy();ix=np.flatnonzero(b.k.lab=='Dress')
d[ix[656]]-=np.array([.24,-.29,0])
d[ix[[442,469,749]]]+=np.array([-.84,1.09,0])
source_load=np.load
def route(path,*args,**kwargs):
 if Path(path)==old/'offset.npy':return d
 return source_load(path,*args,**kwargs)
b.rr.dump=lambda *a,**kw:None
np.load=route
sc,s1,obs=b.start()
b.activate(sc,0);dg=b.C.evaluated_depsgraph_get()
o=obs['Dress'];m=o.evaluated_get(dg).data;p=b.coords(o,dg)
t=np.empty((len(m.loop_triangles),3),'i');m.loop_triangles.foreach_get('vertices',t.ravel())
pair=selfcheck(tree(p,t),t)
idx=ix
for h,b0 in pair:
 print('tri',t[h].tolist(),t[b0].tolist(),np.round(p[t[h]].mean(0),1),np.round(p[t[b0]].mean(0),1))
np.savez(out/'dress.npz',p=p,t=t,pair=pair,idx=idx)
