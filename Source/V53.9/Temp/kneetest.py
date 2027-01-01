from pathlib import Path
import sys
R=Path(__file__).resolve().parents[2]
sys.path[:0]=[str(R/'V53.9/Tools'),str(R/'V53.8/Tools')]
from ctx538 import *
import knee539
sc,oo,src=begin(p8,'W1')
if 'pose' in sys.argv:
 import pose539
 pose539.apply(sc,oo,src)
if 'old' not in sys.argv:knee539.apply(sc,oo,src)
skin=oo['0972'].copy()
for m in list(skin.modifiers):
 if m.type=='MASK':skin.modifiers.remove(m)
sc.collection.objects.link(skin)
socks=[]
fs=[0,150,160,162,140,171,156]
if 'all' in sys.argv:fs=range(139,172)
cache=[]
for f in fs:
 activate(sc,f);dg=C.evaluated_depsgraph_get()
 key=['0972','0959','0960','0965','0966','Dress','0940']
 ob=parts(oo,dg,key)
 p,t=ob['0972'];t=t[(p[t,2].min(1)<860)&(p[t,2].max(1)>230)&(np.abs(p[t,0]).min(1)<200)]
 tr=tree(p,t);sh=selfcheck(tr,t)
 e=[len(sh)]
 for lab in key[1:]:
  e.append(len(hits(tr,tree(*ob[lab]))))
 pp=coords(skin,dg)
 a,b,c,d=[ob[t0] for t0 in key[1:5]]
 socks.append(np.vstack([a[0],b[0],c[0],d[0]]))
 socktri=np.vstack([a[1],b[1]+len(a[0]),c[1]+len(a[0])+len(b[0]),d[1]+len(a[0])+len(b[0])+len(c[0])])
 cache.append(np.array([v.co[:] for v in oo['0972'].data.vertices]) if 0 else pp)
 print(f,e, 'self',p[t[sh[:4,0]]].mean(1).round(1)if len(sh)else '',flush=True)
np.savez(Path(__file__).resolve().parents[1]/'Temp'/('knee'+sys.argv[-1]+'.npz'),socks=socks,st=socktri,v=np.asarray(cache),frames=np.array(fs))
