import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from b15 import *

sc,o,_=get15('C1',True)
v=[];f=[];dp=[];q=[]
for i in range(172):
 activate(sc,i);dg=C.evaluated_depsgraph_get()
 p,t=geom(o['0940'],dg)
 vp,ft=geom(o['Dress'],dg);sk,sf=geom(o['0972'],dg)
 v.append(p);f.append(t);dp.append(vp);q.append(sk)
 if i%40==0:print(i,p.shape,t.shape,flush=True)
np.savez(temp/'raw.npz',v=np.array(v,'f'),f=np.array(f,'i'),d=np.array(dp,'f'),t=ft,b=np.array(q,'f'),bf=sf)

